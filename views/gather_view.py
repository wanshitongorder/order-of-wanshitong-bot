"""
/gathertimer: a public panel (only its owner can use it) with one button per resource (food/wood/stone/gold) that opens
an hours+minutes popup, plus refresh, upload screenshots (views/gather_upload_view.py), cancel and a DM vs channel
notification toggle. Every button is a DynamicItem
whose custom_id carries the guild and owner, so a panel never times out and keeps working after a bot restart (state is
re-read from the DB on each click).
"""
from __future__ import annotations

import logging
import re

import discord

import database
from events.gather import AIRSHIPS, MAX_DURATION_SEC, RARITIES, RESOURCES, format_duration
from events.schedule import now_ms
from views.gather_upload_view import send_guide

logger = logging.getLogger("wan-shi-tong-bot.gather_view")

MODE_LABELS = {"dm": "DM", "channel": "Channel"}


def _state(timer: dict | None, now: int, resource: str) -> str:
    """One status line for a resource."""
    if timer is None:
        return "Not set"
    last = f"last: {format_duration(timer['duration_sec'])}"
    rarity = next((r for r in RARITIES.values() if r[2] == timer["duration_sec"]), None) if resource in AIRSHIPS else None
    if rarity:
        last = f"last: {rarity[0]} {rarity[1]}, {format_duration(timer['duration_sec'])}"
    if not timer["notified"]:
        if timer["ends_at_ms"] <= now:
            return f"✅ Ready ({last})"
        return f"⏳ Ready <t:{timer['ends_at_ms'] // 1000}:R> ({last})"
    if timer["ends_at_ms"] <= now:
        return f"✅ Ready ({last})"
    return f"Not running ({last})"


def _is_running(timer: dict | None, now: int) -> bool:
    return timer is not None and not timer["notified"] and timer["ends_at_ms"] > now


async def refresh_panel(interaction: discord.Interaction, guild_id: int) -> None:
    """Rebuild the panel from the DB and edit the message the click came from."""
    view = await GatherPanelView.create(guild_id, interaction.user)
    await interaction.response.edit_message(view=view)


async def start_timer_from_command(
    interaction: discord.Interaction, resource: str, hours: int, minutes: int, seconds: int, rarity: str | None = None,
) -> None:
    """/gathertimer with arguments: start one timer without opening the panel. No duration reuses the last one."""
    user_id = interaction.user.id
    total = hours * 3600 + minutes * 60 + seconds
    if resource in AIRSHIPS:
        if total:
            await interaction.response.send_message("❌ Airship timers come from the slot `rarity`, not a typed time.", ephemeral=True)
            return
        total = RARITIES[rarity][2] if rarity else 0
    elif rarity:
        await interaction.response.send_message("❌ `rarity` only applies to airship slots.", ephemeral=True)
        return
    if total == 0:
        last = (await database.get_gather_timers(interaction.guild_id, user_id)).get(resource)
        if last is None:
            await interaction.response.send_message(
                f"❌ You haven't timed {RESOURCES[resource][1]} before. "
                + ("Add a `rarity`." if resource in AIRSHIPS else "Add `hours`, `minutes` or `seconds`."), ephemeral=True)
            return
        total = last["duration_sec"]
    if total > MAX_DURATION_SEC:
        await interaction.response.send_message(f"❌ Timers can be at most {MAX_DURATION_SEC // 3600} hours.", ephemeral=True)
        return
    ends_at = now_ms() + total * 1000
    await database.set_gather_timer(interaction.guild_id, user_id, resource, total, ends_at, interaction.channel_id)
    emoji, label = RESOURCES[resource]
    mode = await database.get_gather_mode(interaction.guild_id, user_id)
    where = "by DM" if mode == "dm" else "in this channel"
    await interaction.response.send_message(
        f"{emoji} **{label}** timer set for {format_duration(total)}, ready <t:{ends_at // 1000}:R>. I'll notify you {where}.",
        ephemeral=True)


class AirshipModal(discord.ui.Modal):
    """Popup asking which rarity the airship slot is; the trip length follows from it."""

    def __init__(self, guild_id: int, resource: str, last: dict | None):
        super().__init__(title=f"{RESOURCES[resource][1]} timer")
        self.guild_id = guild_id
        self.resource = resource
        last_sec = last["duration_sec"] if last else None
        self.rarity = discord.ui.Select(options=[
            discord.SelectOption(label=label, value=key, emoji=emoji, description=format_duration(sec), default=sec == last_sec)
            for key, (emoji, label, sec) in RARITIES.items()
        ])
        self.add_item(discord.ui.Label(text="Slot rarity", description="How long the trip takes depends on it.", component=self.rarity))

    async def on_submit(self, interaction: discord.Interaction):
        total = RARITIES[self.rarity.values[0]][2]
        await database.set_gather_timer(
            self.guild_id, interaction.user.id, self.resource, total, now_ms() + total * 1000, interaction.channel_id)
        await refresh_panel(interaction, self.guild_id)


