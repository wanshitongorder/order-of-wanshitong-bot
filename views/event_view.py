"""
/events: shows which ARC events are currently running (and what's coming up next) for guild's configured server, using
the scheduling engine in events/schedule.py.
"""
from __future__ import annotations

import logging

import discord

import database
from events.data import EVENTS, SERVERS, EventDef
from events.reminders import SVS_EVENT_ID, current_stage, stage_title
from views.event_info_view import EventInfoView
from events.schedule import (
    Server,
    create_context,
    get_chronicle_info,
    get_missing_pool_servers,
    get_server_pool,
    sort_events,
    svs_phase_windows,
)
from views.stats_view import VIEW_TIMEOUT_SECONDS

logger = logging.getLogger("arc-alliance-bot")

MAX_ACTIVE_SHOWN = 10
MAX_UPCOMING_SHOWN = 8
UPCOMING_WINDOW_DAYS = 7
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


def _pad_last_field(embed: discord.Embed) -> None:
    """Add a blank line after the embed's last field, to separate it from the next. Uses a zero-width space because
    Discord strips trailing whitespace, so a plain "\\n" wouldn't render.
    """
    i = len(embed.fields) - 1
    field = embed.fields[i]
    embed.set_field_at(i, name=field.name, value=f"{field.value}\n{chr(0x200B)}", inline=field.inline)


def _svs_phase_line(event: EventDef, server: Server, round_end_ms: int, now_ms: int) -> str | None:
    """The SvS sub-event running now (with the Prelude's current mission day) and when it ends, or None."""
    round_start = round_end_ms - event["duration"] * 86_400_000
    for name, start, end in svs_phase_windows(round_start):
        if start <= now_ms < end:
            line = f"▶️ **{name}** — ends {_ts(end)}"
            stage = current_stage(event, server, now_ms)
            if stage is not None:
                line += f"\n└ {stage_title(stage)}"
            return line
    return None


def _resolve_server(guild_id: int, server_number: int | None) -> Server | None:
    if server_number is None:
        return None
    release_date = SERVERS.get(server_number)
    if release_date is None:
        return None
    return Server(id=server_number, release_date=release_date)


async def _get_active_events(guild_id: int) -> list[EventDef]:
    """Currently-active events for guild_id's configured server. Returns an empty list if the guild has no server
    configured or the server has no release-date data. The returned list is sorted by soonest-ending first, then
    soonest-starting next, then all-time.
    """
    server_number = await database.get_server_number(guild_id)
    server = _resolve_server(guild_id, server_number)
    if server is None:
        return []
    ctx = create_context(server)
    ranked = sort_events(EVENTS, server, ctx=ctx)
    return [e for e, s in ranked if s.is_active]


async def build_event_embed(guild_id: int) -> discord.Embed:
    server_number = await database.get_server_number(guild_id)
    if server_number is None:
        return discord.Embed(
            title="Server not configured",
            description=(
                "This server hasn't been linked to an in-game world yet.\n"
                "Ask an officer to run `/setserver` with your alliance's in-game server first."
            ),
            color=discord.Color.orange(),
        )

    server = _resolve_server(guild_id, server_number)
    if server is None:
        return discord.Embed(
            title="Unknown server",
            description=(
                f"No release-date data for server **{server_number}**.\n"
                "This bot's event schedule data may need updating. Contact the bot administrator."
            ),
            color=discord.Color.orange(),
        )

    ctx = create_context(server)
    ranked = sort_events(EVENTS, server, ctx=ctx)

    active = [(e, s) for e, s in ranked if s.is_active]

    upcoming_window_ms = ctx.now + UPCOMING_WINDOW_DAYS * 86_400_000
    upcoming = [
        (e, s) for e, s in ranked
        if not s.is_active
        and not s.is_disabled
        and not s.is_all_time
        and s.next_start is not None
        and s.next_start <= upcoming_window_ms
    ]
    # `ranked` (from sort_events) already orders non-active events by
    # next_start ascending, but sort explicitly here too so this list's
    # ordering doesn't silently depend on that upstream invariant.
    upcoming.sort(key=lambda pair: pair[1].next_start)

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
            lines.append(f"• **{event['name']}** — ends {_ts(end_ts)}\n*{event.get('description', '')}*")
            if event["id"] == SVS_EVENT_ID:
                phase_line = _svs_phase_line(event, server, end_ts, ctx.now)
                if phase_line:
                    lines.append(phase_line)
        if len(active) > MAX_ACTIVE_SHOWN:
            lines.append(f"…and {len(active) - MAX_ACTIVE_SHOWN} more")
        active_value = _field_value(lines)
    else:
        active_value = "No time-boxed events are running right now."
    embed.add_field(name="🟢 Active Now", value=active_value, inline=False)

    if upcoming:
        _pad_last_field(embed)
        lines = [f"• **{event['name']}** — starts {_ts(status.next_start)}" for event, status in upcoming[:MAX_UPCOMING_SHOWN]]
        if len(upcoming) > MAX_UPCOMING_SHOWN:
            lines.append(f"…and {len(upcoming) - MAX_UPCOMING_SHOWN} more within {UPCOMING_WINDOW_DAYS} days")
        embed.add_field(name=f"🔜 Upcoming (next {UPCOMING_WINDOW_DAYS} days)", value=_field_value(lines), inline=False)

    if all_time:
        _pad_last_field(embed)
        embed.add_field(
            name="🌐 Always Available",
            value=_field_value([" • ".join(e["name"] for e in all_time)]),
            inline=False,
        )

    # Chronicle of Harmony progress + Cross-World Pool, mirroring ChroniclePanel.tsx
    _pad_last_field(embed)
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
            logger.exception("Failed to refresh /events view")
            await interaction.response.send_message(
                "❌ Something went wrong refreshing that view. This has been logged.", ephemeral=True
            )
            return
        await interaction.response.edit_message(embed=embed, view=self.view)


