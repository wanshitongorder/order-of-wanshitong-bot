"""
Persistent "Event Info" / "Event Guide" buttons attached to event reminder messages.

The buttons are stateless (fixed custom_ids, registered once via bot.add_view), so they keep working
across restarts. On click they look up the events currently running for the clicker's guild and let
them pick one, then respond ephemerally.
"""
from __future__ import annotations

import logging
import random

import discord

import database
from events.content import EVENT_CONTENT
from events.data import SERVERS
from views.event_info_view import EventInfoView
from events.reminders import REMINDABLE_EVENTS, current_stage, stage_title
from events.schedule import Server, create_context, get_event_status
from views.stats_view import VIEW_TIMEOUT_SECONDS

logger = logging.getLogger("wan-shi-tong-bot.event_reminder_actions")

INFO_CUSTOM_ID = "eventreminder:info"
GUIDE_CUSTOM_ID = "eventreminder:guide"

# A little flavor for the bottom of each reminder card
SHOW_QUOTES = [
    ("Pride is not the opposite of shame, but its source.", "Uncle Iroh"),
    ("It is important to draw wisdom from many different places. If you take it from only one place, it becomes rigid and stale.", "Uncle Iroh"),
    ("Sometimes the best way to solve your own problems is to help someone else.", "Uncle Iroh"),
    ("You must never give in to despair. Allow yourself to slip down that road, and you surrender to your lowest instincts.", "Uncle Iroh"),
    ("It is a strong tree that bends in the wind and does not break.", "Uncle Iroh"),
    ("Destiny is a funny thing. You never know how things are going to work out.", "Uncle Iroh"),
    ("Life happens wherever you are, whether you make it or not.", "Uncle Iroh"),
    ("In the darkest times, hope is something you give yourself.", "Uncle Iroh"),
    ("Sharing a pot of tea with a fascinating stranger is one of life's true delights.", "Uncle Iroh"),
    ("It's easy to do nothing, it's hard to forgive.", "Aang"),
    ("I know sometimes it hurts more to hope and it hurts more to care. But you have to promise me that you won't stop caring.", "Katara"),
    ("And for the record, I always think things through. But my plans haven't exactly worked, so this time I'm playing it by ear.", "Sokka"),
    ("One of the good things about being blind is that I don't have to waste my time worrying about appearances. I don't care what I look like.", "Toph"),
    ("No one can give you your honor. It's something you earn for yourself by choosing to do what's right.", "Zuko"),
]
GUIDE_COLOR = discord.Color.dark_teal()


async def _server_for(guild_id: int) -> Server | None:
    server_number = await database.get_server_number(guild_id)
    release_date = SERVERS.get(server_number) if server_number is not None else None
    return Server(id=server_number, release_date=release_date) if release_date is not None else None


async def _active_events(guild_id: int) -> list[dict]:
    """Remindable events running right now for the guild's server (empty if no server is set)."""
    server = await _server_for(guild_id)
    if server is None:
        return []
    ctx = create_context(server)
    return [e for e in REMINDABLE_EVENTS if get_event_status(e, server, ctx=ctx).is_active]


def has_guide(event_id: str, server_number: int | None = None) -> bool:
    content = EVENT_CONTENT.get(event_id, {})
    return bool(content.get("guide") or content.get("stage_tips") or content.get("server_guides", {}).get(server_number))


async def build_guide_embeds(guild_id: int, event_id: str) -> list[discord.Embed]:
    """The event's general guide, plus today's stage (scoring + tips) for daily-stage events."""
    content = EVENT_CONTENT[event_id]
    embeds = []
    guide = content.get("guide")
    if guide:
        lines = guide if isinstance(guide, list) else [guide]
        embeds.append(discord.Embed(title=f"{content['name']} — General Guide", description="\n".join(lines)[:4096], color=GUIDE_COLOR))

    server_guide = content.get("server_guides", {}).get(await database.get_server_number(guild_id))
    if server_guide:
        embeds.append(discord.Embed(title=f"{content['name']} — Server Rules", description="\n".join(server_guide)[:4096], color=GUIDE_COLOR))

    server = await _server_for(guild_id) if content.get("stage_tips") else None
    event = next((e for e in REMINDABLE_EVENTS if e["id"] == event_id), None)
    sr = current_stage(event, server) if server and event else None
    if sr is not None:
        stage = content["tasks"][sr.stage - 1]
        lines = [f"**{stage_title(sr)}**"]
        if stage.get("description"):
            lines.append(stage["description"])
        tips = content["stage_tips"].get(sr.stage)
        if tips:
            lines.append("\n**💡 Tips**\n" + "\n".join(tips))
        embeds.append(discord.Embed(title=f"The Greatest Leader Day {sr.stage} Guide", description="\n".join(lines)[:4096], color=GUIDE_COLOR))

    if embeds:
        embeds[-1].set_footer(text="Event data is community-sourced and may not be 100% accurate.")
    return embeds


