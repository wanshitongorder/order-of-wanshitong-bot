"""
/reportpanel: lets an admin choose the channel for the weekly report of recovering and inactive players: one per alliance in
the special guilds, a single one for the whole guild elsewhere.
"""
from __future__ import annotations

import discord

import database
from views.stats_view import VIEW_TIMEOUT_SECONDS


class ObservedSettingsView(discord.ui.View):
    def __init__(self, guild: discord.Guild, alliances: list[str]):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.guild = guild
        self.alliances = alliances[:25]
        self.single = not self.alliances  # one channel for the whole guild, stored under the empty alliance name
        self.alliance = "" if self.single else self.alliances[0]
        self.channels: dict[str, dict] = {}
        self.message: discord.Message | None = None

    async def load(self) -> None:
        self.channels = await database.get_observed_channels(self.guild.id)
        self.clear_items()
        if not self.single:
            self.add_item(AllianceSelect(self.alliances, self.alliance))
        self.add_item(ChannelPick(self.alliance))
        self.add_item(ClearButton(disabled=self.alliance not in self.channels, single=self.single))

    async def build_embed(self) -> discord.Embed:
        embed = discord.Embed(
            title="👁️ Observed players — report channels",
            description="Once a week, each alliance's recovering and inactive players, and who joined or left it, are posted to the "
                        "channel chosen here. Nothing is posted for an alliance without a channel or with nothing to list.",
            color=discord.Color.orange(),
        )
        if self.single:
            target = self.channels.get("")
            channel = self.guild.get_channel(target["channel_id"]) if target else None
            where = channel.mention if channel else ("⚠️ channel missing" if target else "— not set")
            embed.description = (
                "Once a week, this server's recovering and inactive players are posted to the channel chosen here. "
                "Nothing is posted without a channel or without anyone flagged."
            )
            embed.add_field(name="Report channel", value=where, inline=False)
            return embed
        lines = []
        for name in self.alliances:
            target = self.channels.get(name)
            channel = self.guild.get_channel(target["channel_id"]) if target else None
            where = channel.mention if channel else ("⚠️ channel missing" if target else "— not set")
            lines.append(f"**{name}**: {where}")
        embed.add_field(name="Alliances", value="\n".join(lines)[:1024], inline=False)
        embed.set_footer(text=f"Selected: {self.alliance}. Pick a channel below to set it.")
        return embed

    async def refresh(self, interaction: discord.Interaction) -> None:
        await self.load()
        await interaction.response.edit_message(embed=await self.build_embed(), view=self)

    async def on_timeout(self) -> None:
        for item in self.children:
            item.disabled = True
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass


class AllianceSelect(discord.ui.Select):
    def __init__(self, alliances: list[str], current: str):
        options = [discord.SelectOption(label=a[:100], value=a, default=a == current) for a in alliances]
        super().__init__(placeholder="Alliance", options=options, row=0)

    async def callback(self, interaction: discord.Interaction):
        view: ObservedSettingsView = self.view
        view.alliance = self.values[0]
        await view.refresh(interaction)


class ChannelPick(discord.ui.ChannelSelect):
    def __init__(self, alliance: str):
        super().__init__(
            placeholder=f"Report channel for {alliance}"[:150] if alliance else "Report channel", channel_types=[discord.ChannelType.text], row=1,
        )

    async def callback(self, interaction: discord.Interaction):
        view: ObservedSettingsView = self.view
        channel = view.guild.get_channel(self.values[0].id)
        me = view.guild.me
        if channel is None or not channel.permissions_for(me).send_messages or not channel.permissions_for(me).embed_links:
            await interaction.response.send_message(
                "❌ I need **Send Messages** and **Embed Links** in that channel.", ephemeral=True
            )
            return
        await database.set_observed_channel(view.guild.id, view.alliance, channel.id)
        await view.refresh(interaction)


class ClearButton(discord.ui.Button):
    def __init__(self, disabled: bool, single: bool):
        super().__init__(label="Clear the channel" if single else "Clear this alliance's channel", style=discord.ButtonStyle.danger, row=2, disabled=disabled)

    async def callback(self, interaction: discord.Interaction):
        view: ObservedSettingsView = self.view
        await database.set_observed_channel(view.guild.id, view.alliance, None)
        await view.refresh(interaction)
