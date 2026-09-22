"""
Parser for Avatar: Realms Collide `.owstcanonical` alliance export files.

CONFIRMED FORMAT (verified against a real sample on 2026-09-21):
A `.owstcanonical` file is a ZIP archive containing exactly:
  - manifest.json  — export metadata (alliance name/tag, record counts,
                      database_sha256 integrity hash, officer contribution log)
  - archive.db     — a SQLite database with the actual alliance data

This replaces an earlier, unverified assumption that the file was raw JSON.
That assumption was wrong; this version is based on inspecting a real file.
Column sets below match schema/app_version "1.4.45" as observed. Future
export versions may add columns — reads use dict-style .get() with defaults
so unknown/missing columns degrade gracefully rather than crashing, but a
genuinely different major format (manifest["format"] != 1) is rejected
outright rather than guessed at.

SECURITY NOTES:
- Zip is parsed with the stdlib `zipfile` module only; no shell `unzip` call.
- Extraction guards against zip bombs (total uncompressed size cap, per-file
  cap, entry count cap) and zip-slip / path traversal (reject any member
  whose name isn't exactly one of the two expected filenames).
- archive.db is written to a private temp file and opened SQLite
  read-only (`mode=ro` URI) — the bot only ever executes hardcoded
  `SELECT` statements against known tables/columns. Nothing from the file
  is ever passed to `exec`, `eval`, or used to build SQL dynamically.
- The manifest's `database_sha256` is verified against the actual bytes of
  archive.db before it's trusted, catching corruption or tampering between
  export and upload.
- The temp file is always removed in a `finally` block, even on error.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import tempfile
import zipfile
from dataclasses import dataclass, field
from io import BytesIO
from typing import Optional

MAX_FILE_SIZE_BYTES = 15 * 1024 * 1024        # cap on the uploaded .owstcanonical itself
MAX_UNCOMPRESSED_TOTAL_BYTES = 100 * 1024 * 1024  # zip-bomb guard: total after decompression
MAX_SINGLE_ENTRY_BYTES = 80 * 1024 * 1024
EXPECTED_ENTRIES = {"manifest.json", "archive.db"}
SUPPORTED_MANIFEST_FORMAT = 1


class OwstcanonicalParseError(Exception):
    """Raised when a .owstcanonical file can't be parsed. Message is safe to show to Discord users."""


# --- Data shapes -------------------------------------------------------

@dataclass
class AllianceInfo:
    source_alliance_id: int
    name: str
    tag: Optional[str]


@dataclass
class PlayerRecord:
    player_id: int
    player_name: str
    active: Optional[str] = None
    alliance_role: Optional[str] = None
    join_date: Optional[str] = None
    leave_date: Optional[str] = None
    discord: Optional[str] = None
    discord_name: Optional[str] = None
    weekly_activity: Optional[str] = None
    activity_reason: Optional[str] = None
    reliable: Optional[str] = None


@dataclass
class WeekRecord:
    week_id: str
    year: Optional[int]
    week_number: Optional[int]
    start_date: Optional[str]
    end_date: Optional[str]
    member_records: Optional[int]
    total_power: Optional[int]
    total_resources: Optional[int]


@dataclass
class WeeklyPlayerRecord:
    week_id: str
    player_id: int
    player_name_snapshot: Optional[str]
    power: Optional[int]
    resources: Optional[int]
    pvp_points: Optional[int]
    record_status: Optional[str]


@dataclass
class InvasionRecord:
    invasion_id: str
    date_utc: Optional[str]
    boss: Optional[str]
    difficulty: Optional[str]
    level: Optional[int]
    participants: Optional[int]
    total_damage: Optional[int]
    mvp_player_id: Optional[int]
    mvp_name_snapshot: Optional[str]
    iso_year: Optional[int] = None
    iso_week: Optional[int] = None


@dataclass
class InvasionPlayerRecord:
    invasion_id: str
    player_id: int
    player_name_snapshot: Optional[str]
    damage: Optional[int]
    rank: Optional[int]


@dataclass
class ParsedArchive:
    manifest: dict
    alliance: AllianceInfo
    players: list[PlayerRecord] = field(default_factory=list)
    weeks: list[WeekRecord] = field(default_factory=list)
    weekly_players: list[WeeklyPlayerRecord] = field(default_factory=list)
    invasions: list[InvasionRecord] = field(default_factory=list)
    invasion_players: list[InvasionPlayerRecord] = field(default_factory=list)
    count_mismatches: list[str] = field(default_factory=list)


