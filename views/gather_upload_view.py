"""
/gathertimer: the Upload screenshots button on the panel. A guide explains how to get the Troop Management screen, a
file-upload pop-up takes the screenshots, and a confirmation shows the troops that were read (with a menu to pick one
troop per resource when several work the same one) before the timers are saved into gather_timers.
"""
from __future__ import annotations

import logging
from pathlib import Path

import discord

import database
from events.gather import RESOURCES, format_duration
from events.schedule import now_ms
from utils import troop_reader
from views.invasion_upload_view import IMAGE_TYPES, MAX_IMAGE_BYTES, UPLOAD_LIMIT

logger = logging.getLogger("wan-shi-tong-bot.gather_upload_view")

VIEW_TIMEOUT_SECONDS = 900
EXAMPLES = Path(__file__).resolve().parent.parent / "assets" / "images" / "reference" / "troop_management"
EXAMPLE_FILES = ("troop_side_list.png", "troop_management_top.png")
GUIDE = (
    "## 📷 Guide: set timers from screenshots\n"
    "1. While your troops are deployed, tap the **troop list on the right edge of the screen** (the one with the "
    "`5/5` counter on top). That opens **Troop Management**, which shows each troop's countdown.\n"
    "2. Take a screenshot.\n"
    "3. Scroll down until the next troops are showing and take another. Repeat until the last troop.\n"
    "4. Every screenshot must **overlap the one before it by at least one troop** (the same troop shows in both), "
    "or the times can't be lined up.\n"
    "5. Press **Choose screenshots** and upload them **in order, right after taking them**: the countdowns are read "
    "as of the moment you upload.\n"
    f"-# Up to {UPLOAD_LIMIT} screenshots. Only food, wood, stone and gold show here; airships stay manual."
)


async def send_guide(interaction: discord.Interaction, guild_id: int) -> None:
    """Ephemeral guide with the two example screenshots and the button that opens the upload pop-up."""
    files = [discord.File(EXAMPLES / name) for name in EXAMPLE_FILES if (EXAMPLES / name).exists()]
    await interaction.response.send_message(GUIDE, files=files, view=UploadGuideView(guild_id, interaction.user.id), ephemeral=True)


