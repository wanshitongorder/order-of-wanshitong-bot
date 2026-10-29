"""
Daily data sweep: stores the roster of the alliances each guild follows (/setup) into the same weekly tables /sync
fills, so /stats and /playerstats work without an uploaded export. Alliances followed by several guilds are read once.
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
DEFAULT_SERVER = 81  # used to seed a special guild that has no server or followed alliances yet
TOP_ALLIANCES = 4  # what such a special guild follows until it runs /setup
MAX_BOARD_PAGES = 40  # safety stop when reading the whole alliance board
TAG_SAMPLE_SIZE = 3  # member profiles read per alliance when only the tag is missing
MAX_EARLIER_NAMES = 3  # extra profile lookups per player (under former names) when the current name isn't found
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


def _board_entry(row: dict) -> dict:
    return {"name": row["name"], "avatar": row.get("avatar") or "", "power": str(row.get("value")), "tag": row.get("ally_tag") or ""}


async def _alliance_board(session: aiohttp.ClientSession, server: int, pages: int | None = None) -> list[dict] | None:
    """The server's alliances as {"name", "avatar", "power", "tag"}, strongest first (all pages, or the first `pages`),
    or None if the board couldn't be read.
    """
    entries: list[dict] = []
    seen: set[str] = set()
    for page in range(pages or MAX_BOARD_PAGES):
        data = await _get_json(session, "board", board="alliance_power", server=server, page=page)
        rows = (data or {}).get("rows") or []
        if not rows:
            break
        for row in rows:
            if row.get("name") and row["name"] not in seen:
                seen.add(row["name"])
                entries.append(_board_entry(row))
        per = _to_int(data.get("per")) or len(rows)
        if len(rows) < per:
            break
    return entries or None


async def _top_alliances(session: aiohttp.ClientSession, server: int) -> list[dict] | None:
    """The top alliances as {"name", "avatar", "power", "tag"}, strongest first, or None if the board couldn't be read."""
    board = await _alliance_board(session, server, pages=1)
    return board[:TOP_ALLIANCES] if board else None


def _fingerprint(entries: list[dict]) -> str:
    """Identifies one snapshot of the alliance board: the alliances given (strongest first) and their power."""
    return "|".join(f"{a['name']}={a['power']}" for a in entries)


def _tracked_entries(board: list[dict], names: list[str]) -> list[dict]:
    """The board entries of the followed alliances, in board order; a name the board no longer lists is left out."""
    wanted = {n.lower() for n in names}
    return [a for a in board if a["name"].lower() in wanted]


def _api_server(configured: int | None) -> int:
    # The bot stores world numbers (e.g. 1081); the source numbers the same server 81.
    return (configured % 1000 or configured) if configured else DEFAULT_SERVER


_names_cache: dict[int, tuple[float, list[dict]]] = {}


async def server_alliances(server_number: int | None) -> list[dict]:
    """Every alliance on the game server as {"name", "tag"}, strongest first, cached for a few minutes (the /setup picker
    and autocomplete). `server_number` is the world number the guild stored (e.g. 1081).
    """
    server = _api_server(server_number)
    cached = _names_cache.get(server)
    if cached and dt.datetime.now().timestamp() - cached[0] < 600:
        return cached[1]
    async with aiohttp.ClientSession(timeout=REQUEST_TIMEOUT) as session:
        board = await _alliance_board(session, server)
    entries = [{"name": a["name"], "tag": a["tag"]} for a in board] if board else []
    if entries:
        _names_cache[server] = (dt.datetime.now().timestamp(), entries)
    return entries or (cached[1] if cached else [])


async def server_alliance_names(server_number: int | None) -> list[str]:
    """Names of every alliance on the game server, strongest first."""
    return [a["name"] for a in await server_alliances(server_number)]


async def top_alliance_names(guild_id: int) -> list[str]:
    """The strongest alliances on the guild's server (what a special guild follows before /setup)."""
    return (await server_alliance_names(await database.get_server_number(guild_id)))[:TOP_ALLIANCES]


