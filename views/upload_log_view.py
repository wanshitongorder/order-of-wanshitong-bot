"""
/uploadlog: who uploaded what and when with /uploadinvasion, /uploadplayerstats and the /gathertimer screenshot upload, and a button that undoes the latest
invasion upload.
"""
from __future__ import annotations

import logging

import discord

import database
from views.stats_view import VIEW_TIMEOUT_SECONDS

logger = logging.getLogger("arc-alliance-bot")

LOG_LIMIT = 15
KIND_LABELS = {"invasion": "🗡️ Invasion", "playerstats": "📈 Player stats", "gathertimer": "⏱️ Gatherer timers"}


def _line(entry: dict) -> str:
    text = f"{KIND_LABELS.get(entry['kind'], entry['kind'])} • <t:{entry['created_at']}:f> • {entry['user_name'] or 'unknown'}\n{entry['summary']}"
    if entry["undone_at"]:
        text = "~~" + text.replace("\n", "~~\n~~") + f"~~\n↩️ undone <t:{entry['undone_at']}:R>"
    return text


class UploadLogView(discord.ui.View):
    def __init__(self, owner_id: int, guild_id: int):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.owner_id = owner_id
        self.guild_id = guild_id
        self.message: discord.Message | None = None
        self.entries: list[dict] = []
        self.undoable: dict | None = None
        self.confirming = False

    async def refresh(self) -> None:
        self.entries = await database.get_upload_log(self.guild_id, LOG_LIMIT)
        self.undoable = await database.get_last_undoable_upload(self.guild_id)
        self._build_buttons()

    def embed(self, notice: str | None = None) -> discord.Embed:
        description = "\n\n".join(_line(e) for e in self.entries) or "No uploads have been logged yet."
        if self.confirming and self.undoable:
            description = (
                f"⚠️ Undo **{self.undoable['summary']}**?\nThe damage rows it replaced come back and players it added are removed. "
                "If a `/sync` changed this invasion after the upload, those changes are lost too.\n\n" + description
            )
        elif notice:
            description = notice + "\n\n" + description
        embed = discord.Embed(title="Upload log", description=description[:4096], color=discord.Color.blurple())
        embed.set_footer(text=f"Latest {LOG_LIMIT} uploads • only the latest invasion upload can be undone, the others can't")
        return embed

    def _build_buttons(self) -> None:
        self.clear_items()
        if self.confirming:
            confirm = discord.ui.Button(label="Yes, undo it", style=discord.ButtonStyle.danger)
            confirm.callback = self._undo
            back = discord.ui.Button(label="Keep it", style=discord.ButtonStyle.secondary)
            back.callback = self._back
            self.add_item(confirm)
            self.add_item(back)
            return
        undo = discord.ui.Button(
            label="Undo last invasion upload", style=discord.ButtonStyle.danger, emoji="↩️", disabled=self.undoable is None)
        undo.callback = self._ask
        self.add_item(undo)

    async def _ask(self, interaction: discord.Interaction) -> None:
        self.confirming = True
        await self.refresh()
        if self.undoable is None:
            self.confirming = False
            self._build_buttons()
        await interaction.response.edit_message(embed=self.embed(), view=self)

    async def _back(self, interaction: discord.Interaction) -> None:
        self.confirming = False
        await self.refresh()
        await interaction.response.edit_message(embed=self.embed(), view=self)

    async def _undo(self, interaction: discord.Interaction) -> None:
        target = self.undoable
        self.confirming = False
        invasion = await database.undo_last_invasion_upload(self.guild_id, target["id"]) if target else None
        await self.refresh()
        notice = f"✅ Undid the upload of **{target['summary']}**." if invasion else "❌ That upload is no longer the latest one, nothing was changed."
        await interaction.response.edit_message(embed=self.embed(notice), view=self)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message("❌ This isn't your log. Run `/uploadlog` yourself.", ephemeral=True)
            return False
        return True

    async def on_timeout(self) -> None:
        if self.message:
            try:
                await self.message.edit(view=None)
            except discord.HTTPException:
                pass

    async def start(self, interaction: discord.Interaction) -> None:
        """Send the log as the reply to an already deferred interaction."""
        await self.refresh()
        self.message = await interaction.followup.send(embed=self.embed(), view=self, ephemeral=True)
