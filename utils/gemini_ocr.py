"""
Reads one screenshot with the Gemini API (REST, no SDK): by default an "Invasion Rankings" page. Used by
utils/invasion_reader.py and utils/profile_reader.py as the last fallback, after OCR.space, Groq and Hugging Face.
"""
from __future__ import annotations

import asyncio
import base64
import json
import logging
import os

import aiohttp

logger = logging.getLogger("wan-shi-tong-bot.gemini_ocr")

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
# The free-tier models, tried in order. Each model has its own free quota, so a model that is overloaded (5xx), out of quota (429)
# or unavailable to the key (404) hands over to the next one. GEMINI_MODEL overrides (comma-separated).
DEFAULT_MODELS = (
    "gemini-3.8-flash,gemini-3.7-flash,gemini-3.6-flash,gemini-3.5-flash,gemini-3-flash-preview,"
    "gemini-3.1-flash-lite,gemini-3.5-flash-lite,gemini-2.5-flash,gemini-2.5-flash-lite"
)
REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=60)
MAX_ATTEMPTS = 2  # per model
RETRY_STATUSES = {500, 502, 503, 504}  # overloaded: worth another try on the same model
SKIP_STATUSES = {404, 429}  # model unavailable / out of quota: go straight to the next model

PROMPT = (
    "This is a screenshot of the game's Invasion Rankings list. Return every fully visible player row as JSON: "
    "rank (integer; the first three rows show a medal icon with the rank number on it), name (the player name exactly as written, "
    "keeping the difference between 0 and O and between l and I), and score (integer, without thousands separators). "
    "Ignore the highlighted row at the top (the viewer's own entry, rank '-' and score 0) and ignore rows that are cut off at the "
    "top or bottom edge of the list. If the screenshot is not the Invasion Rankings list (any other screen or ranking), "
    "return an empty array."
)

RESPONSE_SCHEMA = {
    "type": "ARRAY",
    "items": {
        "type": "OBJECT",
        "properties": {
            "rank": {"type": "INTEGER"},
            "name": {"type": "STRING"},
            "score": {"type": "INTEGER"},
        },
        "required": ["rank", "name", "score"],
    },
}


class GeminiError(Exception):
    """The screenshots couldn't be read; the message is safe to show to the admin."""


class GeminiBusy(GeminiError):
    """The model is overloaded or out of quota; another model may still answer."""


async def _read_image(
    session: aiohttp.ClientSession, api_key: str, model: str, image: bytes, mime: str, prompt: str, schema: dict
) -> list[dict]:
    payload = {
        "contents": [{"parts": [
            {"text": prompt},
            {"inlineData": {"mimeType": mime, "data": base64.b64encode(image).decode("ascii")}},
        ]}],
        "generationConfig": {"responseMimeType": "application/json", "responseSchema": schema, "temperature": 0},
    }
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            async with session.post(GEMINI_URL.format(model=model), json=payload, headers={"x-goog-api-key": api_key}) as resp:
                if resp.status in RETRY_STATUSES:
                    logger.info("Gemini model %s returned HTTP %s (attempt %s/%s)", model, resp.status, attempt, MAX_ATTEMPTS)
                    if attempt < MAX_ATTEMPTS:
                        await asyncio.sleep(2 ** attempt)
                        continue
                    raise GeminiBusy(f"Gemini is busy or out of quota (HTTP {resp.status}). Try again in a moment.")
                if resp.status in SKIP_STATUSES:
                    logger.info("Gemini model %s returned HTTP %s, skipping it", model, resp.status)
                    raise GeminiBusy(f"Gemini model {model} isn't available right now (HTTP {resp.status}).")
                if resp.status != 200:
                    logger.warning("Gemini returned HTTP %s: %s", resp.status, (await resp.text())[:300])
                    hint = " Check GEMINI_API_KEY and GEMINI_MODEL." if resp.status in (400, 401, 403) else " Try again in a moment."
                    raise GeminiError(f"Gemini returned an error (HTTP {resp.status}).{hint}")
                data = await resp.json(content_type=None)
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            rows = json.loads(text)
        except GeminiError:
            raise
        except (aiohttp.ClientError, asyncio.TimeoutError):
            if attempt < MAX_ATTEMPTS:
                await asyncio.sleep(2 ** attempt)
                continue
            logger.warning("Gemini request failed", exc_info=True)
            raise GeminiBusy("Couldn't reach Gemini. Try again in a moment.")
        except (KeyError, IndexError, TypeError, ValueError):
            logger.warning("Unexpected Gemini response", exc_info=True)
            raise GeminiError("Gemini returned something unreadable for one of the images.")
        return [r for r in rows if isinstance(r, dict)]
    raise GeminiBusy("Gemini is busy. Try again in a moment.")  # not reached: the last attempt returns or raises


async def _read_with_fallback(
    session: aiohttp.ClientSession, api_key: str, models: list[str], image: bytes, mime: str, prompt: str, schema: dict
) -> list[dict]:
    for i, model in enumerate(models):
        try:
            return await _read_image(session, api_key, model, image, mime, prompt, schema)
        except GeminiBusy:
            if i == len(models) - 1:
                raise
            logger.info("Falling back from %s to %s", model, models[i + 1])
    raise GeminiError("No Gemini model is configured.")


async def read_image(image: bytes, mime: str, prompt: str = PROMPT, schema: dict = RESPONSE_SCHEMA) -> list[dict]:
    """Rows of one screenshot (by default [{rank, name, score}] of an Invasion Rankings page), trying each configured
    model in turn. Another prompt and response schema (an ARRAY of OBJECTs) read other kinds of screenshots.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise GeminiError("GEMINI_API_KEY isn't configured on the bot.")
    models = [m.strip() for m in os.getenv("GEMINI_MODEL", DEFAULT_MODELS).split(",") if m.strip()]
    async with aiohttp.ClientSession(timeout=REQUEST_TIMEOUT) as session:
        return await _read_with_fallback(session, api_key, models, image, mime, prompt, schema)
