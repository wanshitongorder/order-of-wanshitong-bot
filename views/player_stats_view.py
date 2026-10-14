"""
/playerstats: a view for one player's profile plus their power, resource, and invasion history, one synced week at a
time.
"""
from __future__ import annotations

import logging

import discord

from datetime import datetime, timezone

import database
from events.avatars import avatar_image
from views.stats_view import VIEW_TIMEOUT_SECONDS, _fmt_delta, _fmt_number, _fmt_pct

logger = logging.getLogger("arc-alliance-bot")

AVATAR_ATTACHMENT = "avatar.png"

MAX_BATTLE_ROWS = 10  # keeps the battle-record field well under Discord's 1024-char field value limit

def _fmt_utc(value: str | None) -> str:
    """'2026-09-18T14:00' -> '2026-09-18 14:00 UTC' (unparseable values pass through)."""
    if not value:
        return "—"
    return value.replace("T", " ")[:16] + " UTC"


STATUS_LABELS = {
    "Yes": ("🟢 Active", "Active and still playing"),
    "No": ("🟡 Inactive", "In the alliance but has been quiet"),
    "Historical": ("⚪ Departed", "No longer in the alliance"),
}

def _fmt_collected(date_str: str | None) -> str:
    """Format a week's collected/end date as a Discord timestamp (renders in each viewer's own local timezone, `:f` =
    short date/time style. Swap for `:R` for relative "3 days ago" style instead). Falls back to the raw string if it
    can't be parsed, since exports have used a couple of different date formats over time (bare date, space-separated
    datetime, ISO with a UTC offset).
    """
    if not date_str:
        return "unknown"
    text = date_str.strip()
    dt = None
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            dt = datetime.strptime(text, fmt)
            break
        except ValueError:
            continue
    if dt is None:
        return text  # unrecognized format
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return f"<t:{int(dt.timestamp())}:f>"

def _fmt_inactive_since(value: str) -> str:
    """Discord timestamp (date plus relative) when parseable, otherwise the raw export string."""
    stamp = _fmt_collected(value)
    if not stamp.startswith("<t:"):
        return stamp
    return f"{stamp.replace(':f>', ':D>')}\n{stamp.replace(':f>', ':R>')}"


class PlayerStatsState:
    """Mutable state for one /playerstats message."""

    def __init__(self, guild_id: int, player_id: int):
        self.guild_id = guild_id
        self.player_id = player_id
        self.week_id: str | None = None  # None = default to the latest week on first load
        self.step = 0  # -1 / +1, set by Prev/Next, consumed on next rebuild

    def set_week(self, week_id: str) -> None:
        self.week_id = week_id
        self.step = 0


async def _load_player_context(state: PlayerStatsState):
    """Fetch the player and their weekly history, resolve which week index the view should show (honoring a pending
    Prev/Next step), and update state to match. Returns (player, history, idx). idx is None if the player has no
    weekly history at all (or the player itself wasn't found).
    """
    player = await database.get_player(state.guild_id, state.player_id)
    if player is None:
        state.step = 0
        return None, [], None

    history = await database.get_player_weekly_history(state.guild_id, state.player_id)
    if not history:
        state.step = 0
        return player, [], None

    if state.week_id is None:
        idx = len(history) - 1
    else:
        idx = next((i for i, w in enumerate(history) if w["week_id"] == state.week_id), len(history) - 1)
    idx = max(0, min(len(history) - 1, idx + state.step))

    state.step = 0
    state.week_id = history[idx]["week_id"]
    return player, history, idx


