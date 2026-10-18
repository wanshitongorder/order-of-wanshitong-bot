"""
Public homepage (`/`, static, describes the bot) plus a read-only HTTP API exposing one
alliance's overview + player/Discord-link data (`/api/alliance`, key-gated).
"""
from __future__ import annotations

import hmac
import logging
import os
from pathlib import Path

from aiohttp import web

import database
from web.guide import render_guide
from web.homepage import render_home, render_privacy, render_terms
from web.mgm import render_mgm
from web.svs import render_svs

logger = logging.getLogger("wan-shi-tong-bot.webapi")

API_KEY = os.getenv("API_KEY")

_PORT = os.getenv("SERVER_PORT") or os.getenv("PORT") or "8080"

STATIC_DIR = Path(__file__).resolve().parent / "static"


async def _static_cache_headers(request: web.Request, response: web.StreamResponse) -> None:
    """Let browsers/CDNs cache /static/ assets. Images rarely change; css/js keep unhashed
    names, so they get a short lifetime instead."""
    if not request.path.startswith("/static/") or response.status != 200:
        return
    if request.path.startswith("/static/img/"):
        response.headers["Cache-Control"] = "public, max-age=604800"
    else:
        response.headers["Cache-Control"] = "public, max-age=3600"


def _authorized(request: web.Request) -> bool:
    if not API_KEY:
        return False
    supplied = request.headers.get("X-API-Key") or request.query.get("key")
    return bool(supplied) and hmac.compare_digest(supplied, API_KEY)


async def handle_alliance(request: web.Request) -> web.Response:
    if not _authorized(request):
        return web.json_response({"error": "unauthorized"}, status=401)

    identifier = request.query.get("alliance")
    if not identifier:
        return web.json_response(
            {"error": "missing 'alliance' query parameter (the alliance's name or tag)"}, status=400
        )

    guild_id = await database.get_guild_id_by_alliance(identifier)
    if guild_id is None:
        return web.json_response({"error": "no alliance found with that name or tag"}, status=404)

    overview = await database.get_alliance_overview(guild_id)
    players = await database.get_alliance_players_public(guild_id)
    return web.json_response({
        "alliance": overview,
        "players": [
            {
                "player_id": p["player_id"],
                "player_name": p["player_name"],
                "active": p["active"],
                "discord_id": p["discord_user_id"],
                # Snapshot taken by /linkplayer when an admin links this player (not a live
                # Discord lookup), so both are null until the player is linked.
                "discord_username": p["discord_username"],
                "discord_nickname": p["discord_nickname"],
                # Separately, whatever the alliance's own export recorded for this player --
                # may be stale or differ from the two fields above.
                "discord_name_from_export": p["discord_name"],
            }
            for p in players
        ],
    })


_HOME_PAGE = render_home()  # static
_GUIDE_PAGE = render_guide()
_MGM_PAGE = render_mgm()
_SVS_PAGE = render_svs()
_PRIVACY_PAGE = render_privacy()
_TERMS_PAGE = render_terms()


async def handle_home(request: web.Request) -> web.Response:
    """Public homepage describing the bot -- no API key needed, no per-guild data."""
    return web.Response(text=_HOME_PAGE, content_type="text/html")


async def handle_guide(request: web.Request) -> web.Response:
    return web.Response(text=_GUIDE_PAGE, content_type="text/html")


async def handle_mgm(request: web.Request) -> web.Response:
    return web.Response(text=_MGM_PAGE, content_type="text/html")


async def handle_svs(request: web.Request) -> web.Response:
    return web.Response(text=_SVS_PAGE, content_type="text/html")


async def handle_privacy(request: web.Request) -> web.Response:
    return web.Response(text=_PRIVACY_PAGE, content_type="text/html")


async def handle_terms(request: web.Request) -> web.Response:
    return web.Response(text=_TERMS_PAGE, content_type="text/html")


def start_web_api(bot) -> None:
    """
    Starts the homepage + API in the bot's event loop. Always starts (the homepage needs no
    key), but /api/alliance stays 401-locked until API_KEY is set in the environment.
    """
    if not API_KEY:
        logger.warning("API_KEY not set in the environment. /api/alliance will reject every request.")

    app = web.Application()
    app.on_response_prepare.append(_static_cache_headers)
    app.router.add_get("/", handle_home)
    app.router.add_get("/guide", handle_guide)
    app.router.add_get("/mgm", handle_mgm)
    app.router.add_get("/svs", handle_svs)
    app.router.add_get("/privacy", handle_privacy)
    app.router.add_get("/terms", handle_terms)
    app.router.add_get("/api/alliance", handle_alliance)
    app.router.add_static("/static/", path=STATIC_DIR)

    async def _run():
        try:
            runner = web.AppRunner(app)
            await runner.setup()
            site = web.TCPSite(runner, "0.0.0.0", int(_PORT))
            await site.start()
            logger.info(f"Web server listening on 0.0.0.0:{_PORT} (/ homepage, /api/alliance?alliance=<name-or-tag>)")
        except Exception:
            logger.exception(f"Failed to start web server on 0.0.0.0:{_PORT}")

    bot.loop.create_task(_run())
