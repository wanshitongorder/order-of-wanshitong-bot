"""
/help and the setup message posted when the bot joins a server.

The command list is read from the command tree so it can't go stale; only the grouping below is hand-written.
Commands not placed in a group land under "Other". Commands registered for one guild only (the special servers' ones) are
listed when /help runs in that guild.
"""
from __future__ import annotations

from dataclasses import dataclass

import discord
from discord import app_commands

# Ordered: (emoji, label, root command names). ADMIN_GROUPS are only shown to administrators.
PUBLIC_GROUPS: list[tuple[str, str, tuple[str, ...]]] = [
    ("📊", "Stats", ("stats", "alliancestats", "invasions", "invasionattendance", "inactives", "playerstats")),
    ("📅", "Events", ("events", "eventinfo")),
    ("⏱️", "Timers", ("gathertimer",)),
    ("⚔️", "MGM", ("mgmteams",)),
    ("🎉", "Fun", ("iroh", "benderquiz")),
    ("📥", "Data uploads", ("inputinvasion", "uploadplayerstats", "uploadlog")),
    ("🛠️", "General", ("ping", "help")),
]
ADMIN_GROUPS: list[tuple[str, str, tuple[str, ...]]] = [
    ("⚙️", "Setup", ("setup", "setupsyncpanel", "sync", "setupeventpanel", "eventreminders", "rolesettings", "reportpanel")),
    ("👥", "Player links", ("linkplayer", "unlinkplayer", "playerlinks")),
    ("🛡️", "Server admin", ("addserver", "customservers", "botusage", "matchavatar", "rematch", "avatarskins")),
]
HIDDEN_PREFIX = "[Dev]"  # dev-only commands are left out of /help

SETUP_STEPS = (
    "1. `/setup` — pick your in-game server and the alliances the bot keeps up to date every day (events use the server too).\n"
    "2. Optional: `/setupsyncpanel` — pick a private officer channel where sync files are uploaded.\n"
    "3. Optional: upload an alliance export (`.owstcanonical`) there, or use `/sync`, for data the daily update doesn't have.\n"
    "4. `/setupeventpanel` — change the event reminder channel and role later (`/setup` offers it as its last step), then choose events with `/eventreminders`.\n"
    "5. `/linkplayer` — link in-game players to Discord members (optional)."
)


def _roots(tree: app_commands.CommandTree, guild_id: int | None) -> dict[str, app_commands.Command | app_commands.Group]:
    """Root commands by name: the global ones plus those registered for this guild only."""
    roots = {c.name: c for c in tree.get_commands()}
    if guild_id is not None:
        roots.update({c.name: c for c in tree.get_commands(guild=discord.Object(id=guild_id))})
    return roots


def _needs_admin(command: app_commands.Command | app_commands.Group) -> bool:
    perms = command.default_permissions
    return bool(perms and perms.administrator)


def _leaf_lines(command: app_commands.Command | app_commands.Group) -> list[str]:
    """One line per usable command; a group expands to its subcommands."""
    leaves = command.walk_commands() if isinstance(command, app_commands.Group) else [command]
    return [f"`/{leaf.qualified_name}` — {leaf.description}" for leaf in leaves if not leaf.description.startswith(HIDDEN_PREFIX)]


@dataclass(frozen=True)
class HelpSection:
    key: str
    emoji: str
    label: str
    embed: discord.Embed


def build_help_sections(tree: app_commands.CommandTree, is_admin: bool, guild_id: int | None = None) -> list[HelpSection]:
    """Overview first, then one section per command group (admin groups only for admins), then setup steps."""
    roots = _roots(tree, guild_id)
    groups = PUBLIC_GROUPS + (ADMIN_GROUPS if is_admin else [])
    placed = {name for _, _, names in PUBLIC_GROUPS + ADMIN_GROUPS for name in names}

    sections: list[HelpSection] = []
    for emoji, label, names in groups:
        lines = [line for name in names if name in roots for line in _leaf_lines(roots[name])]
        if lines:
            sections.append(HelpSection(label.lower(), emoji, label, _section_embed(f"{emoji} {label}", lines)))

    # Commands nobody grouped yet (e.g. newly added ones); admin-only ones stay hidden from non-admins.
    other = [
        line for name, cmd in roots.items()
        if name not in placed and (is_admin or not _needs_admin(cmd))
        for line in _leaf_lines(cmd)
    ]
    if other:
        sections.append(HelpSection("other", "📦", "Other", _section_embed("📦 Other", other)))

    if is_admin:
        sections.append(HelpSection("setup-steps", "🚀", "First-time setup", _section_embed("🚀 First-time setup", [SETUP_STEPS])))

    overview = discord.Embed(
        title="Order of Wan Shi Tong — Help",
        description=(
            "Alliance stats, event schedules and reminders for *Avatar: Realms Collide*.\n\n"
            "Pick a section from the menu below:\n"
            + "\n".join(f"{s.emoji} **{s.label}**" for s in sections)
        ),
        color=discord.Color.gold(),
    )
    return [HelpSection("overview", "🏠", "Overview", overview)] + sections