async def _render_embed(state: PlayerStatsState, player: dict | None, history: list[dict], idx: int | None) -> discord.Embed:
    if player is None:
        return discord.Embed(
            title="Player not found",
            description="No record for this player on this server anymore.",
            color=discord.Color.orange(),
        )

    status_label, status_desc = STATUS_LABELS.get(player["active"], ("❓ Unknown", "Status not recorded"))

    embed = discord.Embed(
        title=f"📜 {player['player_name']}",
        description=(
            f"Player ID `{player['player_id']}`"
            + (f" • Alliance: {player['alliance']}" + (f" [{player['alliance_tag']}]" if player.get("alliance_tag") else "") if player.get("alliance") else "")
            + (f" • Role: {player['alliance_role']}" if player["alliance_role"] else "")
        ),
        color=discord.Color.dark_gold(),
    )
    # Once players.avatar_url (or similar) exists:
    # if player.get("avatar_url"):
    #     embed.set_thumbnail(url=player["avatar_url"])

    status_value = f"{status_label}\n*{status_desc}*"
    if player["active"] != "Historical":
        swept = player.get("source") == "sweep"
        for flag in await database.compute_player_watch(state.guild_id, player_id=state.player_id, swept=swept):
            if flag["kind"] == "recovering":
                peak = f" (was {flag['peak_power']:,})" if flag.get("peak_power") else ""
                status_value += f"\n🩹 Recovering: power dropped{peak}"
            else:
                since = f" since {flag['since']}" if flag.get("since") else " for 2+ weeks"
                status_value += f"\n⚠️ Inactive: no change{since}"
    embed.add_field(name="Status", value=status_value, inline=True)

    linked_user_id = await database.get_player_link_user(state.guild_id, state.player_id)
    # Swept players come with no Discord info, so the field only appears once an admin has run /linkplayer.
    departed = player["active"] == "Historical"
    # A departed player's Yes/No (from the export) no longer says anything, so only a /linkplayer link is worth showing for them.
    show_discord = (player.get("source") != "sweep" or linked_user_id) and (not departed or linked_user_id)
    if departed:
        discord_val = ""
    elif player["discord"] == "Yes":
        # discord == "Yes" means the player is on the alliance's Discord
        # server, not that any account-linking has happened
        discord_val = f"✅ Yes\n{player['discord_name']}" if player["discord_name"] else "✅ Yes"
    else:
        discord_val = "❌ No"
    if linked_user_id:
        # from an admin's /linkplayer, not from the export; mentions in embeds render but never ping
        discord_val = f"{discord_val}\n<@{linked_user_id}>".lstrip("\n")
    elif player["discord"] == "Yes" and not departed:
        discord_val += "\n🔗 *Not linked*"
    if show_discord:
        embed.add_field(name="Discord", value=discord_val, inline=True)
    if player.get("inactive_since"):
        embed.add_field(name="Inactive Since", value=_fmt_inactive_since(player["inactive_since"]), inline=True)
    elif show_discord:
        embed.add_field(name="\u200b", value="\u200b", inline=True)  # spacer to keep the 3-column grid aligned

    if idx is None:
        embed.add_field(
            name="No weekly stats yet",
            value="This player has no synced weekly power/resource records.",
            inline=False,
        )
        embed.set_footer(text="Run /sync to add weekly snapshots.")
        return embed

    week = history[idx]
    prev = history[idx - 1] if idx > 0 else None

    power_delta = None
    power_pct = "—"
    if prev is not None and week["power"] is not None and prev["power"] is not None:
        power_delta = week["power"] - prev["power"]
        power_pct = _fmt_pct(power_delta, prev["power"])

    res_delta = None
    res_pct = "—"
    if prev is not None and week["resources"] is not None and prev["resources"] is not None:
        res_delta = week["resources"] - prev["resources"]
        res_pct = _fmt_pct(res_delta, prev["resources"])

    week_label = f"Week {week['week_number']} · {week['year']}"
    collected = _fmt_collected(week["end_date"] or week["start_date"])
    embed.add_field(name="🗓️ Week Archive", value=f"**{week_label}**\nCollected: {collected}", inline=False)

    embed.add_field(name="Total Power", value=f"**{_fmt_number(week['power'])}**", inline=True)
    embed.add_field(name="Weekly Growth", value=power_pct, inline=True)
    embed.add_field(
        name="Power Gained", value=_fmt_delta(power_delta) if power_delta is not None else "—", inline=True
    )

    embed.add_field(name="Total Resources", value=f"**{_fmt_number(week['resources'])}**", inline=True)
    embed.add_field(
        name="Resource Change", value=_fmt_delta(res_delta) if res_delta is not None else "—", inline=True
    )
    embed.add_field(name="Resource Growth", value=res_pct, inline=True)

    invasions = await database.get_player_invasions_for_week(
        state.guild_id, state.player_id, iso_year=week["year"], iso_week=week["week_number"]
    )
    damages = [r["damage"] for r in invasions if r["damage"] is not None]
    week_damage = sum(damages) if damages else None
    best_hit = max(damages) if damages else None

    if invasions:  # no invasion data for this week -> leave the whole invasion section out
        embed.add_field(name="Invasion Participations", value=str(len(invasions)), inline=True)
        embed.add_field(name="Total Invasion Damage", value=_fmt_number(week_damage) if week_damage is not None else "—", inline=True)
        embed.add_field(name="Best Invasion Damage", value=_fmt_number(best_hit) if best_hit is not None else "—", inline=True)

    if invasions:
        lines = [
            f"`{_fmt_utc(r['date_utc'])}` **{r['boss']}** ({r['difficulty']}) — {_fmt_number(r['damage'])} dmg"
            + (f" `#{r['rank']}`" if r["rank"] else "")
            for r in invasions[:MAX_BATTLE_ROWS]
        ]
        if len(invasions) > MAX_BATTLE_ROWS:
            lines.append(f"…and {len(invasions) - MAX_BATTLE_ROWS} more")
        value = "\n".join(lines)
        if len(value) > 1024:  # defensive: Discord field-value hard limit
            value = value[:1000] + "\n…(truncated)"
        embed.add_field(name=f"⚔️ Invasion Record — {week_label}", value=value, inline=False)

    embed.set_footer(text=f"{week_label} • Week {idx + 1} of {len(history)} tracked • vs. previous recorded week")
    return embed


