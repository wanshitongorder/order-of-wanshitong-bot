"""
Reads one "Invasion Rankings" screenshot with the OCR.space API (word boxes) and rebuilds the rows from the layout. Each
row is anchored on its score (the number on the right), the name is the text left of it, the rank is the small number in
the pill column. The medal ranks 1-3 are icons that OCR doesn't read, so missing ranks are inferred from the row order.
"""
from __future__ import annotations

import asyncio
import io
import logging
import os
import re
import statistics
import time

import aiohttp
from PIL import Image

logger = logging.getLogger("wan-shi-tong-bot.ocrspace_ocr")

OCR_URL = "https://api.ocr.space/parse/image"
REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=60)
MAX_ATTEMPTS = 3  # per engine
MIN_INTERVAL = 2.0  # seconds between two requests: the free plan rate limits bursts (429)
BACKOFF_STEP = 4.0  # seconds added per retry when OCR.space gives no Retry-After
RETRY_STATUSES = {429, 500, 502, 503, 504}
ENGINES = (3, 2)  # 3 is the most accurate (1,000 free/month), 2 is the roomy fallback (25,000 free/month)
MAX_BYTES = 900 * 1024  # the free plan accepts 1 MB
MAX_WIDTH = 1600

SCORE_RE = re.compile(r"^(?:\d{1,3}(?:[,.]\d{3})+|\d+)$")
HEADER_WORDS = {"name", "score", "rank"}


_throttle_lock = asyncio.Lock()
_last_request = 0.0


async def _throttle() -> None:
    """Space every request at least MIN_INTERVAL apart, across all concurrent imports."""
    global _last_request
    async with _throttle_lock:
        wait = _last_request + MIN_INTERVAL - time.monotonic()
        if wait > 0:
            await asyncio.sleep(wait)
        _last_request = time.monotonic()


def _backoff(resp: aiohttp.ClientResponse, attempt: int) -> float:
    try:
        return min(float(resp.headers["Retry-After"]), 30.0)
    except (KeyError, ValueError):
        return BACKOFF_STEP * attempt


class OcrSpaceError(Exception):
    """OCR.space couldn't read the image; the message is safe to show to the admin."""


class OcrSpaceBusy(OcrSpaceError):
    """Rate limited, overloaded or out of quota; another engine may still answer."""


def prepare_image(image: bytes) -> tuple[bytes, str, int]:
    """Re-encode big screenshots (phones) as JPEG under the free plan's size limit. Returns (bytes, mime, width)."""
    try:
        img = Image.open(io.BytesIO(image))
        img.load()
    except OSError:
        raise OcrSpaceError("One of the attachments isn't a readable image.")
    if len(image) <= MAX_BYTES and img.width <= MAX_WIDTH and img.format in ("PNG", "JPEG"):
        return image, "image/png" if img.format == "PNG" else "image/jpeg", img.width
    img = img.convert("RGB")
    if img.width > MAX_WIDTH:
        img = img.resize((MAX_WIDTH, round(img.height * MAX_WIDTH / img.width)), Image.LANCZOS)
    for quality in (90, 80, 70):
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=quality)
        if buf.tell() <= MAX_BYTES:
            break
    return buf.getvalue(), "image/jpeg", img.width


async def read_words(session: aiohttp.ClientSession, api_key: str, image: bytes, mime: str, engine: int) -> list[dict]:
    """Every word OCR.space found, as {text, left, top, width, height}."""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        form = aiohttp.FormData()
        form.add_field("file", image, filename="screenshot.jpg" if mime == "image/jpeg" else "screenshot.png", content_type=mime)
        form.add_field("language", "eng")
        form.add_field("isOverlayRequired", "true")
        form.add_field("OCREngine", str(engine))
        form.add_field("scale", "true")
        await _throttle()
        try:
            async with session.post(OCR_URL, data=form, headers={"apikey": api_key}) as resp:
                if resp.status in RETRY_STATUSES:
                    logger.info("OCR.space engine %s returned HTTP %s (attempt %s/%s)", engine, resp.status, attempt, MAX_ATTEMPTS)
                    if attempt < MAX_ATTEMPTS:
                        await asyncio.sleep(_backoff(resp, attempt))
                        continue
                    raise OcrSpaceBusy(f"OCR.space is busy (HTTP {resp.status}).")
                if resp.status != 200:
                    logger.warning("OCR.space returned HTTP %s: %s", resp.status, (await resp.text())[:300])
                    raise OcrSpaceError(f"OCR.space returned an error (HTTP {resp.status}). Check OCRSPACE_API_KEY.")
                data = await resp.json(content_type=None)
        except (aiohttp.ClientError, asyncio.TimeoutError):
            if attempt < MAX_ATTEMPTS:
                await asyncio.sleep(BACKOFF_STEP * attempt)
                continue
            logger.warning("OCR.space request failed", exc_info=True)
            raise OcrSpaceBusy("Couldn't reach OCR.space.")
        except ValueError:
            raise OcrSpaceError("OCR.space returned something unreadable.")
        if data.get("IsErroredOnProcessing") or not data.get("ParsedResults"):
            logger.warning("OCR.space engine %s error: %s", engine, data.get("ErrorMessage"))
            raise OcrSpaceBusy("OCR.space couldn't process the image (quota or error).")
        words = []
        for result in data["ParsedResults"]:
            overlay = result.get("TextOverlay") or {}
            for line in overlay.get("Lines") or []:
                for w in line.get("Words") or []:
                    try:
                        words.append({"text": str(w["WordText"]).strip(), "left": float(w["Left"]), "top": float(w["Top"]),
                                      "width": float(w["Width"]), "height": float(w["Height"])})
                    except (KeyError, TypeError, ValueError):
                        continue
        return [w for w in words if w["text"]]
    raise OcrSpaceBusy("OCR.space is busy.")  # not reached


def parse_rows(words: list[dict], width: int) -> tuple[list[dict], list[str]]:
    """Rebuild [{rank, name, score}] (top to bottom) from word boxes; the second value holds notes about guessed ranks.
    """
    def yc(w): return w["top"] + w["height"] / 2

    anchors = []
    for w in words:
        if w["left"] > 0.6 * width and SCORE_RE.match(w["text"]):
            value = int(re.sub(r"[,.]", "", w["text"]))
            if value > 0:  # the viewer's own row at the top shows 0
                anchors.append((yc(w), value))
    anchors.sort()
    if not anchors:
        return [], []
    gaps = [b[0] - a[0] for a, b in zip(anchors, anchors[1:])]
    pitch = statistics.median(gaps) if gaps else 0.073 * width
    tol = 0.5 * pitch

    rows = []
    for y, score in anchors:
        name_words = sorted(
            (w for w in words if 0.3 * width < w["left"] < 0.75 * width and abs(yc(w) - y) < tol and w["text"].lower() not in HEADER_WORDS),
            key=lambda w: w["left"],
        )
        ranks = [w for w in words if 0.18 * width < w["left"] < 0.3 * width and w["text"].isdigit() and abs(yc(w) - y) < tol]
        rank = int(min(ranks, key=lambda w: abs(yc(w) - y))["text"]) if ranks else None
        name = " ".join(w["text"] for w in name_words)
        if name:
            rows.append({"rank": rank, "name": name, "score": score})

    notes: list[str] = []
    known = [i for i, r in enumerate(rows) if r["rank"] is not None]
    if rows and not known:
        notes.append("No rank numbers were readable, so this screenshot is assumed to start at rank 1.")
        for i, r in enumerate(rows):
            r["rank"] = i + 1
    else:
        for i, r in enumerate(rows):
            if r["rank"] is None:
                j = min(known, key=lambda k: abs(k - i))
                r["rank"] = rows[j]["rank"] + (i - j)
    return [r for r in rows if r["rank"] >= 1], notes


def looks_like_invasion_rankings(words: list[dict]) -> bool:
    """Whether the page carries the Invasion Rankings title, or at least the Rank / Name / Score column headers."""
    texts = [w["text"].lower() for w in words]
    return any("invasion" in t for t in texts) or HEADER_WORDS <= set(texts)


async def read_page(image: bytes) -> tuple[list[dict], list[str], bool]:
    """Rows of one screenshot via OCR.space: engine 3, then engine 2 when it errors, finds no rows or can't find the
    Invasion Rankings title or headers. The last value says whether those were found.
    """
    api_key = os.getenv("OCRSPACE_API_KEY")
    if not api_key:
        raise OcrSpaceError("OCRSPACE_API_KEY isn't configured on the bot.")
    body, mime, width = prepare_image(image)
    last: OcrSpaceError | None = None
    unverified: tuple[list[dict], list[str], bool] | None = None
    async with aiohttp.ClientSession(timeout=REQUEST_TIMEOUT) as session:
        for engine in ENGINES:
            try:
                words = await read_words(session, api_key, body, mime, engine)
            except OcrSpaceError as exc:
                last = exc
                continue
            rows, notes = parse_rows(words, width)
            if rows:
                if looks_like_invasion_rankings(words):
                    return rows, notes, True
                unverified = unverified or (rows, notes, False)
    if unverified:
        return unverified
    if last is not None:
        raise last
    return [], [], False
