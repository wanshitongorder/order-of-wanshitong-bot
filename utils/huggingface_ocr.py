"""
Reads one screenshot with Hugging Face's Inference Providers API (OpenAI-compatible chat completions on
router.huggingface.co, no SDK), the same job as utils/groq_ocr.py. The invasion and profile readers try it after Groq and
before Gemini.
"""
from __future__ import annotations

import asyncio
import base64
import json
import logging
import os
import re

import aiohttp

from utils.gemini_ocr import PROMPT, RESPONSE_SCHEMA
from utils.groq_ocr import _instructions

logger = logging.getLogger("wan-shi-tong-bot.huggingface_ocr")

HF_URL = "https://router.huggingface.co/v1/chat/completions"
# Vision models, tried in order; HUGGING_FACE_MODEL overrides (comma-separated). A model id may end in ":provider" to
# pin one inference provider. A model that is overloaded, out of credits or doesn't take the request hands over to the
# next one.
DEFAULT_MODELS = "Qwen/Qwen3-VL-30B-A3B-Instruct,google/gemma-4-31B-it"
REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=90)
MAX_ATTEMPTS = 2  # per model
RETRY_STATUSES = {500, 502, 503, 504}  # overloaded: worth another try on the same model
SKIP_STATUSES = {400, 402, 404, 429}  # not usable for this request right now (or out of credits): next model


class HuggingFaceError(Exception):
    """The screenshot couldn't be read; the message is safe to show to the admin."""


class HuggingFaceBusy(HuggingFaceError):
    """The model is overloaded, rate limited or unavailable; another model may still answer."""


def _parse_rows(content: str) -> list[dict]:
    """The "rows" of the model's JSON answer, tolerating code fences or text around the object."""
    try:
        data = json.loads(content)
    except ValueError:
        found = re.search(r"\{.*\}", content, re.S)
        if not found:
            raise
        data = json.loads(found.group(0))
    return [r for r in data["rows"] if isinstance(r, dict)]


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
            async with session.post(HF_URL, json=payload, headers={"Authorization": f"Bearer {api_key}"}) as resp:
                if resp.status in RETRY_STATUSES:
                    logger.info("Hugging Face model %s returned HTTP %s (attempt %s/%s)", model, resp.status, attempt, MAX_ATTEMPTS)
                    if attempt < MAX_ATTEMPTS:
                        await asyncio.sleep(2 ** attempt)
                        continue
                    raise HuggingFaceBusy(f"Hugging Face is busy (HTTP {resp.status}). Try again in a moment.")
                if resp.status in SKIP_STATUSES:
                    logger.info("Hugging Face model %s returned HTTP %s: %s", model, resp.status, (await resp.text())[:200])
                    raise HuggingFaceBusy(f"Hugging Face model {model} isn't available right now (HTTP {resp.status}).")
                if resp.status != 200:
                    logger.warning("Hugging Face returned HTTP %s: %s", resp.status, (await resp.text())[:300])
                    hint = " Check HUGGING_FACE_API_KEY and HUGGING_FACE_MODEL." if resp.status in (401, 403) else " Try again in a moment."
                    raise HuggingFaceError(f"Hugging Face returned an error (HTTP {resp.status}).{hint}")
                data = await resp.json(content_type=None)
            return _parse_rows(data["choices"][0]["message"]["content"])
        except HuggingFaceError:
            raise
        except (aiohttp.ClientError, asyncio.TimeoutError):
            if attempt < MAX_ATTEMPTS:
                await asyncio.sleep(2 ** attempt)
                continue
            logger.warning("Hugging Face request failed", exc_info=True)
            raise HuggingFaceBusy("Couldn't reach Hugging Face. Try again in a moment.")
        except (KeyError, IndexError, TypeError, ValueError):
            logger.warning("Unexpected Hugging Face response", exc_info=True)
            raise HuggingFaceBusy("Hugging Face returned something unreadable.")  # another model may do better
    raise HuggingFaceBusy("Hugging Face is busy. Try again in a moment.")  # not reached: the last attempt returns or raises


async def read_image(image: bytes, mime: str, prompt: str = PROMPT, schema: dict = RESPONSE_SCHEMA) -> list[dict]:
    """Rows of one screenshot (by default [{rank, name, score}] of an Invasion Rankings page), trying each configured
    model in turn. Another prompt and response schema (an ARRAY of OBJECTs) read other kinds of screenshots.
    """
    api_key = os.getenv("HUGGING_FACE_API_KEY")
    if not api_key:
        raise HuggingFaceError("HUGGING_FACE_API_KEY isn't configured on the bot.")
    models = [m.strip() for m in os.getenv("HUGGING_FACE_MODEL", DEFAULT_MODELS).split(",") if m.strip()]
    async with aiohttp.ClientSession(timeout=REQUEST_TIMEOUT) as session:
        for i, model in enumerate(models):
            try:
                return await _read_image(session, api_key, model, image, mime, prompt, schema)
            except HuggingFaceBusy:
                if i == len(models) - 1:
                    raise
                logger.info("Falling back from %s to %s", model, models[i + 1])
    raise HuggingFaceError("No Hugging Face model is configured.")
