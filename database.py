"""
Database layer for the ARC Alliance Bot.

Stores data extracted from .owstcanonical uploads, scoped per Discord guild
(guild_id) so multiple servers using this bot never see each other's data.
"""
from __future__ import annotations

from collections import Counter
import datetime
import json
import logging
import os
import re
import time
from typing import Iterable, Optional

import aiosqlite

from events.data import INITIAL_SERVERS
from utils.name_match import normalize
from utils.parser import ParsedArchive

logger = logging.getLogger("wan-shi-tong-bot.database")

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

CREATE TABLE IF NOT EXISTS command_roles (
    guild_id TEXT NOT NULL,
    command TEXT NOT NULL,
    role_id INTEGER NOT NULL,
    PRIMARY KEY (guild_id, command, role_id)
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

-- Alliances tracked by the daily sweep (separate from `alliances`, which holds the one alliance a /sync export
-- describes). players.alliance refers to name. tag/avatar are NULL until known, '' when the source has none.
CREATE TABLE IF NOT EXISTS swept_alliances (
    guild_id TEXT NOT NULL,
    name TEXT NOT NULL,
    tag TEXT,
    avatar TEXT,
    PRIMARY KEY (guild_id, name)
);

-- Alliances a guild chose to follow with /setup (names on the guild's game server). The sweep fetches the union of these
-- per server, so an alliance followed by several guilds is read once; each guild only stores its own.
CREATE TABLE IF NOT EXISTS guild_tracked_alliances (
    guild_id TEXT NOT NULL,
    alliance TEXT NOT NULL,
    PRIMARY KEY (guild_id, alliance)
);

-- What the last daily sweep of a guild stored: the source's snapshot time (not the time we stored it, which /sync can
-- also touch) and a fingerprint of the alliance board, to tell a real new snapshot from one whose data hasn't landed.
CREATE TABLE IF NOT EXISTS sweep_runs (
    guild_id TEXT PRIMARY KEY,
    snapshot_at INTEGER NOT NULL,
    fingerprint TEXT NOT NULL,
    stored_at INTEGER NOT NULL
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
CREATE TABLE IF NOT EXISTS avatar_matches (
    avatar_id TEXT PRIMARY KEY,
    frame TEXT,
    portrait TEXT,
    score REAL,
    status TEXT NOT NULL,
    asset_count INTEGER NOT NULL,
    matched_at INTEGER NOT NULL  -- unix seconds
);

CREATE TABLE IF NOT EXISTS player_aliases (
    guild_id TEXT NOT NULL,
    alias_key TEXT NOT NULL,  -- normalized (utils/name_match.normalize) name as read from a screenshot
    player_id INTEGER NOT NULL,
    created_by TEXT,
    updated_at INTEGER NOT NULL,  -- unix seconds
    PRIMARY KEY (guild_id, alias_key)
);

-- Numbers an admin read off a profile screenshot (/uploadplayerstats), or the newest week of a /sync export, for values
-- the source gets wrong. Both are lifetime totals, so they act as a floor: a sweep keeps the larger of the source's
-- number and this one, and a sync only ever raises it.
CREATE TABLE IF NOT EXISTS player_stat_floors (
    guild_id TEXT NOT NULL,
    player_id INTEGER NOT NULL,
    pvp_points INTEGER,
    resources INTEGER,
    updated_at INTEGER NOT NULL,  -- unix seconds
    PRIMARY KEY (guild_id, player_id)
);

-- MGM teams built with /mgmteams (name, purpose, colour, leader, members) and exported as a planner teams file. A team's
-- members keep the player's name as the planner stores it; player_id lets an export follow a rename.
CREATE TABLE IF NOT EXISTS mgm_teams (
    guild_id TEXT NOT NULL,
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    alliance TEXT NOT NULL DEFAULT '',  -- the swept alliance the teams belong to; '' on a /sync-only server
    name TEXT NOT NULL,
    purpose TEXT NOT NULL DEFAULT 'rally',  -- rally, defend, reinforce, attack, harass or custom (utils/mgm_teams.PURPOSES)
    custom TEXT NOT NULL DEFAULT '',  -- the purpose's own wording when purpose = 'custom'
    color TEXT NOT NULL,  -- '#rrggbb'
    leader_name TEXT NOT NULL DEFAULT '',
    note TEXT NOT NULL DEFAULT '',
    position INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_mgm_teams_guild ON mgm_teams (guild_id, position);

CREATE TABLE IF NOT EXISTS mgm_team_members (
    team_id INTEGER NOT NULL,
    guild_id TEXT NOT NULL,
    player_name TEXT NOT NULL,
    player_id INTEGER,
    position INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (team_id, player_name)
);

-- The stored flags of an earlier version; recovering/inactive players are now computed live (compute_player_watch).
DROP TABLE IF EXISTS player_watch;

-- Where each alliance's weekly report of recovering/inactive players is posted (/reportpanel); last_post_week is 'YYYY-Www'.
CREATE TABLE IF NOT EXISTS observed_channels (
    guild_id TEXT NOT NULL,
    alliance TEXT NOT NULL,
    channel_id INTEGER NOT NULL,
    last_post_week TEXT,
    PRIMARY KEY (guild_id, alliance)
);

-- Joins and leaves the daily sweep noticed per alliance (a move between alliances is a leave plus a join). They wait here
-- (report_id NULL) until the weekly report lists them; report_id then points at roster_reports, which the copy buttons read.
CREATE TABLE IF NOT EXISTS roster_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id TEXT NOT NULL,
    alliance TEXT NOT NULL,
    created_at INTEGER NOT NULL  -- unix seconds
);

CREATE TABLE IF NOT EXISTS roster_changes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id TEXT NOT NULL,
    player_id INTEGER NOT NULL,
    player_name TEXT NOT NULL,
    alliance TEXT NOT NULL,
    kind TEXT NOT NULL,  -- 'joined' or 'left'
    other_alliance TEXT,  -- where a joiner came from / a leaver went, when that is another tracked alliance
    detected_at INTEGER NOT NULL,  -- unix seconds
    report_id INTEGER
);

CREATE INDEX IF NOT EXISTS idx_roster_changes_pending ON roster_changes(guild_id, alliance, report_id);

-- Who uploaded what (/uploadinvasion, /uploadplayerstats) and when. An invasion upload keeps a JSON snapshot of the rows it
-- replaced (snapshot), which /uploadlog uses to undo the latest one; undone_at is set once it has been undone.
CREATE TABLE IF NOT EXISTS upload_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id TEXT NOT NULL,
    kind TEXT NOT NULL,  -- 'invasion' or 'playerstats'
    user_id TEXT,
    user_name TEXT,
    created_at INTEGER NOT NULL,  -- unix seconds
    summary TEXT NOT NULL,
    ref TEXT,  -- the invasion_id for an invasion upload
    snapshot TEXT,
    undone_at INTEGER
);
CREATE INDEX IF NOT EXISTS idx_upload_log_guild ON upload_log(guild_id, id);

-- One row per completed slash command (/botusage), and one per OCR reader attempt on an upload (outcome 'ok' when its rows
-- were used, 'suspicious' when the page looked wrong and a fallback was consulted, 'error' when the reader raised).
CREATE TABLE IF NOT EXISTS command_usage (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id TEXT,
    command TEXT NOT NULL,
    user_id TEXT,
    used_at INTEGER NOT NULL  -- unix seconds
);
CREATE INDEX IF NOT EXISTS idx_command_usage_time ON command_usage(used_at);

