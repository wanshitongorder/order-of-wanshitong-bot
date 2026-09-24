"""
Event reminders: a once-a-minute loop that posts a single combined "events
started" embed to each guild's /setupeventpanel channel whenever events begin
(typically all at once at the daily reset), based on the scheduling engine in
event_schedule.py. Admins choose which events are included with /eventreminders.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass

import discord
from discord.ext import tasks

import database
from event_data import EVENTS, SERVERS, EventDef
from event_schedule import DAY_MS, Server, create_context, get_event_status, now_ms

logger = logging.getLogger("wan-shi-tong-bot.event_reminders")

LOOP_INTERVAL_MINUTES = 1
# Still announce an event this long after it started, so a bot restart or outage over the daily reset
# doesn't skip it. The sent-reminder table is what stops a wider window from re-announcing.
START_GRACE_MS = 3 * 60 * 60 * 1000
PRUNE_AFTER_MS = 30 * DAY_MS         # forget sent-reminder records older than this
MAX_EMBED_DESCRIPTION = 4000         # Discord's limit is 4096

KIND_START = "start"
KIND_ENDING = "ending"
KIND_ENDED = "ended"
ENDING_SOON_MS = DAY_MS

def _duration_ms(event: EventDef) -> int:
    d = event.get("duration")
    return d * DAY_MS if isinstance(d, int) else 0


# Events that can ever produce a start reminder. "Always available" events never start or end, and
# Chronicle milestones use per-milestone durations, so their start can't be derived here.
REMINDABLE_EVENTS: list[EventDef] = sorted(
    (e for e in EVENTS if e.get("type") not in ("ALL_TIME", "CHRONICLE") and _duration_ms(e)),
    key=lambda e: e["name"],
)


@dataclass(frozen=True)
class Reminder:
    event: EventDef
    start_ms: int  # also the dedupe key: one reminder per event per occurrence
    end_ms: int


def available_reminder_events(server: Server, now: int | None = None) -> list[EventDef]:
    """REMINDABLE_EVENTS that exist for `server` right now (not disabled, and actually scheduled)."""
    ctx = create_context(server, now=now)
    available = []
    for event in REMINDABLE_EVENTS:
        status = get_event_status(event, server, ctx=ctx)
        if status.is_disabled or (not status.is_active and status.next_start is None):
            continue
        available.append(event)
    return available


def compute_due_reminders(server: Server, now: int | None = None, disabled: frozenset[str] | set[str] = frozenset()) -> list[Reminder]:
    """Events that started recently enough to announce for `server`, ignoring which were already sent."""
    ctx = create_context(server, now=now)
    due: list[Reminder] = []

    for event in REMINDABLE_EVENTS:
        if event["id"] in disabled:
            continue
        status = get_event_status(event, server, ctx=ctx)
        if status.is_disabled or not status.is_active or status.remaining_time is None:
            continue

        end = ctx.now + status.remaining_time
        start = end - _duration_ms(event)
        if 0 <= ctx.now - start <= START_GRACE_MS:
            due.append(Reminder(event, start, end))

    due.sort(key=lambda r: (r.start_ms, r.event["name"]))
    return due


def compute_ending_soon_reminders(server: Server, now: int | None = None, disabled: frozenset[str] | set[str] = frozenset()) -> list[Reminder]:
    """Active events with at most ENDING_SOON_MS left for `server`, ignoring which were already sent."""
    ctx = create_context(server, now=now)
    ending: list[Reminder] = []

    for event in REMINDABLE_EVENTS:
        if event["id"] in disabled or _duration_ms(event) <= ENDING_SOON_MS:
            continue
        status = get_event_status(event, server, ctx=ctx)
        if status.is_disabled or not status.is_active or status.remaining_time is None:
            continue
        if 0 < status.remaining_time <= ENDING_SOON_MS:
            end = ctx.now + status.remaining_time
            ending.append(Reminder(event, end - _duration_ms(event), end))

    ending.sort(key=lambda r: (r.end_ms, r.event["name"]))
    return ending


def compute_ended_reminders(server: Server, now: int | None = None, disabled: frozenset[str] | set[str] = frozenset()) -> list[Reminder]:
    """Events that ended within the last START_GRACE_MS for `server`, ignoring which were already sent."""
    now = now_ms() if now is None else now
    ctx = create_context(server, now=now - START_GRACE_MS)  # what was running at the start of the window
    ended: list[Reminder] = []

    for event in REMINDABLE_EVENTS:
        if event["id"] in disabled:
            continue
        status = get_event_status(event, server, ctx=ctx)
        if status.is_disabled or not status.is_active or status.remaining_time is None:
            continue
        end = ctx.now + status.remaining_time
        if end <= now:
            ended.append(Reminder(event, end - _duration_ms(event), end))

    ended.sort(key=lambda r: (r.end_ms, r.event["name"]))
    return ended


def _section(header: str, reminders: list[Reminder], limit: int, past: bool = False) -> str:
    verb = "ended" if past else "ends"
    lines = [f"• **{r.event['name']}** — {verb} <t:{r.end_ms // 1000}:R>" for r in reminders]
    text = f"**{header}**\n" + "\n".join(lines)
    if len(text) > limit:
        kept = text[:limit].rsplit("\n", 1)[0]
        text = f"{kept}\n…and {len(lines) - kept.count(chr(10))} more"
    return text


def _build_embed(started: list[Reminder], ending: list[Reminder], ended: list[Reminder]) -> discord.Embed:
    parts = [
        ("📅 New Events Started", started, False),
        ("⏳ Ending Soon", ending, False),
        ("🏁 Events Ended", ended, True),
    ]
    parts = [p for p in parts if p[1]]
    sections = [_section(h, r, MAX_EMBED_DESCRIPTION // len(parts), past) for h, r, past in parts]
    return discord.Embed(
        title="Event Reminders",
        description="\n\n".join(sections),
        color=discord.Color.gold(),
    )


async def _send_guild_reminders(bot: discord.Client, target: dict, now: int) -> None:
    guild_id = target["guild_id"]
    release_date = SERVERS.get(target["server_number"])
    if release_date is None:
        return

    disabled = await database.get_disabled_reminder_events(guild_id)
    server = Server(id=target["server_number"], release_date=release_date)
    candidates = [
        (KIND_START, compute_due_reminders(server, now, disabled)),
        (KIND_ENDING, compute_ending_soon_reminders(server, now, disabled)),
        (KIND_ENDED, compute_ended_reminders(server, now, disabled)),
    ]

    # Claim before sending so a restart or overlapping tick can never post the same reminder twice.
    claimed: dict[str, list[Reminder]] = {KIND_START: [], KIND_ENDING: [], KIND_ENDED: []}
    for kind, reminders in candidates:
        for r in reminders:
            if await database.claim_event_reminder(guild_id, r.event["id"], kind, r.start_ms):
                claimed[kind].append(r)
    if not any(claimed.values()):
        return

    async def unclaim_all():
        for kind, reminders in claimed.items():
            for r in reminders:
                await database.release_event_reminder(guild_id, r.event["id"], kind, r.start_ms)

    channel = bot.get_channel(target["channel_id"])
    if not isinstance(channel, discord.abc.Messageable):
        logger.warning("Event channel %s for guild %s not found; will retry", target["channel_id"], guild_id)
        await unclaim_all()
        return

    role = channel.guild.get_role(target["role_id"]) if target["role_id"] and hasattr(channel, "guild") else None
    if target["role_id"] and role is None:
        logger.warning("Event role %s for guild %s not found; sending without a ping", target["role_id"], guild_id)

    try:
        await channel.send(
            content=role.mention if role else None,
            embed=_build_embed(claimed[KIND_START], claimed[KIND_ENDING], claimed[KIND_ENDED]),
            allowed_mentions=discord.AllowedMentions(roles=True, everyone=False, users=False),
        )
    except discord.Forbidden:
        # Keep the claim: retrying every minute can't fix missing permissions. An admin re-running
        # /setupeventpanel is what fixes it, and future reminders will go through.
        logger.warning("Missing permission to send event reminders in channel %s (guild %s)", channel.id, guild_id)
    except discord.HTTPException:
        logger.exception("Failed to send event reminders to guild %s; will retry", guild_id)
        await unclaim_all()


def start_reminder_loop(bot: discord.Client) -> None:
    @tasks.loop(minutes=LOOP_INTERVAL_MINUTES)
    async def reminder_loop():
        now = now_ms()
        for target in await database.get_event_reminder_targets():
            try:
                await _send_guild_reminders(bot, target, now)
            except Exception:
                logger.exception("Event reminder failed for guild %s", target["guild_id"])
        await database.prune_event_reminders(now - PRUNE_AFTER_MS)

    @reminder_loop.before_loop
    async def _wait_ready():
        await bot.wait_until_ready()

    reminder_loop.start()
