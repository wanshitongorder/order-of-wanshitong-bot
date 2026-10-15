"""
Copy-names buttons on the weekly report (joined / left) and on /inactives: reply privately with the names in a code block.
"""
from __future__ import annotations

import discord

import database

MAX_CHARS = 1900  # a message holds 2000, minus the code fence and the note
KIND_LABELS = {"joined": "joined", "left": "left"}


def names_message(names: list[str], what: str) -> str:
    """The names one per line in a code block (tap to copy), cut to fit a message with a note saying how many are left out."""
    if not names:
        return f"Nobody {what}."
    shown: list[str] = []
    size = 0
    for name in names:
        if size + len(name) + 1 > MAX_CHARS:
            break
        shown.append(name)
        size += len(name) + 1
    note = f"\n…and {len(names) - len(shown)} more not shown." if len(shown) < len(names) else ""
    return f"**{len(names)} {what}**\n```\n" + "\n".join(shown) + f"\n```{note}"


class CopyNamesButton(
    discord.ui.DynamicItem[discord.ui.Button], template=r"rc:(?P<kind>joined|left):(?P<report>\d+)",
):
    """Persistent: the custom_id carries the report, so it keeps working after a restart."""

    def __init__(self, kind: str, report_id: int):
        super().__init__(
            discord.ui.Button(
                label=f"Copy {KIND_LABELS[kind]}", emoji="📋", style=discord.ButtonStyle.secondary,
                custom_id=f"rc:{kind}:{report_id}",
            ),
        )
        self.kind = kind
        self.report_id = report_id

    @classmethod
    async def from_custom_id(cls, interaction: discord.Interaction, item: discord.ui.Button, match):
        return cls(match["kind"], int(match["report"]))

    async def callback(self, interaction: discord.Interaction):
        changes = await database.get_roster_report_changes(self.report_id)
        names = [c["player_name"] for c in changes if c["kind"] == self.kind]
        await interaction.response.send_message(names_message(names, KIND_LABELS[self.kind]), ephemeral=True)


ROSTER_BUTTONS = (CopyNamesButton,)  # register with bot.add_dynamic_items


def copy_view(report_id: int, changes: list[dict]) -> discord.ui.View | None:
    """A view with a copy button for each kind that has entries, or None when there are no changes."""
    kinds = [k for k in KIND_LABELS if any(c["kind"] == k for c in changes)]
    if not kinds:
        return None
    view = discord.ui.View(timeout=None)
    for kind in kinds:
        view.add_item(CopyNamesButton(kind, report_id))
    return view