CREATE TABLE IF NOT EXISTS reader_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id TEXT,
    command TEXT NOT NULL,  -- 'uploadinvasion' or 'uploadplayerstats'
    reader TEXT NOT NULL,  -- OCR.space, Groq, Hugging Face or Gemini
    outcome TEXT NOT NULL,
    error TEXT,
    created_at INTEGER NOT NULL  -- unix seconds
);
CREATE INDEX IF NOT EXISTS idx_reader_log_time ON reader_log(created_at);
CREATE INDEX IF NOT EXISTS idx_players_name ON players(guild_id, player_name);
"""


# Commands whose use an admin can restrict to roles (/rolesettings); "upload" covers /inputinvasion, /uploadplayerstats and /uploadlog.
# Roles live in command_roles; guild_settings.stats_role_id / playerstats_role_id are the old single-role columns, only
# read once to fill command_roles.
COMMAND_ROLE_KEYS = ("stats", "playerstats", "upload", "mgmteams")
LEGACY_VIEW_ROLE_COLUMNS = {"stats": "stats_role_id", "playerstats": "playerstats_role_id"}


def _import_status(player) -> Optional[str]:
    """Older exports marked players who left as 'Historical'; newer ones write active='No' plus a leave_date instead."""
    if player.active == "No" and player.leave_date:
        return "Historical"
    return player.active


class DuplicateSyncError(Exception):
    """Raised when this exact file (by hash) was already synced for this guild."""


async def init_db() -> None:
    """Create tables if they don't exist. Call once on bot startup."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("PRAGMA foreign_keys = ON;")
        async with db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'command_roles'") as cur:
            had_command_roles = await cur.fetchone() is not None
        async with db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'guild_tracked_alliances'") as cur:
            had_tracked = await cur.fetchone() is not None
        await db.executescript(SCHEMA)
        # Migration: guilds swept before /setup existed keep following the alliances they already have data for.
        if not had_tracked:
            await db.execute(
                "INSERT OR IGNORE INTO guild_tracked_alliances (guild_id, alliance) SELECT guild_id, name FROM swept_alliances"
            )

        # Migration: MGM teams became per alliance (a table made before that has no alliance column).
        async with db.execute("PRAGMA table_info(mgm_teams)") as cur:
            team_columns = {row[1] async for row in cur}
        if "alliance" not in team_columns:
            await db.execute("ALTER TABLE mgm_teams ADD COLUMN alliance TEXT NOT NULL DEFAULT ''")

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
        for column in LEGACY_VIEW_ROLE_COLUMNS.values():
            if column not in columns:
                await db.execute(f"ALTER TABLE guild_settings ADD COLUMN {column} INTEGER")
        # Migration: viewer roles became a list per command (command_roles); carry the old single roles over once.
        if not had_command_roles:
            for command, column in LEGACY_VIEW_ROLE_COLUMNS.items():
                await db.execute(
                    f"INSERT OR IGNORE INTO command_roles (guild_id, command, role_id) "
                    f"SELECT guild_id, ?, {column} FROM guild_settings WHERE {column} IS NOT NULL",
                    (command,),
                )

        # Migration: players.inactive_since was added for follow-up tracking.
        async with db.execute("PRAGMA table_info(players)") as cur:
            player_columns = {row[1] async for row in cur}
        if "inactive_since" not in player_columns:
            await db.execute("ALTER TABLE players ADD COLUMN inactive_since TEXT")
        # Migration: players.source marks rows kept up to date by the daily sweep ('sweep'); NULL = from /sync.
        if "source" not in player_columns:
            await db.execute("ALTER TABLE players ADD COLUMN source TEXT")
        # Migration: players.alliance holds the alliance a swept player belongs to (NULL for /sync rows).
        if "alliance" not in player_columns:
            await db.execute("ALTER TABLE players ADD COLUMN alliance TEXT")
        # Migration: players.avatar is the in-game avatar id of a swept player ('' when unknown).
        if "avatar" not in player_columns:
            await db.execute("ALTER TABLE players ADD COLUMN avatar TEXT")
        # Migration: an alliance's tag and avatar used to be copied onto every player (players.alliance_tag /
        # alliance_avatar). They now live once in swept_alliances; the tag is left NULL so the sweep refetches it.
        legacy = [c for c in ("alliance_tag", "alliance_avatar") if c in player_columns]
        if legacy:
            if "alliance_avatar" in legacy:
                await db.execute(
                    """
                    INSERT OR IGNORE INTO swept_alliances (guild_id, name, avatar)
                    SELECT guild_id, alliance, MAX(alliance_avatar) FROM players
                    WHERE source = 'sweep' AND alliance IS NOT NULL AND alliance != '' GROUP BY guild_id, alliance
                    """
                )
            for column in legacy:
                await db.execute(f"ALTER TABLE players DROP COLUMN {column}")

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

        # Migration: the Goat Gorilla has no difficulty or level of its own; it is always Special, level 1.
        await db.execute(
            "UPDATE invasions SET difficulty = 'Special', level = 1 "
            "WHERE boss = 'Goat Gorilla' AND (difficulty IS NOT 'Special' OR level IS NOT 1)"
        )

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
                (guild_id_str, p.player_id, p.player_name, _import_status(p), p.alliance_role, p.join_date,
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
                resources = MAX(COALESCE(excluded.resources, weekly_players.resources), COALESCE(weekly_players.resources, excluded.resources)),
                pvp_points = MAX(COALESCE(excluded.pvp_points, weekly_players.pvp_points), COALESCE(weekly_players.pvp_points, excluded.pvp_points)),
                record_status = excluded.record_status
            """,
            [
                (guild_id_str, wp.week_id, wp.player_id, wp.player_name_snapshot, wp.power,
                 wp.resources, wp.pvp_points, wp.record_status)
                for wp in parsed.weekly_players
            ],
        )

        # PVP points / resources are lifetime totals, so a larger number in the export must survive later sweeps whose
        # source reports less: raise the floors from the export's newest week.
        if parsed.weeks:
            newest = max(parsed.weeks, key=lambda w: (w.year, w.week_number)).week_id
            await db.executemany(
                """
                INSERT INTO player_stat_floors (guild_id, player_id, pvp_points, resources, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(guild_id, player_id) DO UPDATE SET
                    pvp_points = MAX(COALESCE(excluded.pvp_points, player_stat_floors.pvp_points),
                                     COALESCE(player_stat_floors.pvp_points, excluded.pvp_points)),
                    resources = MAX(COALESCE(excluded.resources, player_stat_floors.resources),
                                    COALESCE(player_stat_floors.resources, excluded.resources)),
                    updated_at = excluded.updated_at
                """,
                [
                    (guild_id_str, wp.player_id, wp.pvp_points, wp.resources, now)
                    for wp in parsed.weekly_players
                    if wp.week_id == newest and (wp.pvp_points is not None or wp.resources is not None)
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
                level = COALESCE(excluded.level, invasions.level), participants = excluded.participants,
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


async def get_sweep_run(guild_id: int) -> Optional[dict]:
    """The guild's last stored sweep as {snapshot_at, fingerprint, stored_at}, or None if it has never been swept."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT snapshot_at, fingerprint, stored_at FROM sweep_runs WHERE guild_id = ?", (str(guild_id),)
        ) as cur:
            row = await cur.fetchone()
    return dict(row) if row else None


async def get_missing_sweep_data(guild_id: int) -> set[str]:
    """
    What is still unknown (NULL) for the guild's current swept players and alliances, as a subset of
    {'alliance', 'avatar', 'role', 'tag', 'alliance_avatar'}. Only rows stored before those fields existed have gaps.
    """
    guild_id_str = str(guild_id)
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            """
            SELECT SUM(alliance IS NULL), SUM(avatar IS NULL), SUM(alliance_role IS NULL)
            FROM players WHERE guild_id = ? AND source = 'sweep' AND active != 'Historical'
            """,
            (guild_id_str,),
        ) as cur:
            no_alliance, no_avatar, no_role = [bool(v) for v in await cur.fetchone()]
        async with db.execute(
            """
            SELECT SUM(a.name IS NULL OR a.tag IS NULL), SUM(a.name IS NULL OR a.avatar IS NULL)
            FROM (SELECT DISTINCT alliance FROM players
                  WHERE guild_id = ? AND source = 'sweep' AND active != 'Historical' AND alliance IS NOT NULL AND alliance != '') cu
            LEFT JOIN swept_alliances a ON a.guild_id = ? AND a.name = cu.alliance
            """,
            (guild_id_str, guild_id_str),
        ) as cur:
            no_tag, no_alliance_avatar = [bool(v) for v in await cur.fetchone()]
    missing = {name for name, gap in (("alliance", no_alliance), ("avatar", no_avatar), ("role", no_role), ("tag", no_tag), ("alliance_avatar", no_alliance_avatar)) if gap}
    if "alliance" in missing:  # players get their alliance in this pass, so its details have to be filled in too
        missing |= {"tag", "alliance_avatar"}
    return missing


async def backfill_sweep(
    guild_id: int,
    members: Optional[list[dict]],
    alliance_avatars: dict[str, str],
    alliance_tags: dict[str, str],
    attempted: set[str],
) -> None:
    """
    Fill only the empty fields of existing swept data, without touching stats or updated_at.
    `members` ({player_id, alliance, avatar, alliance_role}) fills alliance/avatar/role per player; current swept players missing from it
    have left the tracked alliances and are marked 'Historical'. `alliance_avatars` / `alliance_tags` map an alliance
    name to its value and go to swept_alliances. For the fields named in `attempted`, whatever stays unknown becomes ''
    so it isn't requested again.
    """
    guild_id_str = str(guild_id)
    async with aiosqlite.connect(DB_PATH) as db:
        if members is not None:
            await db.executemany(
                """
                UPDATE players SET alliance = COALESCE(alliance, ?), avatar = COALESCE(avatar, ?), alliance_role = COALESCE(alliance_role, ?)
                WHERE guild_id = ? AND player_id = ? AND source = 'sweep'
                """,
                [(m["alliance"], m.get("avatar") or "", m.get("alliance_role"), guild_id_str, m["player_id"]) for m in members],
            )
            listed = {m["player_id"] for m in members}
            async with db.execute(
                "SELECT player_id FROM players WHERE guild_id = ? AND source = 'sweep' AND active != 'Historical'",
                (guild_id_str,),
            ) as cur:
                gone = [(guild_id_str, r[0]) for r in await cur.fetchall() if r[0] not in listed]
            await db.executemany("UPDATE players SET active = 'Historical' WHERE guild_id = ? AND player_id = ?", gone)
        # One alliance row per alliance the current players belong to, then fill in what was fetched.
        await db.execute(
            """
            INSERT OR IGNORE INTO swept_alliances (guild_id, name)
            SELECT DISTINCT guild_id, alliance FROM players
            WHERE guild_id = ? AND source = 'sweep' AND active != 'Historical' AND alliance IS NOT NULL AND alliance != ''
            """,
            (guild_id_str,),
        )
        await db.executemany(
            "UPDATE swept_alliances SET avatar = ? WHERE guild_id = ? AND name = ? AND avatar IS NULL",
            [(avatar, guild_id_str, name) for name, avatar in alliance_avatars.items()],
        )
        await db.executemany(
            "UPDATE swept_alliances SET tag = ? WHERE guild_id = ? AND name = ? AND tag IS NULL",
            [(tag, guild_id_str, name) for name, tag in alliance_tags.items()],
        )
        for table, columns in (
            ("players", {"alliance": "alliance", "avatar": "avatar", "role": "alliance_role"}),
            ("swept_alliances", {"tag": "tag", "alliance_avatar": "avatar"}),
        ):
            fill = ", ".join(f"{col} = COALESCE({col}, '')" for key, col in columns.items() if key in attempted)  # fixed names, not user input
            if fill:
                extra = " AND source = 'sweep'" if table == "players" else ""
                await db.execute(f"UPDATE {table} SET {fill} WHERE guild_id = ?{extra}", (guild_id_str,))
        await db.commit()


ROSTER_KEEP_DAYS = 90


def _roster_diff(old: dict[int, tuple[str, str]], players: list[dict], alliances: list[dict]) -> list[tuple]:
    """
    Joins and leaves between the previous sweep roster (player_id -> (name, alliance)) and the new one, as
    (player_id, name, alliance, kind, other_alliance) rows. Only alliances in both rosters are compared, and one whose
    new roster is empty or under half its old size is skipped (a partial fetch), so a reshuffled top 4 or a failed
    request doesn't read as a mass exit.
    """
    new = {p["player_id"]: (p["name"], p["alliance"]) for p in players}
    new_sizes = Counter(a for _, a in new.values())
    old_sizes = Counter(a for _, a in old.values())
    compared = set()
    for name in {a["name"] for a in alliances} & set(old_sizes):
        if new_sizes[name] * 2 < old_sizes[name]:
            logger.warning("Roster diff skipped alliance %s: %s members now, %s before", name, new_sizes[name], old_sizes[name])
        else:
            compared.add(name)
    rows = []
    for pid, (name, alliance) in new.items():
        before = old.get(pid)
        if alliance in compared and (before is None or before[1] != alliance):
            rows.append((pid, name, alliance, "joined", before[1] if before else None))
    for pid, (name, alliance) in old.items():
        after = new.get(pid)
        if alliance in compared and (after is None or after[1] != alliance):
            rows.append((pid, name, alliance, "left", after[1] if after else None))
    return rows