async def _send_event_info(interaction: discord.Interaction, guild_id: int, event_id: str) -> None:
    """Send a fresh, ephemeral /eventinfo-style panel as a new message (interaction has not responded yet)."""
    info_view = EventInfoView(guild_id=guild_id, event_id=event_id)
    try:
        embed, icon_file = await info_view.initial_embed()
    except Exception:
        logger.exception("Failed to build /eventinfo embed from /events active-event button (event_id=%s)", event_id)
        await interaction.response.send_message(
            "❌ Something went wrong loading that event's info. This has been logged.", ephemeral=True
        )
        return
    kwargs = {"embed": embed, "view": info_view, "ephemeral": True}
    if icon_file is not None:
        kwargs["file"] = icon_file
    await interaction.response.send_message(**kwargs)
    info_view.message = await interaction.original_response()


ACTIVE_PICKER_PROMPT = "Multiple events are active right now. Pick one:"


class ActiveEventInfoView(EventInfoView):
    """Same panel as /eventinfo, opened from the /events active-events picker. Adds a Back button (on its own row, clear
    of EventInfoView's own select/pager row) that returns to the picker instead of dead-ending. Overriding the
    private `_rebuild_items` hook (rather than re-adding the button after the fact) is what keeps Back present across
    every refresh triggered by EventInfoView's own section/table selects and pager buttons, since those call
    `_rebuild_items` -> `clear_items()` directly.
    """

    def __init__(self, guild_id: int, event_id: str, active_events: list[EventDef]):
        super().__init__(guild_id=guild_id, event_id=event_id)
        self.active_events = active_events

    async def _rebuild_items(self) -> tuple[discord.Embed, discord.File | None]:
        embed, icon_file = await super()._rebuild_items()
        self.add_item(BackToActiveListButton())
        return embed, icon_file


class BackToActiveListButton(discord.ui.Button):
    def __init__(self):
        super().__init__(label="◀ Back", style=discord.ButtonStyle.secondary, row=3)

    async def callback(self, interaction: discord.Interaction):
        view: ActiveEventInfoView = self.view
        picker = ActiveEventPickerView(view.guild_id, view.active_events)
        await interaction.response.edit_message(
            content=ACTIVE_PICKER_PROMPT, embed=None, view=picker, attachments=[]
        )
        picker.message = await interaction.original_response()


async def _edit_into_event_info(
    interaction: discord.Interaction, guild_id: int, event_id: str, active_events: list[EventDef]
) -> None:
    """Replace the interaction's own (ephemeral) message with an /eventinfo-style panel for event_id."""
    info_view = ActiveEventInfoView(guild_id=guild_id, event_id=event_id, active_events=active_events)
    try:
        embed, icon_file = await info_view.initial_embed()
    except Exception:
        logger.exception("Failed to build /eventinfo embed from /events active-event picker (event_id=%s)", event_id)
        await interaction.response.send_message(
            "❌ Something went wrong loading that event's info. This has been logged.", ephemeral=True
        )
        return
    attachments = [icon_file] if icon_file is not None else []
    await interaction.response.edit_message(content=None, embed=embed, view=info_view, attachments=attachments)
    info_view.message = await interaction.original_response()


class ActiveEventSelect(discord.ui.Select):
    def __init__(self, guild_id: int, active_events: list[EventDef]):
        self.guild_id = guild_id
        self.active_events = active_events
        options = [
            discord.SelectOption(label=e["name"][:100], value=e["id"])
            for e in active_events[:25]  # Discord select menus cap out at 25 options.
        ]
        super().__init__(placeholder="Choose an active event...", options=options, min_values=1, max_values=1)

    async def callback(self, interaction: discord.Interaction):
        await _edit_into_event_info(interaction, self.guild_id, self.values[0], self.active_events)


class ActiveEventPickerView(discord.ui.View):
    """Ephemeral one-shot picker shown when more than one event is active."""

    def __init__(self, guild_id: int, active_events: list[EventDef]):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.guild_id = guild_id
        self.message: discord.Message | None = None
        self.add_item(ActiveEventSelect(guild_id, active_events))

    async def on_timeout(self) -> None:
        for item in self.children:
            item.disabled = True
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass


class ActiveEventInfoButton(discord.ui.Button):
    def __init__(self):
        super().__init__(label="ℹ️ Active Event Info", style=discord.ButtonStyle.primary, row=0)

    async def callback(self, interaction: discord.Interaction):
        view: EventView = self.view
        try:
            active = await _get_active_events(view.guild_id)
        except Exception:
            logger.exception("Failed to load active events for /events info button")
            await interaction.response.send_message(
                "❌ Something went wrong loading active events. This has been logged.", ephemeral=True
            )
            return

        if not active:
            await interaction.response.send_message(
                "No time-boxed events are active right now.", ephemeral=True
            )
            return

        if len(active) == 1:
            await _send_event_info(interaction, view.guild_id, active[0]["id"])
            return

        picker = ActiveEventPickerView(view.guild_id, active)
        await interaction.response.send_message(ACTIVE_PICKER_PROMPT, view=picker, ephemeral=True)
        picker.message = await interaction.original_response()


class EventView(discord.ui.View):
    def __init__(self, guild_id: int):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.guild_id = guild_id
        self.message: discord.Message | None = None
        self.add_item(RefreshButton())
        self.add_item(ActiveEventInfoButton())

    async def on_timeout(self) -> None:
        for item in self.children:
            item.disabled = True
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass