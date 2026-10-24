"""
/stats: a view for alliance stats and leaderboards, with a dropdown to pick the stat and time range, plus pagination
buttons.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone

import discord

import database
from events.avatars import avatar_image

logger = logging.getLogger("wan-shi-tong-bot.stats_view")

AVATAR_ATTACHMENT = "avatar.png"
VIEW_TIMEOUT_SECONDS = 600
PAGE_SIZE = 10

STATS = ["overview", "power", "resources", "invasions"]
STAT_LABELS = {
    "overview": "📊 Alliance Overview",
    "power": "🏆 Power Leaderboard",
    "resources": "💰 Resource Leaderboard",
    "invasions": "⚔️ Invasion Damage Leaderboard",
}

# Which time-scope options are valid for each stat, and their labels.
SCOPES_BY_STAT = {
    "power": [("week", "🗓️ This Week"), ("growth", "📈 Growth"), ("all_time", "🌐 All Time")],
    "resources": [("week", "🗓️ This Week"), ("growth", "📈 Growth"), ("all_time", "🌐 All Time")],
    "invasions": [
        ("all_time", "🌐 All Time"),
        ("this_week", "🗓️ This Week"),
        ("specific_week", "📅 Specific Week"),
        ("specific_date", "📆 Specific Date"),
    ],
}
DEFAULT_SCOPE = {"power": "week", "resources": "week", "invasions": "all_time"}


_GROWTH_HINT = "Need at least two synced weeks to show growth — run `/sync` again after your next weekly export."
_GROWTH_HINT_SWEPT = "Need at least two weeks of data to show growth — check back next week."


def _fmt_number(n) -> str:
    if n is None:
        return "—"
    n = int(n)
    sign = "-" if n < 0 else ""
    n = abs(n)
    for unit, div in (("B", 1_000_000_000), ("M", 1_000_000), ("K", 1_000)):
        if n >= div:
            return f"{sign}{n / div:.2f}{unit}"
    return f"{sign}{n}"


def _fmt_delta(n) -> str:
    if n is None:
        return "—"
    n = int(n)
    sign = "+" if n >= 0 else "-"
    return f"{sign}{_fmt_number(abs(n))}"


def _fmt_pct(delta, previous_value) -> str:
    if not previous_value:  # zero or None — percentage is undefined, not "0%"
        return "new" if delta and delta > 0 else "—"
    pct = (delta / previous_value) * 100
    return f"{pct:+.1f}%"


def _fmt_timestamp(unix_ts) -> str:
    if not unix_ts:
        return "never"
    dt = datetime.fromtimestamp(unix_ts, tz=timezone.utc)
    return f"<t:{int(dt.timestamp())}:R>"


async def _sweep_source_note(guild_id: int) -> str:
    """Footer note for swept views: where the data comes from and when the source's snapshot was taken."""
    note = "Data from Deng's Den (dengsden.com)"
    run = await database.get_sweep_run(guild_id)
    if run:
        dt = datetime.fromtimestamp(run["snapshot_at"], tz=timezone.utc)
        note += f" · swept {dt:%b} {dt.day}, {dt.hour}:{dt:%M} UTC"
    return note


def _tag(tag) -> str:
    return f" [{tag}]" if tag else ""


def _medal(rank: int) -> str:
    return {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, f"`#{rank}`")


