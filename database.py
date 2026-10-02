"""
Database layer for the ARC Alliance Bot.

Stores data extracted from .owstcanonical uploads, scoped per Discord guild
(guild_id) so multiple servers using this bot never see each other's data.
"""
from __future__ import annotations

import os
import time
from typing import Iterable, Optional

import aiosqlite

from events.data import INITIAL_SERVERS
from utils.parser import ParsedArchive

DB_PATH = os.getenv("DB_PATH", os.path.join(os.path.dirname(__file__), "alliance.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS guild_settings (
    guild_id TEXT PRIMARY KEY,
    sync_channel_id INTEGER,
    server_number INTEGER,
    event_channel_id INTEGER,
    event_role_id INTEGER,
    stats_role_id INTEGER,
    playerstats_role_id INTEGER
);

CREATE TABLE IF NOT EXISTS event_reminders_sent (
    guild_id TEXT NOT NULL,
    event_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    occurrence_ms INTEGER NOT NULL,
    PRIMARY KEY (guild_id, event_id, kind, occurrence_ms)
);

-- Events an admin has switched off for reminders. Opt-out (not opt-in) so newly added events default to on.
CREATE TABLE IF NOT EXISTS event_reminder_disabled (
    guild_id TEXT NOT NULL,
    event_id TEXT NOT NULL,
    PRIMARY KEY (guild_id, event_id)
);

-- Admin-created links between in-game players and Discord accounts. One owner per player; a Discord user can own several (alts).
CREATE TABLE IF NOT EXISTS player_links (
    guild_id TEXT NOT NULL,
    player_id INTEGER NOT NULL,
    discord_user_id TEXT NOT NULL,
    discord_username TEXT,
    discord_nickname TEXT,
    linked_by TEXT NOT NULL,
    linked_at INTEGER NOT NULL,
    PRIMARY KEY (guild_id, player_id)
);
CREATE INDEX IF NOT EXISTS idx_player_links_user ON player_links (guild_id, discord_user_id);

-- Officer follow-up notes on players (e.g. "still active or retiring?"). Kept apart from `players` so /sync never overwrites them.
-- Append-only history: a player's current follow-up is their newest row.
CREATE TABLE IF NOT EXISTS player_followups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id TEXT NOT NULL,
    player_id INTEGER NOT NULL,
    status TEXT NOT NULL,
    note TEXT,
    created_by TEXT NOT NULL,
    created_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_player_followups_player ON player_followups (guild_id, player_id, id);

-- Manual gatherer timers (/gathertimer): at most one per player per resource. Rows stay after firing so the panel can prefill the last duration_sec.
CREATE TABLE IF NOT EXISTS gather_timers (
    guild_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    resource TEXT NOT NULL,
    duration_sec INTEGER NOT NULL,
    ends_at_ms INTEGER NOT NULL,
    channel_id INTEGER,
    notified INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (guild_id, user_id, resource)
);
CREATE INDEX IF NOT EXISTS idx_gather_timers_due ON gather_timers (notified, ends_at_ms);

-- Where a player wants gatherer timers delivered: 'dm' (default) or 'channel'.
CREATE TABLE IF NOT EXISTS gather_prefs (
    guild_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    notify_mode TEXT NOT NULL,
    PRIMARY KEY (guild_id, user_id)
);

-- Every known game server and its release date. Bot-wide, not per guild. Seeded from events.data.INITIAL_SERVERS,
-- extended and corrected with /addserver, and loaded into events.data.SERVERS at startup.
CREATE TABLE IF NOT EXISTS servers (
    server_id INTEGER PRIMARY KEY,
    release_date TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sync_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id TEXT NOT NULL,
    uploaded_by TEXT NOT NULL,
    database_sha256 TEXT NOT NULL,
    canonical_revision TEXT,
    alliance_name TEXT,
    alliance_tag TEXT,
    players_count INTEGER,
    weeks_count INTEGER,
    invasions_count INTEGER,
    imported_at INTEGER NOT NULL,
    UNIQUE(guild_id, database_sha256)
);

CREATE TABLE IF NOT EXISTS alliances (
    guild_id TEXT NOT NULL,
    source_alliance_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    tag TEXT,
    PRIMARY KEY (guild_id, source_alliance_id)
);

CREATE TABLE IF NOT EXISTS players (
    guild_id TEXT NOT NULL,
    player_id INTEGER NOT NULL,
    player_name TEXT NOT NULL,
    active TEXT,
    alliance_role TEXT,
    join_date TEXT,
    leave_date TEXT,
    discord TEXT,
    discord_name TEXT,
    weekly_activity TEXT,
    activity_reason TEXT,
    reliable TEXT,
    inactive_since TEXT,
    updated_at INTEGER NOT NULL,
    PRIMARY KEY (guild_id, player_id)
);

CREATE TABLE IF NOT EXISTS weeks (
    guild_id TEXT NOT NULL,
    week_id TEXT NOT NULL,
    year INTEGER,
    week_number INTEGER,
    start_date TEXT,
    end_date TEXT,
    member_records INTEGER,
    total_power INTEGER,
    total_resources INTEGER,
    PRIMARY KEY (guild_id, week_id)
);

CREATE TABLE IF NOT EXISTS weekly_players (
    guild_id TEXT NOT NULL,
    week_id TEXT NOT NULL,
    player_id INTEGER NOT NULL,
    player_name_snapshot TEXT,
    power INTEGER,
    resources INTEGER,
    pvp_points INTEGER,
    record_status TEXT,
    PRIMARY KEY (guild_id, week_id, player_id),
    FOREIGN KEY (guild_id, week_id) REFERENCES weeks(guild_id, week_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS invasions (
    guild_id TEXT NOT NULL,
    invasion_id TEXT NOT NULL,
    date_utc TEXT,
    boss TEXT,
    difficulty TEXT,
    level INTEGER,
    participants INTEGER,
    total_damage INTEGER,
    mvp_player_id INTEGER,
    mvp_name_snapshot TEXT,
    iso_year INTEGER,
    iso_week INTEGER,
    PRIMARY KEY (guild_id, invasion_id)
);

CREATE TABLE IF NOT EXISTS invasion_players (
    guild_id TEXT NOT NULL,
    invasion_id TEXT NOT NULL,
    player_id INTEGER NOT NULL,
    player_name_snapshot TEXT,
    damage INTEGER,
    rank INTEGER,
    PRIMARY KEY (guild_id, invasion_id, player_id),
    FOREIGN KEY (guild_id, invasion_id) REFERENCES invasions(guild_id, invasion_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_weekly_players_player ON weekly_players(guild_id, player_id);
CREATE INDEX IF NOT EXISTS idx_invasion_players_player ON invasion_players(guild_id, player_id);
CREATE INDEX IF NOT EXISTS idx_players_name ON players(guild_id, player_name);
"""


# Commands whose use an admin can restrict to a role (/rolesettings), mapped to their guild_settings column.
VIEW_ROLE_COLUMNS = {"stats": "stats_role_id", "playerstats": "playerstats_role_id"}


class DuplicateSyncError(Exception):
    """Raised when this exact file (by hash) was already synced for this guild."""


async def init_db() -> None:
    """Create tables if they don't exist. Call once on bot startup."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("PRAGMA foreign_keys = ON;")
        await db.executescript(SCHEMA)

        # Migration: guild_settings.server_number was added after initial release.
        async with db.execute("PRAGMA table_info(guild_settings)") as cur:
            columns = {row[1] async for row in cur}
        if "server_number" not in columns:
            await db.execute("ALTER TABLE guild_settings ADD COLUMN server_number INTEGER")
        # Migration: event reminder settings were added after server_number.
        if "event_channel_id" not in columns:
            await db.execute("ALTER TABLE guild_settings ADD COLUMN event_channel_id INTEGER")
        if "event_role_id" not in columns:
            await db.execute("ALTER TABLE guild_settings ADD COLUMN event_role_id INTEGER")
        # Migration: /rolesettings viewer roles for /stats and /playerstats.
        for column in VIEW_ROLE_COLUMNS.values():
            if column not in columns:
                await db.execute(f"ALTER TABLE guild_settings ADD COLUMN {column} INTEGER")

        # Migration: players.inactive_since was added for follow-up tracking.
        async with db.execute("PRAGMA table_info(players)") as cur:
            player_columns = {row[1] async for row in cur}
        if "inactive_since" not in player_columns:
            await db.execute("ALTER TABLE players ADD COLUMN inactive_since TEXT")

        # Migration: player_links.discord_username/discord_nickname were added so /linkplayer
        # keeps a snapshot of who a player is linked to, without needing a live Discord lookup.
        async with db.execute("PRAGMA table_info(player_links)") as cur:
            link_columns = {row[1] async for row in cur}
        if "discord_username" not in link_columns:
            await db.execute("ALTER TABLE player_links ADD COLUMN discord_username TEXT")
        if "discord_nickname" not in link_columns:
            await db.execute("ALTER TABLE player_links ADD COLUMN discord_nickname TEXT")

        # Migration: gatherer timers were stored in minutes before seconds were supported.
        async with db.execute("PRAGMA table_info(gather_timers)") as cur:
            gather_columns = {row[1] async for row in cur}
        if "duration_min" in gather_columns:
            await db.execute("ALTER TABLE gather_timers RENAME COLUMN duration_min TO duration_sec")
            await db.execute("UPDATE gather_timers SET duration_sec = duration_sec * 60")

        # Migration: servers added with /addserver used to live in custom_servers; they now share the servers table.
        async with db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'custom_servers'") as cur:
            has_custom_servers = await cur.fetchone() is not None
        if has_custom_servers:
            await db.execute("INSERT OR REPLACE INTO servers (server_id, release_date) SELECT server_id, release_date FROM custom_servers")
            await db.execute("DROP TABLE custom_servers")
        # Baseline list: only fills in servers the database doesn't know yet, never overwrites a stored date.
        await db.executemany("INSERT OR IGNORE INTO servers (server_id, release_date) VALUES (?, ?)", INITIAL_SERVERS.items())

        await db.commit()


async def store_parsed_archive(guild_id: int, uploaded_by: int, parsed: ParsedArchive) -> dict:
    """
    Upsert everything from a parsed .owstcanonical archive into this guild's
    slice of the database. Raises DuplicateSyncError if this exact file
    (by database_sha256) was already synced for this guild.

    Returns a summary dict for the confirmation message.
    """
    guild_id_str = str(guild_id)
    db_hash = parsed.manifest.get("database_sha256", "")

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("PRAGMA foreign_keys = ON;")

        # Duplicate-upload guard
        async with db.execute(
            "SELECT 1 FROM sync_log WHERE guild_id = ? AND database_sha256 = ?",
            (guild_id_str, db_hash),
        ) as cur:
            if await cur.fetchone() is not None:
                raise DuplicateSyncError("This exact export was already synced for this server.")

        now = int(time.time())

        await db.execute(
            """
            INSERT INTO alliances (guild_id, source_alliance_id, name, tag)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(guild_id, source_alliance_id) DO UPDATE SET
                name = excluded.name, tag = excluded.tag
            """,
            (guild_id_str, parsed.alliance.source_alliance_id, parsed.alliance.name, parsed.alliance.tag),
        )

        await db.executemany(
            """
            INSERT INTO players
                (guild_id, player_id, player_name, active, alliance_role, join_date, leave_date,
                 discord, discord_name, weekly_activity, activity_reason, reliable, inactive_since, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(guild_id, player_id) DO UPDATE SET
                player_name = excluded.player_name, active = excluded.active,
                alliance_role = excluded.alliance_role, join_date = excluded.join_date,
                leave_date = excluded.leave_date, discord = excluded.discord,
                discord_name = excluded.discord_name, weekly_activity = excluded.weekly_activity,
                activity_reason = excluded.activity_reason, reliable = excluded.reliable,
                inactive_since = excluded.inactive_since, updated_at = excluded.updated_at
            """,
            [
                (guild_id_str, p.player_id, p.player_name, p.active, p.alliance_role, p.join_date,
                 p.leave_date, p.discord, p.discord_name, p.weekly_activity, p.activity_reason,
                 p.reliable, p.inactive_since, now)
                for p in parsed.players
            ],
        )

        await db.executemany(
            """
            INSERT INTO weeks
                (guild_id, week_id, year, week_number, start_date, end_date,
                 member_records, total_power, total_resources)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(guild_id, week_id) DO UPDATE SET
                year = excluded.year, week_number = excluded.week_number,
                start_date = excluded.start_date, end_date = excluded.end_date,
                member_records = excluded.member_records, total_power = excluded.total_power,
                total_resources = excluded.total_resources
            """,
            [
                (guild_id_str, w.week_id, w.year, w.week_number, w.start_date, w.end_date,
                 w.member_records, w.total_power, w.total_resources)
                for w in parsed.weeks
            ],
        )

        await db.executemany(
            """
            INSERT INTO weekly_players
                (guild_id, week_id, player_id, player_name_snapshot, power, resources,
                 pvp_points, record_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(guild_id, week_id, player_id) DO UPDATE SET
                player_name_snapshot = excluded.player_name_snapshot, power = excluded.power,
                resources = excluded.resources, pvp_points = excluded.pvp_points,
                record_status = excluded.record_status
            """,
            [
                (guild_id_str, wp.week_id, wp.player_id, wp.player_name_snapshot, wp.power,
                 wp.resources, wp.pvp_points, wp.record_status)
                for wp in parsed.weekly_players
            ],
        )

        await db.executemany(
            """
            INSERT INTO invasions
                (guild_id, invasion_id, date_utc, boss, difficulty, level, participants,
                 total_damage, mvp_player_id, mvp_name_snapshot, iso_year, iso_week)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(guild_id, invasion_id) DO UPDATE SET
                date_utc = excluded.date_utc, boss = excluded.boss, difficulty = excluded.difficulty,
                level = excluded.level, participants = excluded.participants,
                total_damage = excluded.total_damage, mvp_player_id = excluded.mvp_player_id,
                mvp_name_snapshot = excluded.mvp_name_snapshot,
                iso_year = excluded.iso_year, iso_week = excluded.iso_week
            """,
            [
                (guild_id_str, inv.invasion_id, inv.date_utc, inv.boss, inv.difficulty, inv.level,
                 inv.participants, inv.total_damage, inv.mvp_player_id, inv.mvp_name_snapshot,
                 inv.iso_year, inv.iso_week)
                for inv in parsed.invasions
            ],
        )

        await db.executemany(
            """
            INSERT INTO invasion_players
                (guild_id, invasion_id, player_id, player_name_snapshot, damage, rank)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(guild_id, invasion_id, player_id) DO UPDATE SET
                player_name_snapshot = excluded.player_name_snapshot, damage = excluded.damage,
                rank = excluded.rank
            """,
            [
                (guild_id_str, ip.invasion_id, ip.player_id, ip.player_name_snapshot, ip.damage, ip.rank)
                for ip in parsed.invasion_players
            ],
        )

        await db.execute(
            """
            INSERT INTO sync_log
                (guild_id, uploaded_by, database_sha256, canonical_revision, alliance_name,
                 alliance_tag, players_count, weeks_count, invasions_count, imported_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                guild_id_str, str(uploaded_by), db_hash, parsed.manifest.get("canonical_revision"),
                parsed.alliance.name, parsed.alliance.tag, len(parsed.players), len(parsed.weeks),
                len(parsed.invasions), now,
            ),
        )

        await db.commit()

    return {
        "alliance_name": parsed.alliance.name,
        "alliance_tag": parsed.alliance.tag,
        "players": len(parsed.players),
        "weeks": len(parsed.weeks),
        "invasions": len(parsed.invasions),
        "count_mismatches": parsed.count_mismatches,
    }


async def get_latest_week(guild_id: int) -> Optional[dict]:
    """
    Most recent week for this guild, by (year, week_number), not by string
    sort of week_id, since week_id formats aren't guaranteed sortable.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT week_id, year, week_number, start_date, end_date,
                   member_records, total_power, total_resources
            FROM weeks
            WHERE guild_id = ?
            ORDER BY year DESC, week_number DESC
            LIMIT 1
            """,
            (str(guild_id),),
        ) as cur:
            row = await cur.fetchone()
            return dict(row) if row else None


async def get_power_leaderboard(guild_id: int, week_id: str, limit: Optional[int] = None) -> list[dict]:
    query = """
        SELECT COALESCE(p.player_name, wp.player_name_snapshot) AS name, wp.power AS value
        FROM weekly_players wp
        LEFT JOIN players p ON p.guild_id = wp.guild_id AND p.player_id = wp.player_id
        WHERE wp.guild_id = ? AND wp.week_id = ? AND wp.power IS NOT NULL
        ORDER BY wp.power DESC
    """
    params: list = [str(guild_id), week_id]
    if limit is not None:
        query += " LIMIT ?"
        params.append(limit)
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(query, params) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_resource_leaderboard(guild_id: int, week_id: str, limit: Optional[int] = None) -> list[dict]:
    query = """
        SELECT COALESCE(p.player_name, wp.player_name_snapshot) AS name, wp.resources AS value
        FROM weekly_players wp
        LEFT JOIN players p ON p.guild_id = wp.guild_id AND p.player_id = wp.player_id
        WHERE wp.guild_id = ? AND wp.week_id = ? AND wp.resources IS NOT NULL
        ORDER BY wp.resources DESC
    """
    params: list = [str(guild_id), week_id]
    if limit is not None:
        query += " LIMIT ?"
        params.append(limit)
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(query, params) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_power_alltime(guild_id: int, limit: Optional[int] = None) -> list[dict]:
    """
    "All time" for a snapshot metric (power) means each player's highest
    recorded value across every synced week.
    """
    query = """
        WITH ranked AS (
            SELECT player_id, power, player_name_snapshot,
                   ROW_NUMBER() OVER (PARTITION BY player_id ORDER BY power DESC) AS rn
            FROM weekly_players
            WHERE guild_id = ? AND power IS NOT NULL
        )
        SELECT COALESCE(p.player_name, r.player_name_snapshot) AS name, r.power AS value, p.active AS active
        FROM ranked r
        LEFT JOIN players p ON p.guild_id = ? AND p.player_id = r.player_id
        WHERE r.rn = 1
        ORDER BY r.power DESC
    """
    params: list = [str(guild_id), str(guild_id)]
    if limit is not None:
        query += " LIMIT ?"
        params.append(limit)
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(query, params) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_resources_alltime(guild_id: int, limit: Optional[int] = None) -> list[dict]:
    """Peak resources ever recorded per player, across all synced weeks. See get_power_alltime."""
    query = """
        WITH ranked AS (
            SELECT player_id, resources, player_name_snapshot,
                   ROW_NUMBER() OVER (PARTITION BY player_id ORDER BY resources DESC) AS rn
            FROM weekly_players
            WHERE guild_id = ? AND resources IS NOT NULL
        )
        SELECT COALESCE(p.player_name, r.player_name_snapshot) AS name, r.resources AS value, p.active AS active
        FROM ranked r
        LEFT JOIN players p ON p.guild_id = ? AND p.player_id = r.player_id
        WHERE r.rn = 1
        ORDER BY r.resources DESC
    """
    params: list = [str(guild_id), str(guild_id)]
    if limit is not None:
        query += " LIMIT ?"
        params.append(limit)
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(query, params) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_invasion_leaderboard(
    guild_id: int,
    iso_year: Optional[int] = None,
    iso_week: Optional[int] = None,
    date_str: Optional[str] = None,
    limit: Optional[int] = None,
) -> list[dict]:
    """
    Total damage per player, optionally scoped to one ISO year+week or one
    calendar date (YYYY-MM-DD). With no scope, this is all-time.
    """
    guild_id_str = str(guild_id)

    scope_clause = ""
    scope_params: list = []
    if iso_year is not None and iso_week is not None:
        scope_clause = " AND i.iso_year = ? AND i.iso_week = ?"
        scope_params = [iso_year, iso_week]
    elif date_str is not None:
        scope_clause = " AND date(i.date_utc) = ?"
        scope_params = [date_str]

    query = f"""
        WITH scoped AS (
            SELECT ip.player_id, ip.damage, ip.player_name_snapshot, ip.rowid AS rid
            FROM invasion_players ip
            JOIN invasions i ON i.guild_id = ip.guild_id AND i.invasion_id = ip.invasion_id
            WHERE ip.guild_id = ?{scope_clause}
        ),
        ranked AS (
            SELECT player_id, player_name_snapshot,
                   ROW_NUMBER() OVER (PARTITION BY player_id ORDER BY rid DESC) AS rn
            FROM scoped
        ),
        totals AS (
            SELECT player_id, SUM(damage) AS total_damage, COUNT(*) AS invasion_count
            FROM scoped
            GROUP BY player_id
        )
        SELECT COALESCE(p.player_name, r.player_name_snapshot) AS name,
               t.total_damage AS value, t.invasion_count, p.active AS active
        FROM totals t
        JOIN ranked r ON r.player_id = t.player_id AND r.rn = 1
        LEFT JOIN players p ON p.guild_id = ? AND p.player_id = t.player_id
        ORDER BY t.total_damage DESC
    """
    params: list = [guild_id_str, *scope_params, guild_id_str]
    if limit is not None:
        query += " LIMIT ?"
        params.append(limit)

    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(query, params) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_available_weeks(guild_id: int, limit: int = 25) -> list[dict]:
    """Most recent weeks for this guild, newest first used to populate the 'specific week' picker."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT week_id, year, week_number
            FROM weeks
            WHERE guild_id = ?
            ORDER BY year DESC, week_number DESC
            LIMIT ?
            """,
            (str(guild_id), limit),
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def _get_metric_growth(guild_id: int, column: str, limit: Optional[int] = None) -> Optional[dict]:
    """
    Week-over-week change in `column` (must be 'power' or 'resources' never
    user input) between the two most recently synced weeks. Returns None if
    fewer than two weeks have been synced. Sorted by absolute change, biggest
    gains first (a big loss will sort to the bottom, not disappear).
    """
    assert column in ("power", "resources"), "internal-only parameter, not user input"

    weeks = await get_available_weeks(guild_id, limit=2)
    if len(weeks) < 2:
        return None
    latest_week, previous_week = weeks[0], weeks[1]
    guild_id_str = str(guild_id)

    query = f"""
        SELECT COALESCE(p.player_name, lw.player_name_snapshot) AS name,
               pw.{column} AS previous_value,
               lw.{column} AS current_value,
               (lw.{column} - pw.{column}) AS delta
        FROM weekly_players lw
        JOIN weekly_players pw
            ON pw.guild_id = lw.guild_id AND pw.player_id = lw.player_id AND pw.week_id = ?
        LEFT JOIN players p ON p.guild_id = lw.guild_id AND p.player_id = lw.player_id
        WHERE lw.guild_id = ? AND lw.week_id = ?
              AND lw.{column} IS NOT NULL AND pw.{column} IS NOT NULL
        ORDER BY delta DESC
    """
    params: list = [previous_week["week_id"], guild_id_str, latest_week["week_id"]]
    if limit is not None:
        query += " LIMIT ?"
        params.append(limit)

    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(query, params) as cur:
            rows = [dict(r) for r in await cur.fetchall()]

    return {"rows": rows, "latest_week": latest_week, "previous_week": previous_week}


async def get_power_growth(guild_id: int, limit: Optional[int] = None) -> Optional[dict]:
    return await _get_metric_growth(guild_id, "power", limit)


async def get_resources_growth(guild_id: int, limit: Optional[int] = None) -> Optional[dict]:
    return await _get_metric_growth(guild_id, "resources", limit)


async def get_available_invasion_dates(guild_id: int, limit: int = 25) -> list[str]:
    """Most recent distinct invasion dates (YYYY-MM-DD) used for the 'specific date' picker."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            """
            SELECT DISTINCT date(date_utc) AS d
            FROM invasions
            WHERE guild_id = ? AND date_utc IS NOT NULL
            ORDER BY d DESC
            LIMIT ?
            """,
            (str(guild_id), limit),
        ) as cur:
            return [row[0] for row in await cur.fetchall()]


async def get_alliance_overview(guild_id: int) -> Optional[dict]:
    """
    Player status semantics (confirmed with the alliance, not inferred):
      - active = 'Yes'        -> played within the last 14 days
      - active = 'No'         -> still in the alliance, but 14+ days inactive
      - active = 'Historical' -> no longer in the alliance (departed)
    "Current Members" therefore excludes only 'Historical'. The raw row
    count (no filter) is every player ever tracked, including departed ones.
    """
    guild_id_str = str(guild_id)
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT name, tag FROM alliances WHERE guild_id = ? LIMIT 1",
            (guild_id_str,),
        ) as cur:
            alliance_row = await cur.fetchone()
        if alliance_row is None:
            return None

        async with db.execute(
            "SELECT COUNT(*) AS c FROM players WHERE guild_id = ?", (guild_id_str,)
        ) as cur:
            alltime_tracked_count = (await cur.fetchone())["c"]

        async with db.execute(
            "SELECT COUNT(*) AS c FROM players WHERE guild_id = ? AND active != 'Historical'",
            (guild_id_str,),
        ) as cur:
            current_member_count = (await cur.fetchone())["c"]

        async with db.execute(
            "SELECT COUNT(*) AS c FROM players WHERE guild_id = ? AND active = 'Yes'",
            (guild_id_str,),
        ) as cur:
            active_count = (await cur.fetchone())["c"]

        async with db.execute(
            "SELECT COUNT(*) AS c FROM players WHERE guild_id = ? AND active = 'No'",
            (guild_id_str,),
        ) as cur:
            inactive_count = (await cur.fetchone())["c"]

        async with db.execute(
            "SELECT MAX(imported_at) AS t FROM sync_log WHERE guild_id = ?",
            (guild_id_str,),
        ) as cur:
            last_synced_at = (await cur.fetchone())["t"]

    latest_week = await get_latest_week(guild_id)
    server_number = await get_server_number(guild_id)

    return {
        "name": alliance_row["name"],
        "tag": alliance_row["tag"],
        "server_number": server_number,
        "current_member_count": current_member_count,
        "alltime_tracked_count": alltime_tracked_count,
        "active_count": active_count,
        "inactive_count": inactive_count,
        "last_synced_at": last_synced_at,
        "latest_week": latest_week,
    }


async def get_guild_id_by_alliance(identifier: str) -> Optional[int]:
    """
    Looks up a guild by its alliance's name or tag (case-insensitive), for the web API where
    callers know the alliance, not the Discord guild id. Returns the first match if several
    guilds somehow share a name/tag.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT guild_id FROM alliances WHERE lower(name) = lower(?) OR lower(tag) = lower(?) LIMIT 1",
            (identifier, identifier),
        ) as cur:
            row = await cur.fetchone()
            return int(row[0]) if row else None


async def get_alliance_players_public(guild_id: int) -> list[dict]:
    """
    Player name + linked Discord identity for every tracked player, for the read-only web API.
    `discord_username`/`discord_nickname` are the snapshot taken by `/linkplayer` at link time
    (not a live Discord lookup), so they're only present for linked players.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT p.player_id, p.player_name, p.active, p.discord_name,
                   l.discord_user_id, l.discord_username, l.discord_nickname
            FROM players p
            LEFT JOIN player_links l ON l.guild_id = p.guild_id AND l.player_id = p.player_id
            WHERE p.guild_id = ?
            ORDER BY p.player_name COLLATE NOCASE ASC
            """,
            (str(guild_id),),
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_last_sync_summary(guild_id: int) -> Optional[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT alliance_name, alliance_tag, players_count, weeks_count, invasions_count, imported_at
            FROM sync_log WHERE guild_id = ? ORDER BY imported_at DESC LIMIT 1
            """,
            (str(guild_id),),
        ) as cur:
            row = await cur.fetchone()
            return dict(row) if row else None


async def set_sync_channel(guild_id: int, channel_id: int) -> None:
    """Save the designated sync channel for a guild."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            INSERT INTO guild_settings (guild_id, sync_channel_id)
            VALUES (?, ?)
            ON CONFLICT(guild_id) DO UPDATE SET sync_channel_id = excluded.sync_channel_id
            """,
            (str(guild_id), channel_id),
        )
        await db.commit()

async def get_sync_channel(guild_id: int) -> Optional[int]:
    """Retrieve the designated sync channel for a guild."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT sync_channel_id FROM guild_settings WHERE guild_id = ?", (str(guild_id),)) as cur:
            row = await cur.fetchone()
            return row[0] if row else None


async def set_server_number(guild_id: int, server_number: int) -> None:
    """Save the in-game server/state number this alliance plays on (not present in .owstcanonical exports)."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            INSERT INTO guild_settings (guild_id, server_number)
            VALUES (?, ?)
            ON CONFLICT(guild_id) DO UPDATE SET server_number = excluded.server_number
            """,
            (str(guild_id), server_number),
        )
        await db.commit()


async def get_server_number(guild_id: int) -> Optional[int]:
    """Retrieve the in-game server/state number for a guild, if set."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT server_number FROM guild_settings WHERE guild_id = ?", (str(guild_id),)) as cur:
            row = await cur.fetchone()
            return row[0] if row else None


async def get_view_roles(guild_id: int) -> dict[str, Optional[int]]:
    """Viewer role id per restrictable command (see VIEW_ROLE_COLUMNS); None means everyone may use it."""
    columns = ", ".join(VIEW_ROLE_COLUMNS.values())
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(f"SELECT {columns} FROM guild_settings WHERE guild_id = ?", (str(guild_id),)) as cur:
            row = await cur.fetchone()
    return {command: (row[i] if row else None) for i, command in enumerate(VIEW_ROLE_COLUMNS)}


async def set_view_role(guild_id: int, command: str, role_id: Optional[int]) -> None:
    """Restrict `command` to a role, or pass None to open it to everyone again."""
    column = VIEW_ROLE_COLUMNS[command]  # KeyError on unknown commands; also keeps the f-string below to fixed names
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            f"""
            INSERT INTO guild_settings (guild_id, {column})
            VALUES (?, ?)
            ON CONFLICT(guild_id) DO UPDATE SET {column} = excluded.{column}
            """,
            (str(guild_id), role_id),
        )
        await db.commit()


async def set_event_channel(guild_id: int, channel_id: int, role_id: int) -> None:
    """Save the event reminder channel and the role to ping for a guild."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            INSERT INTO guild_settings (guild_id, event_channel_id, event_role_id)
            VALUES (?, ?, ?)
            ON CONFLICT(guild_id) DO UPDATE SET
                event_channel_id = excluded.event_channel_id,
                event_role_id = excluded.event_role_id
            """,
            (str(guild_id), channel_id, role_id),
        )
        await db.commit()


async def set_event_role(guild_id: int, role_id: int) -> None:
    """Change only the role event reminders ping, keeping the channel."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE guild_settings SET event_role_id = ? WHERE guild_id = ?", (role_id, str(guild_id)))
        await db.commit()


async def get_event_channel(guild_id: int) -> Optional[dict]:
    """Retrieve the event reminder settings for a guild, if a channel is set."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT event_channel_id, event_role_id FROM guild_settings WHERE guild_id = ?",
            (str(guild_id),),
        ) as cur:
            row = await cur.fetchone()
    if not row or row[0] is None:
        return None
    return {"channel_id": row[0], "role_id": row[1]}


async def get_event_reminder_targets() -> list[dict]:
    """Every guild with both an event channel and a server number set (i.e. eligible for reminders)."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            """
            SELECT guild_id, event_channel_id, event_role_id, server_number
            FROM guild_settings
            WHERE event_channel_id IS NOT NULL AND server_number IS NOT NULL
            """
        ) as cur:
            rows = await cur.fetchall()
    return [
        {"guild_id": int(r[0]), "channel_id": r[1], "role_id": r[2], "server_number": r[3]}
        for r in rows
    ]


async def get_disabled_reminder_events(guild_id: int) -> set[str]:
    """Event ids an admin has turned reminders off for in this guild."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT event_id FROM event_reminder_disabled WHERE guild_id = ?", (str(guild_id),)
        ) as cur:
            return {row[0] async for row in cur}


async def set_reminder_events(guild_id: int, enabled_ids: list[str], disabled_ids: list[str]) -> None:
    """Turn reminders on for `enabled_ids` and off for `disabled_ids` (other events are untouched)."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executemany(
            "DELETE FROM event_reminder_disabled WHERE guild_id = ? AND event_id = ?",
            [(str(guild_id), e) for e in enabled_ids],
        )
        await db.executemany(
            "INSERT OR IGNORE INTO event_reminder_disabled (guild_id, event_id) VALUES (?, ?)",
            [(str(guild_id), e) for e in disabled_ids],
        )
        await db.commit()


async def claim_event_reminder(guild_id: int, event_id: str, kind: str, occurrence_ms: int) -> bool:
    """Record a reminder as sent. Returns False if it was already recorded (so the caller must not send it)."""
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            """
            INSERT OR IGNORE INTO event_reminders_sent (guild_id, event_id, kind, occurrence_ms)
            VALUES (?, ?, ?, ?)
            """,
            (str(guild_id), event_id, kind, occurrence_ms),
        )
        await db.commit()
        return cur.rowcount == 1


async def release_event_reminder(guild_id: int, event_id: str, kind: str, occurrence_ms: int) -> None:
    """Undo a claim so a reminder whose send failed is retried on the next tick."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "DELETE FROM event_reminders_sent WHERE guild_id = ? AND event_id = ? AND kind = ? AND occurrence_ms = ?",
            (str(guild_id), event_id, kind, occurrence_ms),
        )
        await db.commit()


async def prune_event_reminders(before_ms: int) -> None:
    """Drop sent-reminder records for occurrences older than `before_ms`."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM event_reminders_sent WHERE occurrence_ms < ?", (before_ms,))
        await db.commit()


# --- /addserver support ----------------------------------------------------

async def set_server_release(server_id: int, release_date: str) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            INSERT INTO servers (server_id, release_date) VALUES (?, ?)
            ON CONFLICT (server_id) DO UPDATE SET release_date = excluded.release_date
            """,
            (server_id, release_date),
        )
        await db.commit()