class UploadGuideView(discord.ui.View):
    def __init__(self, guild_id: int, user_id: int):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.guild_id = guild_id
        self.user_id = user_id

    @discord.ui.button(label="Choose screenshots", emoji="📷", style=discord.ButtonStyle.primary)
    async def choose(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(UploadModal(self.guild_id, self.user_id))


class UploadModal(discord.ui.Modal, title="Troop Management screenshots"):
    def __init__(self, guild_id: int, user_id: int):
        super().__init__()
        self.guild_id = guild_id
        self.user_id = user_id
        self.files = discord.ui.FileUpload(min_values=1, max_values=UPLOAD_LIMIT)
        self.add_item(discord.ui.Label(
            text="Screenshots, in scroll order",
            description="Each one overlaps the previous by at least one troop.",
            component=self.files,
        ))

    async def on_submit(self, interaction: discord.Interaction) -> None:
        await interaction.response.defer(ephemeral=True, thinking=True)
        base_ms = now_ms()
        try:
            error, troops, notes = await self._read(list(self.files.values), base_ms)
            screenshots = len(self.files.values)
        except Exception:
            logger.exception("Unexpected error reading Troop Management screenshots")
            error, troops, notes = "Something went wrong reading the screenshots. This has been logged.", [], []
            screenshots = 0
        if error:
            await interaction.followup.send(f"❌ {error}", ephemeral=True)
            return
        view = await ConfirmView.create(self.guild_id, self.user_id, troops, notes, screenshots, interaction.user.display_name)
        await interaction.followup.send(embed=view.embed(), view=view, ephemeral=True)

    async def _read(self, attachments: list[discord.Attachment], base_ms: int) -> tuple[str | None, list[dict], list[str]]:
        """Returns (error, troops, notes); the error is safe to show."""
        images = []
        for a in attachments:
            mime = (a.content_type or "").split(";")[0]
            if mime not in IMAGE_TYPES:
                return f"`{a.filename}` isn't a PNG, JPEG or WebP image.", [], []
            if a.size > MAX_IMAGE_BYTES:
                return f"`{a.filename}` is too large (max {MAX_IMAGE_BYTES // (1024 * 1024)} MB).", [], []
            try:
                images.append((await a.read(), mime))
            except discord.HTTPException:
                return "Couldn't download the attachments. Try again.", [], []
        screens, notes = [], []
        for number, (image, mime) in enumerate(images, start=1):
            try:
                troops, more = await troop_reader.read_troops(image, mime, self.guild_id)
            except troop_reader.TroopReadError as exc:
                return f"Screenshot {number}: {exc}", [], []
            screens.append(troops)
            notes += more
        merged, merge_notes = troop_reader.merge_screens(screens, base_ms)
        if not merged:
            return "No troop with a running timer was found. Is this the Troop Management screen?", [], []
        return None, merged, list(dict.fromkeys(notes + merge_notes))


def _describe(troop: dict) -> str:
    level = f"Lv.{troop['level']} " if troop["level"] else ""
    return f"{level}X {troop['x']} Y {troop['y']} · {format_duration(troop['seconds'])}"


class TroopSelect(discord.ui.Select):
    def __init__(self, view: "ConfirmView", resource: str, row: int):
        emoji, label = RESOURCES[resource]
        troops = view.by_resource[resource]
        super().__init__(
            placeholder=f"Which {label} troop sets the timer?", row=row,
            options=[
                discord.SelectOption(label=_describe(t), value=str(i), emoji=emoji, default=i == view.chosen[resource])
                for i, t in enumerate(troops)
            ],
        )
        self.confirm_view = view
        self.resource = resource

    async def callback(self, interaction: discord.Interaction):
        self.confirm_view.chosen[self.resource] = int(self.values[0])
        await interaction.response.edit_message(embed=self.confirm_view.embed(), view=self.confirm_view.rebuild())


class ConfirmView(discord.ui.View):
    """The detected troops; one timer per resource is saved, the soonest troop unless another is picked."""

    def __init__(self, guild_id: int, user_id: int, troops: list[dict], notes: list[str], existing: dict[str, dict],
                 screenshots: int = 0, user_name: str = ""):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.guild_id = guild_id
        self.user_id = user_id
        self.notes = notes
        self.screenshots = screenshots
        self.user_name = user_name
        self.existing = existing
        self.unknown = [t for t in troops if t["resource"] is None]  # a cut-off row whose node no screenshot showed
        self.by_resource = {
            r: sorted((t for t in troops if t["resource"] == r), key=lambda t: t["seconds"]) for r in RESOURCES
        }
        self.by_resource = {r: ts for r, ts in self.by_resource.items() if ts}
        self.chosen = {r: 0 for r in self.by_resource}  # sorted soonest first, so 0 is the default
        self.rebuild()

    @classmethod
    async def create(
        cls, guild_id: int, user_id: int, troops: list[dict], notes: list[str], screenshots: int, user_name: str
    ) -> "ConfirmView":
        return cls(guild_id, user_id, troops, notes, await database.get_gather_timers(guild_id, user_id), screenshots, user_name)

    def rebuild(self) -> "ConfirmView":
        self.clear_items()
        row = 0
        for resource, troops in self.by_resource.items():
            if len(troops) > 1:
                self.add_item(TroopSelect(self, resource, row))
                row += 1
        self.confirm.row = self.cancel.row = row
        self.add_item(self.confirm)
        self.add_item(self.cancel)
        self.confirm.disabled = not self.by_resource
        return self

    def embed(self) -> discord.Embed:
        embed = discord.Embed(title="Timers to set", color=discord.Color.gold())
        now = now_ms()
        for resource, troops in self.by_resource.items():
            emoji, label = RESOURCES[resource]
            lines = []
            for i, t in enumerate(troops):
                mark = "▶ " if len(troops) > 1 and i == self.chosen[resource] else ""
                lines.append(f"{mark}{_describe(t)} · <t:{t['ends_at_ms'] // 1000}:R>")
            old = self.existing.get(resource)
            if old and not old["notified"] and old["ends_at_ms"] > now:
                lines.append(f"*Replaces the timer ready <t:{old['ends_at_ms'] // 1000}:R>.*")
            embed.add_field(name=f"{emoji} {label}", value="\n".join(lines), inline=False)
        notes = list(self.notes)
        if self.unknown:
            coords = ", ".join(f"X {t['x']} Y {t['y']}" for t in self.unknown)
            notes.append(f"Couldn't tell which resource the troop at {coords} works (its node was cut off), so it was skipped.")
        if notes:
            embed.add_field(name="Notes", value="\n".join(f"• {n}" for n in notes)[:1024], inline=False)
        embed.set_footer(text="Times count from the moment you uploaded. Press Set timers to save.")
        return embed

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This isn't your upload.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Set timers", style=discord.ButtonStyle.success)
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
        lines = []
        for resource, index in self.chosen.items():
            troop = self.by_resource[resource][index]
            await database.set_gather_timer(
                self.guild_id, self.user_id, resource, troop["seconds"], troop["ends_at_ms"], interaction.channel_id)
            emoji, label = RESOURCES[resource]
            lines.append(f"{emoji} **{label}** ready <t:{troop['ends_at_ms'] // 1000}:R>")
        labels = ", ".join(RESOURCES[r][1] for r in self.chosen)
        await database.log_upload(
            self.guild_id, "gathertimer", self.user_id, self.user_name,
            f"Set {labels} timers from {self.screenshots} screenshot{'s' if self.screenshots != 1 else ''}")
        self.stop()
        await interaction.response.edit_message(
            content="✅ Timers set:\n" + "\n".join(lines) + "\nPress Refresh on your panel to see them.", embed=None, view=None)

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.secondary)
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.stop()
        await interaction.response.edit_message(content="Cancelled, nothing was changed.", embed=None, view=None)
