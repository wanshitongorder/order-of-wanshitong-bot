"""
/inputinvasion: the invasion form with the rows typed in by hand (one `name, damage` line per player), every guild; the
special guilds get a button to read them from Invasion Rankings screenshots instead. Everything after the rows (boss, date,
name resolving, the checks against stored data, saving) is shared with InvasionUploadView; the result carries an Undo button.
"""
from __future__ import annotations

import re

import discord

import database
from utils import invasion_reader
from views.invasion_upload_view import UPLOAD_LIMIT, InvasionUploadView

MAX_TEXT = 4000  # Discord's limit for a text input
LINE = re.compile(r"^\s*(?P<name>.+?)\s*(?:[,;:=\t]|\s)\s*(?P<score>\d[\d.,_]*)\s*$")


def parse_lines(text: str) -> tuple[list[dict], list[str]]:
    """Rows ({rank, name, score}, highest damage first) and the lines that couldn't be read. A line is the player's name
    and a number after a comma, colon, tab or space; thousands separators in the number are fine.
    """
    entries, bad = [], []
    for raw in text.splitlines():
        if not raw.strip():
            continue
        m = LINE.match(raw)
        digits = re.sub(r"\D", "", m["score"]) if m else ""
        if not m or not digits or int(digits) <= 0:
            bad.append(raw.strip())
            continue
        entries.append({"name": m["name"].strip(), "score": int(digits)})
    entries.sort(key=lambda e: -e["score"])
    return [{"rank": i, **e} for i, e in enumerate(entries, start=1)], bad


class PlayersModal(discord.ui.Modal, title="Players and damage"):
    def __init__(self, form: "InvasionInputView"):
        super().__init__()
        self.form = form
        self.text = discord.ui.TextInput(
            label="One player per line: name, damage", style=discord.TextStyle.paragraph, default=form.text or None,
            placeholder="Aang, 12,345,678\nKatara, 9,800,000", min_length=3, max_length=MAX_TEXT,
        )
        self.add_item(self.text)

    async def on_submit(self, interaction: discord.Interaction) -> None:
        form = self.form
        rows, bad = parse_lines(self.text.value)
        if not rows:
            await interaction.response.send_message("❌ No line looked like `name, damage`. Try `Aang, 12345678`.", ephemeral=True)
            return
        form.text = self.text.value[:MAX_TEXT]
        form.page = rows
        form.pages, form.reports, form.notes = [], [], []  # typed rows replace any screenshots read before
        form.rows, form.warnings = await invasion_reader.assemble(form.guild_id, [rows], [], form.rows)
        if bad:
            form.warnings.append("Couldn't read these lines, so they were left out: " + "; ".join(f"`{b[:40]}`" for b in bad[:5]) + ("…" if len(bad) > 5 else ""))
        await form.refresh_checks()
        await interaction.response.edit_message(embed=form.embed(), view=form.rebuild())


class UndoView(discord.ui.View):
    def __init__(self, owner_id: int, guild_id: int, log_id: int):
        super().__init__(timeout=3600)
        self.owner_id, self.guild_id, self.log_id = owner_id, guild_id, log_id

    @discord.ui.button(label="Undo this entry", style=discord.ButtonStyle.danger)
    async def undo(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message("❌ Only the person who entered it can undo it.", ephemeral=True)
            return
        invasion = await database.undo_last_invasion_upload(self.guild_id, self.log_id)
        self.stop()
        if invasion:
            await interaction.response.edit_message(content="↩️ Entry undone, the invasion is back as it was.", embed=None, view=None)
        else:
            await interaction.response.send_message("❌ A newer upload exists, so this one can't be undone any more.", ephemeral=True)


class InvasionInputView(InvasionUploadView):
    """The invasion form with typed rows. `screenshots` (special guilds) adds a button that reads them from Invasion
    Rankings screenshots instead; either source replaces the other.
    """

    command_name = "/inputinvasion"

    def __init__(self, owner_id: int, guild_id: int, screenshots: bool = False):
        self.screenshots = screenshots
        self.text = ""  # what was typed, shown again when the pop-up is reopened
        self.page: list[dict] = []
        super().__init__(owner_id, guild_id)

    @property
    def has_source(self) -> bool:
        return bool(self.rows)

    def source_buttons(self) -> list[discord.ui.Button]:
        typed = discord.ui.Button(
            label="Edit players" if self.page else "Enter players" if self.rows else "Enter players (start here)", row=3,
            style=discord.ButtonStyle.secondary if self.rows else discord.ButtonStyle.primary,
        )

        async def open_modal(interaction: discord.Interaction) -> None:
            await interaction.response.send_modal(PlayersModal(self))

        typed.callback = open_modal
        buttons = [typed]
        if self.screenshots:
            shots = super().source_button()
            shots.label = "Add screenshots"
            shots.style = discord.ButtonStyle.secondary
            buttons.append(shots)
        return buttons

    async def add_attachments(self, attachments: list[discord.Attachment]) -> str | None:
        typed_rows = self.rows if self.page else None
        if typed_rows is not None:  # typed rows are replaced by the screenshots, and come back if reading fails
            self.rows = []
        error = await super().add_attachments(attachments)
        if error and typed_rows is not None:
            self.rows = typed_rows
        elif not error:
            self.text, self.page = "", []
        return error

    def empty_hint(self) -> str:
        hint = ("No players yet. Press **Enter players** and type one line per player: name, then damage. "
                "Names are matched to the players the bot already knows (from `/sync` or the daily sync).")
        if self.screenshots:
            hint += f" Or press **Add screenshots** to read the Invasion Rankings images (up to {UPLOAD_LIMIT} at a time)."
        return hint

    def source_summary(self) -> str:
        return super().source_summary() if self.pages else f"{len(self.rows)} player(s) entered"

    def result_view(self, summary: dict) -> discord.ui.View | None:
        return UndoView(self.owner_id, self.guild_id, summary["log_id"])

    async def start(self, interaction: discord.Interaction) -> None:
        if not await database.list_guild_player_names(self.guild_id):
            await interaction.followup.send(
                "❌ No players are stored for this server yet. Run `/sync` or `/setup` first so names can be matched.", ephemeral=True)
            return
        await super().start(interaction)