async def get_server_releases() -> dict[int, str]:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT server_id, release_date FROM servers")
        return {row[0]: row[1] for row in await cur.fetchall()}


# --- /gathertimer support --------------------------------------------------

async def set_gather_timer(guild_id: int, user_id: int, resource: str, duration_sec: int, ends_at_ms: int, channel_id: Optional[int]) -> None:
    """Start (or replace) a player's timer for one resource."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            INSERT INTO gather_timers (guild_id, user_id, resource, duration_sec, ends_at_ms, channel_id, notified)
            VALUES (?, ?, ?, ?, ?, ?, 0)
            ON CONFLICT (guild_id, user_id, resource) DO UPDATE SET
                duration_sec = excluded.duration_sec,
                ends_at_ms = excluded.ends_at_ms,
                channel_id = excluded.channel_id,
                notified = 0
            """,
            (str(guild_id), str(user_id), resource, duration_sec, ends_at_ms, channel_id),
        )
        await db.commit()


async def get_gather_timers(guild_id: int, user_id: int) -> dict[str, dict]:
    """A player's timers keyed by resource."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            "SELECT resource, duration_sec, ends_at_ms, channel_id, notified FROM gather_timers WHERE guild_id = ? AND user_id = ?",
            (str(guild_id), str(user_id)),
        )
        return {r["resource"]: dict(r) for r in await cur.fetchall()}


async def cancel_gather_timer(guild_id: int, user_id: int, resource: str) -> None:
    """Stop a running timer without forgetting its last duration."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE gather_timers SET notified = 1 WHERE guild_id = ? AND user_id = ? AND resource = ?",
            (str(guild_id), str(user_id), resource),
        )
        await db.commit()


