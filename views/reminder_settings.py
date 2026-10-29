"""
/eventreminders (also shown at the end of /setupeventpanel and /setup): pick which events get a reminder when they start.
"""
from __future__ import annotations

import math

import discord

import database
from events.data import SERVERS, EventDef
from events.reminders import available_reminder_events
from events.schedule import Server
from views.stats_view import VIEW_TIMEOUT_SECONDS

EVENTS_PER_PAGE = 20  # 4 rows of 5 toggle buttons, leaving a 5th row for pagination/bulk controls
BUTTON_LABEL_LIMIT = 22  # keeps 5 per row from wrapping onto their own line on mobile


def _pages(events: list[EventDef]) -> list[list[EventDef]]:
    """Split the events into evenly sized pages that each fit one screen of toggle buttons."""
    page_count = math.ceil(len(events) / EVENTS_PER_PAGE)
    size = math.ceil(len(events) / page_count)
    return [events[i:i + size] for i in range(0, len(events), size)]


def _short_label(name: str) -> str:
    """Event names can run long ("Murong's Grand Melee / MGM", "The Greatest Leader / TGL (Single Server)"). The part
    after a "/" is the in-game abbreviation players actually go by, and for the TGL variants it's also what tells
    them apart, so prefer it over the full name.
    """
    if "/" in name:
        name = name.split("/", 1)[1].strip()
    if len(name) > BUTTON_LABEL_LIMIT:
        name = name[:BUTTON_LABEL_LIMIT - 1].rstrip() + "…"
    return name


class EventToggleButton(discord.ui.Button):
    def __init__(self, event: EventDef, enabled: bool, row: int):
        self.event_id = event["id"]
        super().__init__(
            label=_short_label(event["name"]),
            emoji="✅" if enabled else "⬜",
            style=discord.ButtonStyle.success if enabled else discord.ButtonStyle.secondary,
            row=row,
        )

    async def callback(self, interaction: discord.Interaction):
        view: EventReminderSettingsView = self.view
        now_enabled = self.event_id in view.disabled  # currently off -> this click turns it on
        if now_enabled:
            view.disabled.discard(self.event_id)
            await database.set_reminder_events(view.guild_id, enabled_ids=[self.event_id], disabled_ids=[])
        else:
            view.disabled.add(self.event_id)
            await database.set_reminder_events(view.guild_id, enabled_ids=[], disabled_ids=[self.event_id])
        view.rebuild()
        await interaction.response.edit_message(embed=await view.build_embed(), view=view)


class PageButton(discord.ui.Button):
    def __init__(self, label: str, delta: int, row: int, disabled: bool = False):
        super().__init__(label=label, style=discord.ButtonStyle.secondary, row=row, disabled=disabled)
        self.delta = delta

    async def callback(self, interaction: discord.Interaction):
        view: EventReminderSettingsView = self.view
        view.page = (view.page + self.delta) % len(view.pages)
        view.rebuild()
        await interaction.response.edit_message(embed=await view.build_embed(), view=view)


class BulkToggleButton(discord.ui.Button):
    """Turns every event on this page on or off in one click."""

    def __init__(self, label: str, turn_on: bool, row: int):
        style = discord.ButtonStyle.success if turn_on else discord.ButtonStyle.danger
        super().__init__(label=label, style=style, row=row)
        self.turn_on = turn_on

    async def callback(self, interaction: discord.Interaction):
        view: EventReminderSettingsView = self.view
        page_ids = [e["id"] for e in view.pages[view.page]]
        if self.turn_on:
            view.disabled -= set(page_ids)
            await database.set_reminder_events(view.guild_id, enabled_ids=page_ids, disabled_ids=[])
        else:
            view.disabled |= set(page_ids)
            await database.set_reminder_events(view.guild_id, enabled_ids=[], disabled_ids=page_ids)
        view.rebuild()
        await interaction.response.edit_message(embed=await view.build_embed(), view=view)


