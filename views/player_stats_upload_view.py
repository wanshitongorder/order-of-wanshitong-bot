"""
/uploadplayerstats: form for correcting players' PVP points and resources from profile screenshots. Screenshots are
added with the form's button (as often as needed); each is matched to a player (names the matcher isn't sure about are
picked from a list) and shows the numbers that were read next to the stored ones. Apply saves them as the player's
numbers for the latest week and keeps them until the source reports higher ones. Names picked by hand are remembered as
aliases.
"""
from __future__ import annotations

import asyncio
import logging

import discord

import database
from utils import name_history, name_match, profile_reader

logger = logging.getLogger("wan-shi-tong-bot.player_stats_upload_view")

VIEW_TIMEOUT_SECONDS = 900
IMAGE_TYPES = {"image/png", "image/jpeg", "image/webp"}
MAX_IMAGE_BYTES = 15 * 1024 * 1024
UPLOAD_LIMIT = 10  # Discord's file upload field takes at most 10 files per submit
MAX_ENTRIES = 30  # screenshots per form, to protect the free OCR quotas
MAX_SELECTS = 3  # name pickers shown at once; the next ones appear as these are answered
SKIP = "skip"
READ_DELAY = 1.0  # seconds between two screenshots (the OCR free plans rate limit bursts)


def _fmt(value) -> str:
    return "—" if value is None else f"{value:,}"


def _value_line(label: str, old, new) -> str:
    if new is None:
        return f"{label}: not read, unchanged ({_fmt(old)})"
    line = f"{label}: {_fmt(old)} → **{new:,}**"
    if old is not None and new < old:
        line += " ⚠️ lower than the stored number; the next sweep puts the source's higher one back"
    return line


class PlayerSelect(discord.ui.Select):
    def __init__(self, row: int, index: int, entry: dict):
        options = [
            discord.SelectOption(
                label=c["player_name"][:100], value=str(c["player_id"]),
                description=f"{round(c['ratio'] * 100)}% match" + (" · departed" if str(c.get("active")).lower() == "historical" else ""),
            )
            for c in entry["alternatives"][:24]
        ]
        options.append(discord.SelectOption(label="Skip this screenshot", value=SKIP, emoji="⏭️"))
        super().__init__(placeholder=f"Who is “{entry['read_name']}”?", options=options, min_values=1, max_values=1, row=row)
        self.index = index

    async def callback(self, interaction: discord.Interaction):
        view: PlayerStatsUploadView = self.view
        entry = view.entries[self.index]
        if self.values[0] == SKIP:
            entry["skipped"] = True
        else:
            player = next(c for c in entry["alternatives"] if str(c["player_id"]) == self.values[0])
            entry.update(player_id=player["player_id"], name=player["player_name"], status="confident", picked=True)
            entry["current"] = await database.get_player_latest_stats(view.guild_id, player["player_id"])
        await interaction.response.edit_message(embed=view.embed(), view=view.rebuild())


class AddScreenshotsModal(discord.ui.Modal, title="Add screenshots"):
    """File upload pop-up; it can be opened as often as needed, each batch is read and added to the list."""

    def __init__(self, form: "PlayerStatsUploadView"):
        super().__init__()
        self.form = form
        self.files = discord.ui.FileUpload(min_values=1, max_values=UPLOAD_LIMIT)
        self.add_item(discord.ui.Label(
            text="Player profile screenshots",
            description=f"One screenshot per player, up to {UPLOAD_LIMIT} at a time. Press Add screenshots again for more.",
            component=self.files,
        ))

    async def on_submit(self, interaction: discord.Interaction) -> None:
        form = self.form
        form.busy = True
        await interaction.response.edit_message(embed=form.embed(), view=form.rebuild())  # shows "reading", buttons off
        error = None
        try:
            error = await form.add_attachments(list(self.files.values))
        except Exception:
            logger.exception("Unexpected error reading profile screenshots")
            error = "Something went wrong reading the screenshots. This has been logged."
        finally:
            form.busy = False
        await interaction.edit_original_response(embed=form.embed(), view=form.rebuild())
        if error:
            await interaction.followup.send(f"❌ {error}", ephemeral=True)


