"""
Manual gatherer timers (/gathertimer): the game doesn't expose gather durations, so players enter them by hand.
A periodic loop tells each player when a timer is done, by DM or in the channel they set it in
(their choice, stored in gather_prefs). Timers store an absolute end time, so a restart only delays them.
"""
from __future__ import annotations

import logging

import discord
from discord.ext import tasks

import database
from events.schedule import DAY_MS, now_ms

logger = logging.getLogger("wan-shi-tong-bot.gather_timers")

LOOP_INTERVAL_SECONDS = 15  # timers are accurate to the second, so check more often than once a minute
PRUNE_AFTER_MS = 30 * DAY_MS
MAX_DURATION_SEC = 72 * 3600

# resource key -> (emoji, label)
RESOURCES: dict[str, tuple[str, str]] = {
    "food": ("<:cab:1552248868576698368>", "Food"),
    "wood": ("<:wood:1552248876176637993>", "Wood"),
    "stone": ("<:stone:1552248885311832064>", "Stone"),
    "gold": ("<:coin:1552248845210091522>", "Gold"),
    "airship1": ("<:airship:1555449880879566960>", "Airship 1"),
    "airship2": ("<:airship:1555449880879566960>", "Airship 2"),
}
AIRSHIPS = ("airship1", "airship2")  # timed by rarity instead of a typed duration

# Airship trip length by slot rarity: key -> (emoji, label, seconds)
RARITIES: dict[str, tuple[str, str, int]] = {
    "c": ("🟢", "C (green)", 3 * 3600),
    "b": ("🔵", "B (blue)", 3 * 3600 + 1800),
    "a": ("🟣", "A (purple)", 4 * 3600),
    "s": ("🟠", "S (orange)", 4 * 3600 + 1800),
}


def format_duration(seconds: int) -> str:
    hours, rest = divmod(seconds, 3600)
    mins, secs = divmod(rest, 60)
    parts = [f"{value}{unit}" for value, unit in ((hours, "h"), (mins, "m"), (secs, "s")) if value]
    return " ".join(parts) or "0s"


def ready_message(resource: str, duration_sec: int) -> str:
    emoji, label = RESOURCES[resource]
    if resource in AIRSHIPS:
        return f"{emoji} Your **{label}** is ready! (timer: {format_duration(duration_sec)})"
    return f"{emoji} Your **{label}** gatherers are ready! (timer: {format_duration(duration_sec)})"


def _open_panel_view(timer: dict) -> discord.ui.View | None:
    """A link button to the channel where the timer was set (its /gathertimer panel lives there), or None if unknown."""
    if not timer["channel_id"]:
        return None
    view = discord.ui.View()
    view.add_item(discord.ui.Button(
        label="Open timers", emoji="⏱️", url=f"https://discord.com/channels/{timer['guild_id']}/{timer['channel_id']}"))
    return view


async def _deliver(bot: discord.Client, timer: dict, mode: str) -> None:
    """Send one notification. Raises discord.HTTPException on a transient failure; swallows undeliverable ones."""
    user_id = timer["user_id"]
    content = ready_message(timer["resource"], timer["duration_sec"])

    if mode == "dm":
        try:
            user = await bot.fetch_user(user_id)
            await user.send(content, view=_open_panel_view(timer))
            return
        except discord.Forbidden:
            # DMs closed: fall back to the channel below
            logger.warning("Could not DM user %s (DMs closed or blocked); falling back to channel %s", user_id, timer["channel_id"])

    channel = bot.get_channel(timer["channel_id"]) if timer["channel_id"] else None
    if not isinstance(channel, discord.abc.Messageable):
        logger.warning("No way to notify user %s about their %s timer (channel %s not found)", user_id, timer["resource"], timer["channel_id"])
        return
    try:
        await channel.send(
            f"<@{user_id}> {content}",
            view=_open_panel_view(timer),
            allowed_mentions=discord.AllowedMentions(users=[discord.Object(id=user_id)], roles=False, everyone=False),
        )
    except discord.Forbidden:
        logger.warning("Missing permission to notify user %s in channel %s", user_id, timer["channel_id"])


def start_gather_loop(bot: discord.Client) -> None:
    @tasks.loop(seconds=LOOP_INTERVAL_SECONDS)
    async def gather_loop():
        now = now_ms()
        for timer in await database.get_due_gather_timers(now):
            key = (timer["guild_id"], timer["user_id"], timer["resource"], timer["ends_at_ms"])
            try:
                if not await database.claim_gather_timer(*key):
                    continue
                mode = await database.get_gather_mode(timer["guild_id"], timer["user_id"])
                try:
                    await _deliver(bot, timer, mode)
                except discord.HTTPException:
                    await database.release_gather_timer(*key)
                    raise
            except Exception:
                logger.exception("Gather timer failed for user %s", timer["user_id"])
        await database.prune_gather_timers(now - PRUNE_AFTER_MS)

    @gather_loop.before_loop
    async def _wait_ready():
        await bot.wait_until_ready()

    gather_loop.start()