class WeekPickSelect(discord.ui.Select):
    def __init__(self, state: PlayerStatsState, history: list[dict], idx: int):
        # Newest first, capped at 25 (Discord's hard limit on select options).
        # If a player has more than 25 tracked weeks, older ones drop out of
        # this dropdown but stay reachable via Prev/Next.
        ordered = list(reversed(history))[:25]
        current_week_id = history[idx]["week_id"]
        options = [
            discord.SelectOption(
                label=f"Week {w['week_number']} ({w['year']})",
                value=w["week_id"],
                default=(w["week_id"] == current_week_id),
            )
            for w in ordered
        ]
        super().__init__(placeholder="Jump to a week...", options=options, min_values=1, max_values=1, row=0)

    async def callback(self, interaction: discord.Interaction):
        view: PlayerStatsView = self.view
        view.state.set_week(self.values[0])
        await view.refresh(interaction)


class PrevWeekButton(discord.ui.Button):
    def __init__(self, disabled: bool):
        super().__init__(label="◀ Previous", style=discord.ButtonStyle.secondary, row=1, disabled=disabled)

    async def callback(self, interaction: discord.Interaction):
        view: PlayerStatsView = self.view
        view.state.step = -1
        await view.refresh(interaction)


class WeekIndicatorButton(discord.ui.Button):
    def __init__(self, label: str):
        super().__init__(label=label, style=discord.ButtonStyle.secondary, disabled=True, row=1)


class NextWeekButton(discord.ui.Button):
    def __init__(self, disabled: bool):
        super().__init__(label="Next ▶", style=discord.ButtonStyle.secondary, row=1, disabled=disabled)

    async def callback(self, interaction: discord.Interaction):
        view: PlayerStatsView = self.view
        view.state.step = 1
        await view.refresh(interaction)


class PlayerStatsView(discord.ui.View):
    def __init__(self, guild_id: int, player_id: int):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.state = PlayerStatsState(guild_id, player_id)
        self.message: discord.Message | None = None
        self.avatar_path = None  # in-game avatar of a swept player, attached to the first message only

    def avatar_file(self) -> list[discord.File]:
        """The `files=` list for the first send; later edits keep the attachment, so they don't resend it."""
        return [discord.File(self.avatar_path, filename=AVATAR_ATTACHMENT)] if self.avatar_path else []

    async def _rebuild_items(self) -> discord.Embed:
        player, history, idx = await _load_player_context(self.state)
        embed = await _render_embed(self.state, player, history, idx)
        self.avatar_path = await avatar_image((player or {}).get("avatar"))
        if self.avatar_path:
            embed.set_thumbnail(url=f"attachment://{AVATAR_ATTACHMENT}")

        self.clear_items()
        if idx is not None:
            self.add_item(WeekPickSelect(self.state, history, idx))
            self.add_item(PrevWeekButton(disabled=(idx == 0)))
            self.add_item(WeekIndicatorButton(f"Week {idx + 1}/{len(history)}"))
            self.add_item(NextWeekButton(disabled=(idx == len(history) - 1)))

        return embed

    async def refresh(self, interaction: discord.Interaction) -> None:
        try:
            embed = await self._rebuild_items()
        except Exception:
            logger.exception("Failed to refresh /playerstats view (player_id=%s)", self.state.player_id)
            await interaction.response.send_message(
                "❌ Something went wrong loading that view. This has been logged.", ephemeral=True
            )
            return
        await interaction.response.edit_message(embed=embed, view=self)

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