class GatherTimerModal(discord.ui.Modal):
    """Popup asking how long this resource's gatherers take."""

    def __init__(self, guild_id: int, resource: str, last: dict | None):
        _, label = RESOURCES[resource]
        super().__init__(title=f"{label} gatherer timer")
        self.guild_id = guild_id
        self.resource = resource
        hours, rest = divmod(last["duration_sec"], 3600) if last else (0, 0)
        mins, secs = divmod(rest, 60)
        self.hours = discord.ui.TextInput(default=str(hours) if last else None, placeholder="0", required=False, max_length=3)
        self.minutes = discord.ui.TextInput(default=str(mins) if last else None, placeholder="0", required=False, max_length=3)
        self.seconds = discord.ui.TextInput(default=str(secs) if last else None, placeholder="0", required=False, max_length=3)
        self.add_item(discord.ui.Label(text="Hours", component=self.hours))
        self.add_item(discord.ui.Label(text="Minutes", component=self.minutes))
        self.add_item(discord.ui.Label(text="Seconds", component=self.seconds))

    async def on_submit(self, interaction: discord.Interaction):
        try:
            hours = int(self.hours.value or 0)
            mins = int(self.minutes.value or 0)
            secs = int(self.seconds.value or 0)
        except ValueError:
            hours = mins = secs = -1
        total = hours * 3600 + mins * 60 + secs
        if min(hours, mins, secs) < 0 or not 1 <= total <= MAX_DURATION_SEC:
            await interaction.response.send_message(
                f"❌ Enter whole numbers for a total between 1 second and {MAX_DURATION_SEC // 3600} hours.", ephemeral=True)
            return
        await database.set_gather_timer(
            self.guild_id, interaction.user.id, self.resource, total, now_ms() + total * 1000, interaction.channel_id)
        await refresh_panel(interaction, self.guild_id)


class _OwnerOnly:
    """Mixin for panel buttons: the custom_id is `gather:<action>:<guild>:<owner>[:<resource>]` and only the owner may
    click.
    """

    guild_id: int
    user_id: int

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        # The panel is public so it isn't dismissed by accident, but only its owner may use it.
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is someone else's panel. Use `/gathertimer` to manage your own timers.", ephemeral=True)
            return False
        return True


class SetButton(_OwnerOnly, discord.ui.DynamicItem[discord.ui.Button], template=r"gather:set:(?P<guild>\d+):(?P<user>\d+):(?P<resource>[a-z0-9]+)"):
    def __init__(self, guild_id: int, user_id: int, resource: str):
        super().__init__(
            discord.ui.Button(label="Set timer", style=discord.ButtonStyle.primary, custom_id=f"gather:set:{guild_id}:{user_id}:{resource}"),
        )
        self.guild_id = guild_id
        self.user_id = user_id
        self.resource = resource

    @classmethod
    async def from_custom_id(cls, interaction: discord.Interaction, item: discord.ui.Button, match: re.Match[str]):
        return cls(int(match["guild"]), int(match["user"]), match["resource"])

    async def callback(self, interaction: discord.Interaction):
        last = (await database.get_gather_timers(self.guild_id, self.user_id)).get(self.resource)
        modal = AirshipModal if self.resource in AIRSHIPS else GatherTimerModal
        await interaction.response.send_modal(modal(self.guild_id, self.resource, last))


class RefreshButton(_OwnerOnly, discord.ui.DynamicItem[discord.ui.Button], template=r"gather:refresh:(?P<guild>\d+):(?P<user>\d+)"):
    def __init__(self, guild_id: int, user_id: int):
        super().__init__(
            discord.ui.Button(label="Refresh", emoji="🔄", style=discord.ButtonStyle.secondary, custom_id=f"gather:refresh:{guild_id}:{user_id}"),
        )
        self.guild_id = guild_id
        self.user_id = user_id

    @classmethod
    async def from_custom_id(cls, interaction: discord.Interaction, item: discord.ui.Button, match: re.Match[str]):
        return cls(int(match["guild"]), int(match["user"]))

    async def callback(self, interaction: discord.Interaction):
        await refresh_panel(interaction, self.guild_id)


class ModeButton(_OwnerOnly, discord.ui.DynamicItem[discord.ui.Button], template=r"gather:mode:(?P<guild>\d+):(?P<user>\d+)"):
    def __init__(self, guild_id: int, user_id: int, mode: str = "dm"):
        super().__init__(
            discord.ui.Button(label=f"Notify by: {MODE_LABELS[mode]}", style=discord.ButtonStyle.secondary, custom_id=f"gather:mode:{guild_id}:{user_id}"),
        )
        self.guild_id = guild_id
        self.user_id = user_id

    @classmethod
    async def from_custom_id(cls, interaction: discord.Interaction, item: discord.ui.Button, match: re.Match[str]):
        return cls(int(match["guild"]), int(match["user"]))

    async def callback(self, interaction: discord.Interaction):
        current = await database.get_gather_mode(self.guild_id, self.user_id)  # the label may be stale, so flip what is stored
        await database.set_gather_mode(self.guild_id, self.user_id, "channel" if current == "dm" else "dm")
        await refresh_panel(interaction, self.guild_id)


