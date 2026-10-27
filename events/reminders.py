"""
Event reminders: a once-a-minute loop that posts a single combined "events started" message to each guild's
/setupeventpanel channel whenever events begin (typically all at once at the daily reset), based on the scheduling
engine in events/schedule.py. Admins choose which events are included with /eventreminders.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

import discord
from discord.ext import tasks

import database
from events.content import (
    ABYSS_CHAPTERS, ABYSS_CHAPTERS_END, ALL_OUT_WAR_DAYS, ALL_OUT_WAR_OFFSET_DAYS, BENDER_CALL_DAYS, BENDER_CALL_OFFSET_DAYS, BENDER_CALL_RETURN_OFFSET_DAYS, DESTRUCTION_DAYS, DESTRUCTION_OFFSET_DAYS,
    GOAT_DAYS, GOAT_RETURN_OFFSET_DAYS,
    EVENT_CONTENT, MASTER_BATTLEFIELD_DAYS, MASTER_BATTLEFIELD_OFFSET_DAYS, _utc_timestamp,
)
from events.data import EVENTS, PRELUDE_OFFSET_DAYS, SERVERS, EventDef
from events.schedule import DAY_MS, Server, create_context, get_event_status, now_ms, svs_phase_windows

logger = logging.getLogger("wan-shi-tong-bot.event_reminders")

LOOP_INTERVAL_MINUTES = 1
# Still announce an event this long after it started, so a bot restart or outage over the daily reset
# doesn't skip it. The sent-reminder table is what stops a wider window from re-announcing.
START_GRACE_MS = 3 * 60 * 60 * 1000
PRUNE_AFTER_MS = 30 * DAY_MS         # forget sent-reminder records older than this
MAX_EMBED_DESCRIPTION = 3500         # message text limit is 4000 total, shared with the title and ping

ICON_DIR = Path(__file__).resolve().parent.parent / "assets" / "images" / "events" / "icons"
ICON_PATH = ICON_DIR / "events.png"

KIND_START = "start"
KIND_ENDING = "ending"
KIND_ENDED = "ended"
ENDING_SOON_MS = DAY_MS
SVS_EVENT_ID = "glowworms-ruse"
# Events whose tasks change stage every day (tasks[i] is day i+1), with the day the first stage starts after the
# event start (the SvS Prelude's missions begin partway into the round). Each stage gets its own message.
STAGE_EVENTS = {"tgl-single": 0, "tgl-crossserver": 0, SVS_EVENT_ID: PRELUDE_OFFSET_DAYS}
# SvS phases get their own reminder, except those the event start and the Prelude's daily stages already announce.
SVS_PHASES_WITHOUT_REMINDER = ("Preview", "Glowworm Prelude")
DARKNESS_TO_LIGHT_DAYS = 2  # runs on the first days of the Land of the Abyss; shown as a child line of that phase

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


@dataclass(frozen=True)
class StageReminder:
    reminder: Reminder  # start_ms is the event occurrence, so a stage's dedupe key is (event, "stageN", start_ms)
    stage: int          # 1-based
    stage_end_ms: int

    @property
    def kind(self) -> str:
        return f"stage{self.stage}"


def current_stage(event: EventDef, server: Server, now: int | None = None, ctx=None) -> StageReminder | None:
    """Today's stage of a daily-stage event that is running for `server`, or None."""
    if event["id"] not in STAGE_EVENTS:
        return None
    # Tables flagged "stage": False (e.g. the SvS Valor achievements) are extra Tasks tabs, not daily stages.
    stages = [t for t in EVENT_CONTENT.get(event["id"], {}).get("tasks") or [] if t.get("stage", True)]
    ctx = ctx or create_context(server, now=now)
    status = get_event_status(event, server, ctx=ctx)
    if status.is_disabled or not status.is_active or status.remaining_time is None:
        return None
    end = ctx.now + status.remaining_time
    start = end - _duration_ms(event)
    first_stage = start + STAGE_EVENTS[event["id"]] * DAY_MS
    day = (ctx.now - first_stage) // DAY_MS
    if not 0 <= day < len(stages):
        return None
    return StageReminder(Reminder(event, start, end), day + 1, first_stage + (day + 1) * DAY_MS)


