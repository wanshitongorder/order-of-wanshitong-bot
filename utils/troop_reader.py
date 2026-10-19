"""
Reads Troop Management screenshots for the gatherer timers (/gathertimer): every deployed troop's coordinates, node and
countdown. OCR.space word boxes are matched against the layout of a troop row; a screenshot that still has a troop
without a countdown is re-read with Groq, Hugging Face, then Gemini, when they are configured. merge_screens() joins
several overlapping screenshots into one list, using the troops two screenshots share to work out how much later one
was taken.
"""
from __future__ import annotations

import logging
import os
import re
import statistics

import aiohttp

import database
from events.gather import MAX_DURATION_SEC
from utils import ocrspace_ocr
from utils.profile_reader import LLM_READERS, _rows, _yc

logger = logging.getLogger("wan-shi-tong-bot.troop_reader")

COMMAND = "gathertimer"  # how reader_log names this reader
TIME_RE = re.compile(r"^(\d{1,2}):(\d{2}):(\d{2})$")
COORD_RE = re.compile(r"x\s*[:;.]?\s*(\d{1,4})\s*y\s*[:;.]?\s*(\d{1,4})", re.I)
LEVEL_RE = re.compile(r"l[vy]\.?\s*(\d{1,2})", re.I)
CLOCK_REACH = 2.5  # a row's countdown sits within this many text heights of its coordinates line
NODE_REACH = 3.5  # the node line sits up to this many text heights above the coordinates line
SPREAD_NOTE_SEC = 5  # shared troops whose offsets differ by more than this are reported

# (keyword in the node name, resource); "gold" is tested before "min" because a Gold Mine contains "min"
NODE_KEYWORDS = (("farm", "food"), ("log", "wood"), ("gold", "gold"), ("min", "stone"))

PROMPT = (
    "This is a screenshot of the Troop Management list in the game. Return one JSON object per troop row with: node (the "
    "gathering node name without its level, e.g. 'Farmland', 'Logging Area', 'Mining Site' or 'Gold Mine'; leave it out "
    "when the row is cut off), level (integer after 'Lv.'), x and y (integers, the coordinates 'X : 498 Y : 473') and "
    "time_left (the HH:MM:SS countdown on the green bar). Skip rows that are cut off so far that the coordinates or the "
    "countdown can't be read."
)
SCHEMA = {
    "type": "ARRAY",
    "items": {
        "type": "OBJECT",
        "properties": {
            "node": {"type": "STRING"},
            "level": {"type": "INTEGER"},
            "x": {"type": "INTEGER"},
            "y": {"type": "INTEGER"},
            "time_left": {"type": "STRING"},
        },
        "required": ["x", "y", "time_left"],
    },
}


class TroopReadError(Exception):
    """The screenshot couldn't be read at all; the message is safe to show to the player."""


def resource_of(node: str | None) -> str | None:
    """The gather resource a node name stands for, or None when it isn't a known node."""
    text = (node or "").lower()
    return next((resource for keyword, resource in NODE_KEYWORDS if keyword in text), None)


def parse_seconds(text: str | None) -> int | None:
    """HH:MM:SS as seconds, or None when it isn't a countdown."""
    match = TIME_RE.match((text or "").strip())
    if not match:
        return None
    hours, mins, secs = (int(g) for g in match.groups())
    return hours * 3600 + mins * 60 + secs if mins < 60 and secs < 60 else None


def parse_troops(words: list[dict]) -> list[dict]:
    """[{x, y, node, level, resource, seconds}] from word boxes, top to bottom. Each row is anchored on its
    coordinates line; the countdown is the time nearest to it and the node name is the 'Lv.N <name>' line just above.
    A cut-off row keeps what is visible (node and level are None, or seconds is None when the countdown is missing).
    """
    lines = _rows(words)
    clocks = [w for w in words if parse_seconds(w["text"]) is not None]
    troops = []
    for line in lines:
        match = COORD_RE.search(" ".join(w["text"] for w in line))
        if not match:
            continue
        y = statistics.fmean(_yc(w) for w in line)
        height = statistics.median(w["height"] for w in line)
        near = [w for w in clocks if abs(_yc(w) - y) <= CLOCK_REACH * height]
        clock = min(near, key=lambda w: abs(_yc(w) - y)) if near else None
        node = level = None
        for above in lines:
            above_y = statistics.fmean(_yc(w) for w in above)
            text = " ".join(w["text"] for w in above)
            if 0 < y - above_y <= NODE_REACH * height and LEVEL_RE.search(text) and resource_of(text):
                node, level = text, int(LEVEL_RE.search(text).group(1))
        troops.append({
            "x": int(match.group(1)), "y": int(match.group(2)), "node": node, "level": level,
            "resource": resource_of(node), "seconds": parse_seconds(clock["text"]) if clock else None,
        })
    return troops


def _complete(troops: list[dict]) -> bool:
    return bool(troops) and all(t["seconds"] is not None for t in troops)