async def store_sweep(
    guild_id: int, collected_at: str, iso_year: int, iso_week: int, start_date: str, players: list[dict], alliances: list[dict],
    snapshot_at: int, fingerprint: str,
) -> int:
    """
    Upsert one daily sweep into the current ISO week: a player's row for the week is overwritten by each run,
    so the week ends up holding its last-day values (resources and PVP points a run couldn't read are left as they were).
    Each player dict has player_id, name, alliance, avatar, alliance_role
    (R1-R5 from the source's grade, None if unknown), power, resources and pvp_points; `alliances` ({name, tag, avatar}) are
    stored once in swept_alliances. Sweep players missing from this run are marked 'Historical'. The role is refreshed
    whenever the source gives one; the other /sync-only fields (Discord info) survive. `snapshot_at` and `fingerprint` are
    recorded in sweep_runs, and PVP points / resources never drop below a value saved by apply_stat_correction. Returns the
    number of players stored. Joins and leaves against the previous sweep are recorded in roster_changes (_roster_diff).
    """
    guild_id_str = str(guild_id)
    now = int(time.time())
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("PRAGMA foreign_keys = ON;")
        # Numbers corrected from a screenshot stay until the source reports a higher one. The players are copied because
        # the same list is stored for every guild on the server.
        async with db.execute(
            "SELECT player_id, pvp_points, resources FROM player_stat_floors WHERE guild_id = ?", (guild_id_str,)
        ) as cur:
            floors = {r[0]: r[1:] for r in await cur.fetchall()}
        players = [dict(p) for p in players]
        for p in players:
            for key, floor in zip(("pvp_points", "resources"), floors.get(p["player_id"], (None, None))):
                if floor is not None and (p[key] is None or p[key] < floor):
                    p[key] = floor
        # Who joined or left since the previous sweep (nothing on a guild's first sweep, which has no roster to compare).
        async with db.execute(
            "SELECT player_id, player_name, alliance FROM players "
            "WHERE guild_id = ? AND source = 'sweep' AND active != 'Historical' AND COALESCE(alliance, '') != ''",
            (guild_id_str,),
        ) as cur:
            previous = {r[0]: (r[1], r[2]) for r in await cur.fetchall()}
        if previous:
            await db.executemany(
                "INSERT INTO roster_changes (guild_id, player_id, player_name, alliance, kind, other_alliance, detected_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                [(guild_id_str, *row, now) for row in _roster_diff(previous, players, alliances)],
            )
            # A player id keeps its number through a rename, so the old name becomes an alias: a screenshot taken before
            # the rename still resolves to the player. A name an admin already mapped by hand is left alone.
            await db.executemany(
                "INSERT OR IGNORE INTO player_aliases (guild_id, alias_key, player_id, created_by, updated_at) "
                "VALUES (?, ?, ?, 'sweep', ?)",
                [(guild_id_str, normalize(previous[p["player_id"]][0]), p["player_id"], now) for p in players
                 if p["player_id"] in previous and p["name"] and previous[p["player_id"]][0]
                 and previous[p["player_id"]][0] != p["name"]],
            )
        await db.execute(
            "DELETE FROM roster_changes WHERE detected_at < ?", (now - ROSTER_KEEP_DAYS * 86400,)
        )
        # Reuse the week row a /sync export may already have created for this ISO week.
        async with db.execute(
            "SELECT week_id FROM weeks WHERE guild_id = ? AND year = ? AND week_number = ?",
            (guild_id_str, iso_year, iso_week),
        ) as cur:
            row = await cur.fetchone()
        week_id = row[0] if row else f"{iso_year}-W{iso_week:02d}"

        await db.execute(
            """
            INSERT INTO weeks (guild_id, week_id, year, week_number, start_date, end_date, member_records, total_power, total_resources)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(guild_id, week_id) DO UPDATE SET
                end_date = excluded.end_date, member_records = excluded.member_records,
                total_power = excluded.total_power, total_resources = excluded.total_resources
            """,
            (guild_id_str, week_id, iso_year, iso_week, start_date, collected_at, len(players),
             sum(p["power"] or 0 for p in players), sum(p["resources"] or 0 for p in players)),
        )
        await db.executemany(
            """
            INSERT INTO players (guild_id, player_id, player_name, active, source, alliance, avatar, alliance_role, updated_at)
            VALUES (?, ?, ?, 'Yes', 'sweep', ?, ?, ?, ?)
            ON CONFLICT(guild_id, player_id) DO UPDATE SET
                player_name = excluded.player_name, active = 'Yes', source = 'sweep',
                alliance = excluded.alliance, avatar = excluded.avatar, updated_at = excluded.updated_at,
                alliance_role = COALESCE(excluded.alliance_role, players.alliance_role)
            """,
            [(guild_id_str, p["player_id"], p["name"], p["alliance"], p.get("avatar") or "", p.get("alliance_role"), now) for p in players],
        )
        await db.executemany(
            """
            INSERT INTO swept_alliances (guild_id, name, tag, avatar) VALUES (?, ?, ?, ?)
            ON CONFLICT(guild_id, name) DO UPDATE SET tag = excluded.tag, avatar = excluded.avatar
            """,
            [(guild_id_str, a["name"], a.get("tag") or "", a.get("avatar") or "") for a in alliances],
        )
        await db.executemany(
            """
            INSERT INTO weekly_players (guild_id, week_id, player_id, player_name_snapshot, power, resources, pvp_points, record_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'swept')
            ON CONFLICT(guild_id, week_id, player_id) DO UPDATE SET
                player_name_snapshot = excluded.player_name_snapshot, power = excluded.power,
                resources = COALESCE(excluded.resources, weekly_players.resources),
                pvp_points = COALESCE(excluded.pvp_points, weekly_players.pvp_points)
            """,
            [(guild_id_str, week_id, p["player_id"], p["name"], p["power"], p["resources"], p["pvp_points"]) for p in players],
        )
        await db.execute(
            "UPDATE players SET active = 'Historical' WHERE guild_id = ? AND source = 'sweep' AND updated_at < ?",
            (guild_id_str, now),
        )
        await db.execute(
            """
            INSERT INTO sweep_runs (guild_id, snapshot_at, fingerprint, stored_at) VALUES (?, ?, ?, ?)
            ON CONFLICT(guild_id) DO UPDATE SET
                snapshot_at = excluded.snapshot_at, fingerprint = excluded.fingerprint, stored_at = excluded.stored_at
            """,
            (guild_id_str, snapshot_at, fingerprint, now),
        )
        await db.commit()
    return len(players)


ALL_SWEPT = "*"  # alliance filter meaning "every player kept by the daily sweep" (the whole server view)


def _alliance_clause(alliance: Optional[str]) -> tuple[str, list]:
    """SQL (to append to a WHERE on players aliased `p`) and params restricting rows to swept players / one alliance."""
    if alliance is None:
        return "", []
    if alliance == ALL_SWEPT:
        return " AND p.source = 'sweep'", []
    return " AND p.alliance = ?", [alliance]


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


async def get_power_leaderboard(guild_id: int, week_id: str, limit: Optional[int] = None, alliance: Optional[str] = None) -> list[dict]:
    clause, extra = _alliance_clause(alliance)
    query = f"""
        SELECT COALESCE(p.player_name, wp.player_name_snapshot) AS name, wp.power AS value, p.active AS active
        FROM weekly_players wp
        LEFT JOIN players p ON p.guild_id = wp.guild_id AND p.player_id = wp.player_id
        WHERE wp.guild_id = ? AND wp.week_id = ? AND wp.power IS NOT NULL{clause}
        ORDER BY wp.power DESC
    """
    params: list = [str(guild_id), week_id, *extra]
    if limit is not None:
        query += " LIMIT ?"
        params.append(limit)
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(query, params) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_resource_leaderboard(guild_id: int, week_id: str, limit: Optional[int] = None, alliance: Optional[str] = None) -> list[dict]:
    clause, extra = _alliance_clause(alliance)
    query = f"""
        SELECT COALESCE(p.player_name, wp.player_name_snapshot) AS name, wp.resources AS value, p.active AS active
        FROM weekly_players wp
        LEFT JOIN players p ON p.guild_id = wp.guild_id AND p.player_id = wp.player_id
        WHERE wp.guild_id = ? AND wp.week_id = ? AND wp.resources IS NOT NULL{clause}
        ORDER BY wp.resources DESC
    """
    params: list = [str(guild_id), week_id, *extra]
    if limit is not None:
        query += " LIMIT ?"
        params.append(limit)
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(query, params) as cur:
            return [dict(r) for r in await cur.fetchall()]


def _alltime_alliance_clause(guild_id: int, alliance: Optional[str]) -> tuple[str, str, list, list]:
    """
    (WHERE clause on `p`, SELECT expression for the player's status, clause params, status params) for an all-time board.
    All time keeps a player who moved to another alliance on their old alliance's board, flagged as having left, using the
    'left' rows the sweep recorded in roster_changes; a plain alliance filter would only know the current alliance.
    """
    if alliance is None or alliance == ALL_SWEPT:
        clause, extra = _alliance_clause(alliance)
        return clause, "p.active", extra, []
    clause = (
        " AND (p.alliance = ? OR r.player_id IN (SELECT player_id FROM roster_changes "
        "WHERE guild_id = ? AND alliance = ? AND kind = 'left'))"
    )
    return clause, "CASE WHEN p.alliance = ? THEN p.active ELSE 'Historical' END", [alliance, str(guild_id), alliance], [alliance]


async def get_power_alltime(guild_id: int, limit: Optional[int] = None, alliance: Optional[str] = None) -> list[dict]:
    """
    "All time" for a snapshot metric (power) means each player's highest
    recorded value across every synced week.
    """
    clause, status, extra, status_params = _alltime_alliance_clause(guild_id, alliance)
    query = f"""
        WITH ranked AS (
            SELECT player_id, power, player_name_snapshot,
                   ROW_NUMBER() OVER (PARTITION BY player_id ORDER BY power DESC) AS rn
            FROM weekly_players
            WHERE guild_id = ? AND power IS NOT NULL
        )
        SELECT COALESCE(p.player_name, r.player_name_snapshot) AS name, r.power AS value, {status} AS active
        FROM ranked r
        LEFT JOIN players p ON p.guild_id = ? AND p.player_id = r.player_id
        WHERE r.rn = 1{clause}
        ORDER BY r.power DESC
    """
    params: list = [str(guild_id), *status_params, str(guild_id), *extra]
    if limit is not None:
        query += " LIMIT ?"
        params.append(limit)
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(query, params) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_resources_alltime(guild_id: int, limit: Optional[int] = None, alliance: Optional[str] = None) -> list[dict]:
    """Peak resources ever recorded per player, across all synced weeks. See get_power_alltime."""
    clause, status, extra, status_params = _alltime_alliance_clause(guild_id, alliance)
    query = f"""
        WITH ranked AS (
            SELECT player_id, resources, player_name_snapshot,
                   ROW_NUMBER() OVER (PARTITION BY player_id ORDER BY resources DESC) AS rn
            FROM weekly_players
            WHERE guild_id = ? AND resources IS NOT NULL
        )
        SELECT COALESCE(p.player_name, r.player_name_snapshot) AS name, r.resources AS value, {status} AS active
        FROM ranked r
        LEFT JOIN players p ON p.guild_id = ? AND p.player_id = r.player_id
        WHERE r.rn = 1{clause}
        ORDER BY r.resources DESC
    """
    params: list = [str(guild_id), *status_params, str(guild_id), *extra]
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