async def get_due_gather_timers(now_ms: int) -> list[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            "SELECT guild_id, user_id, resource, duration_sec, ends_at_ms, channel_id FROM gather_timers WHERE notified = 0 AND ends_at_ms <= ?",
            (now_ms,),
        )
        rows = [dict(r) for r in await cur.fetchall()]
    for r in rows:
        r["guild_id"] = int(r["guild_id"])
        r["user_id"] = int(r["user_id"])
    return rows


async def claim_gather_timer(guild_id: int, user_id: int, resource: str, ends_at_ms: int) -> bool:
    """Mark a due timer as handled. Returns False if someone else already did, or it was restarted meanwhile."""
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "UPDATE gather_timers SET notified = 1 WHERE guild_id = ? AND user_id = ? AND resource = ? AND ends_at_ms = ? AND notified = 0",
            (str(guild_id), str(user_id), resource, ends_at_ms),
        )
        await db.commit()
        return cur.rowcount == 1


async def release_gather_timer(guild_id: int, user_id: int, resource: str, ends_at_ms: int) -> None:
    """Undo a claim after a transient send failure so the next tick retries."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE gather_timers SET notified = 0 WHERE guild_id = ? AND user_id = ? AND resource = ? AND ends_at_ms = ?",
            (str(guild_id), str(user_id), resource, ends_at_ms),
        )
        await db.commit()


async def prune_gather_timers(before_ms: int) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM gather_timers WHERE notified = 1 AND ends_at_ms < ?", (before_ms,))
        await db.commit()


async def get_gather_mode(guild_id: int, user_id: int) -> str:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT notify_mode FROM gather_prefs WHERE guild_id = ? AND user_id = ?",
            (str(guild_id), str(user_id)),
        )
        row = await cur.fetchone()
    return row[0] if row else "dm"


async def set_gather_mode(guild_id: int, user_id: int, mode: str) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            INSERT INTO gather_prefs (guild_id, user_id, notify_mode) VALUES (?, ?, ?)
            ON CONFLICT (guild_id, user_id) DO UPDATE SET notify_mode = excluded.notify_mode
            """,
            (str(guild_id), str(user_id), mode),
        )
        await db.commit()