def compute_stage_reminders(server: Server, now: int | None = None, disabled: frozenset[str] | set[str] = frozenset()) -> list[StageReminder]:
    """Daily-stage events whose current stage began within START_GRACE_MS, ignoring which were already sent."""
    ctx = create_context(server, now=now)
    due = []
    for event in REMINDABLE_EVENTS:
        if event["id"] in disabled:
            continue
        sr = current_stage(event, server, ctx=ctx)
        if sr is not None and 0 <= ctx.now - (sr.stage_end_ms - DAY_MS) <= START_GRACE_MS:
            due.append(sr)
    return due


@dataclass(frozen=True)
class PhaseReminder:
    name: str
    index: int            # position in SVS_PHASES, part of the dedupe key
    start_ms: int
    end_ms: int
    round_start_ms: int   # the SvS round, so a phase's dedupe key is (event, "phaseN", round_start_ms)
    children: tuple[tuple[str, int], ...] = ()  # (event name, end_ms) of events that start with the phase

    @property
    def kind(self) -> str:
        return f"phase{self.index}"


CHRONICLE_INDEX_BASE = 100  # PhaseReminder.index of chapter n is this + n, so it never collides with an SVS_PHASES index
BENDER_CALL_INDEX = 200     # Bender Call to Arms (days 3-4 of the Abyss), after the chapter indexes
MASTER_BATTLEFIELD_INDEX = 201  # Master of the Battlefield (days 5-6)
GOAT_RETURN_INDEX = 202         # Throne of the G.O.A.T. returning (days 8-9)
DESTRUCTION_INDEX = 203         # Destruction Operation (days 7-8)
BENDER_CALL_RETURN_INDEX = 204  # Bender Call to Arms returning (days 9-10)
ALL_OUT_WAR_INDEX = 205         # All-Out War (the last 2 days)
# They change over with the Abyss Chronicles chapters at 22:00 UTC, 2 hours before the day boundary.
ABYSS_DAY_EVENT_SHIFT_MS = -2 * 60 * 60 * 1000
# Events inside the Land of the Abyss that get a parent line of their own when they open:
# (PhaseReminder index, days after the Abyss opens, [(event name, days it runs)]).
ABYSS_DAY_EVENTS = (
    (BENDER_CALL_INDEX, BENDER_CALL_OFFSET_DAYS,
     (("Bender Call to Arms", BENDER_CALL_DAYS), ("Throne of the G.O.A.T.", GOAT_DAYS))),
    (MASTER_BATTLEFIELD_INDEX, MASTER_BATTLEFIELD_OFFSET_DAYS, (("Master of the Battlefield", MASTER_BATTLEFIELD_DAYS), ("World Mobilization", MASTER_BATTLEFIELD_DAYS))),
    (DESTRUCTION_INDEX, DESTRUCTION_OFFSET_DAYS, (("Destruction Operation", DESTRUCTION_DAYS),)),
    (GOAT_RETURN_INDEX, GOAT_RETURN_OFFSET_DAYS, (("Throne of the G.O.A.T.", GOAT_DAYS),)),
    (BENDER_CALL_RETURN_INDEX, BENDER_CALL_RETURN_OFFSET_DAYS, (("Bender Call to Arms", BENDER_CALL_DAYS),)),
    (ALL_OUT_WAR_INDEX, ALL_OUT_WAR_OFFSET_DAYS, (("All-Out War", ALL_OUT_WAR_DAYS),)),
)


def _chronicle_windows(abyss_start_ms: int) -> list[tuple[int, str, int, int]]:
    """(chapter number, label, start_ms, end_ms) of each Abyss Chronicles chapter, relative to the Abyss opening.

    A chapter ends when the next one starts; the last one ends at ABYSS_CHAPTERS_END.
    """
    first = _utc_timestamp(ABYSS_CHAPTERS[0][0])
    starts = [abyss_start_ms + (_utc_timestamp(c[0]) - first) * 1000 for c in ABYSS_CHAPTERS]
    ends = starts[1:] + [abyss_start_ms + (_utc_timestamp(ABYSS_CHAPTERS_END) - first) * 1000]
    return [
        (n, f"Abyss Chronicles Ch.{n} ({c[1]}): {c[2]}", start, end)
        for n, (c, start, end) in enumerate(zip(ABYSS_CHAPTERS, starts, ends), start=1)
    ]