class AddButton(discord.ui.Button):
    def __init__(self, first: bool):
        super().__init__(
            label="Add screenshots (start here)" if first else "Add screenshots", emoji="📷", row=3,
            style=discord.ButtonStyle.primary if first else discord.ButtonStyle.secondary,
        )

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.send_modal(AddScreenshotsModal(self.view))


class ApplyButton(discord.ui.Button):
    def __init__(self, disabled: bool):
        super().__init__(label="Apply", style=discord.ButtonStyle.success, row=3, disabled=disabled)

    async def callback(self, interaction: discord.Interaction):
        await self.view.apply(interaction)


class CancelButton(discord.ui.Button):
    def __init__(self):
        super().__init__(label="Cancel", style=discord.ButtonStyle.secondary, row=3)

    async def callback(self, interaction: discord.Interaction):
        self.view.stop()
        await interaction.response.edit_message(embed=discord.Embed(title="Cancelled", description="Nothing was saved.", color=discord.Color.light_grey()), view=None)


class PlayerStatsUploadView(discord.ui.View):
    def __init__(self, user_id: int, guild_id: int):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.user_id = user_id
        self.guild_id = guild_id
        self.entries: list[dict] = []
        self.notes: list[str] = []
        self.busy = False  # screenshots are being read: buttons are off
        self.message: discord.WebhookMessage | None = None
        self.rebuild()

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id == self.user_id:
            return True
        await interaction.response.send_message("❌ Only the admin who ran this command can use it.", ephemeral=True)
        return False

    async def add_attachments(self, attachments: list[discord.Attachment]) -> str | None:
        """Read each screenshot and match its name to a player; a problem with one ends up on its entry. Returns an
        error message (safe to show) when the batch couldn't be taken at all, else None.
        """
        if len(self.entries) + len(attachments) > MAX_ENTRIES:
            return f"At most {MAX_ENTRIES} screenshots per form ({len(self.entries)} added so far)."
        index = name_match.build_index(await database.list_guild_player_names(self.guild_id), await database.get_aliases(self.guild_id))
        for i, attachment in enumerate(attachments):
            entry: dict = {"filename": attachment.filename, "read_name": None, "name": None, "player_id": None, "status": "none", "alternatives": []}
            self.entries.append(entry)
            mime = (attachment.content_type or "").split(";")[0]
            if mime not in IMAGE_TYPES:
                entry["error"] = "that isn't a PNG, JPEG or WebP image."
                continue
            if attachment.size > MAX_IMAGE_BYTES:
                entry["error"] = "that image is too large (over 15 MB)."
                continue
            if i:
                await asyncio.sleep(READ_DELAY)
            try:
                profile, notes = await profile_reader.read_profile(await attachment.read(), mime, self.guild_id)
            except profile_reader.ProfileReadError as exc:
                entry["error"] = str(exc)
                continue
            except Exception:
                logger.exception("Unexpected error reading a profile screenshot")
                entry["error"] = "something went wrong reading it. This has been logged."
                continue
            self.notes.extend(n for n in notes if n not in self.notes)
            entry.update(power=profile.get("power"), pvp=profile.get("pvp_points"), resources=profile.get("resources"), read_name=profile.get("name"))
            if entry["pvp"] is None and entry["resources"] is None:
                entry["error"] = "neither the PVP points nor the resources could be read."
                continue
            if not entry["read_name"]:
                entry["error"] = "the player name could not be read."
                continue
            res = (await name_history.resolve_renames(
                self.guild_id, [entry["read_name"]], [name_match.match_row(entry["read_name"], index)], index))[0]
            entry.update(status=res["status"], player_id=res["player_id"], name=res["name"] or entry["read_name"], alternatives=res["alternatives"])
            if entry["player_id"]:
                entry["current"] = await database.get_player_latest_stats(self.guild_id, entry["player_id"])
        return None

    def _needs_pick(self, entry: dict) -> bool:
        return not entry.get("error") and not entry.get("player_id") and not entry.get("skipped")

    def _applicable(self) -> list[dict]:
        """Entries that will be saved; a player can appear once, the first screenshot of them wins."""
        seen, out = set(), []
        for e in self.entries:
            if e.get("player_id") and not e.get("skipped") and not e.get("error") and e["player_id"] not in seen:
                seen.add(e["player_id"])
                out.append(e)
        return out

    def embed(self) -> discord.Embed:
        if not self.entries:
            embed = discord.Embed(
                title="Player stats from screenshots",
                description="No screenshots yet. Press **Add screenshots** and upload the players' profile screenshots "
                            f"(name, power, PVP points, total gathered resources), up to {UPLOAD_LIMIT} at a time.",
                color=discord.Color.orange(),
            )
            if self.busy:
                embed.set_footer(text="⏳ Reading the screenshots, this takes a few seconds per image…")
            return embed
        saved = {id(e) for e in self._applicable()}
        lines = []
        for e in self.entries:
            if e.get("error"):
                lines.append(f"❌ `{e['filename']}`: {e['error']}")
            elif e.get("skipped"):
                lines.append(f"⏭️ **{e['read_name']}** skipped, not saved")
            elif e.get("player_id"):
                read = f" *(read “{e['read_name']}”)*" if e["read_name"] != e["name"] else ""
                current = e.get("current") or {}
                block = [f"✅ **{e['name']}**{read}", _value_line("PVP points", current.get("pvp_points"), e["pvp"]), _value_line("Resources", current.get("resources"), e["resources"])]
                if e.get("power") is not None:
                    block.append(f"Power read: {e['power']:,} (not saved)")
                if not current:
                    block.append("No record in the latest week yet; one is created.")
                if id(e) not in saved:
                    block.append("⚠️ This player is on an earlier screenshot; this one is ignored.")
                lines.append("\n".join(block))
            else:
                why = "choose the player below" if e["alternatives"] else "no player in this server looks like that name"
                lines.append(f"⚠️ **{e['read_name']}** — {why}")
        embed = discord.Embed(title="Player stats from screenshots", description="\n\n".join(lines)[:4096], color=discord.Color.orange())
        if self.notes:
            embed.add_field(name="Notes", value="\n".join(self.notes)[:1024], inline=False)
        footer = f"{len(self.entries)} screenshot(s) read • {len(saved)} will be saved"
        if self.busy:
            footer = "⏳ Reading the screenshots, this takes a few seconds per image…"
        embed.set_footer(text=footer)
        return embed

    def rebuild(self) -> "PlayerStatsUploadView":
        self.clear_items()
        pending = [(i, e) for i, e in enumerate(self.entries) if self._needs_pick(e) and e["alternatives"]]
        for row, (i, entry) in enumerate(pending[:MAX_SELECTS]):
            self.add_item(PlayerSelect(row, i, entry))
        self.add_item(AddButton(first=not self.entries))
        self.add_item(ApplyButton(disabled=not self._applicable() or bool(pending)))
        self.add_item(CancelButton())
        if self.busy:
            for item in self.children:
                item.disabled = True
        return self

    async def start(self, interaction: discord.Interaction) -> None:
        """Send the form as the reply to an already deferred interaction."""
        self.message = await interaction.followup.send(embed=self.embed(), view=self, ephemeral=True, wait=True)

    async def apply(self, interaction: discord.Interaction) -> None:
        await interaction.response.defer()
        done, aliases = [], []
        for e in self._applicable():
            week = await database.apply_stat_correction(self.guild_id, e["player_id"], e["name"], e["pvp"], e["resources"])
            parts = [p for p in (f"PVP {e['pvp']:,}" if e["pvp"] is not None else None, f"resources {e['resources']:,}" if e["resources"] is not None else None) if p]
            done.append(f"✅ **{e['name']}**: {', '.join(parts)}" + ("" if week else " *(saved; no week recorded yet)*"))
            if e.get("picked"):
                aliases.append((name_match.normalize(e["read_name"]), e["player_id"]))
        await database.save_aliases(self.guild_id, aliases, interaction.user.id)
        if done:
            await database.log_upload(
                self.guild_id, "playerstats", interaction.user.id, interaction.user.display_name,
                f"{len(done)} player(s): " + "; ".join(d.removeprefix("✅ ").replace("**", "") for d in done)[:500])
        self.stop()
        embed = discord.Embed(title="Saved", description="\n".join(done)[:4096] or "Nothing to save.", color=discord.Color.green())
        await interaction.edit_original_response(embed=embed, view=None)

    async def on_timeout(self) -> None:
        if self.message is not None:
            try:
                await self.message.edit(content="⌛ This form timed out; nothing was saved.", embed=None, view=None)
            except discord.HTTPException:
                pass