# --- /playerstats support --------------------------------------------------

def _escape_like(raw: str) -> str:
    """
    Escape SQLite LIKE wildcards in user-typed search text. Parameter
    binding already prevents SQL injection here; this is purely so a player
    named e.g. "50%_Cool" doesn't accidentally act as a wildcard pattern.
    """
    return raw.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


async def search_players(guild_id: int, query: str, limit: int = 25) -> list[dict]:
    """
    Name search for the /playerstats autocomplete dropdown. Matches
    anywhere in the name (case-insensitive); players whose name *starts*
    with the query are ranked first, then alphabetically. Includes departed
    (active='Historical') players.
    """
    escaped = _escape_like(query.strip())
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT player_id, player_name, active
            FROM players
            WHERE guild_id = ? AND player_name LIKE ? ESCAPE '\\'
            ORDER BY
                CASE WHEN player_name LIKE ? ESCAPE '\\' THEN 0 ELSE 1 END,
                player_name COLLATE NOCASE ASC
            LIMIT ?
            """,
            (str(guild_id), f"%{escaped}%", f"{escaped}%", limit),
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_player(guild_id: int, player_id: int) -> Optional[dict]:
    """Single player's profile fields (not their stats)."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT player_id, player_name, active, alliance_role, join_date, leave_date,
                   discord, discord_name, weekly_activity, activity_reason, reliable, inactive_since
            FROM players
            WHERE guild_id = ? AND player_id = ?
            """,
            (str(guild_id), player_id),
        ) as cur:
            row = await cur.fetchone()
            return dict(row) if row else None


async def get_player_weekly_history(guild_id: int, player_id: int) -> list[dict]:
    """
    This player's own weekly_players records joined to week metadata, in
    chronological order (oldest first). Deltas/growth % for /playerstats
    are computed against *this list's* previous entrym i.e. the previous
    week THIS player has a record for, not necessarily the guild's
    previous synced week (a player who missed a sync just has a gap
    skipped, rather than showing a misleading delta against a stale week).
    Only weeks with a record for this player are included, so there's no
    week-count cap here (unlike the 25-item pickers elsewhere). Prev/Next
    buttons in the view step through all of them.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT w.week_id, w.year, w.week_number, w.start_date, w.end_date,
                   wp.power, wp.resources, wp.pvp_points, wp.record_status
            FROM weekly_players wp
            JOIN weeks w ON w.guild_id = wp.guild_id AND w.week_id = wp.week_id
            WHERE wp.guild_id = ? AND wp.player_id = ?
              AND (w.end_date IS NOT NULL OR w.start_date IS NOT NULL)  -- skip weeks not collected yet
            ORDER BY w.year ASC, w.week_number ASC
            """,
            (str(guild_id), player_id),
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_player_invasions_for_week(
    guild_id: int, player_id: int, iso_year: int, iso_week: int
) -> list[dict]:
    """
    Every invasion this player took part in during one ISO year+week, most
    recent first. Same iso_year/iso_week convention as the rest of the
    codebase (see build_invasion_embed's "this_week" branch in
    stats_view.py): a synced week's (year, week_number) is treated as
    (iso_year, iso_week) for matching against invasions.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT i.date_utc, i.boss, i.difficulty, ip.damage, ip.rank
            FROM invasion_players ip
            JOIN invasions i ON i.guild_id = ip.guild_id AND i.invasion_id = ip.invasion_id
            WHERE ip.guild_id = ? AND ip.player_id = ? AND i.iso_year = ? AND i.iso_week = ?
            ORDER BY i.date_utc DESC
            """,
            (str(guild_id), player_id, iso_year, iso_week),
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def link_player(
    guild_id: int,
    player_id: int,
    discord_user_id: int,
    linked_by: int,
    discord_username: Optional[str] = None,
    discord_nickname: Optional[str] = None,
) -> Optional[int]:
    """
    Link a player to a Discord user, replacing any existing link. `discord_username`/
    `discord_nickname` are a snapshot taken at link time (e.g. member.name/member.display_name)
    so the link carries a readable identity without a live Discord lookup later. Returns the
    previous owner's user id, if any.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT discord_user_id FROM player_links WHERE guild_id = ? AND player_id = ?",
            (str(guild_id), player_id),
        ) as cur:
            row = await cur.fetchone()
        await db.execute(
            """
            INSERT INTO player_links
                (guild_id, player_id, discord_user_id, discord_username, discord_nickname, linked_by, linked_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT (guild_id, player_id) DO UPDATE SET
                discord_user_id = excluded.discord_user_id,
                discord_username = excluded.discord_username,
                discord_nickname = excluded.discord_nickname,
                linked_by = excluded.linked_by,
                linked_at = excluded.linked_at
            """,
            (str(guild_id), player_id, str(discord_user_id), discord_username, discord_nickname, str(linked_by), int(time.time())),
        )
        await db.commit()
        return int(row[0]) if row else None


