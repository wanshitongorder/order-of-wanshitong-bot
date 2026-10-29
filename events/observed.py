"""
Weekly report of the recovering (power dropped) and inactive (no movement for 2+ weeks) players, computed from the stored
weekly records, and of the players who joined or left an alliance since the previous report (roster_changes, recorded by
the sweep), posted once per ISO week (channels set with /reportpanel): to each alliance's own channel in the special
guilds, after a sweep, and to the guild's single channel elsewhere (no joins or leaves there), by an hourly loop.
/inactives shares the wording.
"""
from __future__ import annotations

import datetime as dt
import logging

import discord
from discord.ext import tasks

import database
from views.roster_copy import copy_view

logger = logging.getLogger("arc-alliance-bot")

KIND_LABELS = {"recovering": "🩹 Recovering", "inactive": "⚠️ Inactive"}
CHANGE_LABELS = {"joined": "➕ Joined", "left": "➖ Left"}
REPORT_LINES = 20  # per kind


def entry_line(entry: dict) -> str:
    """One recovering or inactive player as a line: name and what changed."""
    if entry["kind"] == "recovering":
        peak, power = entry.get("peak_power"), entry.get("power")
        detail = f"power {power:,} (was {peak:,})" if peak and power is not None else "power dropped"
    else:
        detail = f"no change since {entry['since']}" if entry.get("since") else "no change for 2+ weeks"
    return f"**{entry['name']}** — {detail}"


def iso_week_key(now: dt.datetime | None = None) -> str:
    year, week, _ = (now or dt.datetime.now(dt.timezone.utc)).isocalendar()
    return f"{year}-W{week:02d}"


def change_line(change: dict) -> str:
    """One join or leave as a line: name and, when it was a move between alliances, where from or to."""
    other = change.get("other_alliance")
    if not other:
        return f"**{change['player_name']}**"
    return f"**{change['player_name']}** ({'from' if change['kind'] == 'joined' else 'to'} {other})"


def build_report_embed(alliance: str, entries: list[dict], changes: list[dict] = ()) -> discord.Embed:
    title = "Weekly report" if changes else "Inactives"
    embed = discord.Embed(title=f"{'📋' if changes else '💤'} {title} — {alliance}" if alliance else f"💤 {title}", color=discord.Color.orange())
    for kind, label in CHANGE_LABELS.items():
        rows = [c for c in changes if c["kind"] == kind]
        if not rows:
            continue
        lines = [change_line(c) for c in rows[:REPORT_LINES]]
        if len(rows) > REPORT_LINES:
            lines.append(f"…and {len(rows) - REPORT_LINES} more")
        embed.add_field(name=f"{label} ({len(rows)})", value="\n".join(lines)[:1024], inline=False)
    for kind, label in KIND_LABELS.items():
        rows = [e for e in entries if e["kind"] == kind]
        if not rows:
            continue
        lines = [entry_line(e) for e in rows[:REPORT_LINES]]
        if len(rows) > REPORT_LINES:
            lines.append(f"…and {len(rows) - REPORT_LINES} more")
        embed.add_field(name=f"{label} ({len(rows)})", value="\n".join(lines)[:1024], inline=False)
    footer = ("Recovering: power dropped, cleared once it is back above the old peak. "
              "Inactive: power, resources and PVP points unchanged for 2+ weeks.")
    if changes:
        footer = "Joined / Left: roster changes the daily sync noticed since the last report. " + footer
    embed.set_footer(text=footer[:2048])
    return embed


async def post_weekly_reports(bot: discord.Client, guild_id: int) -> None:
    """
    Post each alliance's report to its channel (an empty alliance name = the guild's single channel), at most once per
    ISO week and never when it has nothing to list: recovering and inactive players, plus (swept alliances) the joins and
    leaves since the previous report, with buttons to copy their names.
    """
    week = iso_week_key()
    for alliance, target in (await database.get_observed_channels(guild_id)).items():
        if target["last_post_week"] == week:
            continue
        entries = await database.compute_player_watch(guild_id, alliance or None, swept=bool(alliance))
        changes = await database.get_pending_roster_changes(guild_id, alliance) if alliance else []
        if not entries and not changes:
            continue
        channel = bot.get_channel(target["channel_id"])
        if not isinstance(channel, discord.abc.Messageable):
            logger.warning("Observed report for %s in guild %s: channel %s not found", alliance, guild_id, target["channel_id"])
            continue
        report_id = await database.claim_roster_changes(guild_id, alliance) if changes else None
        try:
            await channel.send(embed=build_report_embed(alliance, entries, changes), view=copy_view(report_id, changes) if report_id else None)
        except (discord.Forbidden, discord.HTTPException):
            logger.warning("Observed report for %s in guild %s: couldn't post to channel %s", alliance, guild_id, target["channel_id"])
            if report_id:
                await database.release_roster_changes(report_id)
            continue
        await database.mark_observed_posted(guild_id, alliance, week)


def start_observed_loop(bot: discord.Client) -> None:
    """
    Hourly: post the weekly report to the single channel of every guild the sweep doesn't cover (once per ISO week).
    """

    @tasks.loop(hours=1)
    async def observed_loop():
        swept = await database.list_sweep_guilds()
        for guild_id in await database.list_single_observed_guilds():
            if guild_id in swept:
                continue
            try:
                await post_weekly_reports(bot, guild_id)
            except Exception:
                logger.exception("Observed report failed for guild %s", guild_id)

    @observed_loop.before_loop
    async def _wait_ready():
        await bot.wait_until_ready()

    observed_loop.start()
