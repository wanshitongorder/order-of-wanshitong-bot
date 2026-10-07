"""
/avatarskins: a labelled gallery for the manual matching work. One menu switches between the unmatched avatars (with the
matcher's best guess), the matched ones, a temporary side-by-side with the images the API serves (fetched live, never
stored), the frames and the portraits; each page is a single contact sheet image.

Avatars are listed newest first (by when the bot matched or last tried them) and each cell says whether the bot or a
person made the match. The page button opens a pop-up to jump straight to any page, and a menu sends the id of one
avatar of the page as a copyable message, ready for /rematch.
"""
from __future__ import annotations

import asyncio
import datetime as dt
import io
import logging

import aiohttp
import discord
from PIL import Image, ImageDraw, ImageFont

import database
from events.avatars import FACES_URL, PNG_MAGIC, composite_path, existing_avatar
from utils import build_avatars as ba

logger = logging.getLogger("wan-shi-tong-bot.skin_gallery_view")

SHEET_ATTACHMENT = "skins.png"
CELL = 180  # image area of a cell
LABEL_HEIGHT = 52  # id, frame / portrait and the time line under each image
PAD = 8
BACKGROUND = (54, 57, 63, 255)
VIEW_TIMEOUT_SECONDS = 900
FETCH_TIMEOUT = aiohttp.ClientTimeout(total=15)

# kind -> (menu label, description, columns, rows, images per cell)
KINDS = {
    "unmatched": ("Unmatched avatars", "Downloaded avatars the matcher couldn't place, newest first", 4, 3, 1),
    "matched": ("Matched avatars", "Stored matches, newest first, marked bot or manual", 4, 3, 1),
    "compare": ("Matched vs API (temporary)", "Left: fetched live from the API now, not saved. Right: our composite", 2, 3, 2),
    "frames": ("Frames", "Every frame, by file name", 4, 3, 1),
    "portraits": ("Portraits", "Every portrait, by file name", 4, 3, 1),
}
AVATAR_KINDS = {"unmatched", "matched", "compare"}  # numbered cells, newest first, with a copy-id menu

# title, line under it, time line, images (a Path, the bytes of a PNG, or None for a missing one)
Entry = tuple[str, str, str, list]


def _page_size(kind: str) -> int:
    return KINDS[kind][2] * KINDS[kind][3]


def _stamp(unix: int | None) -> str:
    """A UTC date and time like 'Oct 05 20:36', empty when the time is unknown."""
    if not unix:
        return ""
    return dt.datetime.fromtimestamp(unix, dt.timezone.utc).strftime("%b %d %H:%M")


async def _entries(kind: str) -> list[Entry]:
    if kind == "frames":
        return [(p.stem, "", "", [p]) for p in sorted(ba.FRAME_DIR.glob("*.png"))]
    if kind == "portraits":
        return [(p.stem, "", "", [p]) for p in sorted(ba.PORTRAIT_DIR.glob("*.png"))]
    if kind in ("matched", "compare"):
        entries = []
        for row in await database.get_matched_avatars():
            label = f"{row['frame']} / {row['portrait']}".replace("skin_", "")
            who = "manual" if row["status"] == "manual" else "bot"
            # the composite is built when its page is shown
            entries.append((row["avatar_id"], label, f"{who} {_stamp(row['matched_at'])} UTC", [composite_path(row["frame"], row["portrait"])]))
        return entries
    entries = []
    for row in await database.get_unmatched_avatars():
        path = existing_avatar(row["avatar_id"])
        if path:
            guess = f"{row['frame'] or '?'} / {row['portrait'] or '?'}".replace("skin_", "")
            entries.append((row["avatar_id"], f"guess {guess}", f"tried {_stamp(row['matched_at'])} UTC", [path]))
    return entries


async def _fetch_faces(entries: list[Entry]) -> list[Entry]:
    """For the compare view: put the avatar as the API serves it in front of each composite. Held in memory only."""
    async with aiohttp.ClientSession(timeout=FETCH_TIMEOUT) as session:
        async def fetch(avatar_id: str) -> bytes | None:
            try:
                async with session.get(f"{FACES_URL}/{avatar_id}.png") as resp:
                    body = await resp.read() if resp.status == 200 else b""
                return body if body.startswith(PNG_MAGIC) else None
            except (aiohttp.ClientError, asyncio.TimeoutError):
                logger.warning("Couldn't fetch avatar %s for the comparison", avatar_id)
                return None
        faces = await asyncio.gather(*(fetch(title) for title, _, _, _ in entries))
    return [(title, line, when, [face, *images]) for (title, line, when, images), face in zip(entries, faces)]


def _open(source) -> Image.Image | None:
    if source is None:
        return None
    try:
        return Image.open(io.BytesIO(source) if isinstance(source, bytes) else source).convert("RGBA")
    except OSError:
        return None


