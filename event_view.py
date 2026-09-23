"""
Interactive /event view: shows which ARC events are currently running (and
what's coming up next) for guild's configured server, using the scheduling 
engine in event_schedule.py.
"""
from __future__ import annotations

import logging

import discord

import database
from event_data import EVENTS, SERVERS
from event_schedule import (
    Server,
    create_context,
    get_chronicle_info,
    get_missing_pool_servers,
    get_server_pool,
    sort_events,
)
from stats_view import VIEW_TIMEOUT_SECONDS

logger = logging.getLogger("arc-alliance-bot")

MAX_ACTIVE_SHOWN = 10
MAX_UPCOMING_SHOWN = 8
CHRONICLE_LAST_DAY = 67


def _ts(epoch_ms: int, style: str = "R") -> str:
    """Discord timestamp tag from an epoch-ms value."""
    return f"<t:{epoch_ms // 1000}:{style}>"


def _field_value(lines: list[str], sep: str = "\n") -> str:
    """Join lines for an embed field, trimmed to Discord's 1024-char field-value limit."""
    value = sep.join(lines)
    if len(value) > 1024:
        value = value[:1000] + "\n…(truncated)"
    return value


async def build_event_embed(guild_id: int) -> discord.Embed:
    server_number = await database.get_server_number(guild_id)
    if server_number is None:
        return discord.Embed(
            title="Server not configured",
            description=(
                "This server hasn't been linked to an in-game world yet.\n"
                "Ask an officer to run `/setserver` with your alliance's server/state number first."
            ),
            color=discord.Color.orange(),
        )

    release_date = SERVERS.get(server_number)
    if release_date is None:
        return discord.Embed(
            title="Unknown server",
            description=(
                f"No release-date data for server **{server_number}**.\n"
                "This bot's event schedule data may need updating. Contact the bot administrator."
            ),
            color=discord.Color.orange(),
        )

    server = Server(id=server_number, release_date=release_date)
    ctx = create_context(server)
    ranked = sort_events(EVENTS, server, ctx=ctx)

    active = [(e, s) for e, s in ranked if s.is_active]
    upcoming = [(e, s) for e, s in ranked if not s.is_active and not s.is_disabled and not s.is_all_time and s.next_start is not None]
    all_time = [e for e, s in ranked if s.is_all_time]

    overview = await database.get_alliance_overview(guild_id)
    title_prefix = f"{overview['name']} — " if overview else ""

    embed = discord.Embed(
        title=f"📅 {title_prefix}Events — Server {server_number}",
        description=f"Server age: **{ctx.server_age} days**",
        color=discord.Color.blurple(),
    )

    if active:
        lines = []
        for event, status in active[:MAX_ACTIVE_SHOWN]:
            end_ts = ctx.now + status.remaining_time
            lines.append(f"**{event['name']}** — ends {_ts(end_ts)}\n*{event.get('description', '')}*")
        if len(active) > MAX_ACTIVE_SHOWN:
            lines.append(f"…and {len(active) - MAX_ACTIVE_SHOWN} more")
        embed.add_field(name="🟢 Active Now", value=_field_value(lines, sep="\n\n"), inline=False)
    else:
        embed.add_field(name="🟢 Active Now", value="No time-boxed events are running right now.", inline=False)

    if upcoming:
        lines = [f"**{event['name']}** — starts {_ts(status.next_start)}" for event, status in upcoming[:MAX_UPCOMING_SHOWN]]
        if len(upcoming) > MAX_UPCOMING_SHOWN:
            lines.append(f"…and {len(upcoming) - MAX_UPCOMING_SHOWN} more")
        embed.add_field(name="🔜 Upcoming", value=_field_value(lines), inline=False)

    if all_time:
        embed.add_field(
            name="🌐 Always Available",
            value=_field_value([" • ".join(e["name"] for e in all_time)]),
            inline=False,
        )

    # Chronicle of Harmony progress + Cross-World Pool, mirroring ChroniclePanel.tsx
    pool = get_server_pool(server_number)
    if ctx.server_age > CHRONICLE_LAST_DAY:
        missing = get_missing_pool_servers(pool, now=ctx.now)
        pool_text = f"Cross-World Pool #{pool['pool_number']}: World {pool['start']}–{pool['end']}"
        if missing:
            plural = "s" if len(missing) > 1 else ""
            verb = "haven't" if len(missing) > 1 else "hasn't"
            pool_text += f"\n⚠️ World{plural} {', '.join(map(str, missing))} {verb} finished their Chronicle yet"
        embed.add_field(name="🌐 Cross-World Pool", value=pool_text, inline=False)
    else:
        info = get_chronicle_info(ctx.server_release, now=ctx.now)
        if info:
            chron_text = f"**{info['current']['name']}** ({info['index']}/{info['total']})"
            if info["next"]:
                chron_text += f"\nNext: **{info['next']['name']}** in {info['days_until_next']} day{'s' if info['days_until_next'] != 1 else ''}"
            embed.add_field(name="📖 Chronicle of Harmony", value=chron_text, inline=True)
        embed.add_field(
            name="🌐 (Expected) Cross-World Pool",
            value=f"#{pool['pool_number']}: Server {pool['start']}–{pool['end']}",
            inline=True,
        )

    embed.set_footer(text="Schedule data is community-sourced and may not be 100% accurate.")
    return embed


class RefreshButton(discord.ui.Button):
    def __init__(self):
        super().__init__(label="🔄 Refresh", style=discord.ButtonStyle.secondary, row=0)

    async def callback(self, interaction: discord.Interaction):
        view: EventView = self.view
        try:
            embed = await build_event_embed(view.guild_id)
        except Exception:
            logger.exception("Failed to refresh /event view")
            await interaction.response.send_message(
                "❌ Something went wrong refreshing that view. This has been logged.", ephemeral=True
            )
            return
        await interaction.response.edit_message(embed=embed, view=self.view)


class EventView(discord.ui.View):
    def __init__(self, guild_id: int):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.guild_id = guild_id
        self.message: discord.Message | None = None
        self.add_item(RefreshButton())

    async def on_timeout(self) -> None:
        for item in self.children:
            item.disabled = True
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass