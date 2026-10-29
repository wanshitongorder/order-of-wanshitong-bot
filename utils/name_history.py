"""
Resolves renamed players: the Deng's Den player lookup knows every name a player had on a server, so a name read from a
screenshot that matches nobody on the roster (an old or new name) can still be tied to a stored player id.
"""
from __future__ import annotations

import asyncio
import logging
import os

import aiohttp

import database
from utils import name_match

logger = logging.getLogger("wan-shi-tong-bot.name_history")

API_BASE = os.getenv("SWEEP_API_BASE", "https://dengsden.com/avatar/api")
REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=15)
MAX_LOOKUPS = 40  # per call, so a bad screenshot can't turn into a flood of requests
LOOKUP_DELAY = 0.2


async def lookup_player_id(session: aiohttp.ClientSession, server: int, name: str) -> int | None:
    """The player id the source has for a current or former name on the server, None when unknown or unreachable."""
    try:
        async with session.get(f"{API_BASE}/player", params={"server": server, "name": name}) as resp:
            if resp.status != 200:
                return None
            data = await resp.json(content_type=None)
        return int(data["player_id"])
    except (aiohttp.ClientError, asyncio.TimeoutError, ValueError, KeyError, TypeError):
        return None


async def guild_player_by_history(guild_id: int, name: str) -> dict | None:
    """The guild's stored player (player_id, player_name, active) that once or now had this name, for the Search box."""
    server = await _api_server(guild_id)
    if not server:
        return None
    async with aiohttp.ClientSession(timeout=REQUEST_TIMEOUT) as session:
        pid = await lookup_player_id(session, server, name)
    return next((p for p in await database.list_guild_player_names(guild_id) if p["player_id"] == pid), None)


async def _api_server(guild_id: int) -> int | None:
    """The guild's server as the source numbers it: /setup stores the world (1081), the source wants 81."""
    server = await database.get_server_number(guild_id)
    return server and (server % 1000 or server)


async def resolve_renames(guild_id: int, names: list[str], results: list[dict], index: dict) -> list[dict]:
    """Second chance for the names match_rows left to the admin (status none or review): ask the source who had that
    name and, when that player is one of the guild's, resolve it as confident. The pairing is saved as an alias, so the
    same name never needs another lookup. Returns results (changed in place).
    """
    server = await _api_server(guild_id)
    pending = [i for i, res in enumerate(results) if res["status"] in ("none", "review")]
    if not server or not pending:
        return results
    taken = {res["player_id"] for res in results if res["player_id"] is not None}
    found: list[tuple[str, int]] = []
    async with aiohttp.ClientSession(timeout=REQUEST_TIMEOUT) as session:
        for n, i in enumerate(pending[:MAX_LOOKUPS]):
            if n:
                await asyncio.sleep(LOOKUP_DELAY)
            pid = await lookup_player_id(session, server, names[i])
            player = index["by_id"].get(pid)
            if player is None or pid in taken:
                continue
            taken.add(pid)
            results[i] = {"status": "confident", "player_id": pid, "name": player["player_name"], "alternatives": []}
            found.append((name_match.normalize(names[i]), pid))
    if found:
        await database.save_aliases(guild_id, found, 0)
    return results
