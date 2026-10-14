"""
Daily data sweep for the special guilds: stores the roster of the top alliances on the guild's game server into the same
weekly tables /sync fills, so /stats and /playerstats work without an uploaded export.
"""
from __future__ import annotations

import asyncio
from collections import Counter
import datetime as dt
import logging
import os

import aiohttp
from discord.ext import tasks

import database
from events.observed import post_weekly_reports

logger = logging.getLogger("wan-shi-tong-bot.sweep")

API_BASE = os.getenv("SWEEP_API_BASE", "https://dengsden.com/avatar/api")
DEFAULT_SERVER = 81  # used when a special guild hasn't set its server with /setserver
TOP_ALLIANCES = 4
TAG_SAMPLE_SIZE = 3  # member profiles read per alliance when only the tag is missing
CHECK_EVERY_HOURS = 1  # how often to look for a new snapshot; the source refreshes around 07:00 UTC but skips some days
REQUEST_DELAY_SEC = 0.2
REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=30)


async def _get_json(session: aiohttp.ClientSession, path: str, **params) -> dict | None:
    try:
        async with session.get(f"{API_BASE}/{path}", params=params) as resp:
            if resp.status != 200:
                logger.warning("Sweep request %s returned HTTP %s", path, resp.status)
                return None
            return await resp.json(content_type=None)
    except (aiohttp.ClientError, asyncio.TimeoutError, ValueError):
        logger.warning("Sweep request %s failed", path, exc_info=True)
        return None
    finally:
        await asyncio.sleep(REQUEST_DELAY_SEC)


def _to_int(value) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _role(grade) -> str | None:
    """The source's alliance grade as the rank /sync exports use: grade 5 is R5, grade 4 is R4, and so on."""
    grade = _to_int(grade)
    return f"R{grade}" if grade and grade > 0 else None


async def _top_alliances(session: aiohttp.ClientSession, server: int) -> list[dict] | None:
    """The top alliances as {"name", "avatar", "power"}, strongest first, or None if the board couldn't be read."""
    alliances = await _get_json(session, "board", board="alliance_power", server=server, page=0)
    if not alliances or not alliances.get("rows"):
        return None
    return [
        {"name": row["name"], "avatar": row.get("avatar") or "", "power": str(row.get("value"))}
        for row in alliances["rows"][:TOP_ALLIANCES]
    ]


def _fingerprint(top: list[dict]) -> str:
    """Identifies one snapshot of the alliance board: the top alliances and their power."""
    return "|".join(f"{a['name']}={a['power']}" for a in top)


async def current_fingerprint(server: int) -> str | None:
    """The fingerprint of the board as the source serves it right now (one request), or None if it can't be read."""
    async with aiohttp.ClientSession(timeout=REQUEST_TIMEOUT) as session:
        top = await _top_alliances(session, server)
    return _fingerprint(top) if top else None


def _api_server(configured: int | None) -> int:
    # The bot stores world numbers (e.g. 1081); the source numbers the same server 81.
    return (configured % 1000 or configured) if configured else DEFAULT_SERVER


_names_cache: dict[int, tuple[float, list[str]]] = {}


async def top_alliance_names(guild_id: int) -> list[str]:
    """Names of the top alliances on the guild's server, cached for a few minutes (used by /alliancestats autocomplete).
    """
    server = _api_server(await database.get_server_number(guild_id))
    cached = _names_cache.get(server)
    if cached and dt.datetime.now().timestamp() - cached[0] < 600:
        return cached[1]
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=2.5)) as session:
        top = await _top_alliances(session, server)
    names = [a["name"] for a in top] if top else []
    if names:
        _names_cache[server] = (dt.datetime.now().timestamp(), names)
    return names or (cached[1] if cached else [])


async def _top_alliance_members(session: aiohttp.ClientSession, server: int, top: list[dict] | None = None) -> list[dict] | None:
    """Board rows of every player in the top alliances, or None if the alliance list couldn't be read."""
    top = top or await _top_alliances(session, server)
    if not top:
        return None

    members: list[dict] = []
    seen: set[int] = set()
    for entry in top:
        alliance = entry["name"]
        data = await _get_json(session, "player", server=server, name=alliance)
        for m in (data or {}).get("members") or []:
            player_id = _to_int(m.get("user_no"))
            if player_id is None or player_id in seen or not m.get("name"):
                continue
            seen.add(player_id)
            members.append({
                "player_id": player_id, "name": m["name"], "value": m.get("power"), "alliance": alliance, "avatar": m.get("avatar"),
                "alliance_role": _role(m.get("grade")),
            })
    return members or None


