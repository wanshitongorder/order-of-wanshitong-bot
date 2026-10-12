"""
Event scheduling engine.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional, Union

from events.data import CHRONICLE_OF_HARMONY, SVS_PHASES, EventDef, SERVERS

DAY_MS = 86_400_000

CHRONICLE_UNLOCKS = {"base", "gate", "altar", "sanctum", "shrine", "legacy", "sanctuary", "temple"}
CHRONICLE_DURATIONS = {"temple": 2, "gate": 2}

CHRONICLE_LAST_DAY = CHRONICLE_OF_HARMONY[-1]["day"]  # 67


# --- Small data holders ----------------------------------------------------

@dataclass(frozen=True)
class Server:
    id: int
    release_date: str  # "YYYY-MM-DD"


@dataclass(frozen=True)
class EventStatus:
    is_active: bool = False
    is_all_time: bool = False
    is_disabled: bool = False
    remaining_time: Optional[int] = None  # ms
    next_start: Optional[int] = None      # epoch ms


@dataclass(frozen=True)
class EventContext:
    now: int              # epoch ms
    server_age: int        # whole days since release
    server_release: int    # epoch ms
    server: Server


def _default_status(**overrides) -> EventStatus:
    return EventStatus(**overrides)


# --- Time helpers ------------------------------------------------------

def _parse_date_ms(date_str: Optional[str]) -> Optional[int]:
    """Mirrors JS `new Date("YYYY-MM-DD").getTime()` (UTC midnight)."""
    if not date_str:
        return None
    dt = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    return int(dt.timestamp() * 1000)


def now_ms() -> int:
    return int(datetime.now(tz=timezone.utc).timestamp() * 1000)


def _day_to_ms(days: Union[int, float]) -> int:
    return int(days * DAY_MS)


def create_context(server: Server, *, now: Optional[int] = None) -> EventContext:
    now = now_ms() if now is None else now
    release = _parse_date_ms(server.release_date) or 0
    return EventContext(
        now=now,
        server_release=release,
        server=server,
        server_age=math.floor((now - release) / DAY_MS),
    )


# --- Event field helpers -------------------------------------------------

def _duration_days(event: EventDef) -> int:
    d = event.get("duration")
    return d if isinstance(d, int) else 0


def _repeat_days(event: EventDef) -> int:
    r = event.get("repeat")
    return r if isinstance(r, int) else 0


def _timing(event: EventDef) -> tuple[int, int]:
    return _duration_days(event), _repeat_days(event)


def _seed_start(event: EventDef, seed: str) -> Optional[int]:
    seeds = event.get("seed_start_date")
    if not seeds:
        return None
    return _parse_date_ms(seeds.get(seed))


def get_server_seed(server: Server) -> str:
    return "SEED_B" if server.id % 2 == 0 else "SEED_C"


# --- Core math (ported 1:1 from eventSchedule.ts) -------------------------

def _completed_events_from_start(
    event_start: int, repeat_days: int, duration_days: int, server_release_ms: int, reference_ms: int
) -> int:
    if repeat_days <= 0 or duration_days <= 0:
        return 0

    release_day = math.floor(server_release_ms / DAY_MS)
    now_day = math.floor(reference_ms / DAY_MS)
    anchor_day = math.floor(event_start / DAY_MS)

    diff_from_release = anchor_day - release_day
    offset = ((diff_from_release % repeat_days) + repeat_days) % repeat_days

    first_start_day = release_day + offset
    last_countable_day = now_day - duration_days

    if last_countable_day < first_start_day:
        return 0

    return math.floor((last_countable_day - first_start_day) / repeat_days) + 1


def _is_event_active(now: int, base_start: int, repeat_ms: int, duration_ms: int) -> bool:
    if now < base_start:
        return False
    return ((now - base_start) % repeat_ms) < duration_ms


def _compute_event_status(
    ctx: EventContext,
    start: Optional[int],
    duration_days: int,
    repeat_days: int,
    transition_start: Optional[int] = None,
) -> EventStatus:
    if start is None:
        return _default_status()

    now = ctx.now
    duration = _day_to_ms(duration_days)
    repeat = _day_to_ms(repeat_days)

    has_repeat = repeat > 0
    base_start = transition_start if transition_start is not None else start

    cycles = max(0, math.floor((now - base_start) / repeat)) if has_repeat else 0
    current_start = base_start + (cycles + 1) * repeat if transition_start is not None else base_start + cycles * repeat

    next_start: Optional[int] = None
    if has_repeat or now < start:
        if now < start:
            next_start = start
        else:
            next_start = current_start + (0 if transition_start is not None else repeat)

    is_active = transition_start is None and current_start <= now <= current_start + duration

    return EventStatus(
        is_active=is_active,
        is_all_time=False,
        is_disabled=False,
        remaining_time=(current_start + duration - now) if is_active else None,
        next_start=next_start if not is_active else None,
    )


def _compute_from_event(
    ctx: EventContext, event: EventDef, start: Optional[int], transition_start: Optional[int] = None
) -> EventStatus:
    duration, repeat = _timing(event)
    return _compute_event_status(ctx, start, duration, repeat, transition_start)


# --- Per-type handlers (ported 1:1) ---------------------------------------

def _minor(event: EventDef, ctx: EventContext) -> EventStatus:
    return _compute_from_event(ctx, event, _parse_date_ms(event.get("start_date")))


def _unique(event: EventDef, ctx: EventContext) -> EventStatus:
    duration, _ = _timing(event)
    start = _parse_date_ms(event.get("start_date"))
    if ctx.now >= (start or 0) + _day_to_ms(duration):
        return _default_status(is_disabled=True)
    return _compute_from_event(ctx, event, start)


def _seed_transition(event: EventDef, ctx: EventContext) -> tuple[Optional[int], Optional[int], int]:
    """Shared 4/5-cycle seed-transition logic used by TGL/Wheel/Desert Troublemakers."""
    duration, repeat = _timing(event)
    current_seed = get_server_seed(ctx.server)
    start_from_seed = _seed_start(event, current_seed)
    start_from_seed_a = _seed_start(event, "SEED_A")

    if start_from_seed is None:
        # Data gap: this event's seed_start_date is missing the server's
        # current seed. Fail safe (treat as "no cycles yet") rather than
        # crash the whole /events command over one bad entry.
        return start_from_seed, start_from_seed_a, 0

    event_count = _completed_events_from_start(start_from_seed, repeat, duration, ctx.server_release, ctx.now)
    return start_from_seed, start_from_seed_a, event_count


def _tgl_single(event: EventDef, ctx: EventContext) -> EventStatus:
    duration, repeat = _timing(event)
    start_from_seed, start_from_seed_a, event_count = _seed_transition(event, ctx)

    if event_count >= 5:
        return _default_status(is_disabled=True)

    if event_count < 4:
        start, transition = start_from_seed, None
    elif event_count == 4:
        if _is_event_active(ctx.now, start_from_seed_a, _day_to_ms(repeat), _day_to_ms(duration)):
            start, transition = start_from_seed_a, None
        else:
            start, transition = start_from_seed, start_from_seed_a
    else:
        start, transition = start_from_seed_a, None

    return _compute_from_event(ctx, event, start, transition)


def _tgl_cross(event: EventDef, ctx: EventContext) -> EventStatus:
    duration, repeat = _timing(event)
    _, start_from_seed_a, event_count = _seed_transition(event, ctx)

    if event_count < 5:
        return _default_status(is_disabled=True)

    return _compute_from_event(ctx, event, start_from_seed_a)


def _wheel(event: EventDef, ctx: EventContext) -> EventStatus:
    duration, repeat = _timing(event)
    start_from_seed, start_from_seed_a, event_count = _seed_transition(event, ctx)

    if event_count < 4:
        start, transition = start_from_seed, None
    elif event_count == 4:
        if _is_event_active(ctx.now, start_from_seed_a, _day_to_ms(repeat), _day_to_ms(duration)):
            start, transition = start_from_seed_a, None
        else:
            start, transition = start_from_seed, start_from_seed_a
    else:
        start, transition = start_from_seed_a, None

    return _compute_from_event(ctx, event, start, transition)


def _new_world(event: EventDef, ctx: EventContext) -> EventStatus:
    duration, repeat = _timing(event)
    if ctx.server_age > duration:
        return _default_status(is_disabled=True)
    return _compute_event_status(ctx, ctx.server_release, duration, repeat)


def _chronicle(event: EventDef, ctx: EventContext) -> EventStatus:
    base_duration = _duration_days(event)
    milestones = [e for e in CHRONICLE_OF_HARMONY if e["unlock"] in CHRONICLE_UNLOCKS]

    server_age = ctx.server_age
    if server_age >= 61:
        return _default_status(is_disabled=True)

    idx = next((i for i, e in enumerate(milestones) if server_age <= e["day"]), -1)
    if idx == -1:
        return _default_status()

    if milestones[idx]["day"] == server_age and idx + 1 < len(milestones):
        idx += 1

    current = milestones[idx]
    duration = CHRONICLE_DURATIONS.get(current["unlock"], base_duration)
    start = ctx.server_release + _day_to_ms(current["day"] - duration)

    return _compute_event_status(ctx, start, duration, 0)


TEMPLE_WAR_DISABLED = True  # Temple War is being reworked since SvS (renamed Guardian's Trial); flip once it returns


def _temple_war(event: EventDef, ctx: EventContext) -> EventStatus:
    if TEMPLE_WAR_DISABLED:
        return _default_status(is_disabled=True)
    duration, repeat = _timing(event)
    TEMPLE_UNLOCK = 61
    CHRONICLE_END = 67
    FIRST_APPEARANCE = CHRONICLE_END + 14

    if ctx.server_age <= TEMPLE_UNLOCK:
        return _default_status(is_disabled=True)

    if ctx.server_age < FIRST_APPEARANCE + 1:
        start = ctx.server_release + _day_to_ms(FIRST_APPEARANCE)
    else:
        start = _parse_date_ms(event.get("start_date"))

    return _compute_event_status(ctx, start, duration, repeat)


def _unalaq_pass(event: EventDef, ctx: EventContext) -> EventStatus:
    duration, repeat = _timing(event)
    START = 25
    END = START + duration
    if ctx.server_age > END:
        return _default_status(is_disabled=True)
    return _compute_event_status(ctx, ctx.server_release + _day_to_ms(START), duration, repeat)


def _desert_troublemakers(event: EventDef, ctx: EventContext) -> EventStatus:
    duration, repeat = _timing(event)
    start_from_seed, start_from_seed_a, event_count = _seed_transition(event, ctx)

    if event_count < 5:
        start, transition = start_from_seed, None
    elif event_count == 5:
        if _is_event_active(ctx.now, start_from_seed_a, _day_to_ms(repeat), _day_to_ms(duration)):
            start, transition = start_from_seed_a, None
        else:
            start, transition = start_from_seed, start_from_seed_a
    else:
        start, transition = start_from_seed_a, None

    return _compute_from_event(ctx, event, start, transition)


def _biweekly(event: EventDef, ctx: EventContext) -> EventStatus:
    current_seed = get_server_seed(ctx.server)

    if ctx.server_age <= 7:
        # BiWeekly events cannot start during the New World Event.
        return _default_status(is_disabled=True)

    if ctx.server_age > 52:
        return _compute_from_event(ctx, event, _seed_start(event, "SEED_A"))

    pair_parity_even = (ctx.server.id // 2) % 2 == 0

    if current_seed == "SEED_B":
        current_seed = "SEED_B" if pair_parity_even else "SEED_B2"
    elif current_seed == "SEED_C":
        current_seed = "SEED_C" if pair_parity_even else "SEED_C2"

    return _compute_from_event(ctx, event, _seed_start(event, current_seed))


VOM_TO_MGM_TRANSITION_DAY = 68  # servers open 68+ days switch from Vault to MGM


def _vom(event: EventDef, ctx: EventContext) -> EventStatus:
    if ctx.server_age >= VOM_TO_MGM_TRANSITION_DAY:
        return _default_status(is_disabled=True)
    return _compute_from_event(ctx, event, _parse_date_ms(event.get("start_date")))


def _mgm(event: EventDef, ctx: EventContext) -> EventStatus:
    if ctx.server_age < VOM_TO_MGM_TRANSITION_DAY:
        return _default_status(is_disabled=True)
    return _compute_from_event(ctx, event, _parse_date_ms(event.get("start_date")))


def _worldboss_single(event: EventDef, ctx: EventContext) -> EventStatus:
    if ctx.server_age >= 64:
        return _default_status(is_disabled=True)
    return _compute_from_event(ctx, event, _parse_date_ms(event.get("start_date")))


def _worldboss_multi(event: EventDef, ctx: EventContext) -> EventStatus:
    if ctx.server_age < 64:
        return _default_status(is_disabled=True)
    return _compute_from_event(ctx, event, _parse_date_ms(event.get("start_date")))


GLOWWORMS_RUSE_MIN_WORLD_AGE = 78  # worlds younger than this at the round's start don't take part


def _glowworms_ruse(event: EventDef, ctx: EventContext) -> EventStatus:
    duration, repeat = _timing(event)
    anchor = _parse_date_ms(event.get("start_date"))
    if anchor is None or repeat <= 0:
        return _default_status()

    cycles = max(0, math.floor((ctx.now - anchor) / _day_to_ms(repeat)))
    start = anchor + cycles * _day_to_ms(repeat)
    if ctx.now > start + _day_to_ms(duration):
        start += _day_to_ms(repeat)
    # Participation is decided when the round starts: skip rounds the world is too young for.
    while (start - ctx.server_release) / DAY_MS < GLOWWORMS_RUSE_MIN_WORLD_AGE:
        start += _day_to_ms(repeat)

    return _compute_event_status(ctx, start, duration, repeat)


def svs_phase_windows(round_start_ms: int) -> list[tuple[str, int, int]]:
    """Return (name, start_ms, end_ms) for each SvS phase of the round starting at round_start_ms."""
    return [
        (p["name"], round_start_ms + _day_to_ms(p["offset"]), round_start_ms + _day_to_ms(p["offset"] + p["duration"]))
        for p in SVS_PHASES
    ]


_HANDLERS = {
    "MINOR": _minor,
    "UNIQUE": _unique,
    "TGL": _tgl_single,
    "TGL_CROSSSERVER": _tgl_cross,
    "WHEEL": _wheel,
    "NEW_WORLD": _new_world,
    "CHRONICLE": _chronicle,
    "TEMPLE_WAR": _temple_war,
    "UNALAQ_PASS": _unalaq_pass,
    "DESERT_TROUBLEMAKERS": _desert_troublemakers,
    "BIWEEKLY": _biweekly,
    "VOM": _vom,
    "MGM": _mgm,
    "GLOWWORMS_RUSE": _glowworms_ruse,
    "WORLDBOSS_SINGLE": _worldboss_single,
    "WORLDBOSS_MULTI": _worldboss_multi,
}


# --- Public API ------------------------------------------------------------

def get_event_status(event: EventDef, server: Server, *, ctx: Optional[EventContext] = None) -> EventStatus:
    ctx = ctx or create_context(server)

    if event.get("type") == "ALL_TIME":
        return _default_status(is_all_time=True)

    handler = _HANDLERS.get(event.get("type", ""))
    if handler is None:
        return _default_status()

    return handler(event, ctx)


def sort_events(events: list[EventDef], server: Server, *, ctx: Optional[EventContext] = None) -> list[tuple[EventDef, EventStatus]]:
    """Returns (event, status) pairs ordered: active first (soonest-ending first), then upcoming (soonest-starting
    first), then all-time, then disabled.
    """
    ctx = ctx or create_context(server)
    pairs = [(e, get_event_status(e, server, ctx=ctx)) for e in events]

    def key(pair):
        _, s = pair
        return (
            1 if s.is_disabled else 0,
            1 if s.is_all_time else 0,
            0 if s.is_active else 1,
            s.remaining_time if (s.is_active and s.remaining_time is not None) else math.inf,
            s.next_start if s.next_start is not None else math.inf,
        )

    return sorted(pairs, key=key)


# --- Chronicle progress summary (for the /events embed) ---------------------

def get_chronicle_info(server_release_ms: int, *, now: Optional[int] = None) -> Optional[dict]:
    """Port of chronicle.ts's getChronicleInfo: current/next milestone + ETA."""
    now = now_ms() if now is None else now
    server_age = math.floor((now - server_release_ms) / DAY_MS)

    entries = CHRONICLE_OF_HARMONY
    current_index = -1
    for i, e in enumerate(entries):
        if server_age >= e["day"]:
            current_index = i

    if current_index == -1:
        return None

    current = entries[current_index]
    nxt = entries[current_index + 1] if current_index + 1 < len(entries) else None

    if nxt is None:
        if server_age <= current["day"]:
            return {"current": current, "next": None, "days_until_next": None,
                    "index": current_index + 1, "total": len(entries)}
        return None

    return {
        "current": current,
        "next": nxt,
        "days_until_next": nxt["day"] - server_age,
        "index": current_index + 1,
        "total": len(entries),
    }


# --- Cross-World Pool (port of ChroniclePanel.tsx) --------------------------

def get_server_pool(server_id: int) -> dict:
    if server_id <= 1008:
        return {"start": 1001, "end": 1008, "pool_number": 1}

    group_index = (server_id - 1009) // 4
    start = 1009 + group_index * 4
    return {"start": start, "end": start + 3, "pool_number": group_index + 2}


def _is_server_ready(release_date: str, *, now: Optional[int] = None) -> bool:
    now = now_ms() if now is None else now
    release = _parse_date_ms(release_date) or 0
    server_age = math.floor((now - release) / DAY_MS)
    return server_age > CHRONICLE_LAST_DAY - 2


def get_missing_pool_servers(pool: dict, *, now: Optional[int] = None) -> list[int]:
    """Server IDs in this pool that haven't finished their Chronicle yet (or don't exist)."""
    expected_ids = list(range(pool["start"], pool["end"] + 1))
    ready_ids = {
        sid for sid, release in SERVERS.items()
        if pool["start"] <= sid <= pool["end"] and _is_server_ready(release, now=now)
    }
    return [sid for sid in expected_ids if sid not in ready_ids]