async def unlink_player(guild_id: int, player_id: int) -> Optional[int]:
    """Remove a player's link. Returns the user id that owned it, or None if it wasn't linked."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT discord_user_id FROM player_links WHERE guild_id = ? AND player_id = ?",
            (str(guild_id), player_id),
        ) as cur:
            row = await cur.fetchone()
        if row is None:
            return None
        await db.execute("DELETE FROM player_links WHERE guild_id = ? AND player_id = ?", (str(guild_id), player_id))
        await db.commit()
        return int(row[0])


async def get_players_for_user(guild_id: int, discord_user_id: int) -> list[dict]:
    """Players linked to a Discord user, active ones first."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT p.player_id, p.player_name, p.active
            FROM player_links l
            JOIN players p ON p.guild_id = l.guild_id AND p.player_id = l.player_id
            WHERE l.guild_id = ? AND l.discord_user_id = ?
            ORDER BY CASE WHEN p.active = 'Historical' THEN 1 ELSE 0 END, p.player_name COLLATE NOCASE ASC
            """,
            (str(guild_id), str(discord_user_id)),
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_player_links(guild_id: int, discord_user_id: Optional[int] = None, view: str = "linked") -> list[dict]:
    """
    Players with their linked Discord user (`discord_user_id` is None when unlinked), ordered by name.

    `view`: "linked" = only linked players, "unlinked" = current members with no link,
    "all" = linked players plus every current (non-departed) member. `discord_user_id` restricts to one user's links.
    """
    query = """
        SELECT l.discord_user_id, p.player_id, p.player_name, p.active
        FROM players p
        LEFT JOIN player_links l ON l.guild_id = p.guild_id AND l.player_id = p.player_id
        WHERE p.guild_id = ?
    """
    params: list = [str(guild_id)]
    if discord_user_id is not None:
        query += " AND l.discord_user_id = ?"
        params.append(str(discord_user_id))
    elif view == "linked":
        query += " AND l.discord_user_id IS NOT NULL"
    elif view == "unlinked":
        query += " AND l.discord_user_id IS NULL AND p.active != 'Historical'"
    else:
        query += " AND (l.discord_user_id IS NOT NULL OR p.active != 'Historical')"
    query += " ORDER BY p.player_name COLLATE NOCASE ASC"
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(query, params) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def add_followup(guild_id: int, player_id: int, status: str, note: Optional[str], created_by: int) -> None:
    """Append a follow-up entry; it becomes the player's current follow-up."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            INSERT INTO player_followups (guild_id, player_id, status, note, created_by, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (str(guild_id), player_id, status, note, str(created_by), int(time.time())),
        )
        await db.commit()