async def _player_stats(session: aiohttp.ClientSession, server: int, row: dict) -> dict:
    """One member's record; falls back to the board's power value if the profile can't be loaded."""
    record = {
        "player_id": int(row["player_id"]), "name": row["name"],
        "power": _to_int(row.get("value")), "resources": None, "pvp_points": None, "alliance": row.get("alliance"), "tag": "", "avatar": row.get("avatar") or "",
        "alliance_role": row.get("alliance_role"),
    }
    data = await _get_json(session, "player", server=server, name=row["name"])
    if not data or _to_int(data.get("player_id")) != record["player_id"]:  # unreachable, or a different player with the same name
        return record
    stats = data.get("stats") or {}
    record["tag"] = stats.get("ally_tag") or ""
    record["avatar"] = data.get("avatar") or record["avatar"]
    # The snapshot boards are what the source updates every time; the profile's `stats` block (and the roster power)
    # can lag behind them, so they are only the fallback.
    record["power"] = _to_int(stats.get("power")) or record["power"]
    record["pvp_points"] = _to_int(stats.get("pvpkill_pt"))
    for board in data.get("boards") or []:
        value = _to_int(board.get("value"))
        if board.get("board") == "rss":
            record["resources"] = value
        elif board.get("board") == "power" and value is not None:
            record["power"] = value
        elif board.get("board") == "pvp" and value is not None:
            record["pvp_points"] = value
    return record


async def _snapshot_time(session: aiohttp.ClientSession) -> float | None:
    """Unix time the source's current data was taken at, or None if it couldn't be read."""
    meta = await _get_json(session, "meta")
    taken_at = ((meta or {}).get("snapshot") or {}).get("taken_at")
    try:
        return dt.datetime.fromisoformat(taken_at.replace("Z", "+00:00")).timestamp()
    except (AttributeError, ValueError):
        return None


async def collect_server(server: int) -> tuple[list[dict], list[dict], str] | None:
    """Fetch the top alliances, their players and the board's fingerprint for one API server (once, however many
    guilds share it).
    """
    async with aiohttp.ClientSession(timeout=REQUEST_TIMEOUT) as session:
        top = await _top_alliances(session, server)
        rows = await _top_alliance_members(session, server, top)
        if not rows:
            return None
        players = [await _player_stats(session, server, row) for row in rows]
    tags = _majority_tags(players)
    alliances = [{"name": a["name"], "tag": tags.get(a["name"], ""), "avatar": a["avatar"]} for a in top]
    return players, alliances, _fingerprint(top)


def _majority_tags(players: list[dict]) -> dict[str, str]:
    """An alliance has one tag: the most common one among its members (a stray profile can show another)."""
    counts: dict[str, Counter] = {}
    for p in players:
        if p["tag"]:
            counts.setdefault(p["alliance"], Counter())[p["tag"]] += 1
    return {alliance: c.most_common(1)[0][0] for alliance, c in counts.items()}


async def collect_backfill(server: int, missing: set[str]) -> dict | None:
    """Fetch only what `missing` needs. The alliance avatars come with the alliance board (1 request), the members'
    alliance/avatar with each alliance's roster (1 per alliance), and the tags from a few member profiles per
    alliance.
    """
    async with aiohttp.ClientSession(timeout=REQUEST_TIMEOUT) as session:
        top = await _top_alliances(session, server)
        if not top:
            return None
        result: dict = {"members": None, "alliance_avatars": {a["name"]: a["avatar"] for a in top}, "alliance_tags": {}}
        if not missing & {"alliance", "avatar", "tag", "role"}:
            return result
        members = await _top_alliance_members(session, server, top)
        if not members:
            return None
        result["members"] = members
        if "tag" in missing:
            samples = [m for a in top for m in [x for x in members if x["alliance"] == a["name"]][:TAG_SAMPLE_SIZE]]
            profiles = [await _player_stats(session, server, m) for m in samples]
            result["alliance_tags"] = _majority_tags(profiles)
        return result