def _sheet(kind: str, entries: list[Entry], first_number: int) -> discord.File:
    """The contact sheet of one page; avatar cells are numbered from `first_number` to match the copy-id menu."""
    _, _, columns, _, per_cell = KINDS[kind]
    size = CELL if per_cell == 1 else CELL * 3 // 4
    cell_w = size * per_cell + PAD * (per_cell - 1)
    font = ImageFont.load_default(size=13)
    rows = max(1, -(-len(entries) // columns))
    sheet = Image.new("RGBA", (columns * (cell_w + PAD) + PAD, rows * (size + LABEL_HEIGHT + PAD) + PAD), BACKGROUND)
    draw = ImageDraw.Draw(sheet)
    for i, (title, line, when, images) in enumerate(entries):
        x = PAD + (i % columns) * (cell_w + PAD)
        y = PAD + (i // columns) * (size + LABEL_HEIGHT + PAD)
        for j, source in enumerate(images):
            image = _open(source)
            left = x + j * (size + PAD)
            if image is None:
                draw.text((left + 8, y + size // 2), "missing", fill=(170, 170, 170, 255), font=font)
                continue
            image.thumbnail((size, size), Image.LANCZOS)
            sheet.alpha_composite(image, (left + (size - image.width) // 2, y + (size - image.height) // 2))
        heading = f"{first_number + i}. {title}" if kind in AVATAR_KINDS else title
        draw.text((x, y + size + 2), heading, fill=(255, 255, 255, 255), font=font)
        for k, text in enumerate((line, when)):
            if text.strip() and text.strip() != "UTC":
                draw.text((x, y + size + 18 + 16 * k), text, fill=(170, 170, 170, 255), font=font)
    buffer = io.BytesIO()
    sheet.save(buffer, "PNG")
    buffer.seek(0)
    return discord.File(buffer, filename=SHEET_ATTACHMENT)


class KindSelect(discord.ui.Select):
    def __init__(self, current: str):
        super().__init__(
            placeholder="What to view",
            options=[
                discord.SelectOption(label=label, value=key, description=desc[:100], default=(key == current))
                for key, (label, desc, *_) in KINDS.items()
            ],
            row=0,
        )

    async def callback(self, interaction: discord.Interaction) -> None:
        self.view.kind = self.values[0]
        self.view.page = 0
        await self.view.show(interaction)


class CopyIdSelect(discord.ui.Select):
    """Picking an avatar of the page replies with its id alone in a code block, which has a copy button."""

    def __init__(self, chunk: list[Entry], first_number: int):
        super().__init__(
            placeholder="Copy an avatar id",
            options=[
                discord.SelectOption(label=f"{first_number + i}. {title}", value=title, description=f"{line} {when}".strip()[:100])
                for i, (title, line, when, _) in enumerate(chunk)
            ],
            row=1,
        )

    async def callback(self, interaction: discord.Interaction) -> None:
        avatar_id = self.values[0]
        await interaction.response.send_message(f"```\n{avatar_id}\n```Paste it as the `avatar` of `/rematch`.", ephemeral=True)


class GoToPageModal(discord.ui.Modal, title="Go to page"):
    number = discord.ui.TextInput(label="Page number", placeholder="1", min_length=1, max_length=5)

    def __init__(self, view: "SkinGalleryView", pages: int):
        super().__init__()
        self.gallery = view
        self.pages = pages
        self.number.placeholder = f"1 to {pages}"

    async def on_submit(self, interaction: discord.Interaction) -> None:
        try:
            page = int(str(self.number.value).strip())
        except ValueError:
            await interaction.response.send_message(f"❌ Enter a page number from 1 to {self.pages}.", ephemeral=True)
            return
        self.gallery.page = min(max(page, 1), self.pages) - 1
        await self.gallery.show(interaction)


class SkinGalleryView(discord.ui.View):
    def __init__(self, owner_id: int, kind: str = "unmatched"):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.owner_id = owner_id
        self.kind = kind
        self.page = 0

    async def _render(self) -> tuple[discord.Embed, discord.File]:
        entries = await _entries(self.kind)
        page_size = _page_size(self.kind)
        pages = max(1, -(-len(entries) // page_size))
        self.page = min(self.page, pages - 1)
        first_number = self.page * page_size + 1
        chunk = entries[self.page * page_size:(self.page + 1) * page_size]
        if self.kind in ("matched", "compare"):
            await asyncio.gather(*(asyncio.to_thread(ba.ensure_composite, path) for _, _, _, images in chunk for path in images))
        if self.kind == "compare":
            chunk = await _fetch_faces(chunk)

        self.clear_items()
        self.add_item(KindSelect(self.kind))
        row = 1
        if self.kind in AVATAR_KINDS and chunk:
            self.add_item(CopyIdSelect(chunk, first_number))
            row = 2
        prev = discord.ui.Button(label="◀ Prev", row=row, disabled=self.page == 0)
        prev.callback = self._turn(-1)
        indicator = discord.ui.Button(label=f"Page {self.page + 1}/{pages}", row=row, style=discord.ButtonStyle.primary, disabled=pages == 1)
        indicator.callback = self._ask_page(pages)
        nxt = discord.ui.Button(label="Next ▶", row=row, disabled=self.page >= pages - 1)
        nxt.callback = self._turn(1)
        for item in (prev, indicator, nxt):
            self.add_item(item)

        label, desc = KINDS[self.kind][:2]
        embed = discord.Embed(title=f"{label} ({len(entries)})", description=desc if chunk else "Nothing to show here.", color=discord.Color.blurple())
        embed.set_image(url=f"attachment://{SHEET_ATTACHMENT}")
        if pages > 1:
            embed.set_footer(text="Click the page number to jump to any page.")
        return embed, _sheet(self.kind, chunk, first_number)

    def _turn(self, step: int):
        async def callback(interaction: discord.Interaction) -> None:
            self.page += step
            await self.show(interaction)
        return callback

    def _ask_page(self, pages: int):
        async def callback(interaction: discord.Interaction) -> None:
            await interaction.response.send_modal(GoToPageModal(self, pages))
        return callback

    async def show(self, interaction: discord.Interaction) -> None:
        await interaction.response.defer()  # building the sheet reads many images
        embed, sheet = await self._render()
        await interaction.edit_original_response(embed=embed, view=self, attachments=[sheet])

    async def start(self, interaction: discord.Interaction) -> None:
        await interaction.response.defer(ephemeral=True)
        embed, sheet = await self._render()
        await interaction.followup.send(embed=embed, view=self, file=sheet, ephemeral=True)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message("❌ This isn't your gallery. Run `/avatarskins` yourself.", ephemeral=True)
            return False
        return True
