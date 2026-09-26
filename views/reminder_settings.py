"""
Event reminder picker (/eventreminders, and shown at the end of /setupeventpanel):
lets an admin choose which of their server's events get a start reminder in the
guild's event channel. Events default to on; only switched-off ones are stored.
"""
from __future__ import annotations

import math

import discord

import database
from events.data import SERVERS, EventDef
from events.reminders import available_reminder_events
from events.schedule import Server
from views.stats_view import VIEW_TIMEOUT_SECONDS

MAX_SELECT_OPTIONS = 25  # Discord select menus cap out at 25 options.


def _pages(events: list[EventDef]) -> list[list[EventDef]]:
    """Split the events into evenly sized groups that each fit one select menu."""
    page_count = math.ceil(len(events) / MAX_SELECT_OPTIONS)
    size = math.ceil(len(events) / page_count)
    return [events[i:i + size] for i in range(0, len(events), size)]


class ReminderSelect(discord.ui.Select):
    def __init__(self, events: list[EventDef], enabled: set[str], index: int, total: int):
        self.event_ids = [e["id"] for e in events]
        options = [
            discord.SelectOption(label=e["name"][:100], value=e["id"], default=e["id"] in enabled)
            for e in events
        ]
        super().__init__(
            placeholder=f"Events {events[0]['name'][0]}–{events[-1]['name'][0]} ({index}/{total})",
            options=options,
            min_values=0,
            max_values=len(options),
            row=index - 1,
        )

    async def callback(self, interaction: discord.Interaction):
        view: EventReminderSettingsView = self.view
        selected = set(self.values)
        await database.set_reminder_events(
            view.guild_id,
            enabled_ids=[i for i in self.event_ids if i in selected],
            disabled_ids=[i for i in self.event_ids if i not in selected],
        )
        view.disabled = (view.disabled - set(self.event_ids)) | (set(self.event_ids) - selected)
        view.rebuild()
        await interaction.response.edit_message(embed=await view.build_embed(), view=view)


class EventReminderSettingsView(discord.ui.View):
    def __init__(self, guild_id: int, events: list[EventDef], disabled: set[str]):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.guild_id = guild_id
        self.events = events
        self.disabled = set(disabled)
        self.message: discord.Message | None = None
        self.rebuild()

    @classmethod
    async def create(cls, guild_id: int) -> EventReminderSettingsView | None:
        """
        Picker for the events that exist on this guild's server. Returns None if the guild has no
        server set (or none with schedule data), since which events apply depends on the server.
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
        """Re-create the selects so each one's pre-selected options match the saved state."""
        self.clear_items()
        enabled = {e["id"] for e in self.events} - self.disabled
        pages = _pages(self.events)
        for i, events in enumerate(pages, start=1):
            self.add_item(ReminderSelect(events, enabled, i, len(pages)))

    async def build_embed(self) -> discord.Embed:
        total = len(self.events)
        on = total - len(self.disabled & {e["id"] for e in self.events})
        description = (
            "Pick which events get a reminder when they **start**. "
            "Checked events are on; uncheck one to turn it off. Changes save immediately.\n\n"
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


NO_SERVER_MESSAGE = (
    "This alliance's in-game server isn't set (or has no schedule data yet), and which events exist "
    "depends on it. Run `/setserver` first."
)