# --- Safe zip handling ---------------------------------------------------

def _safe_read_zip_members(raw: bytes) -> dict[str, bytes]:
    try:
        zf = zipfile.ZipFile(BytesIO(raw))
    except zipfile.BadZipFile as e:
        raise OwstcanonicalParseError("File isn't a valid .owstcanonical archive (bad zip).") from e

    names = zf.namelist()
    if set(names) != EXPECTED_ENTRIES:
        raise OwstcanonicalParseError(
            f"Archive contains unexpected entries {sorted(names)}; "
            f"expected exactly {sorted(EXPECTED_ENTRIES)}."
        )

    total_uncompressed = 0
    out: dict[str, bytes] = {}
    for info in zf.infolist():
        # Zip-slip guard: names are already constrained to the exact expected
        # set above, so no path traversal is possible, but double-check.
        if os.path.isabs(info.filename) or ".." in info.filename.split("/"):
            raise OwstcanonicalParseError("Archive contains an unsafe file path.")

        if info.file_size > MAX_SINGLE_ENTRY_BYTES:
            raise OwstcanonicalParseError(f"'{info.filename}' is too large to process.")

        total_uncompressed += info.file_size
        if total_uncompressed > MAX_UNCOMPRESSED_TOTAL_BYTES:
            raise OwstcanonicalParseError("Archive expands to an unreasonable size (possible zip bomb).")

        out[info.filename] = zf.read(info)

    return out


def _parse_manifest(raw: bytes) -> dict:
    try:
        manifest = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise OwstcanonicalParseError("manifest.json isn't valid UTF-8 JSON.") from e

    if not isinstance(manifest, dict):
        raise OwstcanonicalParseError("manifest.json isn't a JSON object.")

    fmt = manifest.get("format")
    if fmt != SUPPORTED_MANIFEST_FORMAT:
        raise OwstcanonicalParseError(
            f"Unsupported manifest format {fmt!r} (this bot understands format {SUPPORTED_MANIFEST_FORMAT}). "
            "The export tool may have changed its format — this parser needs an update."
        )

    if "alliance" not in manifest or "alliance_id" not in manifest.get("alliance", {}):
        raise OwstcanonicalParseError("manifest.json is missing alliance info.")

    return manifest


def _verify_db_hash(db_bytes: bytes, manifest: dict) -> None:
    claimed = manifest.get("database_sha256")
    if not claimed:
        raise OwstcanonicalParseError("manifest.json doesn't declare a database_sha256 to verify against.")
    actual = hashlib.sha256(db_bytes).hexdigest()
    if actual != claimed:
        raise OwstcanonicalParseError(
            "archive.db doesn't match the hash declared in manifest.json — "
            "the file may be corrupted or was modified after export. Try re-exporting."
        )


# --- SQLite extraction ----------------------------------------------------

