"""
/inactives: the recovering (power dropped) and inactive (no movement for 2+ weeks) players, per alliance or for the whole
guild on /sync servers.
"""
from __future__ import annotations

import discord

import database
from events.observed import KIND_LABELS, entry_line
from views.roster_copy import names_message
from views.stats_view import VIEW_TIMEOUT_SECONDS

PAGE_SIZE = 12
KINDS = ("recovering", "inactive")


class InactivesView(discord.ui.View):
    def __init__(self, guild_id: int, alliances: list[str], alliance: str | None, label: str):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.guild_id = guild_id
        self.alliances = alliances[:25]
        self.alliance = alliance  # None = every flagged player of the guild (no sweep)
        self.label = label
        self.kind = KINDS[1]  # inactive first
        self.page = 0
        self.entries: list[dict] = []
        self.message: discord.Message | None = None

    async def load(self) -> None:
        self.entries = await database.compute_player_watch(self.guild_id, self.alliance, swept=self.alliance is not None)
        self.page = 0
        self._rebuild()

    def _shown(self) -> list[dict]:
        return [e for e in self.entries if e["kind"] == self.kind]

    def _pages(self) -> int:
        return max(1, -(-len(self._shown()) // PAGE_SIZE))

    def _rebuild(self) -> None:
        self.clear_items()
        if len(self.alliances) > 1:
            self.add_item(AllianceSelect(self.alliances, self.alliance))
        self.add_item(PageButton("◀", -1, disabled=self.page <= 0))
        self.add_item(PageButton("▶", 1, disabled=self.page >= self._pages() - 1))
        other = KINDS[1] if self.kind == KINDS[0] else KINDS[0]
        self.add_item(KindButton(f"Show {KIND_LABELS[other].split(' ', 1)[1].lower()}"))
        self.add_item(CopyButton(disabled=not self._shown()))

    def embed(self) -> discord.Embed:
        embed = discord.Embed(title=f"💤 Inactives — {self.label}", color=discord.Color.orange())
        counts = {k: sum(1 for e in self.entries if e["kind"] == k) for k in KINDS}
        shown = self._shown()
        self.page = min(self.page, self._pages() - 1)
        chunk = shown[self.page * PAGE_SIZE:(self.page + 1) * PAGE_SIZE]
        name = f"{KIND_LABELS[self.kind]} ({len(shown)})"
        if chunk:
            embed.add_field(name=name, value="\n".join(entry_line(e) for e in chunk)[:1024], inline=False)
        else:
            embed.add_field(name=name, value="Nobody right now.", inline=False)
        embed.set_footer(text=(
            f"Page {self.page + 1}/{self._pages()} · {counts['recovering']} recovering, {counts['inactive']} inactive. "
            "Recovering clears once power is back above its old peak; inactive means power, resources and PVP points "
            "unchanged for 2+ weeks."
        ))
        return embed

    async def render(self, interaction: discord.Interaction) -> None:
        self._rebuild()
        await interaction.response.edit_message(embed=self.embed(), view=self)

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
        view: InactivesView = self.view
        view.alliance = view.label = self.values[0]
        await view.load()
        await view.render(interaction)


class PageButton(discord.ui.Button):
    def __init__(self, label: str, step: int, disabled: bool):
        super().__init__(label=label, style=discord.ButtonStyle.secondary, row=1, disabled=disabled)
        self.step = step

    async def callback(self, interaction: discord.Interaction):
        view: InactivesView = self.view
        view.page += self.step
        await view.render(interaction)


class CopyButton(discord.ui.Button):
    def __init__(self, disabled: bool):
        super().__init__(label="Copy names", emoji="📋", style=discord.ButtonStyle.secondary, row=1, disabled=disabled)

    async def callback(self, interaction: discord.Interaction):
        view: InactivesView = self.view
        names = [e["name"] for e in view._shown()]
        await interaction.response.send_message(names_message(names, view.kind), ephemeral=True)


class KindButton(discord.ui.Button):
    def __init__(self, label: str):
        super().__init__(label=label, style=discord.ButtonStyle.primary, row=1)

    async def callback(self, interaction: discord.Interaction):
        view: InactivesView = self.view
        view.kind = KINDS[1] if view.kind == KINDS[0] else KINDS[0]
        view.page = 0
        await view.render(interaction)
