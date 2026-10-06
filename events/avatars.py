"""
Downloads the in-game avatar of every swept player into assets/images/downloads/<id>.png. A file that already exists is
never fetched again; the avatar id changes when a player picks a new avatar. Each pass then matches new avatars to their
frame + portrait (events/avatar_match.py). Once an avatar is matched its download is deleted: the composite in
assets/images/avatars/ replaces it (see avatar_image). Unmatched avatars and alliance emblems keep theirs.
"""
from __future__ import annotations

import asyncio
import logging
import re
from pathlib import Path

import aiohttp
from discord.ext import tasks

import database
from events.sweep import API_BASE
from utils import build_avatars as ba

logger = logging.getLogger("wan-shi-tong-bot.avatars")

DOWNLOAD_DIR = Path(__file__).resolve().parent.parent / "assets" / "images" / "downloads"
FACES_URL = API_BASE.rsplit("/api", 1)[0] + "/faces"
CHECK_EVERY_HOURS = 1  # also retries downloads that failed earlier
REQUEST_DELAY_SEC = 0.2
REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=30)
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
_ID_RE = re.compile(r"^[0-9a-f]{16}$")  # also keeps odd values from becoming file paths


def avatar_path(avatar_id: str) -> Path:
    return DOWNLOAD_DIR / f"{avatar_id}.png"


def existing_avatar(avatar_id: str | None) -> Path | None:
    """Path of the downloaded avatar file for this id, or None if the id is empty/invalid or not downloaded yet."""
    if not avatar_id or not _ID_RE.match(avatar_id):
        return None
    path = avatar_path(avatar_id)
    return path if path.exists() else None


def composite_path(frame: str, portrait: str) -> Path:
    return ba.OUT_DIR / f"{frame}__{portrait}.png"


async def avatar_image(avatar_id: str | None) -> Path | None:
    """The image to show for an avatar id: its download if still on disk, else the composite of its stored match, else
    None.
    """
    path = existing_avatar(avatar_id)
    if path or not avatar_id or not _ID_RE.match(avatar_id):
        return path
    match = (await database.get_avatar_composites()).get(avatar_id)
    if not match:
        return None
    return await asyncio.to_thread(ba.ensure_composite, composite_path(*match))  # built on first use, then it's just a file


async def prune_matched() -> int:
    """Delete the downloads of matched avatars once their composite exists (built if needed). Returns how many files
    were removed.
    """
    removed = 0
    for avatar_id, (frame, portrait) in (await database.get_avatar_composites()).items():
        path = avatar_path(avatar_id)
        if _ID_RE.match(avatar_id) and path.exists() and await asyncio.to_thread(ba.ensure_composite, composite_path(frame, portrait)):
            path.unlink()  # the composite is built first if it's missing, so the image is never lost
            removed += 1
    return removed


async def fetch_face(session: aiohttp.ClientSession, avatar_id: str) -> bytes | None:
    """The avatar as the API serves it, held in memory (nothing is written to disk); None if it isn't available."""
    if not _ID_RE.match(avatar_id):
        return None
    try:
        async with session.get(f"{FACES_URL}/{avatar_id}.png") as resp:
            body = await resp.read() if resp.status == 200 else b""
        return body if body.startswith(PNG_MAGIC) else None
    except (aiohttp.ClientError, asyncio.TimeoutError):
        logger.warning("Couldn't fetch avatar %s", avatar_id)
        return None


async def download_missing() -> int:
    """Fetch every swept player's avatar that isn't on disk yet and isn't matched (those use their composite). Returns
    how many were downloaded.
    """
    done = await database.get_avatar_composites()
    ids = [a for a in await database.get_swept_avatar_ids() if _ID_RE.match(a) and a not in done and not avatar_path(a).exists()]
    if not ids:
        return 0
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
    logger.info("Downloading %s avatar(s)", len(ids))
    saved = 0
    async with aiohttp.ClientSession(timeout=REQUEST_TIMEOUT) as session:
        for avatar_id in ids:
            try:
                async with session.get(f"{FACES_URL}/{avatar_id}.png") as resp:
                    body = await resp.read() if resp.status == 200 else b""
                if body.startswith(PNG_MAGIC):
                    tmp = avatar_path(avatar_id).with_suffix(".tmp")
                    tmp.write_bytes(body)
                    tmp.replace(avatar_path(avatar_id))  # never leaves a half-written file behind
                    saved += 1
                else:
                    logger.warning("Avatar %s not available (HTTP %s)", avatar_id, resp.status)
            except (aiohttp.ClientError, asyncio.TimeoutError, OSError):
                logger.warning("Avatar %s download failed", avatar_id, exc_info=True)
            await asyncio.sleep(REQUEST_DELAY_SEC)
    logger.info("Downloaded %s of %s avatar(s)", saved, len(ids))
    return saved


def start_avatar_loop(bot) -> None:
    @tasks.loop(hours=CHECK_EVERY_HOURS)
    async def avatar_loop():
        try:
            await download_missing()
        except Exception:
            logger.exception("Avatar download failed")
        try:
            from events.avatar_match import match_new  # imported here: avatar_match itself imports DOWNLOAD_DIR from this module
            await match_new()
            removed = await prune_matched()
            if removed:
                logger.info("Removed %s downloaded avatar(s) that have a composite", removed)
        except Exception:
            logger.exception("Avatar matching failed")

    @avatar_loop.before_loop
    async def _wait_ready():
        await bot.wait_until_ready()

    avatar_loop.start()
