"""
/invasionattendance: who joined each of the last invasions (an alliance's, or the whole guild's on /sync servers) and who missed them.
"""
from __future__ import annotations

import discord

import database
from views.invasions_view import _title, _when
from views.stats_view import VIEW_TIMEOUT_SECONDS

MARKS = {True: "✅", False: "❌", None: "➖"}
PAGE_SIZE = 12


class AttendanceView(discord.ui.View):
    def __init__(self, guild_id: int, alliances: list[str], alliance: str | None, count: int, label: str):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.guild_id = guild_id
        self.alliances = alliances[:25]
        self.alliance = alliance  # None = the guild's own members (no sweep)
        self.label = label
        self.count = count
        self.page = 0
        self.missed_only = True
        self.data: dict = {"invasions": [], "players": []}
        self.message: discord.Message | None = None

    async def load(self) -> None:
        self.data = await database.get_invasion_attendance(self.guild_id, self.alliance, self.count)
        self.page = 0
        self._rebuild()

    def _players(self) -> list[tuple[int, dict]]:
        """Players with their miss count, most misses first; only those who joined none when `missed_only`."""
        rows = [(sum(1 for f in p["flags"] if f is False), p) for p in self.data["players"]]
        rows.sort(key=lambda t: (-t[0], t[1]["name"].lower()))
        return [r for r in rows if r[0] and True not in r[1]["flags"]] if self.missed_only else rows

    def _pages(self) -> int:
        return max(1, -(-len(self._players()) // PAGE_SIZE))

    def _rebuild(self) -> None:
        self.clear_items()
        if len(self.alliances) > 1:
            self.add_item(AllianceSelect(self.alliances, self.alliance))
        if self.data["invasions"]:
            pages = self._pages()
            self.add_item(PageButton("◀", -1, disabled=self.page <= 0))
            self.add_item(PageButton("▶", 1, disabled=self.page >= pages - 1))
            self.add_item(ToggleButton(self.missed_only))

    def embed(self) -> discord.Embed:
        invasions = self.data["invasions"]
        players = self.data["players"]
        embed = discord.Embed(title=f"📋 Invasion attendance — {self.label}", color=discord.Color.orange())
        if not invasions:
            embed.description = "No invasions stored for this alliance yet. They come from `/sync` files and `/uploadinvasion`."
            return embed

        rows = []
        for n, inv in enumerate(invasions):
            eligible = [p for p in players if p["flags"][n] is not None]
            joined = sum(1 for p in eligible if p["flags"][n])
            rows.append(f"`{n + 1}.` `{_when(inv)}` **{_title(inv)}** — {joined}/{len(eligible)}")
        embed.add_field(name="Invasions (newest first)", value="\n".join(rows)[:1024], inline=False)

        shown = self._players()
        pages = self._pages()
        self.page = min(self.page, pages - 1)
        chunk = shown[self.page * PAGE_SIZE:(self.page + 1) * PAGE_SIZE]
        if chunk:
            lines = [
                f"**{p['name']}** — {sum(1 for f in p['flags'] if f)}/{sum(1 for f in p['flags'] if f is not None)}\n"
                f"{''.join(MARKS[f] for f in p['flags'])}"
                for _, p in chunk
            ]
            title = "Missed every invasion" if self.missed_only else "Players, most misses first"
            embed.add_field(name=f"{title} ({len(shown)})", value="\n".join(lines)[:1024], inline=False)
        elif players:
            embed.add_field(name="Missed every invasion", value="Nobody missed them all. 🎉", inline=False)
        else:
            embed.add_field(name="Roster", value="No current members stored for this alliance.", inline=False)
        perfect = sum(1 for p in players if False not in p["flags"])
        embed.set_footer(text=f"Page {self.page + 1}/{pages} · {perfect} of {len(players)} members missed none · "
                              "✅ joined ❌ missed ➖ not in the alliance yet. Marks follow the invasions above.")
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
        view: AttendanceView = self.view
        view.alliance = view.label = self.values[0]
        await view.load()
        await view.render(interaction)


class PageButton(discord.ui.Button):
    def __init__(self, label: str, step: int, disabled: bool):
        super().__init__(label=label, style=discord.ButtonStyle.secondary, row=1, disabled=disabled)
        self.step = step

    async def callback(self, interaction: discord.Interaction):
        view: AttendanceView = self.view
        view.page += self.step
        await view.render(interaction)


class ToggleButton(discord.ui.Button):
    def __init__(self, missed_only: bool):
        super().__init__(label="Show everyone" if missed_only else "Only who missed all", row=1,
                         style=discord.ButtonStyle.primary)

    async def callback(self, interaction: discord.Interaction):
        view: AttendanceView = self.view
        view.missed_only = not view.missed_only
        view.page = 0
        await view.render(interaction)