async def _send_info(interaction: discord.Interaction, event_id: str) -> None:
    view = EventInfoView(guild_id=interaction.guild_id, event_id=event_id)
    embed, icon_file = await view.initial_embed()
    kwargs = {"embed": embed, "view": view, "ephemeral": True}
    if icon_file is not None:
        kwargs["file"] = icon_file
    await interaction.response.send_message(**kwargs)
    view.message = await interaction.original_response()


async def _send_guide(interaction: discord.Interaction, event_id: str) -> None:
    embeds = await build_guide_embeds(interaction.guild_id, event_id)
    if not embeds:
        await interaction.response.send_message("ℹ️ No guide is available for this event right now.", ephemeral=True)
        return
    await interaction.response.send_message(embeds=embeds, ephemeral=True)


class EventPickerSelect(discord.ui.Select):
    def __init__(self, events: list[dict], kind: str):
        self.kind = kind
        options = [discord.SelectOption(label=e["name"][:100], value=e["id"]) for e in events[:25]]
        super().__init__(placeholder="Choose an event...", options=options, min_values=1, max_values=1)

    async def callback(self, interaction: discord.Interaction):
        send = _send_info if self.kind == "info" else _send_guide
        try:
            await send(interaction, self.values[0])
        except Exception:
            logger.exception("Failed to send event %s (event=%s)", self.kind, self.values[0])
            if not interaction.response.is_done():
                await interaction.response.send_message("❌ Something went wrong. This has been logged.", ephemeral=True)


class EventPickerView(discord.ui.View):
    def __init__(self, events: list[dict], kind: str):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.add_item(EventPickerSelect(events, kind))


async def _handle_click(interaction: discord.Interaction, kind: str) -> None:
    events = await _active_events(interaction.guild_id)
    if kind == "guide":
        server_number = await database.get_server_number(interaction.guild_id)
        events = [e for e in events if has_guide(e["id"], server_number)]
        empty = "No guides are available for the events running right now."
    else:
        events = [e for e in events if e["id"] in EVENT_CONTENT]
        empty = "No running events found. Use `/eventinfo` to look up any event."

    if not events:
        await interaction.response.send_message(f"ℹ️ {empty}", ephemeral=True)
    elif len(events) == 1:
        await (_send_info if kind == "info" else _send_guide)(interaction, events[0]["id"])
    else:
        await interaction.response.send_message(view=EventPickerView(events, kind), ephemeral=True)


class ReminderButtons(discord.ui.ActionRow):
    @discord.ui.button(label="Event Info", emoji="📖", style=discord.ButtonStyle.primary, custom_id=INFO_CUSTOM_ID)
    async def info(self, interaction: discord.Interaction, button: discord.ui.Button):
        await _handle_click(interaction, "info")

    @discord.ui.button(label="Event Guide", emoji="🧭", style=discord.ButtonStyle.secondary, custom_id=GUIDE_CUSTOM_ID)
    async def guide(self, interaction: discord.Interaction, button: discord.ui.Button):
        await _handle_click(interaction, "guide")


class ReminderActionsView(discord.ui.LayoutView):
    """Reminder message layout (Components V2): optional ping/label line, then a card with the body and buttons.

    Called with no arguments it is the bare view registered via bot.add_view, which only routes button clicks.
    """

    def __init__(self, body: str = "", *, title: str = "Event Reminders", prefix: str | None = None, icon: str | None = None):
        super().__init__(timeout=None)
        if prefix:
            self.add_item(discord.ui.TextDisplay(prefix))
        container = discord.ui.Container(accent_colour=discord.Color.gold())
        texts = [discord.ui.TextDisplay(f"## {title}")]
        if body:
            texts.append(discord.ui.TextDisplay(body))
        if icon:
            # Body sits inside the section so it fills the space beside the thumbnail instead of below it.
            container.add_item(discord.ui.Section(*texts, accessory=discord.ui.Thumbnail(icon)))
        else:
            for text in texts:
                container.add_item(text)
        container.add_item(discord.ui.Separator())
        container.add_item(ReminderButtons())
        # "-#" is Discord's subtext markdown, so this renders like a small footer caption.
        quote, speaker = random.choice(SHOW_QUOTES)
        container.add_item(discord.ui.TextDisplay(f"-# 💬 \"{quote}\" — {speaker}"))
        self.add_item(container)
