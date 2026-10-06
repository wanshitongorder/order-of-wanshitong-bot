"""
/matchavatar and /rematch: step through the avatars the automatic matcher couldn't place (or, in rematch mode, the ones
it did match), pick the frame and portrait by hand and confirm. The preview shows the avatar next to the composite of
the current choice; a matched avatar's download is gone, so it is fetched live from the API for the preview and never
stored. Confirmed matches are stored with status 'manual', which the matcher never retries or overwrites.
"""
from __future__ import annotations

import asyncio
import io
import logging

import aiohttp
import discord
from PIL import Image

import database
from events.avatar_match import asset_count
from events.avatars import existing_avatar, fetch_face, prune_matched
from utils import build_avatars as ba

logger = logging.getLogger("wan-shi-tong-bot.avatar_match_view")

PREVIEW_ATTACHMENT = "preview.png"
PREVIEW_SIZE = 256
DEFAULT_PORTRAIT = "skin_image_basic"  # the placeholder portrait of players who haven't picked one
PORTRAITS_PER_PAGE = 25  # Discord's select menu limit
VIEW_TIMEOUT_SECONDS = 900


def _stems(folder) -> list[str]:
    return [p.stem for p in sorted(folder.glob("*.png"))]


async def _original(avatar_id: str) -> Image.Image | None:
    """The avatar as downloaded, else (matched avatars have no download) fetched from the API into memory only."""
    path = existing_avatar(avatar_id)
    if path:
        return Image.open(path).convert("RGBA")
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as session:
        body = await fetch_face(session, avatar_id)
    try:
        return Image.open(io.BytesIO(body)).convert("RGBA") if body else None
    except OSError:
        return None