def _section_embed(title: str, lines: list[str]) -> discord.Embed:
    return discord.Embed(title=title, description="\n".join(lines)[:4000], color=discord.Color.gold())


def build_welcome_embed() -> discord.Embed:
    embed = discord.Embed(
        title="Thanks for adding Order of Wan Shi Tong! 📜",
        description=(
            "I track alliance power and resources, show event schedules and post event reminders.\n\n"
            "**An administrator can get set up with these steps:**\n" + SETUP_STEPS +
            "\n\nEveryone can use `/help` to see what I can do."
        ),
        color=discord.Color.gold(),
    )
    embed.set_footer(text="Unofficial fan-made bot, not affiliated with Nickelodeon or Avatar Studios.")
    return embed


def welcome_channel(guild: discord.Guild) -> discord.abc.Messageable | None:
    """The system channel if the bot can post there, otherwise the first channel it can post an embed in."""
    me = guild.me
    candidates = [guild.system_channel] if guild.system_channel else []
    candidates += guild.text_channels
    for channel in candidates:
        perms = channel.permissions_for(me)
        if perms.view_channel and perms.send_messages and perms.embed_links:
            return channel
    return None


# Extra explanation shown by `/help command:<name>`, on top of what's generated from the command itself.
# Keyed by qualified command name; commands without an entry still get their description and options.
DETAILS: dict[str, str] = {
    "stats": "Opens interactive leaderboards. Use the menu and buttons to switch between overview, power, resources, growth and invasion damage, and to pick a week or date.",
    "invasionattendance": "Shows who joined each of the last invasions (up to 10; pick an alliance on servers that track several, otherwise it covers your own members) and who missed them: the invasions with how many members joined, then the players who missed at least one, most misses first. Only damage above zero counts as joining; members who arrived after an invasion are not counted as missing it.",
    "reportpanel": "Opens a panel to choose the channel for the weekly report of recovering and inactive players (power dropped, or no movement for 2+ weeks), which on servers that track several alliances also lists who joined or left each alliance, with buttons to copy the names. One channel for the server, or one per alliance on servers that track several. Administrators only.",
    "mgmteams": "Builds an alliance's MGM teams (Alpha, Beta, Omega, Anklebiters...); on servers that track several alliances you name the alliance in the command. Each team has a name, a purpose (Rally, Defend, Reinforce, Attack, Disrupt or your own), a colour (any hex code, or a palette name), a leader and members picked from your current roster (the alliance's players are suggested in a list, with an optional name filter), so the names are exact. Open a team to edit it; **Export JSON** attaches a teams file that you open in the MGM planner on the website (Share & Export → Open teams file), and **Import JSON** reads a teams file or plan file saved by the planner back in (merge into the teams you have, or replace them). In the special servers a second button reads the players from Invasion Rankings screenshots instead. For administrators, or the roles chosen in `/rolesettings`.",
    "inactives": "Lists the players flagged (an alliance's on servers that track several, otherwise your own members): Recovering (their power dropped; cleared once it is back above the old peak) and Inactive (power, resources and PVP points unchanged for 2+ weeks). Each alliance can also get a weekly report in its own channel, set by an admin with /reportpanel.",
    "invasions": "Lists the stored invasions of the server's alliances, newest first, with the boss, difficulty, time (UTC) and total damage. Pick an alliance to narrow the list, or an invasion to see its damage ranking.",
    "playerstats": "Shows one player's profile and a week-by-week history. Leave `player` empty to use the player an admin linked to your Discord account. If you have several linked players, pick one from the list.",
    "events": "Shows what's running now and what starts in the next 7 days for your alliance's server, plus the Cross-World Pool. During a server's first 67 days it also shows Chronicle of Harmony progress. Needs an admin to run `/setup` first.",
    "eventinfo": "Full details for one event: tasks, rewards and tips, with a live badge showing whether it's running for your server.",
    "gathertimer": "A panel for food, wood, stone and gold gatherer timers (only you can use your own panel, and it never expires). The game doesn't expose gather times, so click a resource and enter the time yourself. The two airship slots are timed by rarity instead (C 3h, B 3.5h, A 4h, S 4.5h). To skip the panel, give `resource` and a time, e.g. `/gathertimer resource:Food hours:2 minutes:30`, or `resource:Airship 1 rarity:S`; a resource with no time/rarity reuses its last duration. When it's done you get a message with a button that jumps back to your panel. You can also press Upload screenshots: tap the troop list on the right edge of the screen (the one with the 5/5 counter) to open Troop Management, screenshot it, scroll down and screenshot again until the last troop (each screenshot must overlap the previous one by at least one troop), then upload them in order right away. Check the troops it read, pick one troop per resource if several work the same one, and press Set timers. Use the toggle to be notified by DM (falls back to the channel if your DMs are closed) or with a ping in the channel where you set the timer.",
    "ping": "Checks that the bot is online and shows its latency.",
    "iroh": "Like a magic 8-ball: ask Uncle Iroh any yes/no question and he answers with a bit of tea-flavoured wisdom, plus an Iroh GIF.",
    "benderquiz": "A six-question quiz: pick the option that fits you best each time and you're told whether you're a Waterbender, Earthbender, Firebender or Airbender. Only you can answer your quiz, and it times out after 3 minutes.",
    "help": "Without `command` you get the sectioned menu. Give a command name to see exactly what it does and what its options mean.",
    "setup": "Two steps: type your in-game server number, then which of its alliances to track. The bot then refreshes those alliances' rosters once a day, which fills `/stats`, `/playerstats`, `/inactives` and the weekly report without any export. Event schedules and reminders use the server too. The last step, optional, sets the channel and role for event reminders (the same as `/setupeventpanel`). Run it again to change the alliances; pick another server and the old selection is cleared (Change server button). A Discord server can follow several alliances (for example a server-wide Discord).",
    "setupsyncpanel": "Picks the private officer channel the bot watches for `.owstcanonical` files. Anything uploaded there is imported automatically.",
    "sync": "Manually import an alliance export. Re-uploading an identical file does nothing.",
    "setupeventpanel": "Registers where event reminders are posted and which role is pinged. Requires `/setup` first, and the bot needs permission to send messages, embed links and mention that role there.",
    "eventreminders": "Choose which events are included in reminders. Everything is on by default; newly added events are on automatically.",
    "rolesettings": "Use the buttons to pick the roles for `/stats`, `/playerstats` and `/mgmteams`; only members with one of the chosen roles (and administrators) can then use the command. Leave the popup empty to open a command back up to its default: `/stats` and `/playerstats` start open to everyone, `/mgmteams` starts for administrators only. A third button picks the roles allowed to use the uploads (`/inputinvasion`, and in the special servers `/uploadplayerstats` and `/uploadlog`), which are for administrators only until a role is chosen. The last button changes the role event reminders ping (needs `/setupeventpanel` first).",
    "linkplayer": "Links an in-game player to a Discord member so `/playerstats` can default to them and profiles show who they are. A member can have several players (alts); a player has one owner, and re-linking replaces the old owner.",
    "unlinkplayer": "Removes a player's Discord link.",
    "alliancestats": "The same leaderboards as `/stats`, limited to one of the alliances this Discord server tracks (chosen with `/setup`); pick the alliance from the list. The overview shows its tag and avatar. Growth compares weeks collected by the daily update, except for this server's own alliance, whose older synced weeks are used too.",
    "inputinvasion": "Add an invasion by typing it in: press Enter players and write one line per player, name then damage (`Aang, 12,345,678`). Names are matched to the players the bot knows, and you can resolve the ones it isn't sure about. Then pick the boss, difficulty, level and date. The result is stored like an invasion from a `/sync`, so a later sync of it updates the same rows, and an Undo button under the result takes the entry back. For administrators, or the roles chosen in `/rolesettings`.",
    "uploadplayerstats": "Fix players' PVP points and total gathered resources from screenshots of their profiles. Press Add screenshots (one per player, as many as you need), check what was read next to the stored numbers, then press Apply. The numbers are kept until the daily update reports higher ones; power is only shown, never changed.",
    "uploadlog": "Lists the latest invasion, player stats and gatherer timer (screenshot) uploads with who made them and when. **Undo last invasion upload** puts the invasion back as it was before the latest upload (a new invasion is removed; a re-upload gets its old damage rows back). Only the latest invasion upload can be undone; the other uploads are logged but can't be undone.",
    "botusage": "Shows how often each command was used and how each OCR reader (OCR.space, Groq, Hugging Face, Gemini) did on uploads: ok, suspicious (the page looked wrong and a fallback was asked) or error, plus the latest reader errors. Pick the last 7, 30 or 90 days.",
    "matchavatar": "Walks through the player avatars the automatic matcher couldn't place and lets you pick their frame and portrait by hand.",
    "rematch": "Review avatars that are already matched and change their frame or portrait. Give `avatar` to review just one.",
    "avatarskins": "Labelled galleries of the avatars, frames and portraits that are still unmatched, to help you spot them.",
    "addserver": "Registers a newly opened game server and its release date so `/setup` accepts it and `/events` can use the date. Running it again with the same number corrects the date.",
    "customservers": "Lists servers added with `/addserver` that aren't in `INITIAL_SERVERS` in `events/data.py` yet, as lines ready to paste there.",
    "playerlinks": "Lists current members and who they're linked to. Use `show` to see only linked or only unlinked players, which makes it easy to find who still needs linking.",
}