async def get_available_weeks(guild_id: int, limit: int = 25, swept_only: bool = False) -> list[dict]:
    """
    Most recent weeks for this guild, newest first used to populate the 'specific week' picker.
    With swept_only, only weeks holding daily-sweep records (not older /sync exports).
    """
    swept_clause = (
        " AND week_id IN (SELECT week_id FROM weekly_players WHERE guild_id = weeks.guild_id AND record_status = 'swept')"
        if swept_only else ""
    )
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            f"""
            SELECT week_id, year, week_number
            FROM weeks
            WHERE guild_id = ?{swept_clause}
            ORDER BY year DESC, week_number DESC
            LIMIT ?
            """,
            (str(guild_id), limit),
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def _get_metric_growth(guild_id: int, column: str, limit: Optional[int] = None, alliance: Optional[str] = None) -> Optional[dict]:
    """
    Week-over-week change in `column` (must be 'power' or 'resources' never
    user input) between the two most recently synced weeks. Returns None if
    fewer than two weeks have been synced. Sorted by absolute change, biggest
    gains first (a big loss will sort to the bottom, not disappear).
    """
    assert column in ("power", "resources"), "internal-only parameter, not user input"

    # Growth only uses swept weeks, so older /sync exports don't produce misleading deltas; the exception is the
    # guild's own synced alliance, whose history was recorded by /sync before the daily sweep started.
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT name FROM alliances WHERE guild_id = ? LIMIT 1", (str(guild_id),)) as cur:
            own = await cur.fetchone()
    swept_only = alliance is not None and not (own and alliance.lower() == (own[0] or "").lower())
    weeks = await get_available_weeks(guild_id, limit=2, swept_only=swept_only)
    if len(weeks) < 2:
        return None
    latest_week, previous_week = weeks[0], weeks[1]
    guild_id_str = str(guild_id)
    clause, extra = _alliance_clause(alliance)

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
              AND lw.{column} IS NOT NULL AND pw.{column} IS NOT NULL{clause}
        ORDER BY delta DESC
    """
    params: list = [previous_week["week_id"], guild_id_str, latest_week["week_id"], *extra]
    if limit is not None:
        query += " LIMIT ?"
        params.append(limit)

    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(query, params) as cur:
            rows = [dict(r) for r in await cur.fetchall()]

    return {"rows": rows, "latest_week": latest_week, "previous_week": previous_week}


async def get_power_growth(guild_id: int, limit: Optional[int] = None, alliance: Optional[str] = None) -> Optional[dict]:
    return await _get_metric_growth(guild_id, "power", limit, alliance)


async def get_resources_growth(guild_id: int, limit: Optional[int] = None, alliance: Optional[str] = None) -> Optional[dict]:
    return await _get_metric_growth(guild_id, "resources", limit, alliance)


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


async def get_invasion_list(guild_id: int, alliance: Optional[str] = None, limit: int = 25) -> list[dict]:
    """
    Invasions newest first, each with the `alliance` most of its participants belong to (None when they are unknown).
    `alliance` keeps only that alliance's invasions.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT * FROM (
                SELECT i.invasion_id, i.date_utc, i.boss, i.difficulty, i.level, i.participants, i.total_damage,
                       i.mvp_name_snapshot,
                       (SELECT p.alliance FROM invasion_players ip
                        JOIN players p ON p.guild_id = ip.guild_id AND p.player_id = ip.player_id
                        WHERE ip.guild_id = i.guild_id AND ip.invasion_id = i.invasion_id
                          AND p.alliance IS NOT NULL AND p.alliance != ''
                        GROUP BY p.alliance ORDER BY COUNT(*) DESC LIMIT 1) AS alliance
                FROM invasions i
                WHERE i.guild_id = ?
            )
            WHERE (? IS NULL OR alliance = ?)
            ORDER BY date_utc DESC
            LIMIT ?
            """,
            (str(guild_id), alliance, alliance, limit),
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_invasion_ranking(guild_id: int, invasion_id: str) -> list[dict]:
    """One invasion's players by damage, highest first, with their current name."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT COALESCE(p.player_name, ip.player_name_snapshot) AS name, ip.damage
            FROM invasion_players ip
            LEFT JOIN players p ON p.guild_id = ip.guild_id AND p.player_id = ip.player_id
            WHERE ip.guild_id = ? AND ip.invasion_id = ?
            ORDER BY ip.damage DESC, ip.rank
            """,
            (str(guild_id), invasion_id),
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_invasion_attendance(guild_id: int, alliance: Optional[str], n: int = 5) -> dict:
    """
    Who joined the alliance's last `n` invasions.

    Returns {"invasions": [...newest first, as get_invasion_list...], "players": [{"name", "flags"}]} where flags has one
    entry per invasion: True = dealt damage, False = missed, None = not yet in the alliance (join_date, or else first tracked week, after it).
    The roster is the alliance's current swept members; with `alliance` None (a guild fed by /sync, not the sweep) it is
    the guild's current members and every stored invasion counts.
    """
    invasions = await get_invasion_list(guild_id, alliance, n)
    if not invasions:
        return {"invasions": [], "players": []}
    ids = [i["invasion_id"] for i in invasions]
    marks = ",".join("?" for _ in ids)
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT player_id, player_name, join_date FROM players
            WHERE guild_id = ? AND active != 'Historical'
              AND (CASE WHEN ? IS NULL THEN COALESCE(source, '') != 'sweep' ELSE source = 'sweep' AND alliance = ? END)
            """,
            (str(guild_id), alliance, alliance),
        ) as cur:
            roster = [dict(r) for r in await cur.fetchall()]
        # Sweeps store no join_date, so a player's first tracked week stands in for it; players already there in the
        # guild's very first week were not seen arriving, so they get no cut-off.
        async with db.execute(
            """
            SELECT wp.player_id, MIN(w.start_date) FROM weekly_players wp
            JOIN weeks w ON w.guild_id = wp.guild_id AND w.week_id = wp.week_id
            WHERE wp.guild_id = ? AND w.start_date IS NOT NULL
            GROUP BY wp.player_id
            """,
            (str(guild_id),),
        ) as cur:
            first_seen = {r[0]: r[1] for r in await cur.fetchall()}
        tracking_start = min(first_seen.values(), default=None)
        async with db.execute(
            f"SELECT invasion_id, player_id FROM invasion_players "
            f"WHERE guild_id = ? AND invasion_id IN ({marks}) AND COALESCE(damage, 0) > 0",
            (str(guild_id), *ids),
        ) as cur:
            attended = {(r[0], r[1]) for r in await cur.fetchall()}
    players = []
    for p in roster:
        joined = (p["join_date"] or "")[:10]
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", joined):
            joined = ""  # unknown or odd format
        if not joined:
            seen = first_seen.get(p["player_id"])
            joined = seen if seen and seen != tracking_start else ""
        flags = []
        for inv in invasions:
            if (inv["invasion_id"], p["player_id"]) in attended:
                flags.append(True)
            elif joined and joined > (inv["date_utc"] or "")[:10]:
                flags.append(None)
            else:
                flags.append(False)
        players.append({"name": p["player_name"], "flags": flags})
    return {"invasions": invasions, "players": players}


INACTIVE_WEEKS = 2  # weeks without any change in power, resources and PVP points before a player counts as inactive
RECOVERING_WINDOW = 4  # recorded weeks looked back at for the power peak a recovering player is measured against


def _iso_monday(year: int, week: int) -> datetime.date:
    return datetime.date.fromisocalendar(year, week, 1)


def _same_stats(a: tuple, b: tuple) -> bool:
    """True if two weekly records (date, power, resources, pvp_points) have equal power and equal numbers where both have one."""
    if a[1] is None or b[1] is None:
        return False
    return all(x == y for x, y in zip(a[1:], b[1:]) if x is not None and y is not None)


async def compute_player_watch(
    guild_id: int, alliance: Optional[str] = None, player_id: Optional[int] = None, swept: Optional[bool] = None,
) -> list[dict]:
    """
    Recovering and inactive players, computed from the stored weekly records (nothing is saved).

    Entries are {player_id, name, alliance, kind, since, peak_power, power}, recovering first, then by name.
    - recovering: current power is below its highest value in the previous RECOVERING_WINDOW recorded weeks (peak_power);
      it clears by itself once power is back at that peak.
    - inactive: the latest INACTIVE_WEEKS + 1 consecutive ISO weeks hold the same power, resources and PVP points
      (`since` = Monday of the first of them).
    History is every weekly record except weeks without a snapshot, so a swept alliance's /sync history counts too.
    `swept` picks the members: the sweep's (special guilds, optionally only `alliance`) or a /sync guild's own; it
    defaults to swept when an alliance is given. `player_id` limits the result to one player.
    """
    if swept is None:
        swept = alliance is not None
    guild_id_str = str(guild_id)
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        if swept:
            member_sql = "source = 'sweep' AND COALESCE(alliance, '') != '' AND (? IS NULL OR alliance = ?)"
            member_args: tuple = (alliance, alliance)
        else:
            member_sql = "COALESCE(source, '') != 'sweep'"
            member_args = ()
        async with db.execute(
            f"""
            SELECT player_id, player_name, alliance FROM players
            WHERE guild_id = ? AND active != 'Historical' AND (? IS NULL OR player_id = ?) AND {member_sql}
            """,
            (guild_id_str, player_id, player_id, *member_args),
        ) as cur:
            members = {r["player_id"]: dict(r) for r in await cur.fetchall()}
        if not members:
            return []
        async with db.execute(
            """
            SELECT wp.player_id, w.year, w.week_number, wp.power, wp.resources, wp.pvp_points
            FROM weekly_players wp
            JOIN weeks w ON w.guild_id = wp.guild_id AND w.week_id = wp.week_id
            WHERE wp.guild_id = ? AND (? IS NULL OR wp.player_id = ?) AND wp.record_status != 'No Snapshot'
              AND w.year IS NOT NULL AND w.week_number IS NOT NULL
            ORDER BY w.year, w.week_number
            """,
            (guild_id_str, player_id, player_id),
        ) as cur:
            by_week: dict[int, dict] = {}  # one record per player and ISO week, even if /sync wrote the week twice
            for r in await cur.fetchall():
                monday = _iso_monday(r["year"], r["week_number"])
                by_week.setdefault(r["player_id"], {})[monday] = (monday, r["power"], r["resources"], r["pvp_points"])
    entries = []
    for pid, member in members.items():
        weeks = by_week.get(pid) or {}
        rows = [weeks[m] for m in sorted(weeks)]
        if not rows or rows[-1][1] is None:
            continue
        power = rows[-1][1]
        base = {"player_id": pid, "name": member["player_name"], "alliance": member["alliance"], "power": power}
        earlier = [r[1] for r in rows[-1 - RECOVERING_WINDOW:-1] if r[1] is not None]
        if earlier and power < max(earlier):
            entries.append({**base, "kind": "recovering", "since": None, "peak_power": max(earlier)})
        run = 1  # walk back while the weeks are consecutive and match the latest one
        while (
            run < len(rows)
            and rows[-1 - run][0] == rows[-run][0] - datetime.timedelta(weeks=1)
            and _same_stats(rows[-1 - run], rows[-1])
        ):
            run += 1
        if run > INACTIVE_WEEKS:
            entries.append({**base, "kind": "inactive", "since": rows[-run][0].isoformat(), "peak_power": None})
    entries.sort(key=lambda e: (e["kind"] != "recovering", e["name"].lower()))
    return entries


async def set_observed_channel(guild_id: int, alliance: str, channel_id: Optional[int]) -> None:
    """Set the channel an alliance's weekly report goes to; None clears it."""
    async with aiosqlite.connect(DB_PATH) as db:
        if channel_id is None:
            await db.execute("DELETE FROM observed_channels WHERE guild_id = ? AND alliance = ?", (str(guild_id), alliance))
        else:
            await db.execute(
                """
                INSERT INTO observed_channels (guild_id, alliance, channel_id) VALUES (?, ?, ?)
                ON CONFLICT(guild_id, alliance) DO UPDATE SET channel_id = excluded.channel_id
                """,
                (str(guild_id), alliance, channel_id),
            )
        await db.commit()


async def get_observed_channels(guild_id: int) -> dict[str, dict]:
    """alliance -> {channel_id, last_post_week} for every alliance that has a report channel."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT alliance, channel_id, last_post_week FROM observed_channels WHERE guild_id = ?", (str(guild_id),)
        ) as cur:
            return {
                r["alliance"]: {"channel_id": r["channel_id"], "last_post_week": r["last_post_week"]}
                for r in await cur.fetchall()
            }


async def list_single_observed_guilds() -> list[int]:
    """Guilds with one guild-wide report channel (stored under the empty alliance name), the ones the sweep doesn't cover."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT guild_id FROM observed_channels WHERE alliance = ''") as cur:
            return [int(r[0]) for r in await cur.fetchall()]


async def mark_observed_posted(guild_id: int, alliance: str, week: str) -> None:
    """Remember that the alliance's report for this ISO week ('YYYY-Www') went out."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE observed_channels SET last_post_week = ? WHERE guild_id = ? AND alliance = ?",
            (week, str(guild_id), alliance),
        )
        await db.commit()


async def get_pending_roster_changes(guild_id: int, alliance: str) -> list[dict]:
    """The alliance's joins and leaves no report has listed yet, joins first, then by name."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT player_id, player_name, alliance, kind, other_alliance FROM roster_changes
            WHERE guild_id = ? AND alliance = ? AND report_id IS NULL
            ORDER BY kind = 'left', LOWER(player_name)
            """,
            (str(guild_id), alliance),
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def claim_roster_changes(guild_id: int, alliance: str) -> int:
    """Create a report for the alliance's pending changes and stamp them with its id (which the copy buttons carry)."""
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "INSERT INTO roster_reports (guild_id, alliance, created_at) VALUES (?, ?, ?)",
            (str(guild_id), alliance, int(time.time())),
        )
        report_id = cur.lastrowid
        await db.execute(
            "UPDATE roster_changes SET report_id = ? WHERE guild_id = ? AND alliance = ? AND report_id IS NULL",
            (report_id, str(guild_id), alliance),
        )
        await db.commit()
    return report_id


async def release_roster_changes(report_id: int) -> None:
    """Undo claim_roster_changes when the report couldn't be posted, so the changes go into the next one."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE roster_changes SET report_id = NULL WHERE report_id = ?", (report_id,))
        await db.execute("DELETE FROM roster_reports WHERE id = ?", (report_id,))
        await db.commit()


async def get_roster_report_changes(report_id: int) -> list[dict]:
    """The joins and leaves a posted report listed, in the same order it showed them."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT player_id, player_name, alliance, kind, other_alliance FROM roster_changes
            WHERE report_id = ? ORDER BY kind = 'left', LOWER(player_name)
            """,
            (report_id,),
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_own_alliance_name(guild_id: int) -> Optional[str]:
    """Name of the alliance a /sync export described for this guild, or None."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT name FROM alliances WHERE guild_id = ? LIMIT 1", (str(guild_id),)) as cur:
            row = await cur.fetchone()
    return row[0] if row else None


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


async def get_swept_avatar_ids() -> list[str]:
    """Distinct avatar ids of every swept player and swept alliance (all guilds)."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            """
            SELECT avatar FROM players WHERE source = 'sweep' AND avatar IS NOT NULL AND avatar != ''
            UNION
            SELECT avatar FROM swept_alliances WHERE avatar IS NOT NULL AND avatar != ''
            """
        ) as cur:
            return [row[0] for row in await cur.fetchall()]


async def get_alliance_only_avatar_ids() -> set[str]:
    """Avatar ids used by a swept alliance but by no swept player: alliance emblems, which have no frame + portrait."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            """
            SELECT DISTINCT avatar FROM swept_alliances WHERE avatar IS NOT NULL AND avatar != ''
            EXCEPT
            SELECT avatar FROM players WHERE source = 'sweep' AND avatar IS NOT NULL AND avatar != ''
            """
        ) as cur:
            return {row[0] for row in await cur.fetchall()}


async def get_matched_avatars() -> list[dict]:
    """Settled matches ('matched' or 'manual') as {avatar_id, frame, portrait, status, matched_at}, newest first."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT avatar_id, frame, portrait, status, matched_at FROM avatar_matches WHERE status IN ('matched', 'manual') "
            "AND frame IS NOT NULL AND portrait IS NOT NULL ORDER BY matched_at DESC, avatar_id"
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_avatar_composites() -> dict[str, tuple[str, str]]:
    """{avatar_id: (frame, portrait)} for every avatar with a settled match ('matched' or 'manual')."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT avatar_id, frame, portrait FROM avatar_matches WHERE status IN ('matched', 'manual') AND frame IS NOT NULL AND portrait IS NOT NULL"
        ) as cur:
            return {row[0]: (row[1], row[2]) for row in await cur.fetchall()}


async def get_avatar_match_states() -> dict[str, tuple[str, int]]:
    """{avatar_id: (status, asset_count)} for every avatar already matched ('matched' or 'unmatched')."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT avatar_id, status, asset_count FROM avatar_matches") as cur:
            return {row[0]: (row[1], row[2]) for row in await cur.fetchall()}


async def save_avatar_matches(rows: list[dict]) -> None:
    """Upsert matches: dicts with avatar_id, frame, portrait, score, status ('matched', 'unmatched', 'manual' or 'alliance'), asset_count."""
    now = int(time.time())
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executemany(
            """
            INSERT INTO avatar_matches (avatar_id, frame, portrait, score, status, asset_count, matched_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(avatar_id) DO UPDATE SET frame = excluded.frame, portrait = excluded.portrait, score = excluded.score,
                status = excluded.status, asset_count = excluded.asset_count, matched_at = excluded.matched_at
            """,
            [(r["avatar_id"], r["frame"], r["portrait"], r["score"], r["status"], r["asset_count"], now) for r in rows],
        )
        await db.commit()


async def get_unmatched_avatars() -> list[dict]:
    """Avatars the matcher couldn't place, newest first, with its best guess: {avatar_id, frame, portrait, matched_at}.

    Manual matches are not listed.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT avatar_id, frame, portrait, matched_at FROM avatar_matches WHERE status = 'unmatched' ORDER BY matched_at DESC, avatar_id"
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_avatar_match(avatar_id: str) -> dict | None:
    """The stored match of one avatar id (frame/portrait are file stems, e.g. skin_30101 / skin_40004), or None."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM avatar_matches WHERE avatar_id = ?", (avatar_id,)) as cur:
            row = await cur.fetchone()
            return dict(row) if row else None


async def get_swept_alliances(guild_id: int) -> list[str]:
    """Alliances of the players the daily sweep currently tracks, strongest first (by latest-week power)."""
    latest = await get_latest_week(guild_id)
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            """
            SELECT p.alliance FROM players p
            LEFT JOIN weekly_players wp ON wp.guild_id = p.guild_id AND wp.player_id = p.player_id AND wp.week_id = ?
            WHERE p.guild_id = ? AND p.source = 'sweep' AND p.active != 'Historical' AND p.alliance IS NOT NULL AND p.alliance != ''
            GROUP BY p.alliance
            ORDER BY SUM(COALESCE(wp.power, 0)) DESC
            """,
            (latest["week_id"] if latest else None, str(guild_id)),
        ) as cur:
            return [row[0] for row in await cur.fetchall()]


async def get_sweep_overview(guild_id: int, alliance: str) -> Optional[dict]:
    """
    Overview of the swept players for a guild: `alliance` is one alliance name, or ALL_SWEPT for the whole server.
    The whole-server view also lists each alliance's member count and power (`breakdown`).
    """
    clause, extra = _alliance_clause(alliance)
    guild_id_str = str(guild_id)
    latest_week = await get_latest_week(guild_id)
    run = await get_sweep_run(guild_id)
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            f"""
            SELECT COUNT(*) AS tracked, SUM(p.active != 'Historical') AS current_members,
                   SUM(p.active = 'Yes') AS active, MAX(p.updated_at) AS last_updated
            FROM players p WHERE p.guild_id = ?{clause}
            """,
            [guild_id_str, *extra],
        ) as cur:
            counts = dict(await cur.fetchone())
        if not counts["tracked"]:
            return None
        info = {}
        if alliance != ALL_SWEPT:
            async with db.execute("SELECT tag, avatar FROM swept_alliances WHERE guild_id = ? AND name = ?", (guild_id_str, alliance)) as cur:
                info = dict(await cur.fetchone() or {})
        totals, breakdown = None, []
        if latest_week:
            async with db.execute(
                f"""
                SELECT COUNT(*) AS records, SUM(wp.power) AS power, SUM(wp.resources) AS resources
                FROM weekly_players wp JOIN players p ON p.guild_id = wp.guild_id AND p.player_id = wp.player_id
                WHERE wp.guild_id = ? AND wp.week_id = ?{clause}
                """,
                [guild_id_str, latest_week["week_id"], *extra],
            ) as cur:
                totals = dict(await cur.fetchone())
            if alliance == ALL_SWEPT:
                async with db.execute(
                    """
                    SELECT p.alliance AS name, sa.tag AS tag, COUNT(*) AS members, SUM(wp.power) AS power
                    FROM weekly_players wp JOIN players p ON p.guild_id = wp.guild_id AND p.player_id = wp.player_id
                    LEFT JOIN swept_alliances sa ON sa.guild_id = p.guild_id AND sa.name = p.alliance
                    WHERE wp.guild_id = ? AND wp.week_id = ? AND p.source = 'sweep' AND p.alliance IS NOT NULL AND p.alliance != ''
                    GROUP BY p.alliance ORDER BY power DESC
                    """,
                    (guild_id_str, latest_week["week_id"]),
                ) as cur:
                    breakdown = [dict(r) for r in await cur.fetchall()]
    return {
        "server_number": await get_server_number(guild_id), "tag": info.get("tag"), "avatar": info.get("avatar"),
        "tracked": counts["tracked"], "current_members": counts["current_members"] or 0,
        "active": counts["active"] or 0, "last_updated": run["snapshot_at"] if run else counts["last_updated"],
        "latest_week": latest_week, "totals": totals, "breakdown": breakdown,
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


async def get_tracked_alliances(guild_id: int) -> list[str]:
    """Alliances the guild follows (chosen in /setup, or seeded for a special guild), sorted by name."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT alliance FROM guild_tracked_alliances WHERE guild_id = ? ORDER BY alliance COLLATE NOCASE", (str(guild_id),)
        ) as cur:
            return [r[0] for r in await cur.fetchall()]


async def set_tracked_alliances(guild_id: int, alliances: list[str], server_number: Optional[int] = None) -> None:
    """
    Replace the alliances the guild follows, and the guild's server too when `server_number` is given. The guild's stored
    sweep run is dropped, so the next hourly check treats the guild as due and fetches the new selection.
    """
    guild_id_str = str(guild_id)
    async with aiosqlite.connect(DB_PATH) as db:
        if server_number is not None:
            await db.execute(
                """
                INSERT INTO guild_settings (guild_id, server_number) VALUES (?, ?)
                ON CONFLICT(guild_id) DO UPDATE SET server_number = excluded.server_number
                """,
                (guild_id_str, server_number),
            )
        await db.execute("DELETE FROM guild_tracked_alliances WHERE guild_id = ?", (guild_id_str,))
        await db.executemany(
            "INSERT OR IGNORE INTO guild_tracked_alliances (guild_id, alliance) VALUES (?, ?)",
            [(guild_id_str, name) for name in alliances],
        )
        await db.execute("DELETE FROM sweep_runs WHERE guild_id = ?", (guild_id_str,))
        await db.commit()


async def list_sweep_guilds() -> dict[int, list[str]]:
    """Every guild with a server and at least one followed alliance, as {guild_id: [alliance names]}."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            """
            SELECT t.guild_id, t.alliance FROM guild_tracked_alliances t
            JOIN guild_settings g ON g.guild_id = t.guild_id AND g.server_number IS NOT NULL
            """
        ) as cur:
            rows = await cur.fetchall()
    guilds: dict[int, list[str]] = {}
    for guild_id, alliance in rows:
        guilds.setdefault(int(guild_id), []).append(alliance)
    return guilds


async def get_server_number(guild_id: int) -> Optional[int]:
    """Retrieve the in-game server/state number for a guild, if set."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT server_number FROM guild_settings WHERE guild_id = ?", (str(guild_id),)) as cur:
            row = await cur.fetchone()
            return row[0] if row else None