class CancelButton(_OwnerOnly, discord.ui.DynamicItem[discord.ui.Button], template=r"gather:cancel:(?P<guild>\d+):(?P<user>\d+):(?P<resource>[a-z0-9]+)"):
    def __init__(self, guild_id: int, user_id: int, resource: str):
        emoji, label = RESOURCES[resource]
        super().__init__(
            discord.ui.Button(label=f"Cancel {label}", emoji=emoji, style=discord.ButtonStyle.danger, custom_id=f"gather:cancel:{guild_id}:{user_id}:{resource}"),
        )
        self.guild_id = guild_id
        self.user_id = user_id
        self.resource = resource

    @classmethod
    async def from_custom_id(cls, interaction: discord.Interaction, item: discord.ui.Button, match: re.Match[str]):
        return cls(int(match["guild"]), int(match["user"]), match["resource"])

    async def callback(self, interaction: discord.Interaction):
        await database.cancel_gather_timer(self.guild_id, self.user_id, self.resource)
        await refresh_panel(interaction, self.guild_id)


class UploadButton(_OwnerOnly, discord.ui.DynamicItem[discord.ui.Button], template=r"gather:upload:(?P<guild>\d+):(?P<user>\d+)"):
    def __init__(self, guild_id: int, user_id: int):
        super().__init__(
            discord.ui.Button(label="Upload screenshots", emoji="📷", style=discord.ButtonStyle.secondary, custom_id=f"gather:upload:{guild_id}:{user_id}"),
        )
        self.guild_id = guild_id
        self.user_id = user_id

    @classmethod
    async def from_custom_id(cls, interaction: discord.Interaction, item: discord.ui.Button, match: re.Match[str]):
        return cls(int(match["guild"]), int(match["user"]))

    async def callback(self, interaction: discord.Interaction):
        await send_guide(interaction, self.guild_id)


PANEL_BUTTONS = (SetButton, RefreshButton, ModeButton, UploadButton, CancelButton)  # register all with bot.add_dynamic_items


class GatherPanelView(discord.ui.LayoutView):
    """Components V2 card: one row per resource with its status and a Set timer button, then refresh/mode/cancel
    buttons.

    timeout=None: the buttons are DynamicItems, so the message stays usable forever, even after a restart.
    """

    def __init__(self):
        super().__init__(timeout=None)

    @classmethod
    async def create(cls, guild_id: int, user: discord.abc.User) -> GatherPanelView:
        timers = await database.get_gather_timers(guild_id, user.id)
        mode = await database.get_gather_mode(guild_id, user.id)
        now = now_ms()
        view = cls()

        container = discord.ui.Container(accent_colour=discord.Color.gold())
        container.add_item(discord.ui.TextDisplay(
            f"## ⏱️ {user.display_name}'s timers\n"
            "Pick a gatherer and enter how long it takes, pick an airship slot's rarity, or upload Troop Management "
            "screenshots to set the gatherers for you. I'll tell you when they're done."))
        for resource, (emoji, label) in RESOURCES.items():
            if resource in ("food", AIRSHIPS[0]):
                container.add_item(discord.ui.Separator())
            container.add_item(discord.ui.Section(
                f"### {emoji} {label}\n{_state(timers.get(resource), now, resource)}",
                accessory=SetButton(guild_id, user.id, resource),
            ))
        container.add_item(discord.ui.Separator())
        controls = discord.ui.ActionRow()
        controls.add_item(RefreshButton(guild_id, user.id))
        controls.add_item(ModeButton(guild_id, user.id, mode))
        controls.add_item(UploadButton(guild_id, user.id))
        container.add_item(controls)
        running = [r for r in RESOURCES if _is_running(timers.get(r), now)]
        # Gather timers on one row, airships on another (each group is at most 4 buttons, under the row limit of 5).
        for group in ([r for r in running if r not in AIRSHIPS], [r for r in running if r in AIRSHIPS]):
            if group:
                cancels = discord.ui.ActionRow()
                for resource in group:
                    cancels.add_item(CancelButton(guild_id, user.id, resource))
                container.add_item(cancels)
        where = "by DM (or in the channel if your DMs are closed)" if mode == "dm" else "with a ping in the channel where you set the timer"
        container.add_item(discord.ui.TextDisplay(f"-# Notifying {where}."))
        view.add_item(container)
        return view