async def _preview(avatar_id: str, frame: str | None, portrait: str | None) -> discord.File:
    """The original avatar on the left, composite of the current choice on the right (blank if nothing is chosen)."""
    sheet = Image.new("RGBA", (PREVIEW_SIZE * 2, PREVIEW_SIZE), (54, 57, 63, 255))
    original = await _original(avatar_id)
    if original is not None:
        original.thumbnail((PREVIEW_SIZE, PREVIEW_SIZE), Image.LANCZOS)
        sheet.alpha_composite(original, ((PREVIEW_SIZE - original.width) // 2, (PREVIEW_SIZE - original.height) // 2))
    if frame and portrait:
        composite = await asyncio.to_thread(ba.build_one, frame, portrait)
        sheet.alpha_composite(Image.open(composite).convert("RGBA"), (PREVIEW_SIZE, 0))
    buffer = io.BytesIO()
    sheet.save(buffer, "PNG")
    buffer.seek(0)
    return discord.File(buffer, filename=PREVIEW_ATTACHMENT)


class FrameSelect(discord.ui.Select):
    def __init__(self, frames: list[str], current: str | None):
        super().__init__(
            placeholder="Frame",
            options=[discord.SelectOption(label=f, value=f, default=(f == current)) for f in frames],
            row=0,
        )

    async def callback(self, interaction: discord.Interaction) -> None:
        self.view.frame = self.values[0]
        await self.view.refresh(interaction)


class PortraitSelect(discord.ui.Select):
    def __init__(self, portraits: list[str], current: str | None):
        super().__init__(
            placeholder="Portrait",
            options=[discord.SelectOption(label=p, value=p, default=(p == current)) for p in portraits] or [discord.SelectOption(label="-", value="-")],
            row=1,
        )

    async def callback(self, interaction: discord.Interaction) -> None:
        self.view.portrait = self.values[0]
        await self.view.refresh(interaction)


class MatchAvatarView(discord.ui.View):
    def __init__(self, owner_id: int, queue: list[dict], rematch: bool = False):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.owner_id = owner_id
        self.queue = queue  # {avatar_id, frame, portrait}: the matcher's best guess (unmatched) or the stored match (rematch)
        self.rematch = rematch
        self.changed = 0
        self.index = 0
        self.frames = _stems(ba.FRAME_DIR)
        self.portraits = sorted(_stems(ba.PORTRAIT_DIR), key=lambda p: p != DEFAULT_PORTRAIT)  # the default silhouette comes first
        self.frame: str | None = None
        self.portrait: str | None = None
        self.portrait_page = 0
        self.matched = 0
        self._load_current()

    @property
    def current(self) -> dict | None:
        return self.queue[self.index] if self.index < len(self.queue) else None

    def _load_current(self) -> None:
        """Start from the matcher's best guess for the avatar now in front of the user."""
        guess = self.current or {}
        self.frame = guess.get("frame") if guess.get("frame") in self.frames else None
        self.portrait = guess.get("portrait") if guess.get("portrait") in self.portraits else None
        self.portrait_page = self.portraits.index(self.portrait) // PORTRAITS_PER_PAGE if self.portrait else 0

    def _pages(self) -> int:
        return max(1, -(-len(self.portraits) // PORTRAITS_PER_PAGE))

    def _rebuild_items(self) -> None:
        self.clear_items()
        if self.current is None:
            return
        start = self.portrait_page * PORTRAITS_PER_PAGE
        self.add_item(FrameSelect(self.frames, self.frame))
        self.add_item(PortraitSelect(self.portraits[start:start + PORTRAITS_PER_PAGE], self.portrait))
        prev = discord.ui.Button(label="◀ Portraits", row=2, disabled=self.portrait_page == 0)
        prev.callback = self._page(-1)
        nxt = discord.ui.Button(label=f"Portraits {self.portrait_page + 1}/{self._pages()} ▶", row=2, disabled=self.portrait_page >= self._pages() - 1)
        nxt.callback = self._page(1)
        confirm = discord.ui.Button(label="Confirm", style=discord.ButtonStyle.success, row=2, disabled=not (self.frame and self.portrait))
        confirm.callback = self._confirm
        skip = discord.ui.Button(label="Keep" if self.rematch else "Skip", style=discord.ButtonStyle.secondary, row=2)
        skip.callback = self._skip
        for button in (prev, nxt, confirm, skip):
            self.add_item(button)

    def _embed(self) -> discord.Embed:
        current = self.current
        if current is None:
            if self.rematch:
                return discord.Embed(title="Done", description=f"Changed **{self.changed}** of **{len(self.queue)}** matches.", color=discord.Color.green())
            left = len(self.queue) - self.matched
            return discord.Embed(
                title="Done",
                description=f"Matched **{self.matched}** by hand." + (f" **{left}** skipped, they stay unmatched." if left else " Nothing left to match."),
                color=discord.Color.green(),
            )
        embed = discord.Embed(
            title=f"{'Rematch' if self.rematch else 'Match'} avatar {self.index + 1}/{len(self.queue)}",
            description=(
                f"Avatar `{current['avatar_id']}`\n"
                f"Frame: **{self.frame or 'not chosen'}**\nPortrait: **{self.portrait or 'not chosen'}**"
            ),
            color=discord.Color.blurple(),
        )
        embed.set_image(url=f"attachment://{PREVIEW_ATTACHMENT}")
        source = "fetched live from the API, not saved" if self.rematch else "downloaded avatar"
        action = "Confirm to replace the stored match, Keep to leave it." if self.rematch else "Pick frame and portrait, then Confirm."
        embed.set_footer(text=f"Left: {source} • Right: your choice. {action}")
        return embed

    async def _show(self, interaction: discord.Interaction) -> None:
        self._rebuild_items()
        current = self.current
        await interaction.response.defer()  # the preview may need a live fetch from the API
        files = [await _preview(current["avatar_id"], self.frame, self.portrait)] if current else []
        await interaction.edit_original_response(embed=self._embed(), view=self if current else None, attachments=files)
        if current is None:
            self.stop()

    async def refresh(self, interaction: discord.Interaction) -> None:
        await self._show(interaction)

    def _page(self, step: int):
        async def callback(interaction: discord.Interaction) -> None:
            self.portrait_page = min(max(self.portrait_page + step, 0), self._pages() - 1)
            await self._show(interaction)
        return callback

    async def _confirm(self, interaction: discord.Interaction) -> None:
        current = self.current
        if current is None or not (self.frame and self.portrait):
            await interaction.response.defer()
            return
        if self.rematch and (self.frame, self.portrait) == (current.get("frame"), current.get("portrait")):
            await self._advance(interaction)  # same as stored: nothing to write
            return
        await database.save_avatar_matches([{
            "avatar_id": current["avatar_id"], "frame": self.frame, "portrait": self.portrait,
            "score": 0.0, "status": "manual", "asset_count": asset_count(),
        }])
        self.matched += 1
        self.changed += 1
        await prune_matched()  # the composite replaces the download
        await self._advance(interaction)

    async def _skip(self, interaction: discord.Interaction) -> None:
        await self._advance(interaction)

    async def _advance(self, interaction: discord.Interaction) -> None:
        self.index += 1
        self._load_current()
        await self._show(interaction)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message("❌ This isn't your matching session. Run `/matchavatar` yourself.", ephemeral=True)
            return False
        return True

    async def start(self, interaction: discord.Interaction) -> None:
        self._rebuild_items()
        current = self.current
        await interaction.response.defer(ephemeral=True)  # the preview may need a live fetch from the API
        await interaction.followup.send(
            embed=self._embed(), view=self, file=await _preview(current["avatar_id"], self.frame, self.portrait), ephemeral=True,
        )