def compute_phase_reminders(server: Server, now: int | None = None, disabled: frozenset[str] | set[str] = frozenset()) -> list[PhaseReminder]:
    """SvS phases that began within START_GRACE_MS during a running round, ignoring which were already sent."""
    event = next((e for e in REMINDABLE_EVENTS if e["id"] == SVS_EVENT_ID), None)
    if event is None or event["id"] in disabled:
        return []
    ctx = create_context(server, now=now)
    status = get_event_status(event, server, ctx=ctx)
    if status.is_disabled or not status.is_active or status.remaining_time is None:
        return []
    round_start = ctx.now + status.remaining_time - _duration_ms(event)
    due = []
    for i, (name, start, end) in enumerate(svs_phase_windows(round_start)):
        if name not in SVS_PHASES_WITHOUT_REMINDER and 0 <= ctx.now - start <= START_GRACE_MS:
            children = ()
            if name == "Land of the Abyss":
                # Darkness to Light and Chronicles chapter 1 open with the phase, so they are child lines; later
                # chapters get their own reminder below.
                _, label, _, chapter_end = _chronicle_windows(start)[0]
                children = (("Darkness to Light", start + DARKNESS_TO_LIGHT_DAYS * DAY_MS + ABYSS_DAY_EVENT_SHIFT_MS), (label, chapter_end))
            due.append(PhaseReminder(name, i, start, end, round_start, children))
        if name == "Land of the Abyss":
            for index, offset_days, events in ABYSS_DAY_EVENTS:
                event_start = start + offset_days * DAY_MS + ABYSS_DAY_EVENT_SHIFT_MS
                if 0 <= ctx.now - event_start <= START_GRACE_MS:
                    # Same parent line as the phase's own reminder, with its own index so they are sent separately.
                    children = tuple((n, event_start + d * DAY_MS) for n, d in events)
                    due.append(PhaseReminder(name, index, event_start, end, round_start, children))
            for n, label, c_start, c_end in _chronicle_windows(start)[1:]:
                if 0 <= ctx.now - c_start <= START_GRACE_MS:
                    due.append(PhaseReminder(label, CHRONICLE_INDEX_BASE + n, c_start, c_end, round_start))
    return due


def stage_title(sr: StageReminder) -> str:
    stage = EVENT_CONTENT[sr.reminder.event["id"]]["tasks"][sr.stage - 1]
    return stage.get("title") or f"Stage {sr.stage}"


def _section(header: str, reminders: list[Reminder], limit: int, past: bool = False) -> str:
    verb = "ended" if past else "ends"
    lines = [f"• **{r.event['name']}** — {verb} <t:{r.end_ms // 1000}:R>" for r in reminders]
    text = f"**{header}**\n" + "\n".join(lines)
    if len(text) > limit:
        kept = text[:limit].rsplit("\n", 1)[0]
        text = f"{kept}\n…and {len(lines) - kept.count(chr(10))} more"
    return text


def _build_body(started: list[Reminder], ending: list[Reminder], ended: list[Reminder], stages: list[StageReminder], phases: list[PhaseReminder]) -> str:
    parts = [
        ("📅 New Events Started", started, False),
        ("⏳ Ending Soon", ending, False),
        ("🏁 Events Ended", ended, True),
    ]
    parts = [p for p in parts if p[1]]
    stage_lines = [
        f"• **{sr.reminder.event['name']}** — {stage_title(sr)}, ends <t:{sr.stage_end_ms // 1000}:R>" for sr in stages
    ]
    phase_lines = []
    for p in phases:
        phase_lines.append(f"• **{p.name}** — ends <t:{p.end_ms // 1000}:R>")
        phase_lines.extend(f"└ **{name}** — ends <t:{end // 1000}:R>" for name, end in p.children)
    limit = MAX_EMBED_DESCRIPTION // (len(parts) + bool(stage_lines) + bool(phase_lines))
    sections = [_section(h, r, limit, past) for h, r, past in parts]
    if stage_lines:
        sections.append("**🏆 Today's TGL/SVS Stage**\n" + "\n".join(stage_lines))
    if phase_lines:
        sections.append("**⚔️ SvS Phase Started**\n" + "\n".join(phase_lines))
    return "\n\n".join(sections)


def _build_view(started, ending, ended, stages, phases, prefix: str | None = None) -> discord.ui.LayoutView:
    from views.reminder_actions import ReminderActionsView  # deferred: that module imports this one
    icon = f"attachment://{ICON_PATH.name}" if ICON_PATH.is_file() else None
    return ReminderActionsView(_build_body(started, ending, ended, stages, phases), prefix=prefix, icon=icon)