async def get_command_roles(guild_id: int) -> dict[str, list[int]]:
    """Role ids allowed per restrictable command (see COMMAND_ROLE_KEYS); an empty list means no role was chosen."""
    roles: dict[str, list[int]] = {command: [] for command in COMMAND_ROLE_KEYS}
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT command, role_id FROM command_roles WHERE guild_id = ?", (str(guild_id),)) as cur:
            for command, role_id in await cur.fetchall():
                if command in roles:
                    roles[command].append(role_id)
    return roles


async def set_command_roles(guild_id: int, command: str, role_ids: list[int]) -> None:
    """Replace the roles allowed to use `command`; an empty list clears them."""
    if command not in COMMAND_ROLE_KEYS:
        raise KeyError(command)
    gid = str(guild_id)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM command_roles WHERE guild_id = ? AND command = ?", (gid, command))
        await db.executemany(
            "INSERT OR IGNORE INTO command_roles (guild_id, command, role_id) VALUES (?, ?, ?)",
            [(gid, command, role_id) for role_id in role_ids],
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
            SELECT p.player_id, p.player_name, p.active, sa.tag AS alliance_tag
            FROM players p
            LEFT JOIN swept_alliances sa ON sa.guild_id = p.guild_id AND sa.name = p.alliance
            WHERE p.guild_id = ? AND p.player_name LIKE ? ESCAPE '\\'
            ORDER BY
                CASE WHEN p.player_name LIKE ? ESCAPE '\\' THEN 0 ELSE 1 END,
                p.player_name COLLATE NOCASE ASC
            LIMIT ?
            """,
            (str(guild_id), f"%{escaped}%", f"{escaped}%", limit),
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def search_roster(guild_id: int, query: str, alliance: Optional[str] = None, limit: int = 25) -> list[dict]:
    """
    Current members matching a name search, for picking MGM team members (/mgmteams). A member is any stored player who
    has not left (active != 'Historical'), whether the sweep or a /sync export put them there, so a swept server and a
    /sync-only server use the same query. `alliance` narrows to one swept alliance. The same name from both sources is
    returned once (the sweep's row wins); names that start with the query come first.
    """
    escaped = _escape_like(query.strip())
    params: list = [str(guild_id), f"%{escaped}%"]
    alliance_sql = ""
    if alliance:
        alliance_sql = " AND p.alliance = ?"
        params.append(alliance)
    params += [f"{escaped}%", limit * 3]
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            f"""
            SELECT p.player_id, p.player_name, p.active, p.alliance, sa.tag AS alliance_tag, p.source
            FROM players p
            LEFT JOIN swept_alliances sa ON sa.guild_id = p.guild_id AND sa.name = p.alliance
            WHERE p.guild_id = ? AND p.active != 'Historical' AND p.player_name LIKE ? ESCAPE '\\'{alliance_sql}
            ORDER BY
                CASE WHEN p.player_name LIKE ? ESCAPE '\\' THEN 0 ELSE 1 END,
                p.player_name COLLATE NOCASE ASC,
                CASE WHEN p.source = 'sweep' THEN 0 ELSE 1 END
            LIMIT ?
            """,
            params,
        ) as cur:
            rows = [dict(r) for r in await cur.fetchall()]
    seen: set[str] = set()
    unique = []
    for row in rows:
        key = row["player_name"].strip().casefold()
        if key not in seen:
            seen.add(key)
            unique.append(row)
    return unique[:limit]


async def lookup_roster_names(guild_id: int, names: list[str], alliance: Optional[str] = None) -> dict[str, tuple[int, str]]:
    """
    Which of these names are current members (active != 'Historical', in `alliance` when given). Returns
    {casefolded name: (player_id, the name as stored)}; the sweep's row wins when a name is stored twice.
    """
    wanted = sorted({n for n in names if n})
    if not wanted:
        return {}
    found: dict[str, tuple[int, str]] = {}
    async with aiosqlite.connect(DB_PATH) as db:
        for start in range(0, len(wanted), 400):  # stay under SQLite's variable limit
            chunk = wanted[start:start + 400]
            marks = ",".join("?" for _ in chunk)
            params: list = [str(guild_id), *chunk, *[n.lower() for n in chunk]]
            alliance_sql = ""
            if alliance:
                alliance_sql = " AND alliance = ?"
                params.append(alliance)
            async with db.execute(
                f"""
                SELECT player_id, player_name FROM players
                WHERE guild_id = ? AND active != 'Historical' AND (player_name IN ({marks}) OR LOWER(player_name) IN ({marks})){alliance_sql}
                ORDER BY CASE WHEN source = 'sweep' THEN 0 ELSE 1 END
                """,
                params,
            ) as cur:
                for player_id, player_name in await cur.fetchall():
                    found.setdefault(player_name.casefold(), (player_id, player_name))
    return found


MGM_TEAMS_MAX = 12          # the planner's limits (web/static/mgm.js TEAMS_MAX / MEMBERS_MAX)
MGM_TEAM_MEMBERS_MAX = 40


async def list_mgm_teams(guild_id: int, alliance: str = "") -> list[dict]:
    """
    The MGM teams of one alliance of the guild ('' on a /sync-only server) in order, each with `members` (a list of
    {player_name, player_id}). A member whose player_id is still stored shows the player's current name, and the leader
    follows a rename.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM mgm_teams WHERE guild_id = ? AND alliance = ? ORDER BY position, id", (str(guild_id), alliance)
        ) as cur:
            teams = [dict(r) for r in await cur.fetchall()]
        async with db.execute(
            "SELECT team_id, player_name, player_id FROM mgm_team_members WHERE guild_id = ? ORDER BY position, rowid",
            (str(guild_id),),
        ) as cur:
            members = [dict(r) for r in await cur.fetchall()]
        ids = sorted({m["player_id"] for m in members if m["player_id"] is not None})
        current: dict[int, str] = {}
        if ids:
            marks = ",".join("?" for _ in ids)
            async with db.execute(
                f"SELECT player_id, player_name FROM players WHERE guild_id = ? AND player_id IN ({marks})", (str(guild_id), *ids)
            ) as cur:
                current = {row[0]: row[1] for row in await cur.fetchall()}
    by_team: dict[int, list[dict]] = {t["id"]: [] for t in teams}
    renamed: dict[int, dict[str, str]] = {t["id"]: {} for t in teams}
    for m in members:
        if m["team_id"] not in by_team:
            continue
        name = current.get(m["player_id"], m["player_name"]) if m["player_id"] is not None else m["player_name"]
        renamed[m["team_id"]][m["player_name"]] = name
        by_team[m["team_id"]].append({"player_name": name, "player_id": m["player_id"]})
    for t in teams:
        t["members"] = by_team[t["id"]]
        t["leader_name"] = renamed[t["id"]].get(t["leader_name"], t["leader_name"])
    return teams


async def get_mgm_team(guild_id: int, team_id: int, alliance: str = "") -> Optional[dict]:
    """One team of the alliance with its members, or None."""
    for team in await list_mgm_teams(guild_id, alliance):
        if team["id"] == team_id:
            return team
    return None


async def mgm_team_name_taken(guild_id: int, name: str, except_id: Optional[int] = None, alliance: str = "") -> bool:
    """Whether another team of the alliance already has this name (ignoring case); the planner matches teams by name."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT id FROM mgm_teams WHERE guild_id = ? AND alliance = ? AND name = ? COLLATE NOCASE AND id != ?",
            (str(guild_id), alliance, name, except_id if except_id is not None else -1),
        ) as cur:
            return await cur.fetchone() is not None


async def create_mgm_team(guild_id: int, name: str, purpose: str, custom: str, color: str, note: str,
                          alliance: str = "") -> Optional[int]:
    """Adds a team at the end of the alliance's list and returns its id, or None when it already has MGM_TEAMS_MAX."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT COUNT(*), COALESCE(MAX(position), -1) FROM mgm_teams WHERE guild_id = ? AND alliance = ?", (str(guild_id), alliance)
        ) as cur:
            count, last = await cur.fetchone()
        if count >= MGM_TEAMS_MAX:
            return None
        cursor = await db.execute(
            "INSERT INTO mgm_teams (guild_id, alliance, name, purpose, custom, color, note, position) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (str(guild_id), alliance, name, purpose, custom, color, note, last + 1),
        )
        await db.commit()
        return cursor.lastrowid


async def update_mgm_team(guild_id: int, team_id: int, **fields) -> None:
    """Changes any of name, purpose, custom, color, leader_name and note of a team."""
    allowed = {"name", "purpose", "custom", "color", "leader_name", "note"}
    changes = {k: v for k, v in fields.items() if k in allowed}
    if not changes:
        return
    assignments = ", ".join(f"{k} = ?" for k in changes)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(f"UPDATE mgm_teams SET {assignments} WHERE guild_id = ? AND id = ?", (*changes.values(), str(guild_id), team_id))
        await db.commit()


async def set_mgm_team_members(guild_id: int, team_id: int, members: list[tuple[str, Optional[int]]]) -> None:
    """Replaces a team's members (name, player_id), in order, without repeats (ignoring case) and up to MGM_TEAM_MEMBERS_MAX."""
    rows, seen = [], set()
    for name, player_id in members:
        key = name.strip().casefold()
        if name.strip() and key not in seen and len(rows) < MGM_TEAM_MEMBERS_MAX:
            seen.add(key)
            rows.append((team_id, str(guild_id), name.strip(), player_id, len(rows)))
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM mgm_team_members WHERE guild_id = ? AND team_id = ?", (str(guild_id), team_id))
        await db.executemany(
            "INSERT INTO mgm_team_members (team_id, guild_id, player_name, player_id, position) VALUES (?, ?, ?, ?, ?)", rows
        )
        await db.commit()


