"""
Reads one screenshot with the Groq API (OpenAI-compatible chat completions, no SDK), the same job as utils/gemini_ocr.py
and used before it and before utils/huggingface_ocr.py: invasion pages and player profiles that OCR.space couldn't read.
"""
from __future__ import annotations

import asyncio
import base64
import json
import logging
import os

import aiohttp

from utils.gemini_ocr import PROMPT, RESPONSE_SCHEMA

logger = logging.getLogger("wan-shi-tong-bot.groq_ocr")

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
# Vision models, tried in order; GROQ_MODEL overrides (comma-separated). A model that is overloaded, out of quota or
# unavailable to the key hands over to the next one.
DEFAULT_MODELS = "qwen/qwen3.8-27b"
REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=60)
MAX_ATTEMPTS = 3  # per model
RETRY_STATUSES = {500, 502, 503, 504}  # overloaded: worth another try on the same model
SKIP_STATUSES = {404}  # model unavailable to the key: go straight to the next model
MAX_RATE_WAIT = 45.0  # seconds: a screenshot costs thousands of tokens and the free plan allows 8,000 a minute, so a 429
# usually clears within the minute; a longer wait means the daily quota is gone and the next model is tried instead


class GroqError(Exception):
    """The screenshot couldn't be read; the message is safe to show to the admin."""


class GroqBusy(GroqError):
    """The model is overloaded or out of quota; another model may still answer."""


def _instructions(prompt: str, schema: dict) -> str:
    """The prompt plus the JSON shape to answer in: json mode needs an object, so the rows go under "rows"."""
    keys = ", ".join(schema["items"]["properties"])
    return f'{prompt} Answer only with a JSON object {{"rows": [...]}} holding one item per row with the keys: {keys}.'


async def _read_image(
    session: aiohttp.ClientSession, api_key: str, model: str, image: bytes, mime: str, prompt: str, schema: dict
) -> list[dict]:
    payload = {
        "model": model,
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": _instructions(prompt, schema)},
            {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{base64.b64encode(image).decode('ascii')}"}},
        ]}],
    }
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            async with session.post(GROQ_URL, json=payload, headers={"Authorization": f"Bearer {api_key}"}) as resp:
                if resp.status in RETRY_STATUSES:
                    logger.info("Groq model %s returned HTTP %s (attempt %s/%s)", model, resp.status, attempt, MAX_ATTEMPTS)
                    if attempt < MAX_ATTEMPTS:
                        await asyncio.sleep(2 ** attempt)
                        continue
                    raise GroqBusy(f"Groq is busy or out of quota (HTTP {resp.status}). Try again in a moment.")
                if resp.status == 429:
                    try:
                        wait = float(resp.headers.get("retry-after", "")) + 1
                    except ValueError:
                        wait = 20.0
                    logger.info("Groq model %s is rate limited (attempt %s/%s, retry in %.0fs)", model, attempt, MAX_ATTEMPTS, wait)
                    if attempt < MAX_ATTEMPTS and wait <= MAX_RATE_WAIT:
                        await asyncio.sleep(wait)
                        continue
                    raise GroqBusy(f"Groq model {model} is out of quota for now (HTTP 429).")
                if resp.status in SKIP_STATUSES:
                    logger.info("Groq model %s returned HTTP %s, skipping it", model, resp.status)
                    raise GroqBusy(f"Groq model {model} isn't available right now (HTTP {resp.status}).")
                if resp.status != 200:
                    logger.warning("Groq returned HTTP %s: %s", resp.status, (await resp.text())[:300])
                    hint = " Check GROQ_API_KEY and GROQ_MODEL." if resp.status in (400, 401, 403) else " Try again in a moment."
                    raise GroqError(f"Groq returned an error (HTTP {resp.status}).{hint}")
                data = await resp.json(content_type=None)
            rows = json.loads(data["choices"][0]["message"]["content"])["rows"]
        except GroqError:
            raise
        except (aiohttp.ClientError, asyncio.TimeoutError):
            if attempt < MAX_ATTEMPTS:
                await asyncio.sleep(2 ** attempt)
                continue
            logger.warning("Groq request failed", exc_info=True)
            raise GroqBusy("Couldn't reach Groq. Try again in a moment.")
        except (KeyError, IndexError, TypeError, ValueError):
            logger.warning("Unexpected Groq response", exc_info=True)
            raise GroqError("Groq returned something unreadable for one of the images.")
        return [r for r in rows if isinstance(r, dict)]
    raise GroqBusy("Groq is busy. Try again in a moment.")  # not reached: the last attempt returns or raises


async def read_image(image: bytes, mime: str, prompt: str = PROMPT, schema: dict = RESPONSE_SCHEMA) -> list[dict]:
    """Rows of one screenshot (by default [{rank, name, score}] of an Invasion Rankings page), trying each configured
    model in turn. Another prompt and response schema (an ARRAY of OBJECTs) read other kinds of screenshots.
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise GroqError("GROQ_API_KEY isn't configured on the bot.")
    models = [m.strip() for m in os.getenv("GROQ_MODEL", DEFAULT_MODELS).split(",") if m.strip()]
    async with aiohttp.ClientSession(timeout=REQUEST_TIMEOUT) as session:
        for i, model in enumerate(models):
            try:
                return await _read_image(session, api_key, model, image, mime, prompt, schema)
            except GroqBusy:
                if i == len(models) - 1:
                    raise
                logger.info("Falling back from %s to %s", model, models[i + 1])
    raise GroqError("No Groq model is configured.")