async def get_followup_history(guild_id: int, player_id: int, limit: int = 10) -> list[dict]:
    """A player's follow-up entries, newest first."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT status, note, created_by, created_at
            FROM player_followups
            WHERE guild_id = ? AND player_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (str(guild_id), player_id, limit),
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def list_followups(guild_id: int, status: Optional[str] = None, include_resolved: bool = False) -> list[dict]:
    """
    Each player's current (newest) follow-up, joined with the synced profile and linked Discord user.
    Resolved follow-ups are hidden unless `include_resolved` or an explicit `status` filter asks for them.
    """
    query = """
        SELECT f.player_id, f.status, f.note, f.created_by, f.created_at,
               p.player_name, p.active, p.weekly_activity, p.inactive_since,
               l.discord_user_id
        FROM player_followups f
        JOIN players p ON p.guild_id = f.guild_id AND p.player_id = f.player_id
        LEFT JOIN player_links l ON l.guild_id = f.guild_id AND l.player_id = f.player_id
        WHERE f.guild_id = ?
          AND f.id = (SELECT MAX(id) FROM player_followups
                      WHERE guild_id = f.guild_id AND player_id = f.player_id)
    """
    params: list = [str(guild_id)]
    if status is not None:
        query += " AND f.status = ?"
        params.append(status)
    elif not include_resolved:
        query += " AND f.status != 'resolved'"
    query += " ORDER BY f.created_at DESC"
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(query, params) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_player_link_user(guild_id: int, player_id: int) -> Optional[int]:
    """The Discord user id a player is linked to, or None."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT discord_user_id FROM player_links WHERE guild_id = ? AND player_id = ?",
            (str(guild_id), player_id),
        ) as cur:
            row = await cur.fetchone()
            return int(row[0]) if row else None
