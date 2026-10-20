"""
Reads a player profile screenshot (name, power, PVP points, total gathered resources) for /uploadplayerstats. OCR.space
word boxes are matched against the labels on the screen; a screenshot that is still missing a value is re-read with
Groq, Hugging Face, then Gemini, when they are configured.
"""
from __future__ import annotations

import logging
import os
import re
import statistics

import aiohttp

import database
from utils import gemini_ocr, groq_ocr, huggingface_ocr, ocrspace_ocr

logger = logging.getLogger("wan-shi-tong-bot.profile_reader")

LLM_READERS = (  # (name, module, its error, the key that enables it), tried in this order after OCR.space
    ("Groq", groq_ocr, groq_ocr.GroqError, "GROQ_API_KEY"),
    ("Hugging Face", huggingface_ocr, huggingface_ocr.HuggingFaceError, "HUGGING_FACE_API_KEY"),
    ("Gemini", gemini_ocr, gemini_ocr.GeminiError, "GEMINI_API_KEY"),
)
COMMAND = "uploadplayerstats"  # how reader_log names this reader
REQUIRED = ("name", "pvp_points", "resources")  # power is read for the admin to check, never stored
LABELS = {"power", "pvp", "points", "total", "gathered", "resources"}

PROMPT = (
    "This is a screenshot of a player's profile in the game. Return one JSON object per screenshot with: name (the player "
    "name next to the avatar, exactly as written, keeping the difference between 0 and O and between l and I), power "
    "(integer, the number under the 'Power' label), pvp_points (integer, the 'PVP Points' value) and resources (integer, "
    "the 'Total Gathered Resources' value). Integers are written without thousands separators. Leave a field out when it "
    "isn't visible."
)
SCHEMA = {
    "type": "ARRAY",
    "items": {
        "type": "OBJECT",
        "properties": {
            "name": {"type": "STRING"},
            "power": {"type": "INTEGER"},
            "pvp_points": {"type": "INTEGER"},
            "resources": {"type": "INTEGER"},
        },
        "required": ["name"],
    },
}


class ProfileReadError(Exception):
    """The screenshot couldn't be read at all; the message is safe to show to the admin."""


def _yc(w: dict) -> float:
    return w["top"] + w["height"] / 2


def _xc(w: dict) -> float:
    return w["left"] + w["width"] / 2


def _number(text: str) -> int | None:
    if not ocrspace_ocr.SCORE_RE.match(text):
        return None
    return int(re.sub(r"[,.]", "", text))


def _rows(words: list[dict]) -> list[list[dict]]:
    """Words grouped into text lines by their vertical centre, each line left to right."""
    if not words:
        return []
    tol = 0.5 * statistics.median(w["height"] for w in words)
    rows: list[list[dict]] = []
    for w in sorted(words, key=_yc):
        if rows and abs(_yc(w) - statistics.fmean(_yc(x) for x in rows[-1])) <= tol:
            rows[-1].append(w)
        else:
            rows.append([w])
    return [sorted(r, key=lambda w: w["left"]) for r in rows]


def parse_profile(words: list[dict], width: int) -> dict:
    """{name, power, pvp_points, resources} from word boxes; a value that couldn't be found is None."""
    out: dict = {"name": None, "power": None, "pvp_points": None, "resources": None}
    lines = _rows(words)

    for line in lines:  # the list rows: the label on the left, the value at the right edge
        text = " ".join(w["text"] for w in line).lower()  # OCR.space returns "PVP Points" as one box or as two words
        numbers = [(w["left"], _number(w["text"])) for w in line if w["left"] > 0.5 * width and _number(w["text"]) is not None]
        if not numbers:
            continue
        value = max(numbers)[1]
        if "resources" in text and out["resources"] is None:
            out["resources"] = value
        elif "pvp" in text and "points" in text and out["pvp_points"] is None:
            out["pvp_points"] = value

    power = next((w for w in words if w["text"].lower() == "power"), None)
    if power:
        below = [
            w for w in words
            if _number(w["text"]) is not None and 0 < _yc(w) - _yc(power) < 4 * power["height"] and abs(_xc(w) - _xc(power)) < 0.15 * width
        ]
        value = min(below, key=_yc) if below else None
        if value:
            out["power"] = _number(value["text"])
            # The name sits left of the Power column, level with the label and its value.
            top, bottom = _yc(power) - power["height"], _yc(value) + value["height"]
            name_words = [
                w for w in words
                if top <= _yc(w) <= bottom and _xc(w) < power["left"] - 0.02 * width and not set(w["text"].lower().split()) <= LABELS
                and (len(w["text"]) > 1 or w["text"].isalnum())  # the copy icon next to the name reads as a stray symbol
            ]
            name = " ".join(w["text"] for w in sorted(name_words, key=lambda w: w["left"]))
            out["name"] = name or None
    return out


def _complete(profile: dict) -> bool:
    return all(profile.get(k) is not None for k in REQUIRED)


async def _read_ocrspace(image: bytes) -> dict:
    api_key = os.getenv("OCRSPACE_API_KEY")
    body, mime, width = ocrspace_ocr.prepare_image(image)
    best: dict = {}
    last: ocrspace_ocr.OcrSpaceError | None = None
    async with aiohttp.ClientSession(timeout=ocrspace_ocr.REQUEST_TIMEOUT) as session:
        for engine in ocrspace_ocr.ENGINES:
            try:
                words = await ocrspace_ocr.read_words(session, api_key, body, mime, engine)
            except ocrspace_ocr.OcrSpaceError as exc:
                last = exc
                continue
            profile = parse_profile(words, width)
            if sum(v is not None for v in profile.values()) > sum(v is not None for v in best.values()):
                best = profile
            if _complete(profile):
                break
    if not best and last is not None:
        raise last
    return best


async def read_profile(image: bytes, mime: str, guild_id: int | None = None) -> tuple[dict, list[str]]:
    """One screenshot: OCR.space first, then Groq, Hugging Face and Gemini for anything it couldn't read.

    Returns (profile, notes). Every reader attempt is recorded in reader_log.
    """
    notes: list[str] = []
    profile: dict = {}
    failure = "No reader is configured. Set OCRSPACE_API_KEY (or GROQ_API_KEY / HUGGING_FACE_API_KEY / GEMINI_API_KEY) on the bot."
    if os.getenv("OCRSPACE_API_KEY"):
        try:
            profile = await _read_ocrspace(image)
            await database.log_reader_event(guild_id, COMMAND, "OCR.space", "ok" if _complete(profile) else "suspicious")
        except ocrspace_ocr.OcrSpaceError as exc:
            failure = str(exc)
            await database.log_reader_event(guild_id, COMMAND, "OCR.space", "error", str(exc))
    for label, module, error, key in LLM_READERS:
        if _complete(profile) or not os.getenv(key):
            continue
        try:
            rows = await module.read_image(image, mime, PROMPT, SCHEMA)
        except error as exc:
            failure = f"{failure} {exc}" if not profile else failure
            await database.log_reader_event(guild_id, COMMAND, label, "error", str(exc))
        else:
            await database.log_reader_event(guild_id, COMMAND, label, "ok" if rows else "suspicious")
            if rows:
                filled = {k: profile.get(k) if profile.get(k) is not None else rows[0].get(k) for k in ("name", "power", "pvp_points", "resources")}
                if filled != {k: profile.get(k) for k in filled}:
                    notes.append(f"A screenshot was re-read with {label}.")
                profile = filled
    if not profile:
        raise ProfileReadError(failure)
    return profile, notes