async def apply_mgm_import(guild_id: int, alliance: str, teams: list[dict], mode: str) -> dict:
    """
    Puts teams read from a planner file (utils/mgm_teams.parse_teams_file) into an alliance's list, matching by name
    (ignoring case). mode 'merge' adds the file's members to teams that exist and adds the rest; 'replace' makes the list
    match the file (teams that are not in it are deleted). Names that match a current member are linked to the player so
    renames are followed; others are kept as typed. Returns counts: added, updated, removed, skipped (over the team
    limit), plus outside: the names that are not in the roster as "name (team)", in file order.
    """
    existing = await list_mgm_teams(guild_id, alliance)
    by_name = {t["name"].casefold(): t for t in existing}
    known = await lookup_roster_names(guild_id, [n for t in teams for n in t["members"]], alliance or None)
    result: dict = {"added": 0, "updated": 0, "removed": 0, "skipped": 0, "outside": []}
    if mode == "replace":
        keep = {t["name"].casefold() for t in teams}
        for team in existing:
            if team["name"].casefold() not in keep:
                await delete_mgm_team(guild_id, team["id"])
                result["removed"] += 1
    for incoming in teams:
        rows: list[tuple[str, Optional[int]]] = []
        for name in incoming["members"]:
            hit = known.get(name.casefold())
            if hit:
                rows.append((hit[1], hit[0]))
            else:
                rows.append((name, None))
                result["outside"].append(f"{name} ({incoming['name']})")
        leader = incoming["leader"]
        if leader and leader.casefold() in known:
            leader = known[leader.casefold()][1]
        current = by_name.get(incoming["name"].casefold())
        if current is None:
            team_id = await create_mgm_team(guild_id, incoming["name"], incoming["purpose"], incoming["custom"],
                                            incoming["color"], incoming["note"], alliance)
            if team_id is None:
                result["skipped"] += 1
                continue
            await update_mgm_team(guild_id, team_id, leader_name=leader)
            await set_mgm_team_members(guild_id, team_id, rows)
            result["added"] += 1
            continue
        members = rows
        if mode == "merge":
            members = [(m["player_name"], m["player_id"]) for m in current["members"]] + rows
        await update_mgm_team(
            guild_id, current["id"], purpose=incoming["purpose"], custom=incoming["custom"], color=incoming["color"],
            leader_name=leader or (current["leader_name"] if mode == "merge" else ""),
            note=incoming["note"] if incoming["note"] or mode == "replace" else current["note"],
        )
        await set_mgm_team_members(guild_id, current["id"], members)
        result["updated"] += 1
    return result


async def delete_mgm_team(guild_id: int, team_id: int) -> None:
    """Deletes a team and its members."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM mgm_team_members WHERE guild_id = ? AND team_id = ?", (str(guild_id), team_id))
        await db.execute("DELETE FROM mgm_teams WHERE guild_id = ? AND id = ?", (str(guild_id), team_id))
        await db.commit()


async def list_guild_player_names(guild_id: int) -> list[dict]:
    """Every stored player of the guild (id and name), for fuzzy-matching names read from screenshots."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT player_id, player_name, active FROM players WHERE guild_id = ? AND player_name IS NOT NULL",
            (str(guild_id),),
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_aliases(guild_id: int) -> dict[str, int]:
    """Names the admin resolved by hand before: normalized read name -> player id. Every name a player carried in the
    stored weekly records and invasions counts too (a rename leaves the old name in the older rows), unless that name was
    used by two players; a name picked by hand wins over those.
    """
    guild = str(guild_id)
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT player_id, player_name_snapshot FROM weekly_players WHERE guild_id = ? AND player_name_snapshot IS NOT NULL "
            "UNION SELECT player_id, player_name_snapshot FROM invasion_players WHERE guild_id = ? AND player_name_snapshot IS NOT NULL",
            (guild, guild),
        ) as cur:
            seen: dict[str, set[int]] = {}
            async for pid, name in cur:
                seen.setdefault(normalize(name), set()).add(pid)
        aliases = {key: next(iter(ids)) for key, ids in seen.items() if len(ids) == 1}
        async with db.execute("SELECT alias_key, player_id FROM player_aliases WHERE guild_id = ?", (guild,)) as cur:
            aliases.update({key: pid async for key, pid in cur})
    return aliases


async def get_earlier_names(guild_ids: list[int]) -> dict[int, list[str]]:
    """The names each player of these guilds was stored under, newest first: the current stored name, then the names in
    the weekly records from the latest week back (a tag prefix like `[CDXX] ` is dropped). The sweep tries them when the
    source can't find a player by the name the roster shows.
    """
    if not guild_ids:
        return {}
    marks = ",".join("?" * len(guild_ids))
    ids = [str(g) for g in guild_ids]
    names: dict[int, list[str]] = {}

    def add(pid: int, name: str | None) -> None:
        name = re.sub(r"^\[[^\]]*\]\s*", "", name or "").strip()
        if name and name not in names.setdefault(pid, []):
            names[pid].append(name)

    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            f"SELECT player_id, player_name FROM players WHERE guild_id IN ({marks}) AND source = 'sweep'", ids
        ) as cur:
            async for pid, name in cur:
                add(pid, name)
        async with db.execute(
            f"""
            SELECT wp.player_id, wp.player_name_snapshot FROM weekly_players wp
            JOIN weeks w ON w.guild_id = wp.guild_id AND w.week_id = wp.week_id
            WHERE wp.guild_id IN ({marks}) AND wp.player_name_snapshot IS NOT NULL
            ORDER BY w.year DESC, w.week_number DESC
            """, ids,
        ) as cur:
            async for pid, name in cur:
                add(pid, name)
    return names


async def save_aliases(guild_id: int, aliases: list[tuple[str, int]], user_id: int) -> None:
    """Remember (normalized read name, player id) pairs; a later pick for the same name replaces the earlier one."""
    if not aliases:
        return
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executemany(
            """
            INSERT INTO player_aliases (guild_id, alias_key, player_id, created_by, updated_at) VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(guild_id, alias_key) DO UPDATE SET
                player_id = excluded.player_id, created_by = excluded.created_by, updated_at = excluded.updated_at
            """,
            [(str(guild_id), key, pid, str(user_id), int(time.time())) for key, pid in aliases],
        )
        await db.commit()


async def invasion_exists(guild_id: int, invasion_id: str) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT 1 FROM invasions WHERE guild_id = ? AND invasion_id = ?", (str(guild_id), invasion_id)) as cur:
            return await cur.fetchone() is not None


async def _recompute_invasion(db: aiosqlite.Connection, gid: str, invasion_id: str) -> tuple:
    """
    Recompute ranks, participants, total damage and the MVP (highest damage) of one invasion from its invasion_players rows.
    Returns (participants, total, mvp_id, mvp_name, mvp_damage); the MVP fields are None when no rows are left.
    """
    await db.execute(
        """
        UPDATE invasion_players SET rank = (
            SELECT COUNT(*) + 1 FROM invasion_players b
            WHERE b.guild_id = invasion_players.guild_id AND b.invasion_id = invasion_players.invasion_id
              AND b.damage > invasion_players.damage
        ) WHERE guild_id = ? AND invasion_id = ?
        """,
        (gid, invasion_id),
    )
    async with db.execute(
        "SELECT COUNT(*), SUM(damage) FROM invasion_players WHERE guild_id = ? AND invasion_id = ?", (gid, invasion_id)
    ) as cur:
        participants, total = await cur.fetchone()
    async with db.execute(
        """
        SELECT player_id, player_name_snapshot, damage FROM invasion_players
        WHERE guild_id = ? AND invasion_id = ? ORDER BY damage DESC, rank LIMIT 1
        """,
        (gid, invasion_id),
    ) as cur:
        top = await cur.fetchone()
    mvp_id, mvp_name, mvp_damage = tuple(top) if top else (None, None, None)
    await db.execute(
        """
        UPDATE invasions SET participants = ?, total_damage = ?, mvp_player_id = ?, mvp_name_snapshot = ?
        WHERE guild_id = ? AND invasion_id = ?
        """,
        (participants, total, mvp_id, mvp_name, gid, invasion_id),
    )
    return participants, total, mvp_id, mvp_name, mvp_damage


async def save_invasion(guild_id: int, meta: dict, players: list[dict], user_id: int = 0, user_name: str = "") -> dict:
    """
    Store an invasion entered by hand (from the rankings screenshots) in invasions + invasion_players, the tables /sync fills, under
    the same id format so a later /sync of it updates the same rows. players: rank/name/score(=damage)/player_id. Existing damage
    rows of other players are kept; ranks, participants, total damage and MVP (highest damage) are recomputed from all rows.
    The upload is logged in upload_log with a snapshot of the rows it replaces, so undo_last_invasion_upload can restore them.
    Returns the aggregates plus the boss.
    """
    gid = str(guild_id)
    iso = datetime.date.fromisoformat(meta["date_utc"][:10]).isocalendar()
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("PRAGMA foreign_keys = ON;")
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM invasions WHERE guild_id = ? AND invasion_id = ?", (gid, meta["invasion_id"])) as cur:
            before = await cur.fetchone()
        ids = [p["player_id"] for p in players]
        old_players = []
        if ids:
            async with db.execute(
                f"SELECT * FROM invasion_players WHERE guild_id = ? AND invasion_id = ? AND player_id IN ({','.join('?' * len(ids))})",
                (gid, meta["invasion_id"], *ids),
            ) as cur:
                old_players = [dict(r) for r in await cur.fetchall()]
        snapshot = {"invasion": dict(before) if before else None, "players": old_players, "player_ids": ids}
        db.row_factory = None
        await db.execute(
            """
            INSERT INTO invasions (guild_id, invasion_id, date_utc, boss, difficulty, level, iso_year, iso_week)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(guild_id, invasion_id) DO UPDATE SET
                date_utc = excluded.date_utc, boss = excluded.boss, difficulty = excluded.difficulty,
                level = excluded.level, iso_year = excluded.iso_year, iso_week = excluded.iso_week
            """,
            (gid, meta["invasion_id"], meta["date_utc"], meta["boss"], meta["difficulty"], meta["level"], iso[0], iso[1]),
        )
        await db.executemany(
            """
            INSERT INTO invasion_players (guild_id, invasion_id, player_id, player_name_snapshot, damage)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(guild_id, invasion_id, player_id) DO UPDATE SET
                player_name_snapshot = excluded.player_name_snapshot, damage = excluded.damage
            """,
            [(gid, meta["invasion_id"], p["player_id"], p["name"], p["score"]) for p in players],
        )
        participants, total, mvp_id, mvp_name, mvp_damage = await _recompute_invasion(db, gid, meta["invasion_id"])
        log = await db.execute(
            "INSERT INTO upload_log (guild_id, kind, user_id, user_name, created_at, summary, ref, snapshot) "
            "VALUES (?, 'invasion', ?, ?, ?, ?, ?, ?)",
            (
                gid, str(user_id), user_name, int(time.time()),
                f"{meta['boss']} {meta['difficulty']} Lv.{meta['level']} of {meta['date_utc'].replace('T', ' ')} UTC: "
                f"{len(players)} player(s), MVP {mvp_name}" + (" (invasion already existed)" if before else ""),
                meta["invasion_id"], json.dumps(snapshot),
            ),
        )
        await db.commit()
    return {
        **meta, "participants": participants, "total_damage": total or 0,
        "mvp_player_id": mvp_id, "mvp_name": mvp_name, "mvp_damage": mvp_damage, "log_id": log.lastrowid,
    }