def _paginate(rows: list[dict], page: int) -> tuple[list[dict], int, int]:
    """Returns (rows_for_page, clamped_page, total_pages). total_pages is at least 1."""
    total_pages = max(1, (len(rows) + PAGE_SIZE - 1) // PAGE_SIZE)
    page = max(0, min(page, total_pages - 1))
    start = page * PAGE_SIZE
    return rows[start : start + PAGE_SIZE], page, total_pages


async def build_sweep_overview_embed(state: "StatsState") -> discord.Embed:
    """Overview for the special guilds: the whole server (all tracked alliances) or one alliance."""
    overview = await database.get_sweep_overview(state.guild_id, state.alliance)
    if overview is None:
        return discord.Embed(
            title="No data yet",
            description="No data has been collected for this view yet. It is refreshed once a day.",
            color=discord.Color.orange(),
        )

    state.avatar_id = overview.get("avatar") if state.alliance != database.ALL_SWEPT else None
    server = f"Server {overview['server_number']}" if overview.get("server_number") else "Server"
    whole_server = state.alliance == database.ALL_SWEPT
    embed = discord.Embed(title=f"{server} — Top Alliances" if whole_server else f"{state.alliance}{_tag(overview['tag'])} — {server}", color=discord.Color.blurple())
    embed.add_field(name="Players" if whole_server else "Members", value=f"**{overview['current_members']}**", inline=True)
    embed.add_field(name="All-Time Tracked", value=f"**{overview['tracked']}**\n*Includes players who've since left*", inline=True)
    embed.add_field(name="Last updated", value=_fmt_timestamp(overview["last_updated"]), inline=True)

    week, totals = overview["latest_week"], overview["totals"]
    if week and totals:
        embed.add_field(
            name=f"Latest week (W{week.get('week_number')})",
            value=(
                f"Total power: **{_fmt_number(totals['power'])}**\n"
                f"Total resources: **{_fmt_number(totals['resources'])}**\n"
                f"Stats recorded for **{totals['records']}** members this week"
            ),
            inline=False,
        )
    if overview["breakdown"]:
        lines = [f"{_medal(i)} **{a['name']}**{_tag(a['tag'])} — {_fmt_number(a['power'])} power ({a['members']} members)" for i, a in enumerate(overview["breakdown"], start=1)]
        embed.add_field(name="Alliances", value="\n".join(lines), inline=False)
    embed.set_footer(text="Use the dropdown below to view a leaderboard.")
    return embed


async def build_overview_embed(state: "StatsState") -> discord.Embed:
    if state.alliance is not None:
        return await build_sweep_overview_embed(state)
    overview = await database.get_alliance_overview(state.guild_id)
    if overview is None:
        return discord.Embed(
            title="No data yet",
            description="No alliance data has been synced for this server. Run `/sync` with a `.owstcanonical` export first.",
            color=discord.Color.orange(),
        )

    title = f"{overview['name']} [{overview['tag']}]"
    if overview.get("server_number"):
        title += f" — Server {overview['server_number']}"
    embed = discord.Embed(title=title, color=discord.Color.blurple())
    embed.add_field(
        name="Current Members",
        value=f"**{overview['current_member_count']}**\n*In the alliance now*",
        inline=True,
    )
    embed.add_field(
        name="Active",
        value=f"**{overview['active_count']}**\n*Active and still playing*",
        inline=True,
    )
    embed.add_field(
        name="Inactive",
        value=f"**{overview['inactive_count']}**\n*In the alliance but has been quiet*",
        inline=True,
    )
    embed.add_field(
        name="All-Time Tracked",
        value=f"**{overview['alltime_tracked_count']}**\n*Includes members who've since left*",
        inline=True,
    )
    embed.add_field(name="Last synced", value=_fmt_timestamp(overview["last_synced_at"]), inline=True)

    week = overview["latest_week"]
    if week:
        embed.add_field(
            name=f"Latest week (W{week.get('week_number')})",
            value=(
                f"Total power: **{_fmt_number(week['total_power'])}**\n"
                f"Total resources: **{_fmt_number(week['total_resources'])}**\n"
                f"Stats recorded for **{week['member_records']}** members this week"
            ),
            inline=False,
        )
    embed.set_footer(text="Use the dropdown below to view a leaderboard.")
    return embed


async def build_power_embed(state: "StatsState") -> discord.Embed:
    if state.scope == "all_time":
        rows = await database.get_power_alltime(state.guild_id, alliance=state.alliance)
        footer = "All time (peak power per player)"
        return _build_leaderboard_embed(STAT_LABELS["power"], discord.Color.gold(), rows, state, footer, unit="", show_departed=True)
    elif state.scope == "growth":
        growth = await database.get_power_growth(state.guild_id, alliance=state.alliance)
        if growth is None:
            return discord.Embed(
                title=STAT_LABELS["power"],
                description=_GROWTH_HINT_SWEPT if state.alliance else _GROWTH_HINT,
                color=discord.Color.orange(),
            )
        footer = f"Week {growth['previous_week']['week_number']} → Week {growth['latest_week']['week_number']}"
        return _build_growth_embed(STAT_LABELS["power"], discord.Color.gold(), growth["rows"], state, footer)
    else:
        week = await database.get_latest_week(state.guild_id)
        if week is None:
            return discord.Embed(
                title=STAT_LABELS["power"],
                description="No weekly data has been synced yet. Run `/sync` first.",
                color=discord.Color.orange(),
            )
        rows = await database.get_power_leaderboard(state.guild_id, week["week_id"], alliance=state.alliance)
        footer = f"Week {week.get('week_number')}"
        return _build_leaderboard_embed(STAT_LABELS["power"], discord.Color.gold(), rows, state, footer, unit="")


async def build_resources_embed(state: "StatsState") -> discord.Embed:
    if state.scope == "all_time":
        rows = await database.get_resources_alltime(state.guild_id, alliance=state.alliance)
        footer = "All time (peak resources per player)"
        return _build_leaderboard_embed(STAT_LABELS["resources"], discord.Color.green(), rows, state, footer, unit="", show_departed=True)
    elif state.scope == "growth":
        growth = await database.get_resources_growth(state.guild_id, alliance=state.alliance)
        if growth is None:
            return discord.Embed(
                title=STAT_LABELS["resources"],
                description=_GROWTH_HINT_SWEPT if state.alliance else _GROWTH_HINT,
                color=discord.Color.orange(),
            )
        footer = f"Week {growth['previous_week']['week_number']} → Week {growth['latest_week']['week_number']}"
        return _build_growth_embed(STAT_LABELS["resources"], discord.Color.green(), growth["rows"], state, footer)
    else:
        week = await database.get_latest_week(state.guild_id)
        if week is None:
            return discord.Embed(
                title=STAT_LABELS["resources"],
                description="No weekly data has been synced yet. Run `/sync` first.",
                color=discord.Color.orange(),
            )
        rows = await database.get_resource_leaderboard(state.guild_id, week["week_id"], alliance=state.alliance)
        footer = f"Week {week.get('week_number')}"
        return _build_leaderboard_embed(STAT_LABELS["resources"], discord.Color.green(), rows, state, footer, unit="")


async def build_invasion_embed(state: "StatsState") -> discord.Embed:
    if state.scope == "this_week":
        week = await database.get_latest_week(state.guild_id)
        if week is None:
            rows, footer = [], "This week"
        else:
            rows = await database.get_invasion_leaderboard(
                state.guild_id, iso_year=week["year"], iso_week=week["week_number"]
            )
            footer = f"Week {week.get('week_number')}"
    elif state.scope == "specific_week":
        weeks = await database.get_available_weeks(state.guild_id)
        target = next((w for w in weeks if w["week_id"] == state.week_id), weeks[0] if weeks else None)
        if target is None:
            rows, footer = [], "No weeks available"
        else:
            state.week_id = target["week_id"]
            rows = await database.get_invasion_leaderboard(
                state.guild_id, iso_year=target["year"], iso_week=target["week_number"]
            )
            footer = f"Week {target['week_number']}"
    elif state.scope == "specific_date":
        dates = await database.get_available_invasion_dates(state.guild_id)
        target = state.date_str if state.date_str in dates else (dates[0] if dates else None)
        if target is None:
            rows, footer = [], "No invasion dates available"
        else:
            state.date_str = target
            rows = await database.get_invasion_leaderboard(state.guild_id, date_str=target)
            footer = target
    else:  # all_time
        rows = await database.get_invasion_leaderboard(state.guild_id)
        footer = "All time"

    return _build_leaderboard_embed(
        STAT_LABELS["invasions"], discord.Color.red(), rows, state, footer, unit=" dmg",
        show_count=True, show_departed=(footer == "All time"),
    )


def _build_growth_embed(
    title: str,
    color: discord.Color,
    rows: list[dict],
    state: "StatsState",
    footer_scope: str,
) -> discord.Embed:
    """Like _build_leaderboard_embed but formats each row as a week-over-week change: +delta (pct%) → current value.
    Rows are already sorted by absolute delta descending (biggest gains first; big losses sort to the bottom rather
    than being hidden).
    """
    page_rows, clamped_page, total_pages = _paginate(rows, state.page)
    state.page = clamped_page

    if not rows:
        description = "No players had a record in both of the last two synced weeks."
    else:
        start_rank = clamped_page * PAGE_SIZE + 1
        lines = []
        for i, r in enumerate(page_rows, start=start_rank):
            delta_str = _fmt_delta(r["delta"])
            pct_str = _fmt_pct(r["delta"], r["previous_value"])
            current_str = _fmt_number(r["current_value"])
            lines.append(f"{_medal(i)} **{r['name']}** — {delta_str} ({pct_str}) → {current_str}")
        description = "\n".join(lines)

    embed = discord.Embed(title=title, description=description, color=color)
    embed.set_footer(text=f"{footer_scope} • Page {clamped_page + 1}/{total_pages}")
    return embed


def _build_leaderboard_embed(
    title: str,
    color: discord.Color,
    rows: list[dict],
    state: "StatsState",
    footer_scope: str,
    unit: str = "",
    show_count: bool = False,
    show_departed: bool = False,
) -> discord.Embed:
    page_rows, clamped_page, total_pages = _paginate(rows, state.page)
    state.page = clamped_page  # keep state in sync if it was out of range
    show_departed = show_departed or bool(state.alliance)  # the per-alliance views flag leavers on every board

    if not rows:
        description = "No records found for this view. Try a different time scope, or run `/sync` first."
    else:
        start_rank = clamped_page * PAGE_SIZE + 1
        lines = []
        for i, r in enumerate(page_rows, start=start_rank):
            extra = f" ({r['invasion_count']} invasion{'s' if r['invasion_count'] != 1 else ''})" if show_count else ""
            departed = " 🕊️" if show_departed and r.get("active") == "Historical" else ""
            lines.append(f"{_medal(i)} **{r['name']}**{departed} — {_fmt_number(r['value'])}{unit}{extra}")
        description = "\n".join(lines)

    embed = discord.Embed(title=title, description=description, color=color)
    footer = f"{footer_scope} • Page {clamped_page + 1}/{total_pages}"
    if show_departed:
        footer += " • 🕊️ = no longer in the alliance"
    embed.set_footer(text=footer)
    return embed


BUILDERS = {
    "overview": build_overview_embed,
    "power": build_power_embed,
    "resources": build_resources_embed,
    "invasions": build_invasion_embed,
}


class StatsState:
    """Mutable state for one /stats message. Kept separate from the View for clarity."""

    def __init__(self, guild_id: int, alliance: str | None = None):
        self.guild_id = guild_id
        self.avatar_id: str | None = None  # set by the sweep overview: the alliance's avatar id
        self.alliance = alliance  # None = this guild's own alliance (/sync data); else an alliance name or database.ALL_SWEPT
        self.stat = "overview"  # Changed from "power" to "overview"
        self.scope = DEFAULT_SCOPE.get("overview", "all_time")  # Safely defaults since overview has no scopes
        self.week_id: str | None = None
        self.date_str: str | None = None
        self.page = 0

    def set_stat(self, stat: str) -> None:
        self.stat = stat
        self.scope = DEFAULT_SCOPE.get(stat, "all_time")
        self.week_id = None
        self.date_str = None
        self.page = 0

    def set_scope(self, scope: str) -> None:
        self.scope = scope
        self.week_id = None
        self.date_str = None
        self.page = 0


class StatSelect(discord.ui.Select):
    def __init__(self, state: StatsState):
        options = [
            discord.SelectOption(label=STAT_LABELS[key], value=key, default=(key == state.stat))
            for key in STATS
            if not (state.alliance and key == "invasions")  # no invasion data for the daily-collected guilds
        ]
        super().__init__(placeholder="Choose a stat to view...", options=options, min_values=1, max_values=1, row=0)

    async def callback(self, interaction: discord.Interaction):
        view: StatsView = self.view
        view.state.set_stat(self.values[0])
        await view.refresh(interaction)


class ScopeSelect(discord.ui.Select):
    def __init__(self, state: StatsState):
        choices = SCOPES_BY_STAT.get(state.stat, [])
        options = [
            discord.SelectOption(label=label, value=value, default=(value == state.scope))
            for value, label in choices
        ]
        super().__init__(placeholder="Time range...", options=options, min_values=1, max_values=1, row=1)

    async def callback(self, interaction: discord.Interaction):
        view: StatsView = self.view
        view.state.set_scope(self.values[0])
        await view.refresh(interaction)


class WeekPickSelect(discord.ui.Select):
    def __init__(self, state: StatsState, weeks: list[dict]):
        options = [
            discord.SelectOption(
                label=f"Week {w['week_number']} ({w['year']})",
                value=w["week_id"],
                default=(w["week_id"] == state.week_id),
            )
            for w in weeks
        ] or [discord.SelectOption(label="No weeks available", value="__none__")]
        super().__init__(placeholder="Pick a week...", options=options, min_values=1, max_values=1, row=2)

    async def callback(self, interaction: discord.Interaction):
        view: StatsView = self.view
        if self.values[0] != "__none__":
            view.state.week_id = self.values[0]
            view.state.page = 0
        await view.refresh(interaction)


class DatePickSelect(discord.ui.Select):
    def __init__(self, state: StatsState, dates: list[str]):
        options = [
            discord.SelectOption(label=d, value=d, default=(d == state.date_str)) for d in dates
        ] or [discord.SelectOption(label="No dates available", value="__none__")]
        super().__init__(placeholder="Pick a date...", options=options, min_values=1, max_values=1, row=2)

    async def callback(self, interaction: discord.Interaction):
        view: StatsView = self.view
        if self.values[0] != "__none__":
            view.state.date_str = self.values[0]
            view.state.page = 0
        await view.refresh(interaction)


class PrevButton(discord.ui.Button):
    def __init__(self):
        super().__init__(label="◀ Prev", style=discord.ButtonStyle.secondary, row=3)

    async def callback(self, interaction: discord.Interaction):
        view: StatsView = self.view
        view.state.page = max(0, view.state.page - 1)
        await view.refresh(interaction)


class PageIndicatorButton(discord.ui.Button):
    def __init__(self, label: str):
        super().__init__(label=label, style=discord.ButtonStyle.secondary, disabled=True, row=3)


class NextButton(discord.ui.Button):
    def __init__(self):
        super().__init__(label="Next ▶", style=discord.ButtonStyle.secondary, row=3)

    async def callback(self, interaction: discord.Interaction):
        view: StatsView = self.view
        view.state.page += 1  # clamped inside _build_leaderboard_embed on next render
        await view.refresh(interaction)


class StatsView(discord.ui.View):
    def __init__(self, guild_id: int, alliance: str | None = None):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.state = StatsState(guild_id, alliance)
        self.message: discord.Message | None = None
        self.avatar_path = None  # alliance avatar for the overview of /alliancestats; attached only while the overview is shown

    def avatar_file(self) -> list[discord.File]:
        """The `files=` list for the first send."""
        return [discord.File(self.avatar_path, filename=AVATAR_ATTACHMENT)] if self.avatar_path else []

    async def _rebuild_items(self) -> discord.Embed:
        """Query data, build the embed, and rebuild the component layout to match current state."""
        embed = await BUILDERS[self.state.stat](self.state)
        if self.state.alliance is not None:
            note = await _sweep_source_note(self.state.guild_id)
            embed.set_footer(text=f"{embed.footer.text} • {note}" if embed.footer and embed.footer.text else note)
        self.avatar_path = await avatar_image(self.state.avatar_id) if self.state.stat == "overview" else None
        if self.avatar_path:
            embed.set_thumbnail(url=f"attachment://{AVATAR_ATTACHMENT}")

        self.clear_items()
        self.add_item(StatSelect(self.state))

        if self.state.stat != "overview":
            self.add_item(ScopeSelect(self.state))

            if self.state.stat == "invasions" and self.state.scope == "specific_week":
                weeks = await database.get_available_weeks(self.state.guild_id)
                self.add_item(WeekPickSelect(self.state, weeks))
            elif self.state.stat == "invasions" and self.state.scope == "specific_date":
                dates = await database.get_available_invasion_dates(self.state.guild_id)
                self.add_item(DatePickSelect(self.state, dates))

            # Page indicator label is parsed back out of the embed footer we just built,
            # so Prev/Next reflect the exact same pagination the embed used.
            page_label = "Page 1/1"
            if embed.footer and embed.footer.text:
                for part in embed.footer.text.split("•"):
                    part = part.strip()
                    if part.startswith("Page"):
                        page_label = part
                        break
            self.add_item(PrevButton())
            self.add_item(PageIndicatorButton(page_label))
            self.add_item(NextButton())

        return embed

    async def refresh(self, interaction: discord.Interaction) -> None:
        try:
            embed = await self._rebuild_items()
        except Exception:
            logger.exception("Failed to refresh /stats view (stat=%s, scope=%s)", self.state.stat, self.state.scope)
            await interaction.response.send_message(
                "❌ Something went wrong loading that view. This has been logged.", ephemeral=True
            )
            return
        if self.state.alliance is None:
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            # An attachment stays on the message until it's dropped, and unreferenced it shows as a loose image under the
            # leaderboards: re-attach the avatar for the overview, clear it for every other view.
            await interaction.response.edit_message(embed=embed, view=self, attachments=self.avatar_file())

    async def initial_embed(self) -> discord.Embed:
        return await self._rebuild_items()

    async def on_timeout(self) -> None:
        for item in self.children:
            item.disabled = True
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass