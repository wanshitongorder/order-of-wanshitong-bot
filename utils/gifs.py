"""
Shared GIF handling for the fun commands (/iroh, /benderquiz).

A GIF comes from a local folder (attached to the message) and/or a list of URLs. Direct image links go straight into
the embed; Tenor/Giphy page links (e.g. https://tenor.com/view/...) are resolved once to their direct GIF and cached,
and the embed points at that URL, so nothing is downloaded. With nothing configured the embed simply has no GIF.
"""
from __future__ import annotations

import logging
import random
import re
from pathlib import Path

import aiohttp
import discord

log = logging.getLogger(__name__)

IMAGE_SUFFIXES = (".gif", ".webp", ".png")
_OG_IMAGE = re.compile(r'<meta[^>]+property="og:image"[^>]+content="([^"]+)"')
_resolved: dict[str, str | None] = {}  # page link -> direct image URL (None if it couldn't be resolved)


async def direct_url(url: str) -> str | None:
    """Tenor/Giphy page links aren't images; read the page's og:image so the GIF can sit inside the embed."""
    if url.split("?")[0].lower().endswith(IMAGE_SUFFIXES):
        return url
    if url not in _resolved:
        try:
            timeout = aiohttp.ClientTimeout(total=10)
            async with aiohttp.ClientSession(timeout=timeout, headers={"User-Agent": "Mozilla/5.0"}) as session:
                async with session.get(url) as resp:
                    match = _OG_IMAGE.search(await resp.text())
            # og:image gives media1.tenor.com/m/<id>/<name>.gif, which answers HEAD requests with 404 (so Discord's
            # image proxy won't show it); the same GIF at media.tenor.com/<id>/<name>.gif answers both.
            _resolved[url] = match.group(1).replace("://media1.tenor.com/m/", "://media.tenor.com/") if match else None
        except Exception:
            log.warning("Could not resolve GIF link %s", url, exc_info=True)
            return None  # don't cache; try again next time
    return _resolved[url]


async def attach_gif(embed: discord.Embed, folder: Path, urls: list[str], name: str) -> tuple[discord.File | None, str | None]:
    """Pick a random GIF from `folder` and `urls` and set it as the embed image.

    Returns (file to attach, link to post as text). The link is only returned when a page link couldn't be
    resolved, so the caller can fall back to posting it below the embed.
    """
    local = [p for p in folder.glob("*") if p.suffix.lower() in IMAGE_SUFFIXES] if folder.is_dir() else []
    choices: list[str | Path] = [*local, *urls]
    if not choices:
        return None, None
    choice = random.choice(choices)
    log.info("GIF for %s: %s", name, choice)
    if isinstance(choice, Path):
        file = discord.File(choice, filename=f"{name}{choice.suffix.lower()}")
    else:
        direct = await direct_url(choice)
        if not direct:
            log.warning("GIF for %s could not be resolved, posting the link instead: %s", name, choice)
            return None, choice
        embed.set_image(url=direct)
        return None, None
    embed.set_image(url=f"attachment://{file.filename}")
    return file, None