def _icon_files() -> list[discord.File]:
    """A fresh File per send (a discord.File can't be reused); empty if the asset is missing."""
    return [discord.File(ICON_PATH, filename=ICON_PATH.name)] if ICON_PATH.is_file() else []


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
    stage_candidates = compute_stage_reminders(server, now, disabled)
    phase_candidates = compute_phase_reminders(server, now, disabled)

    # Claim before sending so a restart or overlapping tick can never post the same reminder twice.
    claimed: dict[str, list[Reminder]] = {KIND_START: [], KIND_ENDING: [], KIND_ENDED: []}
    for kind, reminders in candidates:
        for r in reminders:
            if await database.claim_event_reminder(guild_id, r.event["id"], kind, r.start_ms):
                claimed[kind].append(r)
    claimed_stages = [
        sr for sr in stage_candidates
        if await database.claim_event_reminder(guild_id, sr.reminder.event["id"], sr.kind, sr.reminder.start_ms)
    ]
    claimed_phases = [
        p for p in phase_candidates
        if await database.claim_event_reminder(guild_id, SVS_EVENT_ID, p.kind, p.round_start_ms)
    ]
    if not (any(claimed.values()) or claimed_stages or claimed_phases):
        return

    async def unclaim_all():
        for kind, reminders in claimed.items():
            for r in reminders:
                await database.release_event_reminder(guild_id, r.event["id"], kind, r.start_ms)
        for sr in claimed_stages:
            await database.release_event_reminder(guild_id, sr.reminder.event["id"], sr.kind, sr.reminder.start_ms)
        for p in claimed_phases:
            await database.release_event_reminder(guild_id, SVS_EVENT_ID, p.kind, p.round_start_ms)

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
            view=_build_view(claimed[KIND_START], claimed[KIND_ENDING], claimed[KIND_ENDED], claimed_stages, claimed_phases, prefix=role.mention if role else None),
            files=_icon_files(),
            allowed_mentions=discord.AllowedMentions(roles=True, everyone=False, users=False),
        )
    except discord.Forbidden:
        # Keep the claim: retrying every minute can't fix missing permissions. An admin re-running
        # /setupeventpanel is what fixes it, and future reminders will go through.
        logger.warning("Missing permission to send event reminders in channel %s (guild %s)", channel.id, guild_id)
    except discord.HTTPException:
        logger.exception("Failed to send event reminders to guild %s; will retry", guild_id)
        await unclaim_all()


async def send_test_reminders(bot: discord.Client, guild_id: int, offset_hours: int = 0) -> str:
    """Dev helper: post the reminder embed now, skipping the sent-reminder table so nothing is claimed.

    `offset_hours` shifts the simulated clock to reach start/ending/ended windows. Returns a status message.
    """
    target = next((t for t in await database.get_event_reminder_targets() if t["guild_id"] == guild_id), None)
    if target is None:
        return "❌ No event channel set up for this server. Run `/setupeventpanel` (and `/setup`) first."
    release_date = SERVERS.get(target["server_number"])
    if release_date is None:
        return "❌ Unknown server number."

    now = now_ms() + offset_hours * 60 * 60 * 1000
    disabled = await database.get_disabled_reminder_events(guild_id)
    server = Server(id=target["server_number"], release_date=release_date)
    started = compute_due_reminders(server, now, disabled)
    ending = compute_ending_soon_reminders(server, now, disabled)
    ended = compute_ended_reminders(server, now, disabled)
    stages = compute_stage_reminders(server, now, disabled)
    phases = compute_phase_reminders(server, now, disabled)
    if not (started or ending or ended or stages or phases):
        return "ℹ️ Nothing would be reminded at that time. Try a different `offset_hours`."

    channel = bot.get_channel(target["channel_id"])
    if not isinstance(channel, discord.abc.Messageable):
        return "❌ Event channel not found."
    await channel.send(view=_build_view(started, ending, ended, stages, phases, prefix="🧪 **Test reminder**"), files=_icon_files())
    return f"✅ Sent test reminder ({len(started)} started, {len(ending)} ending, {len(ended)} ended, {len(stages)} stage, {len(phases)} phase)."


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