async def get_invasions_near(guild_id: int, date_utc: str, hours: float = 6, exclude_id: str = "") -> list[dict]:
    """Stored invasions within `hours` of date_utc ('YYYY-MM-DDTHH:MM'), nearest first, as {invasion_id, date_utc, boss, level}."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT invasion_id, date_utc, boss, level FROM invasions
            WHERE guild_id = ? AND invasion_id != ?
              AND ABS(julianday(replace(date_utc, 'T', ' ')) - julianday(replace(?, 'T', ' '))) * 24 <= ?
            ORDER BY ABS(julianday(replace(date_utc, 'T', ' ')) - julianday(replace(?, 'T', ' ')))
            """,
            (str(guild_id), exclude_id, date_utc, hours, date_utc),
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_stored_invasion(guild_id: int, invasion_id: str) -> Optional[dict]:
    """The stored invasion's {invasion_id, date_utc, boss, difficulty, level}, or None."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT invasion_id, date_utc, boss, difficulty, level FROM invasions WHERE guild_id = ? AND invasion_id = ?",
            (str(guild_id), invasion_id),
        ) as cur:
            row = await cur.fetchone()
    return dict(row) if row else None


async def get_player_damage_history(guild_id: int, player_ids: list[int], exclude_invasion_id: str = "", per_player: int = 10,
                                  boss: Optional[str] = None) -> dict[int, list[int]]:
    """Each player's damage in their latest `per_player` stored invasions (newest first), without exclude_invasion_id.

    With `boss` set, only invasions against that boss count when it is the Goat Gorilla, and only the other bosses when
    it is not, since the Goat Gorilla is far harder and its damage is not comparable.
    """
    if not player_ids:
        return {}
    history: dict[int, list[int]] = {}
    boss_filter = ""
    if boss is not None:
        boss_filter = f" AND i.boss {'=' if boss == 'Goat Gorilla' else '!='} 'Goat Gorilla'"
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            f"""
            SELECT ip.player_id, ip.damage FROM invasion_players ip
            JOIN invasions i ON i.guild_id = ip.guild_id AND i.invasion_id = ip.invasion_id
            WHERE ip.guild_id = ? AND ip.invasion_id != ? AND ip.damage IS NOT NULL
              AND ip.player_id IN ({','.join('?' * len(player_ids))}){boss_filter}
            ORDER BY i.date_utc DESC
            """,
            (str(guild_id), exclude_invasion_id, *player_ids),
        ) as cur:
            async for pid, damage in cur:
                rows = history.setdefault(pid, [])
                if len(rows) < per_player:
                    rows.append(damage)
    return history


async def log_command_use(guild_id: Optional[int], command: str, user_id: int) -> None:
    """Record one completed slash command; a failure here is logged and never raised."""
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute(
                "INSERT INTO command_usage (guild_id, command, user_id, used_at) VALUES (?, ?, ?, ?)",
                (str(guild_id) if guild_id else None, command, str(user_id), int(time.time())),
            )
            await db.commit()
    except Exception:
        logger.exception("Couldn't log command use")


async def log_reader_event(guild_id: Optional[int], command: str, reader: str, outcome: str, error: str = "") -> None:
    """Record one OCR reader attempt (outcome 'ok', 'suspicious' or 'error'); a failure here is logged and never raised."""
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute(
                "INSERT INTO reader_log (guild_id, command, reader, outcome, error, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (str(guild_id) if guild_id else None, command, reader, outcome, error[:200] or None, int(time.time())),
            )
            await db.commit()
    except Exception:
        logger.exception("Couldn't log reader event")


async def get_usage_summary(days: int) -> dict:
    """
    Usage of the last `days` days: {commands: [(name, count)] busiest first, readers: {reader: {outcome: count}},
    errors: the 5 newest reader errors as {created_at, reader, command, error}}.
    """
    since = int(time.time()) - days * 86400
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT command, COUNT(*) AS n FROM command_usage WHERE used_at >= ? GROUP BY command ORDER BY n DESC, command", (since,)
        ) as cur:
            commands = [(r["command"], r["n"]) for r in await cur.fetchall()]
        readers: dict[str, dict[str, int]] = {}
        async with db.execute(
            "SELECT reader, outcome, COUNT(*) AS n FROM reader_log WHERE created_at >= ? GROUP BY reader, outcome", (since,)
        ) as cur:
            for r in await cur.fetchall():
                readers.setdefault(r["reader"], {})[r["outcome"]] = r["n"]
        async with db.execute(
            "SELECT created_at, reader, command, error FROM reader_log WHERE outcome = 'error' AND created_at >= ? "
            "ORDER BY id DESC LIMIT 5", (since,)
        ) as cur:
            errors = [dict(r) for r in await cur.fetchall()]
    return {"commands": commands, "readers": readers, "errors": errors}


async def prune_usage_logs(days: int = 180) -> None:
    """Delete command_usage and reader_log rows older than `days` days."""
    cutoff = int(time.time()) - days * 86400
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM command_usage WHERE used_at < ?", (cutoff,))
        await db.execute("DELETE FROM reader_log WHERE created_at < ?", (cutoff,))
        await db.commit()


async def log_upload(guild_id: int, kind: str, user_id: int, user_name: str, summary: str) -> None:
    """Add a row to upload_log for an upload that has nothing to undo (/uploadplayerstats)."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO upload_log (guild_id, kind, user_id, user_name, created_at, summary) VALUES (?, ?, ?, ?, ?, ?)",
            (str(guild_id), kind, str(user_id), user_name, int(time.time()), summary),
        )
        await db.commit()


async def get_upload_log(guild_id: int, limit: int = 15) -> list[dict]:
    """The guild's latest uploads, newest first, as {id, kind, user_id, user_name, created_at, summary, ref, undone_at}."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT id, kind, user_id, user_name, created_at, summary, ref, undone_at FROM upload_log "
            "WHERE guild_id = ? ORDER BY id DESC LIMIT ?",
            (str(guild_id), limit),
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def get_last_undoable_upload(guild_id: int) -> Optional[dict]:
    """The newest invasion upload that has not been undone, as an upload_log row without its snapshot, or None."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT id, user_name, created_at, summary, ref FROM upload_log "
            "WHERE guild_id = ? AND kind = 'invasion' AND undone_at IS NULL ORDER BY id DESC LIMIT 1",
            (str(guild_id),),
        ) as cur:
            row = await cur.fetchone()
    return dict(row) if row else None


async def undo_last_invasion_upload(guild_id: int, log_id: int) -> Optional[str]:
    """
    Undo the invasion upload log_id, which must still be the guild's newest un-undone invasion upload (so a snapshot
    never has a later one on top of it). An invasion the upload created is deleted; one that existed gets its meta and the
    replaced damage rows back and the players the upload added removed, then ranks, totals and the MVP are recomputed.
    Returns the invasion id, or None if that upload is no longer the latest one to undo.
    """
    gid = str(guild_id)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("PRAGMA foreign_keys = ON;")
        async with db.execute(
            "SELECT id, ref, snapshot FROM upload_log WHERE guild_id = ? AND kind = 'invasion' AND undone_at IS NULL "
            "ORDER BY id DESC LIMIT 1",
            (gid,),
        ) as cur:
            row = await cur.fetchone()
        if row is None or row[0] != log_id:
            return None
        _, inv_id, raw = row
        snap = json.loads(raw)
        before, old_players = snap["invasion"], snap["players"]
        if before is None:
            await db.execute("DELETE FROM invasion_players WHERE guild_id = ? AND invasion_id = ?", (gid, inv_id))
            await db.execute("DELETE FROM invasions WHERE guild_id = ? AND invasion_id = ?", (gid, inv_id))
        else:
            ids = snap["player_ids"]
            if ids:
                await db.execute(
                    f"DELETE FROM invasion_players WHERE guild_id = ? AND invasion_id = ? AND player_id IN ({','.join('?' * len(ids))})",
                    (gid, inv_id, *ids),
                )
            await db.executemany(
                "INSERT INTO invasion_players (guild_id, invasion_id, player_id, player_name_snapshot, damage, rank) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                [(gid, inv_id, r["player_id"], r["player_name_snapshot"], r["damage"], r["rank"]) for r in old_players],
            )
            await db.execute(
                "UPDATE invasions SET date_utc = ?, boss = ?, difficulty = ?, level = ?, iso_year = ?, iso_week = ? "
                "WHERE guild_id = ? AND invasion_id = ?",
                (before["date_utc"], before["boss"], before["difficulty"], before["level"], before["iso_year"], before["iso_week"], gid, inv_id),
            )
            await _recompute_invasion(db, gid, inv_id)
        await db.execute("UPDATE upload_log SET undone_at = ? WHERE id = ?", (int(time.time()), log_id))
        await db.commit()
    return inv_id


async def get_player_latest_stats(guild_id: int, player_id: int) -> Optional[dict]:
    """The player's record in the guild's latest week as {week_id, power, resources, pvp_points}, or None if there is none."""
    week = await get_latest_week(guild_id)
    if week is None:
        return None
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT week_id, power, resources, pvp_points FROM weekly_players WHERE guild_id = ? AND week_id = ? AND player_id = ?",
            (str(guild_id), week["week_id"], player_id),
        ) as cur:
            row = await cur.fetchone()
    return dict(row) if row else None


async def apply_stat_correction(guild_id: int, player_id: int, name: str, pvp_points: Optional[int], resources: Optional[int]) -> Optional[str]:
    """
    Store PVP points / resources read off a profile screenshot (None leaves that value alone): the guild's latest week row
    gets them now, and they are kept as a floor so later sweeps don't put a lower number from the source back. The week's
    totals are recomputed. Returns the week id that was updated, or None if the guild has no week yet.
    """
    gid = str(guild_id)
    week = await get_latest_week(guild_id)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            INSERT INTO player_stat_floors (guild_id, player_id, pvp_points, resources, updated_at) VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(guild_id, player_id) DO UPDATE SET
                pvp_points = COALESCE(excluded.pvp_points, player_stat_floors.pvp_points),
                resources = COALESCE(excluded.resources, player_stat_floors.resources),
                updated_at = excluded.updated_at
            """,
            (gid, player_id, pvp_points, resources, int(time.time())),
        )
        if week is not None:
            cur = await db.execute(
                "UPDATE weekly_players SET pvp_points = COALESCE(?, pvp_points), resources = COALESCE(?, resources) "
                "WHERE guild_id = ? AND week_id = ? AND player_id = ?",
                (pvp_points, resources, gid, week["week_id"], player_id),
            )
            if cur.rowcount == 0:  # the sweep hasn't recorded this player this week
                await db.execute(
                    "INSERT INTO weekly_players (guild_id, week_id, player_id, player_name_snapshot, resources, pvp_points, record_status) "
                    "VALUES (?, ?, ?, ?, ?, ?, 'swept')",
                    (gid, week["week_id"], player_id, name, resources, pvp_points),
                )
            await db.execute(
                """
                UPDATE weeks SET
                    member_records = (SELECT COUNT(*) FROM weekly_players WHERE guild_id = weeks.guild_id AND week_id = weeks.week_id),
                    total_power = (SELECT COALESCE(SUM(power), 0) FROM weekly_players WHERE guild_id = weeks.guild_id AND week_id = weeks.week_id),
                    total_resources = (SELECT COALESCE(SUM(resources), 0) FROM weekly_players WHERE guild_id = weeks.guild_id AND week_id = weeks.week_id)
                WHERE guild_id = ? AND week_id = ?
                """,
                (gid, week["week_id"]),
            )
        await db.commit()
    return week["week_id"] if week else None


async def get_player(guild_id: int, player_id: int) -> Optional[dict]:
    """Single player's profile fields (not their stats)."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT p.player_id, p.player_name, p.active, p.alliance_role, p.join_date, p.leave_date,
                   p.discord, p.discord_name, p.weekly_activity, p.activity_reason, p.reliable, p.inactive_since,
                   p.alliance, sa.tag AS alliance_tag, p.source, p.avatar
            FROM players p
            LEFT JOIN swept_alliances sa ON sa.guild_id = p.guild_id AND sa.name = p.alliance
            WHERE p.guild_id = ? AND p.player_id = ?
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
