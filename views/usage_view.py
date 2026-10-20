"""
/botusage: how often each slash command was used and how each OCR reader did on uploads (ok, suspicious, error) over the last
7, 30 or 90 days, with the newest reader errors. For the bot owner's server only.
"""
from __future__ import annotations

import logging

import discord

import database
from views.stats_view import VIEW_TIMEOUT_SECONDS

logger = logging.getLogger("arc-alliance-bot")

PERIODS = (7, 30, 90)
COMMAND_LINES = 15
FIELD_LIMIT = 1024  # Discord's embed field value limit


class UsageView(discord.ui.View):
    def __init__(self, owner_id: int, days: int = 30):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.owner_id = owner_id
        self.days = days
        self.message: discord.Message | None = None
        select = discord.ui.Select(
            placeholder="Period",
            options=[discord.SelectOption(label=f"Last {d} days", value=str(d), default=(d == days)) for d in PERIODS],
        )
        select.callback = self._pick(select)
        self.add_item(select)

    async def embed(self) -> discord.Embed:
        data = await database.get_usage_summary(self.days)
        embed = discord.Embed(title=f"Bot usage, last {self.days} days", color=discord.Color.blurple())
        commands = data["commands"]
        lines = [f"`/{name}` — {count}" for name, count in commands[:COMMAND_LINES]]
        if len(commands) > COMMAND_LINES:
            lines.append(f"…and {len(commands) - COMMAND_LINES} more commands")
        total = sum(count for _, count in commands)
        embed.add_field(name=f"Commands ({total} uses)", value="\n".join(lines)[:FIELD_LIMIT] or "No commands used yet.", inline=False)
        readers = data["readers"]
        reader_lines = [
            f"**{reader}** — ✅ {o.get('ok', 0)} · ⚠️ {o.get('suspicious', 0)} · ❌ {o.get('error', 0)}"
            for reader, o in sorted(readers.items())
        ]
        embed.add_field(
            name="OCR readers (ok · suspicious · error)",
            value="\n".join(reader_lines)[:FIELD_LIMIT] or "No uploads read yet.", inline=False)
        if data["errors"]:
            errors = [f"<t:{e['created_at']}:R> **{e['reader']}** (/{e['command']}): {e['error'] or 'no message'}" for e in data["errors"]]
            embed.add_field(name="Latest reader errors", value="\n".join(errors)[:FIELD_LIMIT], inline=False)
        embed.set_footer(text="Counted from when this logging was added; entries older than 180 days are deleted")
        return embed

    def _pick(self, select: discord.ui.Select):
        async def callback(interaction: discord.Interaction) -> None:
            fresh = UsageView(self.owner_id, int(select.values[0]))
            fresh.message = self.message
            await interaction.response.edit_message(embed=await fresh.embed(), view=fresh)
            self.stop()
        return callback

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message("❌ This isn't your report. Run `/botusage` yourself.", ephemeral=True)
            return False
        return True

    async def on_timeout(self) -> None:
        if self.message:
            try:
                await self.message.edit(view=None)
            except discord.HTTPException:
                pass

    async def start(self, interaction: discord.Interaction) -> None:
        """Send the report as the reply to an already deferred interaction."""
        self.message = await interaction.followup.send(embed=await self.embed(), view=self, ephemeral=True)
