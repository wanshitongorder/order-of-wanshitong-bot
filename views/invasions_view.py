"""
/invasions: the stored invasions of each alliance of the server with their times, and the damage ranking of one invasion.
"""
from __future__ import annotations

import logging
import re
from pathlib import Path

import discord

import database
from views.stats_view import VIEW_TIMEOUT_SECONDS

logger = logging.getLogger("arc-alliance-bot")

ICON_DIR = Path(__file__).resolve().parent.parent / "assets" / "images" / "events" / "invasion"
ICON_FILES = {  # boss name with only letters, lowercase -> file in ICON_DIR
    "dragoneel": "DragonEel.png",
    "heibai": "HeiBei.png",
    "heibei": "HeiBei.png",
    "wanshitong": "WanShiTong.png",
    "generaloldiron": "GeneralOldIron.png",
    "goatgorilla": "Goatgorilla.png",
}
ALL = "*"  # value of the "all alliances" option
LIST_LIMIT = 25  # a select menu holds at most 25 options
RANKING_LINES = 20


def boss_icon(boss: str | None) -> discord.File | None:
    """The boss's icon as an attachment named like its file, or None when there is none."""
    name = ICON_FILES.get(re.sub(r"[^a-z]", "", (boss or "").lower()))
    if name is None or not (ICON_DIR / name).is_file():
        return None
    return discord.File(ICON_DIR / name, filename=name)


def _title(inv: dict) -> str:
    level = f" L{inv['level']}" if inv.get("level") else ""
    return f"{inv.get('boss') or 'Unknown boss'} — {inv.get('difficulty') or '?'}{level}"


def _when(inv: dict) -> str:
    return (inv.get("date_utc") or "unknown time").replace("T", " ")[:16]


class InvasionsView(discord.ui.View):
    def __init__(self, guild_id: int, alliances: list[str], alliance: str | None):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.guild_id = guild_id
        self.alliances = alliances[:24]
        self.alliance = alliance  # None = every alliance
        self.invasions: list[dict] = []
        self.selected: dict | None = None
        self.message: discord.Message | None = None

    async def load(self) -> None:
        self.invasions = await database.get_invasion_list(self.guild_id, self.alliance, LIST_LIMIT)
        self.selected = None
        self._rebuild()

    def _rebuild(self) -> None:
        self.clear_items()
        if self.alliances:
            self.add_item(AllianceSelect(self.alliances, self.alliance))
        if self.invasions:
            self.add_item(InvasionSelect(self.invasions, self.selected["invasion_id"] if self.selected else None))
        if self.selected:
            self.add_item(BackButton())

    async def list_embed(self) -> discord.Embed:
        scope = self.alliance or "all alliances"
        embed = discord.Embed(title=f"⚔️ Invasions — {scope}", color=discord.Color.orange())
        if not self.invasions:
            embed.description = "No invasions stored yet. They come from `/sync` files and `/uploadinvasion`."
            return embed
        lines = []
        for inv in self.invasions:
            where = f" · {inv['alliance']}" if inv.get("alliance") and not self.alliance else ""
            total = f" · {inv['total_damage']:,} dmg" if inv.get("total_damage") else ""
            lines.append(f"`{_when(inv)}` **{_title(inv)}**{where}{total}")
        embed.description = "\n".join(lines)[:4096]
        embed.set_footer(text=f"Newest {len(self.invasions)} shown (times in UTC). Pick one below for its ranking.")
        return embed

    async def detail_embed(self, inv: dict) -> discord.Embed:
        embed = discord.Embed(title=f"⚔️ {_title(inv)}", color=discord.Color.orange())
        embed.add_field(name="When (UTC)", value=_when(inv), inline=True)
        embed.add_field(name="Alliance", value=inv.get("alliance") or "unknown", inline=True)
        embed.add_field(name="Players", value=str(inv.get("participants") or "—"), inline=True)
        if inv.get("total_damage"):
            embed.add_field(name="Total damage", value=f"{inv['total_damage']:,}", inline=True)
        ranking = await database.get_invasion_ranking(self.guild_id, inv["invasion_id"])
        if ranking:
            medals = {1: "🥇", 2: "🥈", 3: "🥉"}
            lines = [
                f"{medals.get(n, f'`{n}.`')} **{r['name']}** — {r['damage']:,}"
                for n, r in enumerate(ranking[:RANKING_LINES], 1) if r["damage"] is not None
            ]
            if len(ranking) > RANKING_LINES:
                lines.append(f"…and {len(ranking) - RANKING_LINES} more")
            embed.add_field(name="Damage ranking", value="\n".join(lines)[:1024] or "—", inline=False)
        return embed

    async def render(self, interaction: discord.Interaction) -> None:
        """Edit the message to the list or the selected invasion, swapping the boss icon."""
        self._rebuild()
        icon = boss_icon(self.selected.get("boss")) if self.selected else None
        embed = await (self.detail_embed(self.selected) if self.selected else self.list_embed())
        if icon:
            embed.set_thumbnail(url=f"attachment://{icon.filename}")
        await interaction.response.edit_message(embed=embed, view=self, attachments=[icon] if icon else [])

    async def on_timeout(self) -> None:
        for item in self.children:
            item.disabled = True
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass


class AllianceSelect(discord.ui.Select):
    def __init__(self, alliances: list[str], current: str | None):
        options = [discord.SelectOption(label="All alliances", value=ALL, default=current is None)]
        options += [discord.SelectOption(label=a[:100], value=a, default=a == current) for a in alliances]
        super().__init__(placeholder="Alliance", options=options, row=0)

    async def callback(self, interaction: discord.Interaction):
        view: InvasionsView = self.view
        view.alliance = None if self.values[0] == ALL else self.values[0]
        await view.load()
        await view.render(interaction)


class InvasionSelect(discord.ui.Select):
    def __init__(self, invasions: list[dict], current: str | None):
        options = [
            discord.SelectOption(
                label=f"{_when(inv)} · {inv.get('boss') or '?'}"[:100], value=inv["invasion_id"],
                description=(f"{inv.get('difficulty') or ''} · {inv['alliance']}" if inv.get("alliance") else inv.get("difficulty") or None),
                default=inv["invasion_id"] == current,
            )
            for inv in invasions[:LIST_LIMIT]
        ]
        super().__init__(placeholder="Pick an invasion for its ranking", options=options, row=1)

    async def callback(self, interaction: discord.Interaction):
        view: InvasionsView = self.view
        view.selected = next((i for i in view.invasions if i["invasion_id"] == self.values[0]), None)
        await view.render(interaction)


class BackButton(discord.ui.Button):
    def __init__(self):
        super().__init__(label="Back to the list", style=discord.ButtonStyle.secondary, row=2)

    async def callback(self, interaction: discord.Interaction):
        view: InvasionsView = self.view
        view.selected = None
        await view.render(interaction)