async def _alliance_members(session: aiohttp.ClientSession, server: int, top: list[dict]) -> list[dict] | None:
    """Board rows of every player in the given alliances, or None if there are none."""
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


async def _player_stats(session: aiohttp.ClientSession, server: int, row: dict, earlier_names: list[str] = ()) -> dict:
    """One member's record; falls back to the board's power value if the profile can't be loaded. The roster shows a
    player's current name, but the source's name index can lag behind a rename, so the profile is also tried under the
    names the player had before (`earlier_names`, newest first).
    """
    record = {
        "player_id": int(row["player_id"]), "name": row["name"],
        "power": _to_int(row.get("value")), "resources": None, "pvp_points": None, "alliance": row.get("alliance"), "tag": "", "avatar": row.get("avatar") or "",
        "alliance_role": row.get("alliance_role"),
    }
    data = None
    for name in [row["name"], *[n for n in earlier_names if n != row["name"]][:MAX_EARLIER_NAMES]]:
        found = await _get_json(session, "player", server=server, name=name)
        if found and _to_int(found.get("player_id")) == record["player_id"]:  # not a different player with the same name
            data = found
            break
    if not data:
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


async def collect_server(
    server: int, board: list[dict], names: list[str], earlier_names: dict[int, list[str]] | None = None,
) -> tuple[list[dict], list[dict]] | None:
    """Fetch the players of the named alliances (found on `board`) for one API server, once however many guilds follow
    them. `earlier_names` maps a player id to the names it had before (database.get_earlier_names). Returns
    (players, alliances) or None when none of them could be read.
    """
    top = _tracked_entries(board, names)
    async with aiohttp.ClientSession(timeout=REQUEST_TIMEOUT) as session:
        rows = await _alliance_members(session, server, top)
        if not rows:
            return None
        earlier_names = earlier_names or {}
        players = [await _player_stats(session, server, row, earlier_names.get(row["player_id"], [])) for row in rows]
    tags = _majority_tags(players)
    alliances = [{"name": a["name"], "tag": tags.get(a["name"]) or a["tag"], "avatar": a["avatar"]} for a in top]
    return players, alliances


def _majority_tags(players: list[dict]) -> dict[str, str]:
    """An alliance has one tag: the most common one among its members (a stray profile can show another)."""
    counts: dict[str, Counter] = {}
    for p in players:
        if p["tag"]:
            counts.setdefault(p["alliance"], Counter())[p["tag"]] += 1
    return {alliance: c.most_common(1)[0][0] for alliance, c in counts.items()}


async def collect_backfill(server: int, missing: set[str], names: list[str]) -> dict | None:
    """Fetch only what `missing` needs for the named alliances. The alliance avatars come with the alliance board, the
    members' alliance/avatar with each alliance's roster (1 per alliance), and the tags from a few member profiles per
    alliance.
    """
    async with aiohttp.ClientSession(timeout=REQUEST_TIMEOUT) as session:
        board = await _alliance_board(session, server)
        top = _tracked_entries(board or [], names)
        if not top:
            return None
        result: dict = {"members": None, "alliance_avatars": {a["name"]: a["avatar"] for a in top}, "alliance_tags": {}}
        if not missing & {"alliance", "avatar", "tag", "role"}:
            return result
        members = await _alliance_members(session, server, top)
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


async def _seed_special_guilds(special_guild_ids: list[int]) -> None:
    """A special guild that never ran /setup follows the top alliances of its server, as the sweep always did."""
    followed = await database.list_sweep_guilds()
    for guild_id in special_guild_ids:
        if guild_id in followed or await database.get_tracked_alliances(guild_id):
            continue
        try:
            names = await top_alliance_names(guild_id)
            if names:
                await database.set_tracked_alliances(guild_id, names, await database.get_server_number(guild_id) or DEFAULT_SERVER)
                logger.info("Guild %s follows the top alliances %s until it runs /setup", guild_id, names)
        except Exception:
            logger.exception("Couldn't seed the followed alliances of guild %s", guild_id)