def _visible_leaves(tree: app_commands.CommandTree, is_admin: bool, guild_id: int | None = None) -> dict[str, app_commands.Command]:
    """Usable commands by qualified name (groups expanded), minus dev commands and admin ones for non-admins."""
    leaves: dict[str, app_commands.Command] = {}
    for root in _roots(tree, guild_id).values():
        if _needs_admin(root) and not is_admin:
            continue
        for leaf in (root.walk_commands() if isinstance(root, app_commands.Group) else [root]):
            if not leaf.description.startswith(HIDDEN_PREFIX):
                leaves[leaf.qualified_name] = leaf
    return leaves


def command_names(tree: app_commands.CommandTree, is_admin: bool, guild_id: int | None = None) -> list[str]:
    return sorted(_visible_leaves(tree, is_admin, guild_id))


def _usage(command: app_commands.Command) -> str:
    parts = [f"/{command.qualified_name}"]
    parts += [f"<{p.name}>" if p.required else f"[{p.name}]" for p in command.parameters]
    return " ".join(parts)


def build_command_help(tree: app_commands.CommandTree, name: str, is_admin: bool, guild_id: int | None = None) -> discord.Embed | None:
    """Detailed help for one command, or None if it doesn't exist / isn't available to this user."""
    name = name.strip().lstrip("/").lower()
    leaves = _visible_leaves(tree, is_admin, guild_id)
    command = leaves.get(name)
    if command is None:
        # A bare group name lists its subcommands.
        subs = [c for qn, c in leaves.items() if qn.startswith(name + " ")]
        if not subs:
            return None
        return _section_embed(f"Command: /{name}", [f"`/{c.qualified_name}` — {c.description}" for c in subs])

    embed = discord.Embed(title=f"Command: /{command.qualified_name}", description=command.description, color=discord.Color.gold())
    embed.add_field(name="Usage", value=f"`{_usage(command)}`", inline=False)

    root = _roots(tree, guild_id).get(command.qualified_name.split()[0])
    who = "Administrators" if root is not None and _needs_admin(root) else "Everyone"
    embed.add_field(name="Who can use it", value=who, inline=True)

    if command.parameters:
        lines = []
        for p in command.parameters:
            line = f"`{p.name}` ({'required' if p.required else 'optional'}) — {p.description}"
            if p.choices:
                line += "\n└ Options: " + ", ".join(c.name for c in p.choices)
            lines.append(line)
        embed.add_field(name="Options", value="\n".join(lines)[:1024], inline=False)

    detail = DETAILS.get(command.qualified_name)
    if detail:
        embed.add_field(name="Details", value=detail[:1024], inline=False)
    return embed