async def store_for_guild(guild_id: int, players: list[dict], alliances: list[dict], snapshot_at: float, fingerprint: str) -> int:
    now = dt.datetime.now(dt.timezone.utc)
    iso_year, iso_week, _ = now.isocalendar()
    monday = (now - dt.timedelta(days=now.weekday())).date()
    return await database.store_sweep(
        guild_id, now.strftime("%Y-%m-%dT%H:%M:%S+00:00"), iso_year, iso_week, monday.isoformat(), players, alliances,
        int(snapshot_at), fingerprint,
    )


def start_sweep_loop(bot, guild_ids: list[int]) -> None:
    if not guild_ids:
        return

    async def sweep_all() -> None:
        async with aiohttp.ClientSession(timeout=REQUEST_TIMEOUT) as session:
            taken_at = await _snapshot_time(session)
        if taken_at is None:
            logger.warning("Sync check skipped: couldn't read when the data was last updated")
            return
        # Guilds on the same game server share one fetch; its result is copied into each guild.
        due: dict[int, dict[int, dict | None]] = {}  # server -> guild -> its last stored sweep, for guilds on an older snapshot
        backfill: dict[int, dict[int, set[str]]] = {}  # server -> guild -> data missing from its stored rows
        for guild_id in guild_ids:
            try:
                server = _api_server(await database.get_server_number(guild_id))
                run = await database.get_sweep_run(guild_id)
                logger.info(
                    "Sync check for guild %s: snapshot %s, stored snapshot %s -> %s", guild_id,
                    dt.datetime.fromtimestamp(taken_at, dt.timezone.utc).isoformat(timespec="seconds"),
                    dt.datetime.fromtimestamp(run["snapshot_at"], dt.timezone.utc).isoformat(timespec="seconds") if run else "none",
                    "newer snapshot" if run is None or taken_at > run["snapshot_at"] else "up to date",
                )
                if run is None or taken_at > run["snapshot_at"]:
                    due.setdefault(server, {})[guild_id] = run
                elif missing := await database.get_missing_sweep_data(guild_id):  # swept before those columns existed
                    backfill.setdefault(server, {})[guild_id] = missing
            except Exception:
                logger.exception("Sweep failed for guild %s", guild_id)
        if not due and not backfill:
            logger.info("Sync check: data not updated since the last sweep (snapshot %s)", dt.datetime.fromtimestamp(taken_at, dt.timezone.utc).isoformat())
            return

        for server, runs in due.items():
            try:
                # The snapshot time can run ahead of the data, so confirm the board really changed before the full fetch.
                fingerprint = await current_fingerprint(server)
                guilds = [g for g, run in runs.items() if run is None or run["fingerprint"] != fingerprint]
                if not guilds:
                    logger.info("Server %s: the snapshot is newer but its data hasn't changed yet, checking again later", server)
                    continue
                logger.info("Sync is starting for server %s (guilds %s)", server, guilds)
                collected = await collect_server(server)
                if not collected:
                    logger.warning("Sweep for server %s found no data", server)
                    continue
                players, alliances, fingerprint = collected
            except Exception:
                logger.exception("Sweep failed for server %s", server)
                continue
            for guild_id in guilds:
                try:
                    stored = await store_for_guild(guild_id, players, alliances, taken_at, fingerprint)
                    logger.info("Sweep stored %s players for guild %s", stored, guild_id)
                except Exception:
                    logger.exception("Sweep failed for guild %s", guild_id)
                    continue
                try:
                    await post_weekly_reports(bot, guild_id)
                except Exception:
                    logger.exception("Weekly inactives report failed for guild %s", guild_id)

        # Data is current but some columns are empty: fetch only what those need, not every player's profile.
        for server, per_guild in backfill.items():
            try:
                needed = set().union(*per_guild.values())
                logger.info("Filling missing %s for server %s (guilds %s)", sorted(needed), server, list(per_guild))
                data = await collect_backfill(server, needed)
                if data is None:
                    logger.warning("Backfill for server %s found no data", server)
                    continue
                for guild_id, missing in per_guild.items():
                    await database.backfill_sweep(
                        guild_id, data["members"], data["alliance_avatars"], data["alliance_tags"], missing
                    )
                    logger.info("Filled %s for guild %s", sorted(missing), guild_id)
            except Exception:
                logger.exception("Backfill failed for server %s", server)

    @tasks.loop(hours=CHECK_EVERY_HOURS)
    async def sweep_loop():
        await sweep_all()

    @sweep_loop.before_loop
    async def _wait_ready():
        await bot.wait_until_ready()  # the loop's first iteration then runs at startup, catching up after downtime

    sweep_loop.start()