def _for_guild(players: list[dict], alliances: list[dict], names: list[str]) -> tuple[list[dict], list[dict]]:
    """The part of a server fetch a guild follows; each guild must store only its own alliances."""
    wanted = {n.lower() for n in names}
    return (
        [p for p in players if (p["alliance"] or "").lower() in wanted],
        [a for a in alliances if a["name"].lower() in wanted],
    )


def start_sweep_loop(bot, special_guild_ids: list[int] | None = None) -> None:
    async def sweep_all() -> None:
        async with aiohttp.ClientSession(timeout=REQUEST_TIMEOUT) as session:
            taken_at = await _snapshot_time(session)
        if taken_at is None:
            logger.warning("Sync check skipped: couldn't read when the data was last updated")
            return
        await _seed_special_guilds(special_guild_ids or [])
        guilds = await database.list_sweep_guilds()
        # Guilds on the same game server share one fetch; each stores only the alliances it follows.
        due: dict[int, dict[int, tuple[dict | None, list[str]]]] = {}  # server -> guild -> (its last sweep, followed alliances)
        backfill: dict[int, dict[int, tuple[set[str], list[str]]]] = {}  # server -> guild -> (data missing, followed alliances)
        for guild_id, names in guilds.items():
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
                    due.setdefault(server, {})[guild_id] = (run, names)
                elif missing := await database.get_missing_sweep_data(guild_id):  # swept before those columns existed
                    backfill.setdefault(server, {})[guild_id] = (missing, names)
            except Exception:
                logger.exception("Sweep failed for guild %s", guild_id)
        if not due and not backfill:
            logger.info("Sync check: data not updated since the last sweep (snapshot %s)", dt.datetime.fromtimestamp(taken_at, dt.timezone.utc).isoformat())
            return

        for server, runs in due.items():
            try:
                # The snapshot time can run ahead of the data, so confirm the followed alliances really changed before
                # the full fetch.
                async with aiohttp.ClientSession(timeout=REQUEST_TIMEOUT) as session:
                    board = await _alliance_board(session, server)
                if not board:
                    logger.warning("Sweep for server %s couldn't read the alliance board", server)
                    continue
                fingerprints = {g: _fingerprint(_tracked_entries(board, names)) for g, (_, names) in runs.items()}
                guilds_due = [g for g, (run, _) in runs.items() if fingerprints[g] and (run is None or run["fingerprint"] != fingerprints[g])]
                if not guilds_due:
                    logger.info("Server %s: the snapshot is newer but its data hasn't changed yet, checking again later", server)
                    continue
                wanted = sorted({n for g in guilds_due for n in runs[g][1]}, key=str.lower)
                logger.info("Sync is starting for server %s (guilds %s, %s alliances)", server, guilds_due, len(wanted))
                collected = await collect_server(server, board, wanted, await database.get_earlier_names(guilds_due))
                if not collected:
                    logger.warning("Sweep for server %s found no data", server)
                    continue
                players, alliances = collected
            except Exception:
                logger.exception("Sweep failed for server %s", server)
                continue
            for guild_id in guilds_due:
                try:
                    own_players, own_alliances = _for_guild(players, alliances, runs[guild_id][1])
                    if not own_players:
                        logger.warning("Sweep for guild %s found none of its alliances %s", guild_id, runs[guild_id][1])
                        continue
                    stored = await store_for_guild(guild_id, own_players, own_alliances, taken_at, fingerprints[guild_id])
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
                needed = set().union(*(m for m, _ in per_guild.values()))
                wanted = sorted({n for _, names in per_guild.values() for n in names}, key=str.lower)
                logger.info("Filling missing %s for server %s (guilds %s)", sorted(needed), server, list(per_guild))
                data = await collect_backfill(server, needed, wanted)
                if data is None:
                    logger.warning("Backfill for server %s found no data", server)
                    continue
                for guild_id, (missing, names) in per_guild.items():
                    own = {n.lower() for n in names}
                    members = None if data["members"] is None else [m for m in data["members"] if m["alliance"].lower() in own]
                    await database.backfill_sweep(
                        guild_id, members, {n: v for n, v in data["alliance_avatars"].items() if n.lower() in own},
                        {n: v for n, v in data["alliance_tags"].items() if n.lower() in own}, missing,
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