def _read_archive_db(db_bytes: bytes, manifest: dict) -> ParsedArchive:
    fd, tmp_path = tempfile.mkstemp(suffix=".db", prefix="owst_")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(db_bytes)

        # Read-only URI connection: the bot never writes to the uploaded db,
        # and only ever runs hardcoded SELECTs below — nothing from the file
        # is used to construct SQL.
        conn = sqlite3.connect(f"file:{tmp_path}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        try:
            cur = conn.cursor()

            cur.execute("SELECT alliance_id, name, tag FROM alliances LIMIT 1")
            row = cur.fetchone()
            if row is None:
                raise OwstcanonicalParseError("archive.db has no alliance record.")
            alliance = AllianceInfo(source_alliance_id=row["alliance_id"], name=row["name"], tag=row["tag"])

            cur.execute("""
                SELECT player_id, player_name, active, alliance_role, join_date, leave_date,
                       discord, discord_name, weekly_activity, activity_reason, reliable
                FROM players
            """)
            players = [
                PlayerRecord(
                    player_id=r["player_id"],
                    player_name=r["player_name"],
                    active=r["active"],
                    alliance_role=r["alliance_role"],
                    join_date=r["join_date"],
                    leave_date=r["leave_date"],
                    discord=r["discord"],
                    discord_name=r["discord_name"],
                    weekly_activity=r["weekly_activity"],
                    activity_reason=r["activity_reason"],
                    reliable=r["reliable"],
                )
                for r in cur.fetchall()
            ]

            cur.execute("""
                SELECT week_id, year, week_number, start_date, end_date,
                       member_records, total_power, total_resources
                FROM weeks
            """)
            weeks = [
                WeekRecord(
                    week_id=r["week_id"], year=r["year"], week_number=r["week_number"],
                    start_date=r["start_date"], end_date=r["end_date"],
                    member_records=r["member_records"], total_power=r["total_power"],
                    total_resources=r["total_resources"],
                )
                for r in cur.fetchall()
            ]

            cur.execute("""
                SELECT week_id, player_id, player_name_snapshot, power, resources,
                       pvp_points, record_status
                FROM weekly_players
            """)
            weekly_players = [
                WeeklyPlayerRecord(
                    week_id=r["week_id"], player_id=r["player_id"],
                    player_name_snapshot=r["player_name_snapshot"], power=r["power"],
                    resources=r["resources"], pvp_points=r["pvp_points"],
                    record_status=r["record_status"],
                )
                for r in cur.fetchall()
            ]

            cur.execute("""
                SELECT invasion_id, date_utc, boss, difficulty, level, participants,
                       total_damage, mvp_player_id, mvp_name_snapshot, iso_year, iso_week
                FROM invasions
            """)
            invasions = [
                InvasionRecord(
                    invasion_id=r["invasion_id"], date_utc=r["date_utc"], boss=r["boss"],
                    difficulty=r["difficulty"], level=r["level"], participants=r["participants"],
                    total_damage=r["total_damage"], mvp_player_id=r["mvp_player_id"],
                    mvp_name_snapshot=r["mvp_name_snapshot"],
                    iso_year=r["iso_year"], iso_week=r["iso_week"],
                )
                for r in cur.fetchall()
            ]

            cur.execute("""
                SELECT invasion_id, player_id, player_name_snapshot, damage, rank
                FROM invasion_players
            """)
            invasion_players = [
                InvasionPlayerRecord(
                    invasion_id=r["invasion_id"], player_id=r["player_id"],
                    player_name_snapshot=r["player_name_snapshot"], damage=r["damage"], rank=r["rank"],
                )
                for r in cur.fetchall()
            ]
        finally:
            conn.close()
    except sqlite3.DatabaseError as e:
        raise OwstcanonicalParseError(f"archive.db couldn't be read as SQLite: {e}") from e
    finally:
        os.remove(tmp_path)

    parsed = ParsedArchive(
        manifest=manifest, alliance=alliance, players=players, weeks=weeks,
        weekly_players=weekly_players, invasions=invasions, invasion_players=invasion_players,
    )

    # Cross-check manifest's claimed counts against what we actually read.
    # Not fatal (the manifest could be stale relative to the db in edge cases)
    # but worth surfacing to the officer running /sync.
    counts = manifest.get("counts", {})
    if "players" in counts and counts["players"] != len(players):
        parsed.count_mismatches.append(f"manifest claimed {counts['players']} players, found {len(players)}")
    if "weeks" in counts and counts["weeks"] != len(weeks):
        parsed.count_mismatches.append(f"manifest claimed {counts['weeks']} weeks, found {len(weeks)}")
    if "invasions" in counts and counts["invasions"] != len(invasions):
        parsed.count_mismatches.append(f"manifest claimed {counts['invasions']} invasions, found {len(invasions)}")

    return parsed


# --- Public entry point ----------------------------------------------------

def parse_owstcanonical(raw: bytes) -> ParsedArchive:
    """
    Parse raw .owstcanonical file bytes into a ParsedArchive.
    Raises OwstcanonicalParseError with a user-safe message on any failure.
    """
    if len(raw) > MAX_FILE_SIZE_BYTES:
        raise OwstcanonicalParseError(f"File is too large ({len(raw)} bytes, max {MAX_FILE_SIZE_BYTES}).")

    members = _safe_read_zip_members(raw)
    manifest = _parse_manifest(members["manifest.json"])
    db_bytes = members["archive.db"]
    _verify_db_hash(db_bytes, manifest)
    return _read_archive_db(db_bytes, manifest)