async def _read_ocrspace(image: bytes) -> list[dict]:
    api_key = os.getenv("OCRSPACE_API_KEY")
    body, mime, _ = ocrspace_ocr.prepare_image(image)
    best: list[dict] = []
    last: ocrspace_ocr.OcrSpaceError | None = None
    async with aiohttp.ClientSession(timeout=ocrspace_ocr.REQUEST_TIMEOUT) as session:
        for engine in ocrspace_ocr.ENGINES:
            try:
                words = await ocrspace_ocr.read_words(session, api_key, body, mime, engine)
            except ocrspace_ocr.OcrSpaceError as exc:
                last = exc
                continue
            troops = parse_troops(words)
            if len([t for t in troops if t["seconds"] is not None]) > len([t for t in best if t["seconds"] is not None]):
                best = troops
            if _complete(troops):
                break
    if not best and last is not None:
        raise last
    return best


def _from_llm(rows: list[dict]) -> list[dict]:
    troops = []
    for row in rows:
        try:
            x, y = int(row["x"]), int(row["y"])
        except (KeyError, TypeError, ValueError):
            continue
        node = row.get("node") if isinstance(row.get("node"), str) else None
        level = row.get("level") if isinstance(row.get("level"), int) else None
        troops.append({"x": x, "y": y, "node": node, "level": level, "resource": resource_of(node),
                       "seconds": parse_seconds(row.get("time_left") if isinstance(row.get("time_left"), str) else None)})
    return troops


async def read_troops(image: bytes, mime: str, guild_id: int | None = None) -> tuple[list[dict], list[str]]:
    """One screenshot: OCR.space first, then Groq, Hugging Face and Gemini while a troop has no readable countdown.

    Returns (troops, notes); troops without a countdown are dropped. Every reader attempt is recorded in reader_log.
    """
    notes: list[str] = []
    troops: list[dict] = []
    failure = "No reader is configured. Set OCRSPACE_API_KEY (or GROQ_API_KEY / HUGGING_FACE_API_KEY / GEMINI_API_KEY) on the bot."
    if os.getenv("OCRSPACE_API_KEY"):
        try:
            troops = await _read_ocrspace(image)
            await database.log_reader_event(guild_id, COMMAND, "OCR.space", "ok" if _complete(troops) else "suspicious")
        except ocrspace_ocr.OcrSpaceError as exc:
            failure = str(exc)
            await database.log_reader_event(guild_id, COMMAND, "OCR.space", "error", str(exc))
    for label, module, error, key in LLM_READERS:
        if _complete(troops) or not os.getenv(key):
            continue
        try:
            rows = await module.read_image(image, mime, PROMPT, SCHEMA)
        except error as exc:
            failure = f"{failure} {exc}" if not troops else failure
            await database.log_reader_event(guild_id, COMMAND, label, "error", str(exc))
        else:
            found = _from_llm(rows)
            await database.log_reader_event(guild_id, COMMAND, label, "ok" if _complete(found) else "suspicious")
            if sum(t["seconds"] is not None for t in found) > sum(t["seconds"] is not None for t in troops):
                troops = found
                notes.append(f"A screenshot was re-read with {label}.")
    readable = [t for t in troops if t["seconds"] is not None]
    if not readable:
        raise TroopReadError(failure if not troops else "A screenshot has troops but no readable countdown.")
    return readable, notes


def merge_screens(screens: list[list[dict]], base_ms: int) -> tuple[list[dict], list[str]]:
    """Join the troops of several screenshots (in upload order) into one list, de-duplicated by coordinates.

    Every countdown is moved to the moment of the first screenshot: a troop two screenshots share shows a lower
    countdown in the later one by exactly the time between them, so that difference is added to all of its times.
    Each result also carries ends_at_ms = base_ms + its aligned seconds and is dropped when that is not a plausible
    timer. Returns (troops, notes).
    """
    notes: list[str] = []
    aligned: dict[tuple[int, int], dict] = {}  # (x, y) -> troop with seconds at the first screenshot's moment
    pending = list(enumerate(screens, start=1))
    first = True
    while pending:
        for position, (number, troops) in enumerate(pending):
            shared = [t for t in troops if (t["x"], t["y"]) in aligned]
            if first or shared:
                break
        else:
            number, troops = pending[0]  # nothing overlaps: take the next one as it is
            position, shared = 0, []
            notes.append(
                f"Screenshot {number} has no troop in common with the other screenshots, so I couldn't tell how much "
                "later it was taken. Its timers may be too long by that gap (usually under a minute). "
                "Next time scroll less, so the same troop shows in both screenshots.")
        pending.pop(position)
        offsets = [aligned[(t["x"], t["y"])]["seconds"] - t["seconds"] for t in shared]
        offset = round(statistics.fmean(offsets)) if offsets else 0
        if offsets and max(offsets) - min(offsets) > SPREAD_NOTE_SEC:
            notes.append(f"Screenshot {number}: the shared troops disagree by {max(offsets) - min(offsets)} s, so the "
                         "times may be off by a few seconds.")
        for t in troops:
            key = (t["x"], t["y"])
            if key not in aligned:
                aligned[key] = {**t, "seconds": t["seconds"] + offset}
            else:
                known = aligned[key]  # a row cut off in one screenshot is completed from the other
                for field in ("node", "level", "resource"):
                    known[field] = known[field] or t[field]
        first = False
    merged = []
    for t in aligned.values():
        if 0 < t["seconds"] <= MAX_DURATION_SEC:
            merged.append({**t, "ends_at_ms": base_ms + t["seconds"] * 1000})
    return merged, notes