class EventReminderSettingsView(discord.ui.View):
    def __init__(self, guild_id: int, events: list[EventDef], disabled: set[str]):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.guild_id = guild_id
        self.events = events
        self.disabled = set(disabled)
        self.pages = _pages(events)
        self.page = 0
        self.message: discord.Message | None = None
        self.rebuild()

    @classmethod
    async def create(cls, guild_id: int) -> EventReminderSettingsView | None:
        """Picker for the events that exist on this guild's server. Returns None if the guild has no server set (or none
        with schedule data), since which events apply depends on the server.
        """
        server_number = await database.get_server_number(guild_id)
        release_date = SERVERS.get(server_number) if server_number is not None else None
        if release_date is None:
            return None
        events = available_reminder_events(Server(id=server_number, release_date=release_date))
        if not events:
            return None
        return cls(guild_id, events, await database.get_disabled_reminder_events(guild_id))

    def rebuild(self) -> None:
        """Re-create the buttons for the current page so their on/off state matches the saved data."""
        self.clear_items()
        for i, event in enumerate(self.pages[self.page]):
            self.add_item(EventToggleButton(event, enabled=event["id"] not in self.disabled, row=i // 5))

        controls_row = 4
        if len(self.pages) > 1:
            self.add_item(PageButton("◀", delta=-1, row=controls_row))
            self.add_item(discord.ui.Button(
                label=f"Page {self.page + 1}/{len(self.pages)}", style=discord.ButtonStyle.secondary,
                row=controls_row, disabled=True,
            ))
            self.add_item(PageButton("▶", delta=1, row=controls_row))
        self.add_item(BulkToggleButton("Enable all on page", turn_on=True, row=controls_row))
        self.add_item(BulkToggleButton("Disable all on page", turn_on=False, row=controls_row))

    async def build_embed(self) -> discord.Embed:
        total = len(self.events)
        on = total - len(self.disabled & {e["id"] for e in self.events})
        description = (
            "Pick which events get a reminder when they **start**. "
            "Click an event to toggle it on or off; changes save immediately.\n\n"
            f"**{on} of {total}** events enabled."
        )
        if await database.get_event_channel(self.guild_id) is None:
            description += "\n\n⚠️ No reminder channel is set yet. Run `/setupeventpanel` to choose one."
        return discord.Embed(title="🔔 Event Reminders", description=description, color=discord.Color.gold())

    async def on_timeout(self) -> None:
        for item in self.children:
            item.disabled = True
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass


async def register_event_panel(guild: discord.Guild, channel: discord.TextChannel, role: discord.Role) -> str | None:
    """Check the bot can post and ping there, post the info panel and save the channel and role for event reminders.

    Returns an error message to show the admin, or None once it is set up.
    """
    # Check up front so admins learn exactly what's missing now, not when the first reminder silently fails.
    perms = channel.permissions_for(guild.me)
    missing = [
        label for label, ok in (
            ("View Channel", perms.view_channel),
            ("Send Messages", perms.send_messages),
            ("Embed Links", perms.embed_links),
            # A non-mentionable role can only be pinged by a bot with this permission.
            ("Mention @everyone, @here, and All Roles", role.mentionable or perms.mention_everyone),
        ) if not ok
    ]
    if missing:
        return (
            f"❌ I can't post event reminders in {channel.mention}. I'm missing these permissions there:\n"
            + "\n".join(f"• **{p}**" for p in missing)
            + "\n\nGrant them to the bot's role (or the channel's permission overrides), then try again."
        )
    embed = discord.Embed(
        title="📅 Alliance Event Reminders",
        description=(
            f"**Event reminders for {role.mention} will be posted in this channel.**\n\n"
            "You'll get one combined reminder whenever new events start (usually at the daily reset). "
            "Admins can choose which events are included with `/eventreminders`.\n\n"
            "Use `/events` to see what's running right now and `/eventinfo` for full details on any event. "
            "Reminders need the alliance's server set with `/setup`."
        ),
        color=discord.Color.gold(),
    )
    try:
        await channel.send(embed=embed)
    except discord.Forbidden:
        return (
            f"❌ This bot does not have permission to send messages or embeds in {channel.mention}. "
            "Please check the channel roles and permissions, then try again."
        )
    await database.set_event_channel(guild.id, channel.id, role.id)
    return None


NO_SERVER_MESSAGE = (
    "This alliance's in-game server isn't set (or has no schedule data yet), and which events exist "
    "depends on it. Run `/setup` first."
)
