import os
import logging
import datetime

from dotenv import load_dotenv
load_dotenv(os.getenv("ENV_FILE", ".env"))

import discord
from discord import app_commands
from discord.ext import commands

import database
from views.iroh_view import build_iroh_reply
from views.bender_view import BenderQuizView
from onboarding import build_command_help, build_help_sections, build_welcome_embed, command_names, welcome_channel
from views.help_view import HelpView
from database import DuplicateSyncError
from utils.parser import parse_owstcanonical, OwstcanonicalParseError
from views.stats_view import StatsView
from views.player_stats_view import PlayerStatsView
from views.event_view import EventView, build_event_embed
from views.event_info_view import EventInfoView, event_autocomplete
from views.reminder_actions import ReminderActionsView
from events.reminders import start_reminder_loop, send_test_reminders
from events.data import INITIAL_SERVERS, SERVERS, add_server, min_server, max_server
from events.sweep import start_sweep_loop, top_alliance_names
from events.observed import start_observed_loop
from events.avatars import existing_avatar, start_avatar_loop
from events.gather import start_gather_loop, RARITIES, RESOURCES as GATHER_RESOURCES
from views.gather_view import GatherPanelView, PANEL_BUTTONS, start_timer_from_command
from views.reminder_settings import EventReminderSettingsView, NO_SERVER_MESSAGE
from views.avatar_match_view import MatchAvatarView
from views.skin_gallery_view import SkinGalleryView
from views.invasion_upload_view import InvasionUploadView
from views.invasion_attendance_view import AttendanceView
from views.invasions_view import InvasionsView
from views.inactives_view import InactivesView
from views.mgm_teams_view import TeamsView
from views.roster_copy import ROSTER_BUTTONS
from views.observed_settings_view import ObservedSettingsView
from views.player_stats_upload_view import PlayerStatsUploadView
from views.upload_log_view import UploadLogView
from views.usage_view import UsageView
from utils import invasion_reader
from views.settings_view import SettingsView, can_view, deny
from web.webapi import start_web_api

TOKEN = os.getenv('DISCORD_TOKEN')
DEV_GUILD_ID = os.getenv("DEV_GUILD_ID")
# The one guild whose administrators may run /addserver (the bot owner's own server). Unset -> the command isn't registered.
ADMIN_GUILD_ID = os.getenv("ADMIN_GUILD_ID")
# Guilds whose roster is refreshed by the daily scheduler (plus the admin guild), alongside /sync.
SPECIAL_GUILD_IDS = [
    int(g) for g in dict.fromkeys(
        [g.strip() for g in os.getenv("SPECIAL_GUILD_IDS", "").split(",") if g.strip()] + ([ADMIN_GUILD_ID] if ADMIN_GUILD_ID else [])
    )
]
if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN not set in environment/.env — refusing to start.")

# Log to stdout only; never log file contents or tokens
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("wan-shi-tong-bot.app")

# Configure gateway intents
intents = discord.Intents.default()
intents.message_content = True

MAX_UPLOAD_SIZE_BYTES = 15 * 1024 * 1024  # cap uploads at 15MB to avoid Discord gateway timeouts and memory issues

class AllianceBot(commands.Bot):
    async def setup_hook(self) -> None:
        await database.init_db()
        await database.prune_usage_logs()
        SERVERS.update(await database.get_server_releases())  # the server list lives in the database
        # All data is guild-scoped, so no command should run in DMs (guild_id would be None).
        for command in self.tree.get_commands():
            command.guild_only = True
        if DEV_GUILD_ID:
            logger.info("Dev mode: skipping automatic command sync; run !syncdev to sync.")
        else:
            synced = await self.tree.sync()
            logger.info(f"Synced {len(synced)} slash command(s).")
            for guild_id in SPECIAL_GUILD_IDS:  # already includes the admin guild
                try:
                    synced = await self.tree.sync(guild=discord.Object(id=guild_id))
                except discord.Forbidden:
                    # One bad id must not stop the bot: it isn't in that guild, or was invited without the applications.commands scope.
                    logger.error(f"Can't sync commands to guild {guild_id}: the bot isn't in it or lacks the applications.commands scope. Check SPECIAL_GUILD_IDS / ADMIN_GUILD_ID.")
                    continue
                logger.info(f"Synced {len(synced)} guild command(s) to guild {guild_id}.")
        self.add_view(ReminderActionsView())
        self.add_dynamic_items(*PANEL_BUTTONS, *ROSTER_BUTTONS)
        start_reminder_loop(self)
        start_gather_loop(self)
        start_sweep_loop(self, SPECIAL_GUILD_IDS)
        start_observed_loop(self, SPECIAL_GUILD_IDS)
        start_avatar_loop(self)
        start_web_api(self)


bot = AllianceBot(command_prefix='!', intents=intents)

if DEV_GUILD_ID:
    # Dev build only serves the dev guild, even if its commands were ever synced globally.
    async def _dev_guild_only(interaction: discord.Interaction) -> bool:
        if interaction.guild_id == int(DEV_GUILD_ID):
            return True
        await interaction.response.send_message("This is the development bot and is not available in this server.", ephemeral=True)
        return False

    bot.tree.interaction_check = _dev_guild_only


@bot.listen("on_app_command_completion")
async def log_command_completion(interaction: discord.Interaction, command):
    """Count every completed slash command for /botusage."""
    await database.log_command_use(interaction.guild_id, command.qualified_name, interaction.user.id)


@bot.event
async def on_ready():
    logger.info(f'Logged in as {bot.user.name} (ID: {bot.user.id})')

@bot.event
async def on_guild_join(guild: discord.Guild):
    """Post setup instructions when the bot is added to a server."""
    if DEV_GUILD_ID and guild.id != int(DEV_GUILD_ID):
        return  # the dev bot only serves the dev guild
    channel = welcome_channel(guild)
    if channel is None:
        logger.info("Joined guild %s but found no channel to post the welcome message in.", guild.id)
        return
    try:
        await channel.send(embed=build_welcome_embed())
    except discord.HTTPException:
        logger.exception("Failed to post welcome message in guild %s", guild.id)


if DEV_GUILD_ID:
    @bot.command(name="syncdev")
    @commands.is_owner()
    async def syncdev(ctx: commands.Context):
        """Owner-only: sync slash commands to the dev guild (instant)."""
        guild = discord.Object(id=int(DEV_GUILD_ID))
        bot.tree.copy_global_to(guild=guild)
        synced = await bot.tree.sync(guild=guild)
        logger.info(f"Synced {len(synced)} slash command(s) to dev guild.")
        await ctx.reply(f"✅ Synced {len(synced)} command(s) to the dev guild.")


@bot.event
async def on_message(message: discord.Message):
    # Process standard prefix commands (if any)
    await bot.process_commands(message)

    # Ignore bot messages or messages without attachments
    if message.author.bot or not message.attachments or message.guild is None:
        return

    # Check if this is the registered sync channel
    sync_channel_id = await database.get_sync_channel(message.guild.id)
    if not sync_channel_id or message.channel.id != sync_channel_id:
        return

    # Look for the .owstcanonical file
    target_file = next((att for att in message.attachments if att.filename.lower().endswith(".owstcanonical")), None)
    if not target_file:
        return

    # Same rule as /sync: only administrators may overwrite alliance data.
    if not message.author.guild_permissions.administrator:
        await message.reply("❌ Only administrators can sync alliance exports.")
        return

    # Guard against excessively large files[cite: 1]
    if target_file.size > MAX_UPLOAD_SIZE_BYTES:
        await message.reply(f"❌ File is too large ({target_file.size} bytes).")
        return

    status_msg = await message.reply("⏳ Processing alliance export...")

    try:
        raw = await target_file.read()
        parsed = parse_owstcanonical(raw) #[cite: 1]
        
        summary = await database.store_parsed_archive( #[cite: 2]
            guild_id=message.guild.id,
            uploaded_by=message.author.id,
            parsed=parsed,
        )
        
        lines = [
            f"✅ **Auto-Sync Complete:** {summary['alliance_name']} [{summary['alliance_tag']}]",
            f"• {summary['players']} players | {summary['weeks']} weeks | {summary['invasions']} invasions",
        ]
        if summary["count_mismatches"]:
            lines.append(f"⚠️ Note: {'; '.join(summary['count_mismatches'])}")

        await status_msg.edit(content="\n".join(lines))
        
    except OwstcanonicalParseError as e: #[cite: 1]
        await status_msg.edit(content=f"❌ Couldn't parse file: {e}")
    except DuplicateSyncError: #[cite: 2]
        await status_msg.edit(content="ℹ️ This exact export was already synced for this server.")
    except Exception:
        logger.exception("Unexpected error in auto-sync listener")
        await status_msg.edit(content="❌ An unexpected error occurred while saving the data.")


def _is_admin(interaction: discord.Interaction) -> bool:
    perms = getattr(interaction.user, "guild_permissions", None)
    return bool(perms and perms.administrator)


async def help_command_autocomplete(interaction: discord.Interaction, current: str) -> list[app_commands.Choice[str]]:
    needle = current.strip().lstrip("/").lower()
    names = [n for n in command_names(bot.tree, _is_admin(interaction), interaction.guild_id) if needle in n]
    return [app_commands.Choice(name=f"/{n}", value=n) for n in names[:25]]


@bot.tree.command(name="help", description="Show what the bot can do and how to set it up.")
@app_commands.describe(command="Show detailed help for one command")
@app_commands.autocomplete(command=help_command_autocomplete)
async def help_command(interaction: discord.Interaction, command: str | None = None):
    """Public command; administrators additionally see the admin commands and first-time setup steps."""
    is_admin = _is_admin(interaction)
    if command:
        embed = build_command_help(bot.tree, command, is_admin, interaction.guild_id)
        if embed is None:
            await interaction.response.send_message(
                f"❌ I don't know a command called `{command}`. Run `/help` to see what's available.", ephemeral=True
            )
            return
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    view = HelpView(build_help_sections(bot.tree, is_admin, interaction.guild_id))
    await interaction.response.send_message(embed=view.overview, view=view, ephemeral=True)
    view.message = await interaction.original_response()


@bot.tree.command(name="ping", description="Responds with Pong and the bot latency!")
async def ping(interaction: discord.Interaction):
    """Slash command that replies with Pong! and latency."""
    latency = round(bot.latency * 1000)
    await interaction.response.send_message(f'Pong! 🏓 (`{latency}ms`)')


@bot.tree.command(name="iroh", description="Ask Uncle Iroh a question and receive his wisdom (and a little tea).")
@app_commands.describe(question="What do you seek guidance on?")
async def iroh(interaction: discord.Interaction, question: app_commands.Range[str, 1, 200]):
    """Public, 8-ball style fun command."""
    await interaction.response.defer()  # fetching the GIF can take longer than the 3 s response deadline
    embed, file, content = await build_iroh_reply(question)
    kwargs = {"embed": embed}
    if file is not None:
        kwargs["file"] = file
    await interaction.followup.send(**kwargs)
    if content:
        # Message text always renders above embeds, so a GIF page link goes in its own message below.
        await interaction.followup.send(content)


@bot.tree.command(name="benderquiz", description="Take a short quiz to find out what kind of bender you are.")
async def benderquiz(interaction: discord.Interaction):
    """Public, quiz-style fun command; only the person who ran it can answer."""
    view = BenderQuizView(interaction.user)
    await interaction.response.send_message(embed=view.question_embed(), view=view)
    view.message = await interaction.original_response()


@bot.tree.command(name="gathertimer", description="Set gatherer and airship timers and get notified when they're done.")
@app_commands.describe(
    resource="Start this timer straight away instead of opening the panel (no time/rarity = reuse its last duration)",
    rarity="Airship slots only: the slot's rarity, which sets the trip length",
    hours="Hours for the timer",
    minutes="Minutes for the timer",
    seconds="Seconds for the timer",
)
@app_commands.choices(
    resource=[app_commands.Choice(name=label, value=key) for key, (_, label) in GATHER_RESOURCES.items()],
    rarity=[app_commands.Choice(name=f"{label}, {sec / 3600:g}h", value=key) for key, (_, label, sec) in RARITIES.items()],
)
async def gathertimer(
    interaction: discord.Interaction,
    resource: str | None = None,
    hours: app_commands.Range[int, 0, 72] = 0,
    minutes: app_commands.Range[int, 0, 59] = 0,
    seconds: app_commands.Range[int, 0, 59] = 0,
    rarity: str | None = None,
):
    """Without options: a public panel (so it isn't dismissed by accident), usable only by the player who opened it.
    With a resource: starts that timer directly and replies privately."""
    if resource is not None:
        await start_timer_from_command(interaction, resource, hours, minutes, seconds, rarity)
    elif hours or minutes or seconds or rarity:
        await interaction.response.send_message("❌ Pick a `resource` to start a timer on.", ephemeral=True)
    else:
        await interaction.response.send_message(view=await GatherPanelView.create(interaction.guild_id, interaction.user))


@bot.tree.command(name="stats", description="View alliance stats: power/resource leaderboards, invasion damage, and more.")
async def stats(interaction: discord.Interaction):
    """
    Public, read-only command. Opens on the power leaderboard with dropdowns
    to switch stat/time-range and buttons to page through results 10 at a
    time. Anyone in the channel can use the controls, not just the person
    who ran the command.
    """
    if not await can_view(interaction, "stats"):
        await deny(interaction, "stats")
        return
    await interaction.response.defer(thinking=True)

    # Special guilds see the whole server's tracked alliances instead of a single alliance.
    view = StatsView(guild_id=interaction.guild_id, alliance=database.ALL_SWEPT if interaction.guild_id in SPECIAL_GUILD_IDS else None)
    try:
        embed = await view.initial_embed()
    except Exception:
        logger.exception("Unexpected error building initial /stats embed")
        await interaction.followup.send("❌ Something went wrong loading stats. This has been logged.")
        return

    await interaction.followup.send(embed=embed, view=view)
    view.message = await interaction.original_response()


async def swept_alliance_autocomplete(interaction: discord.Interaction, current: str) -> list[app_commands.Choice[str]]:
    if interaction.guild_id not in SPECIAL_GUILD_IDS:
        return []
    names = await alliance_choices(interaction.guild_id)
    return [app_commands.Choice(name=n, value=n) for n in names if current.lower() in n.lower()][:25]


async def alliance_choices(guild_id: int) -> list[str]:
    """Alliances with stored data; before the first sweep has stored any, the current top alliances."""
    return await database.get_swept_alliances(guild_id) or await top_alliance_names(guild_id)


@bot.tree.command(
    name="invasionattendance",
    description="See who joined each of the last invasions and who missed them.",
)
@app_commands.describe(
    alliance="The alliance (servers with several alliances; default: the strongest)",
    count="How many invasions to look at (1-10, default 5)",
)
@app_commands.autocomplete(alliance=swept_alliance_autocomplete)
async def invasionattendance(
    interaction: discord.Interaction, alliance: str | None = None,
    count: app_commands.Range[int, 1, 10] = 5,
):
    """Attendance of the last invasions per player, missers first. The special guilds pick an alliance; others use their own."""
    if not await can_view(interaction, "stats"):
        await deny(interaction, "stats")
        return
    if interaction.guild_id in SPECIAL_GUILD_IDS:
        known = await alliance_choices(interaction.guild_id)
        if not known:
            await interaction.response.send_message("❌ No alliances are stored for this server yet.", ephemeral=True)
            return
        match = known[0]
        if alliance:
            match = next((n for n in known if n.lower() == alliance.strip().lower()), None)
            if match is None:
                await interaction.response.send_message("❌ Pick an alliance from the list.", ephemeral=True)
                return
        label = match
    else:  # a /sync guild: its own members and every stored invasion
        known, match = [], None
        label = await database.get_own_alliance_name(interaction.guild_id) or "Alliance"
    await interaction.response.defer(thinking=True)
    view = AttendanceView(interaction.guild_id, known, match, count, label)
    try:
        await view.load()
        embed = view.embed()
    except Exception:
        logger.exception("Unexpected error building /invasionattendance")
        await interaction.followup.send("❌ Something went wrong loading attendance. This has been logged.")
        return
    await interaction.followup.send(embed=embed, view=view)
    view.message = await interaction.original_response()



@bot.tree.command(
    name="reportpanel",
    description="Choose the channel for the weekly report of recovering and inactive players.",
)
@app_commands.default_permissions(administrator=True)
async def reportpanel(interaction: discord.Interaction):
    """Admin-only panel: one report channel per alliance in the special guilds, one for the whole guild elsewhere."""
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ You need **Administrator** permissions to use this.", ephemeral=True)
        return
    special = interaction.guild_id in SPECIAL_GUILD_IDS
    view = ObservedSettingsView(interaction.guild, await alliance_choices(interaction.guild_id) if special else [])
    await view.load()
    await interaction.response.send_message(embed=await view.build_embed(), view=view, ephemeral=True)
    view.message = await interaction.original_response()


@bot.tree.command(
    name="mgmteams",
    description="Build an alliance's MGM teams (purpose, leader, members) and export them for the MGM planner.",
)
@app_commands.describe(alliance="The alliance whose teams to build (required on servers that track several alliances)")
@app_commands.autocomplete(alliance=swept_alliance_autocomplete)
async def mgmteams(interaction: discord.Interaction, alliance: str | None = None):
    """Opens the private team builder; administrators and the roles chosen in /rolesettings may use it."""
    if not await can_view(interaction, "mgmteams"):
        await deny(interaction, "mgmteams")
        return
    match = None  # a /sync-only server has one alliance: its own members
    if interaction.guild_id in SPECIAL_GUILD_IDS:
        known = await alliance_choices(interaction.guild_id)
        if not known:
            await interaction.response.send_message("❌ No alliances are stored for this server yet.", ephemeral=True)
            return
        if not alliance:
            await interaction.response.send_message(
                "❌ Pick the alliance whose teams you want: `/mgmteams alliance:` and choose one from the list.", ephemeral=True)
            return
        match = next((n for n in known if n.lower() == alliance.strip().lower()), None)
        if match is None:
            await interaction.response.send_message("❌ Pick an alliance from the list.", ephemeral=True)
            return
    view = TeamsView(interaction.guild, match)
    await view.load()
    await interaction.response.send_message(embed=view.embed(), view=view.rebuild(), ephemeral=True)
    view.message = await interaction.original_response()


@bot.tree.command(
    name="inactives",
    description="See the players who are recovering (power dropped) or inactive (no movement for 2+ weeks).",
)
@app_commands.describe(alliance="The alliance (servers with several alliances; default: the strongest)")
@app_commands.autocomplete(alliance=swept_alliance_autocomplete)
async def inactives(interaction: discord.Interaction, alliance: str | None = None):
    """Lists the flagged players. The special guilds pick an alliance; other servers see their own members."""
    if not await can_view(interaction, "stats"):
        await deny(interaction, "stats")
        return
    if interaction.guild_id in SPECIAL_GUILD_IDS:
        known = await alliance_choices(interaction.guild_id)
        if not known:
            await interaction.response.send_message("❌ No alliances are stored for this server yet.", ephemeral=True)
            return
        match = known[0]
        if alliance:
            match = next((n for n in known if n.lower() == alliance.strip().lower()), None)
            if match is None:
                await interaction.response.send_message("❌ Pick an alliance from the list.", ephemeral=True)
                return
        label = match
    else:  # a /sync guild: its own members
        known, match = [], None
        label = await database.get_own_alliance_name(interaction.guild_id) or "Alliance"
    await interaction.response.defer(thinking=True)
    view = InactivesView(interaction.guild_id, known, match, label)
    try:
        await view.load()
        embed = view.embed()
    except Exception:
        logger.exception("Unexpected error building /inactives")
        await interaction.followup.send("❌ Something went wrong loading inactives. This has been logged.")
        return
    await interaction.followup.send(embed=embed, view=view)
    view.message = await interaction.original_response()


if SPECIAL_GUILD_IDS:
    @bot.tree.command(
        name="alliancestats",
        description="View stats for one alliance of the server: power/resource leaderboards and more.",
        guilds=[discord.Object(id=g) for g in SPECIAL_GUILD_IDS],
    )
    @app_commands.describe(alliance="The alliance to show")
    @app_commands.autocomplete(alliance=swept_alliance_autocomplete)
    async def alliancestats(interaction: discord.Interaction, alliance: str):
        """Same view as /stats, restricted to one alliance. Only registered in the special guilds."""
        if interaction.guild_id not in SPECIAL_GUILD_IDS:  # guild-scoped already; this stays as a second lock
            await interaction.response.send_message("❌ This command isn't available in this server.", ephemeral=True)
            return
        if not await can_view(interaction, "stats"):
            await deny(interaction, "stats")
            return
        known = await alliance_choices(interaction.guild_id)
        match = next((n for n in known if n.lower() == alliance.strip().lower()), None)
        if match is None:
            await interaction.response.send_message("❌ Pick an alliance from the list.", ephemeral=True)
            return
        await interaction.response.defer(thinking=True)
        view = StatsView(guild_id=interaction.guild_id, alliance=match)
        try:
            embed = await view.initial_embed()
        except Exception:
            logger.exception("Unexpected error building initial /alliancestats embed")
            await interaction.followup.send("❌ Something went wrong loading stats. This has been logged.")
            return
        await interaction.followup.send(embed=embed, view=view, files=view.avatar_file())
        view.message = await interaction.original_response()

    @bot.tree.command(
        name="invasions",
        description="View the invasions of each alliance of the server, with their times and damage rankings.",
        guilds=[discord.Object(id=g) for g in SPECIAL_GUILD_IDS],
    )
    @app_commands.describe(alliance="Only this alliance's invasions (default: all)")
    @app_commands.autocomplete(alliance=swept_alliance_autocomplete)
    async def invasions(interaction: discord.Interaction, alliance: str | None = None):
        """Lists the stored invasions newest first; a dropdown opens one invasion's ranking. Only registered in the special guilds."""
        if interaction.guild_id not in SPECIAL_GUILD_IDS:  # guild-scoped already; this stays as a second lock
            await interaction.response.send_message("❌ This command isn't available in this server.", ephemeral=True)
            return
        if not await can_view(interaction, "stats"):
            await deny(interaction, "stats")
            return
        known = await alliance_choices(interaction.guild_id)
        match = None
        if alliance:
            match = next((n for n in known if n.lower() == alliance.strip().lower()), None)
            if match is None:
                await interaction.response.send_message("❌ Pick an alliance from the list.", ephemeral=True)
                return
        await interaction.response.defer(thinking=True)
        view = InvasionsView(interaction.guild_id, known, match)
        try:
            await view.load()
            embed = await view.list_embed()
        except Exception:
            logger.exception("Unexpected error building /invasions")
            await interaction.followup.send("❌ Something went wrong loading invasions. This has been logged.")
            return
        await interaction.followup.send(embed=embed, view=view)
        view.message = await interaction.original_response()


async def player_autocomplete(interaction: discord.Interaction, current: str) -> list[app_commands.Choice[str]]:
    """
    Live-filters players by name as the user types. Choice values are the
    numeric player_id (unambiguous even if two players share a display
    name); Choice names are what's shown in the dropdown.
    """
    if interaction.guild_id is None or not await can_view(interaction, "playerstats"):
        return []
    matches = await database.search_players(interaction.guild_id, current, limit=25)
    choices = []
    for m in matches:
        suffix = " (departed)" if m["active"] == "Historical" else ""
        tag = f" [{m['alliance_tag']}]" if m.get("alliance_tag") else ""
        name = f"{m['player_name']}{tag}{suffix}"
        choices.append(app_commands.Choice(name=name[:100], value=str(m["player_id"])))
    return choices


async def _resolve_player_arg(guild_id: int, raw: str):
    """
    `raw` is normally a numeric player_id chosen from the autocomplete list.
    Falls back to name matching in case the user typed free text and hit
    enter without picking a suggestion. Returns a player dict, a list of
    ambiguous candidate dicts (len > 1), or None if nothing matched.
    """
    raw = raw.strip()
    if raw.isdigit():
        player = await database.get_player(guild_id, int(raw))
        if player is not None:
            return player

    matches = await database.search_players(guild_id, raw, limit=10)
    if not matches:
        return None
    exact = [m for m in matches if m["player_name"].lower() == raw.lower()]
    if len(exact) == 1:
        return await database.get_player(guild_id, exact[0]["player_id"])
    if len(matches) == 1:
        return await database.get_player(guild_id, matches[0]["player_id"])
    return matches


@bot.tree.command(name="playerstats", description="View one player's power, resource, and invasion history.")
@app_commands.describe(player="Start typing a player's name to search (leave empty for your linked player)")
@app_commands.autocomplete(player=player_autocomplete)
async def playerstats(interaction: discord.Interaction, player: str | None = None):
    """
    Public, read-only command, same visibility model as /stats. `player` is
    normally a player_id string supplied by the autocomplete list above; when
    omitted, defaults to the player an admin linked to the caller via /linkplayer.
    """
    if not await can_view(interaction, "playerstats"):
        await deny(interaction, "playerstats")
        return
    await interaction.response.defer(thinking=True)

    if player is None:
        linked = await database.get_players_for_user(interaction.guild_id, interaction.user.id)
        if not linked:
            await interaction.followup.send(
                "❌ You don't have a linked player. Pick a name from the list, or ask an admin to link you with `/linkplayer`."
            )
            return
        if len(linked) > 1:
            names = ", ".join(f"**{m['player_name']}**" for m in linked[:10])
            await interaction.followup.send(f"❌ You have several linked players ({names}). Pick one from the autocomplete list.")
            return
        resolved = await database.get_player(interaction.guild_id, linked[0]["player_id"])
    else:
        resolved = await _resolve_player_arg(interaction.guild_id, player)
    if resolved is None:
        await interaction.followup.send(
            f"❌ Couldn't find a player matching `{player}`. Try typing part of their name and picking a suggestion."
        )
        return
    if isinstance(resolved, list):
        names = ", ".join(f"**{m['player_name']}**" for m in resolved[:10])
        await interaction.followup.send(
            f"❌ That matches multiple players ({names}). Pick one from the autocomplete list instead of typing free text."
        )
        return

    view = PlayerStatsView(guild_id=interaction.guild_id, player_id=resolved["player_id"])
    try:
        embed = await view.initial_embed()
    except Exception:
        logger.exception("Unexpected error building initial /playerstats embed")
        await interaction.followup.send("❌ Something went wrong loading player stats. This has been logged.")
        return

    await interaction.followup.send(embed=embed, view=view, files=view.avatar_file())
    view.message = await interaction.original_response()


@bot.tree.command(name="linkplayer", description="Link an in-game player to a Discord member.")
@app_commands.describe(player="Start typing a player's name to search", member="The Discord member who plays this character")
@app_commands.autocomplete(player=player_autocomplete)
@app_commands.default_permissions(administrator=True)
@app_commands.checks.has_permissions(administrator=True)
async def linkplayer(interaction: discord.Interaction, player: str, member: discord.Member):
    """Admin-only. A member can be linked to several players (alts); a player has one owner."""
    resolved = await _resolve_player_arg(interaction.guild_id, player)
    if resolved is None or isinstance(resolved, list):
        await interaction.response.send_message("❌ Pick a player from the autocomplete list.", ephemeral=True)
        return
    previous = await database.link_player(
        interaction.guild_id, resolved["player_id"], member.id, interaction.user.id,
        discord_username=member.name, discord_nickname=member.display_name,
    )
    note = f" (was linked to <@{previous}>)" if previous and previous != member.id else ""
    await interaction.response.send_message(
        f"✅ Linked **{resolved['player_name']}** to {member.mention}{note}.",
        ephemeral=True,
        allowed_mentions=discord.AllowedMentions.none(),
    )


@bot.tree.command(name="unlinkplayer", description="Remove the Discord link from an in-game player.")
@app_commands.describe(player="Start typing a player's name to search")
@app_commands.autocomplete(player=player_autocomplete)
@app_commands.default_permissions(administrator=True)
@app_commands.checks.has_permissions(administrator=True)
async def unlinkplayer(interaction: discord.Interaction, player: str):
    """Admin-only."""
    resolved = await _resolve_player_arg(interaction.guild_id, player)
    if resolved is None or isinstance(resolved, list):
        await interaction.response.send_message("❌ Pick a player from the autocomplete list.", ephemeral=True)
        return
    previous = await database.unlink_player(interaction.guild_id, resolved["player_id"])
    if previous is None:
        await interaction.response.send_message(f"ℹ️ **{resolved['player_name']}** isn't linked to anyone.", ephemeral=True)
        return
    await interaction.response.send_message(
        f"✅ Unlinked **{resolved['player_name']}** from <@{previous}>.",
        ephemeral=True,
        allowed_mentions=discord.AllowedMentions.none(),
    )


PLAYERLINK_VIEWS = [
    app_commands.Choice(name="All current members", value="all"),
    app_commands.Choice(name="Linked only", value="linked"),
    app_commands.Choice(name="Not linked yet", value="unlinked"),
]


@bot.tree.command(name="playerlinks", description="List in-game players and which Discord members they're linked to.")
@app_commands.describe(show="Which players to list (default: all current members)", member="Only show this member's links")
@app_commands.choices(show=PLAYERLINK_VIEWS)
@app_commands.default_permissions(administrator=True)
@app_commands.checks.has_permissions(administrator=True)
async def playerlinks(
    interaction: discord.Interaction,
    show: app_commands.Choice[str] | None = None,
    member: discord.Member | None = None,
):
    """Admin-only. Unlinked members are included by default so admins can see who still needs /linkplayer."""
    mode = show.value if show else "all"
    rows = await database.get_player_links(interaction.guild_id, member.id if member else None, mode)
    if not rows:
        await interaction.response.send_message("ℹ️ Nothing to show for that filter.", ephemeral=True)
        return

    linked_count = sum(1 for r in rows if r["discord_user_id"])
    lines = [
        f"• **{r['player_name']}**{' (departed)' if r['active'] == 'Historical' else ''} — "
        + (f"<@{r['discord_user_id']}>" if r["discord_user_id"] else "🔗 *not linked*")
        for r in rows
    ]

    # Split across several embeds (each under the description limit) instead of cutting the list off.
    chunks, current, size = [], [], 0
    for line in lines:
        if current and size + len(line) + 1 > 3800:
            chunks.append(current)
            current, size = [], 0
        current.append(line)
        size += len(line) + 1
    chunks.append(current)

    embeds = [
        discord.Embed(
            title=f"Player links — {linked_count}/{len(rows)} linked" if i == 0 else None,
            description="\n".join(chunk),
            color=discord.Color.blurple(),
        )
        for i, chunk in enumerate(chunks)
    ]
    mentions = discord.AllowedMentions.none()
    # One embed per message: Discord caps the combined size of a message's embeds at 6000 characters.
    await interaction.response.send_message(embed=embeds[0], ephemeral=True, allowed_mentions=mentions)
    for extra in embeds[1:]:
        await interaction.followup.send(embed=extra, ephemeral=True, allowed_mentions=mentions)


@bot.tree.command(name="events", description="View which alliance events are currently running (and what's next).")
async def events(interaction: discord.Interaction):
    """
    Public, read-only command, same visibility model as /stats. Requires the
    guild's server/state number to have been set via /setserver
    """
    await interaction.response.defer(thinking=True)

    try:
        embed = await build_event_embed(interaction.guild_id)
    except Exception:
        logger.exception("Unexpected error building initial /events embed")
        await interaction.followup.send("❌ Something went wrong loading the event schedule. This has been logged.")
        return

    view = EventView(guild_id=interaction.guild_id)
    await interaction.followup.send(embed=embed, view=view)
    view.message = await interaction.original_response()


@bot.tree.command(name="eventinfo", description="Look up full details (tasks, rewards, tips) for a specific event.")
@app_commands.describe(event="Start typing an event's name to search")
@app_commands.autocomplete(event=event_autocomplete)
async def eventinfo(interaction: discord.Interaction, event: str):
    """
    Public, read-only command. `event` is normally an event id string
    supplied by the autocomplete list above; falls back to nothing special
    since the autocomplete list is exhaustive (there's no free-text search
    fallback needed the way /playerstats needs one for player names).
    """
    await interaction.response.defer(thinking=True)

    view = EventInfoView(guild_id=interaction.guild_id, event_id=event)
    try:
        embed, icon_file = await view.initial_embed()
    except Exception:
        logger.exception("Unexpected error building initial /eventinfo embed (event=%s)", event)
        await interaction.followup.send("❌ Something went wrong loading that event's info. This has been logged.")
        return

    kwargs = {"embed": embed, "view": view}
    if icon_file is not None:
        kwargs["file"] = icon_file
    await interaction.followup.send(**kwargs)
    view.message = await interaction.original_response()


@bot.tree.command(name="sync", description="Upload a .owstcanonical alliance export to store a new snapshot.")
@app_commands.describe(file="The .owstcanonical MASTER export file (zip containing manifest.json + archive.db)")
# 1. Hides the command in the Discord UI from non-admins
@app_commands.default_permissions(administrator=True)
# 2. Enforces the check at the code level
@app_commands.checks.has_permissions(administrator=True)
async def sync(interaction: discord.Interaction, file: discord.Attachment):
    """
    Officer/Admin-only command: accepts a .owstcanonical attachment, parses it,
    and upserts the alliance/player/week/invasion data it contains.
    """
    await interaction.response.defer(thinking=True, ephemeral=True)

    # --- Validate before touching content ---
    if not file.filename.lower().endswith(".owstcanonical"):
        await interaction.followup.send(
            f"❌ Expected a `.owstcanonical` file, got `{file.filename}`.",
            ephemeral=True,
        )
        return

    if file.size > MAX_UPLOAD_SIZE_BYTES:
        await interaction.followup.send(
            f"❌ File is too large ({file.size} bytes, max {MAX_UPLOAD_SIZE_BYTES}).",
            ephemeral=True,
        )
        return

    # --- Download and parse ---
    try:
        raw = await file.read()
    except discord.HTTPException:
        await interaction.followup.send("❌ Couldn't download the attachment from Discord, try again.", ephemeral=True)
        return

    try:
        parsed = parse_owstcanonical(raw)
    except OwstcanonicalParseError as e:
        # Message is deliberately user-safe (no stack trace, no internals leaked)
        await interaction.followup.send(f"❌ Couldn't parse file: {e}", ephemeral=True)
        return
    except Exception:
        # Catch-all so a parser bug never crashes the bot or leaks a traceback to users
        logger.exception("Unexpected error parsing .owstcanonical upload")
        await interaction.followup.send(
            "❌ Something went wrong parsing that file. This has been logged.",
            ephemeral=True,
        )
        return

    # --- Store ---
    try:
        summary = await database.store_parsed_archive(
            guild_id=interaction.guild_id,
            uploaded_by=interaction.user.id,
            parsed=parsed,
        )
    except DuplicateSyncError:
        await interaction.followup.send(
            "ℹ️ This exact export was already synced for this server, nothing new to store.",
            ephemeral=True,
        )
        return
    except Exception:
        logger.exception("Unexpected error storing snapshot")
        await interaction.followup.send(
            "❌ Parsed the file but failed to save it to the database. This has been logged.",
            ephemeral=True,
        )
        return

    lines = [
        f"✅ Synced **{summary['alliance_name']}** [{summary['alliance_tag']}]:",
        f"• {summary['players']} players",
        f"• {summary['weeks']} weekly snapshots",
        f"• {summary['invasions']} invasions",
    ]
    if summary["count_mismatches"]:
        lines.append("")
        lines.append("⚠️ Note: " + "; ".join(summary["count_mismatches"]))

    await interaction.followup.send("\n".join(lines), ephemeral=True)

@bot.tree.command(name="setupsyncpanel", description="Set up a channel to automatically listen for .owstcanonical files.")
@app_commands.describe(channel="The channel to use as the sync listener (defaults to current channel)")
@app_commands.default_permissions(administrator=True)
@app_commands.checks.has_permissions(administrator=True)
async def setupsyncpanel(interaction: discord.Interaction, channel: discord.TextChannel = None):
    """Creates a persistent visual panel and registers the channel for auto-syncing."""
    target_channel = channel or interaction.channel
    
    embed = discord.Embed(
        title="🛡️ Alliance Data Sync Panel",
        description=(
            "**Drop your `.owstcanonical` export files directly into this channel!**\n\n"
            "The bot is now listening. Any valid export file uploaded here will be "
            "automatically parsed and added to the alliance database so you can view it with `/stats`."
        ),
        color=discord.Color.blurple()
    )
    
    try:
        await target_channel.send(embed=embed)
    except discord.Forbidden:
        await interaction.response.send_message(
            f"❌ This bot does not have permission to send messages or embeds in {target_channel.mention}. "
            "Please check the channel roles and permissions, then try again.",
            ephemeral=True
        )
        return

    await database.set_sync_channel(interaction.guild_id, target_channel.id)
    
    await interaction.response.send_message(
        f"✅ Sync panel successfully set up in {target_channel.mention}.", 
        ephemeral=True
    )

@bot.tree.command(name="setupeventpanel", description="Set up a channel for alliance event reminders.")
@app_commands.describe(
    role="The role to ping when a reminder is posted",
    channel="The channel to post event reminders in (defaults to current channel)",
)
@app_commands.default_permissions(administrator=True)
@app_commands.checks.has_permissions(administrator=True)
async def setupeventpanel(
    interaction: discord.Interaction,
    role: discord.Role,
    channel: discord.TextChannel = None,
):
    """Creates an info panel and registers the channel and role for event reminders."""
    target_channel = channel or interaction.channel

    # Fail before touching anything: reminders can't work without a server, so don't half-set-up the panel.
    view = await EventReminderSettingsView.create(interaction.guild_id)
    if view is None:
        await interaction.response.send_message(
            f"❌ {NO_SERVER_MESSAGE} Then run `/setupeventpanel` again.", ephemeral=True
        )
        return

    # Check up front so admins learn exactly what's missing now, not when the first reminder silently fails.
    perms = target_channel.permissions_for(interaction.guild.me)
    missing = [
        label for label, ok in (
            ("View Channel", perms.view_channel),
            ("Send Messages", perms.send_messages),
            ("Embed Links", perms.embed_links),
            # A non-mentionable role can only be pinged by a bot with this permission.
            ("Mention @everyone, @here, and All Roles", role.mentionable or perms.mention_everyone),
        ) if not ok
    ]
    if missing:
        await interaction.response.send_message(
            f"❌ I can't post event reminders in {target_channel.mention}. I'm missing these permissions there:\n"
            + "\n".join(f"• **{p}**" for p in missing)
            + "\n\nGrant them to the bot's role (or the channel's permission overrides), then run the command again.",
            ephemeral=True,
        )
        return

    embed = discord.Embed(
        title="📅 Alliance Event Reminders",
        description=(
            f"**Event reminders for {role.mention} will be posted in this channel.**\n\n"
            "You'll get one combined reminder whenever new events start (usually at the daily reset). "
            "Admins can choose which events are included with `/eventreminders`.\n\n"
            "Use `/events` to see what's running right now and `/eventinfo` for full details on any event. "
            "Reminders need the alliance's server set with `/setserver`."
        ),
        color=discord.Color.gold(),
    )

    try:
        await target_channel.send(embed=embed)
    except discord.Forbidden:
        await interaction.response.send_message(
            f"❌ This bot does not have permission to send messages or embeds in {target_channel.mention}. "
            "Please check the channel roles and permissions, then try again.",
            ephemeral=True
        )
        return

    await database.set_event_channel(interaction.guild_id, target_channel.id, role.id)

    success = f"✅ Event panel successfully set up in {target_channel.mention}."

    # Continue straight into choosing which events get reminders (same picker as /eventreminders).
    await interaction.response.send_message(
        success, embed=await view.build_embed(), view=view, ephemeral=True
    )
    view.message = await interaction.original_response()

@bot.tree.command(name="eventreminders", description="Choose which events get a reminder when they start.")
@app_commands.default_permissions(administrator=True)
@app_commands.checks.has_permissions(administrator=True)
async def eventreminders(interaction: discord.Interaction):
    """Admin-only: ephemeral picker for which events are included in start reminders."""
    view = await EventReminderSettingsView.create(interaction.guild_id)
    if view is None:
        await interaction.response.send_message(f"❌ {NO_SERVER_MESSAGE}", ephemeral=True)
        return
    await interaction.response.send_message(embed=await view.build_embed(), view=view, ephemeral=True)
    view.message = await interaction.original_response()

if DEV_GUILD_ID:
    @bot.tree.command(name="forceeventreminders", description="[Dev] Post a test event reminder now, without recording it as sent.")
    @app_commands.describe(offset_hours="Simulate this many hours from now (negative for past) to hit start/ending/ended windows")
    @app_commands.default_permissions(administrator=True)
    @app_commands.checks.has_permissions(administrator=True)
    async def forceeventreminders(interaction: discord.Interaction, offset_hours: int = 0):
        await interaction.response.defer(ephemeral=True)
        await interaction.followup.send(await send_test_reminders(bot, interaction.guild_id, offset_hours), ephemeral=True)

@bot.tree.command(name="setserver",description="Set the in-game server/state number this alliance plays on.")
@app_commands.describe(number="The server/state number, e.g. 1081")
@app_commands.default_permissions(administrator=True)
@app_commands.checks.has_permissions(administrator=True)
async def setserver(interaction: discord.Interaction, number: int):
    """Officer/Admin-only command: records the alliance's game server number, since it's not present in .owstcanonical exports."""
    if not min_server() <= number <= max_server():
        await interaction.response.send_message(
            f"❌ Server number must be between {min_server()} and {max_server()}.", ephemeral=True)
        return
    await database.set_server_number(interaction.guild_id, number)
    await interaction.response.send_message(
        f"✅ Server number set to **{number}**.",
        ephemeral=True,
    )


if SPECIAL_GUILD_IDS:
    @bot.tree.command(
        name="uploadinvasion",
        description="Upload an invasion from Invasion Rankings screenshots (special servers only).",
        guilds=[discord.Object(id=g) for g in SPECIAL_GUILD_IDS],
    )
    async def uploadinvasion(interaction: discord.Interaction):
        """Opens the invasion form (boss, difficulty, level, date, time); screenshots are added with its button, as many as needed."""
        if interaction.guild_id not in SPECIAL_GUILD_IDS:  # guild-scoped already; this stays as a second lock
            await interaction.response.send_message("❌ This command isn't available in this server.", ephemeral=True)
            return
        if not await can_view(interaction, "upload"):
            await deny(interaction, "upload")
            return
        await interaction.response.defer(thinking=True, ephemeral=True)
        view = InvasionUploadView(interaction.user.id, interaction.guild_id)
        await view.start(interaction)

    @bot.tree.command(
        name="uploadplayerstats",
        description="Correct a player's PVP points and resources from profile screenshots (special servers only).",
        guilds=[discord.Object(id=g) for g in SPECIAL_GUILD_IDS],
    )
    async def uploadplayerstats(interaction: discord.Interaction):
        """Opens the form; profile screenshots are added with its button, matched to players and confirmed before saving."""
        if interaction.guild_id not in SPECIAL_GUILD_IDS:  # guild-scoped already; this stays as a second lock
            await interaction.response.send_message("❌ This command isn't available in this server.", ephemeral=True)
            return
        if not await can_view(interaction, "upload"):
            await deny(interaction, "upload")
            return
        await interaction.response.defer(thinking=True, ephemeral=True)
        view = PlayerStatsUploadView(interaction.user.id, interaction.guild_id)
        await view.start(interaction)

    @bot.tree.command(
        name="uploadlog",
        description="See who uploaded what and undo the latest invasion upload (special servers only).",
        guilds=[discord.Object(id=g) for g in SPECIAL_GUILD_IDS],
    )
    async def uploadlog(interaction: discord.Interaction):
        """Shows the recent uploads with who made them and a button that undoes the latest invasion upload."""
        if interaction.guild_id not in SPECIAL_GUILD_IDS:  # guild-scoped already; this stays as a second lock
            await interaction.response.send_message("❌ This command isn't available in this server.", ephemeral=True)
            return
        if not await can_view(interaction, "upload"):
            await deny(interaction, "upload")
            return
        await interaction.response.defer(thinking=True, ephemeral=True)
        view = UploadLogView(interaction.user.id, interaction.guild_id)
        await view.start(interaction)


if ADMIN_GUILD_ID:
    @bot.tree.command(
        name="addserver",
        description="Add a newly opened game server and its release date (bot owner's server only).",
        guild=discord.Object(id=int(ADMIN_GUILD_ID)),
    )
    @app_commands.describe(number="The new server/state number, e.g. 1108", release_date="Release date, YYYY-MM-DD (UTC)")
    @app_commands.default_permissions(administrator=True)
    @app_commands.checks.has_permissions(administrator=True)
    async def addserver(interaction: discord.Interaction, number: app_commands.Range[int, 1001, 99999], release_date: str):
        """Registers a server so /setserver accepts it and /events uses its release date. Re-running it corrects a date."""
        if interaction.guild_id != int(ADMIN_GUILD_ID):  # guild-scoped already; this stays as a second lock
            await interaction.response.send_message("❌ This command isn't available in this server.", ephemeral=True)
            return
        try:
            release = datetime.date.fromisoformat(release_date.strip()).isoformat()
        except ValueError:
            await interaction.response.send_message("❌ Release date must look like `2026-10-09`.", ephemeral=True)
            return
        previous = SERVERS.get(number)
        await database.set_server_release(number, release)
        add_server(number, release)
        note = f" (was {previous})" if previous and previous != release else ""
        await interaction.response.send_message(
            f"✅ Server **{number}** released **{release}**{note}. Known servers now go up to **{max_server()}**.",
            ephemeral=True,
        )

    @addserver.error
    async def addserver_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.MissingPermissions):
            await interaction.response.send_message("❌ You need **Administrator** permissions to run `/addserver`.", ephemeral=True)
        else:
            logger.exception("Unhandled error in /addserver", exc_info=error)

    @bot.tree.command(
        name="matchavatar",
        description="Match avatars the bot couldn't place to a frame and portrait by hand (bot owner's server only).",
        guild=discord.Object(id=int(ADMIN_GUILD_ID)),
    )
    @app_commands.default_permissions(administrator=True)
    @app_commands.checks.has_permissions(administrator=True)
    async def matchavatar(interaction: discord.Interaction):
        """Only registered in the admin guild; kept out of /help like /addserver."""
        if interaction.guild_id != int(ADMIN_GUILD_ID):  # guild-scoped already; this stays as a second lock
            await interaction.response.send_message("❌ This command isn't available in this server.", ephemeral=True)
            return
        queue = [a for a in await database.get_unmatched_avatars() if existing_avatar(a["avatar_id"])]
        if not queue:
            await interaction.response.send_message("✅ No unmatched avatars right now.", ephemeral=True)
            return
        await MatchAvatarView(interaction.user.id, queue).start(interaction)

    @matchavatar.error
    async def matchavatar_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.MissingPermissions):
            await interaction.response.send_message("❌ You need **Administrator** permissions to run `/matchavatar`.", ephemeral=True)
        else:
            logger.exception("Unhandled error in /matchavatar", exc_info=error)

    @bot.tree.command(
        name="botusage",
        description="See how often commands are used and how the OCR readers do (bot owner's server only).",
        guild=discord.Object(id=int(ADMIN_GUILD_ID)),
    )
    @app_commands.default_permissions(administrator=True)
    @app_commands.checks.has_permissions(administrator=True)
    async def botusage(interaction: discord.Interaction):
        """Only registered in the admin guild; shows command counts and OCR reader outcomes over 7, 30 or 90 days."""
        if interaction.guild_id != int(ADMIN_GUILD_ID):  # guild-scoped already; this stays as a second lock
            await interaction.response.send_message("❌ This command isn't available in this server.", ephemeral=True)
            return
        await interaction.response.defer(thinking=True, ephemeral=True)
        await UsageView(interaction.user.id).start(interaction)

    @botusage.error
    async def botusage_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.MissingPermissions):
            await interaction.response.send_message("❌ You need **Administrator** permissions to run `/botusage`.", ephemeral=True)
        else:
            logger.exception("Unhandled error in /botusage", exc_info=error)

    @bot.tree.command(
        name="rematch",
        description="Review already matched avatars and change their frame/portrait by hand (bot owner's server only).",
        guild=discord.Object(id=int(ADMIN_GUILD_ID)),
    )
    @app_commands.describe(avatar="Optional: one avatar id to review instead of every matched avatar")
    @app_commands.default_permissions(administrator=True)
    @app_commands.checks.has_permissions(administrator=True)
    async def rematch(interaction: discord.Interaction, avatar: str | None = None):
        """Manual counterpart of /matchavatar for matched avatars. Their downloads are gone, so each image is fetched live from the
        API for the preview and never stored; a change is saved as a manual match."""
        if interaction.guild_id != int(ADMIN_GUILD_ID):  # guild-scoped already; this stays as a second lock
            await interaction.response.send_message("❌ This command isn't available in this server.", ephemeral=True)
            return
        queue = await database.get_matched_avatars()  # matched by the bot or by hand, ordered by id
        if avatar:
            queue = [a for a in queue if a["avatar_id"] == avatar.strip().lower()]
        if not queue:
            await interaction.response.send_message("❌ That avatar isn't matched." if avatar else "✅ No matched avatars to review.", ephemeral=True)
            return
        await MatchAvatarView(interaction.user.id, queue, rematch=True).start(interaction)

    @rematch.autocomplete("avatar")
    async def rematch_avatar_autocomplete(interaction: discord.Interaction, current: str) -> list[app_commands.Choice[str]]:
        """Matched avatars, newest first, filtered by the id, frame or portrait typed so far."""
        needle = current.strip().lower()
        choices = []
        for row in await database.get_matched_avatars():
            label = f"{row['avatar_id']} · {row['frame']} / {row['portrait']}".replace("skin_", "")
            if needle in label.lower():
                choices.append(app_commands.Choice(name=label[:100], value=row["avatar_id"]))
            if len(choices) == 25:
                break
        return choices

    @rematch.error
    async def rematch_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.MissingPermissions):
            await interaction.response.send_message("❌ You need **Administrator** permissions to run `/rematch`.", ephemeral=True)
        else:
            logger.exception("Unhandled error in /rematch", exc_info=error)

    @bot.tree.command(
        name="avatarskins",
        description="Browse the unmatched avatars, frames and portraits as labelled galleries (bot owner's server only).",
        guild=discord.Object(id=int(ADMIN_GUILD_ID)),
    )
    @app_commands.default_permissions(administrator=True)
    @app_commands.checks.has_permissions(administrator=True)
    async def avatarskins(interaction: discord.Interaction):
        """Companion to /matchavatar: shows what's unmatched first, then the frame and portrait names to pick from."""
        if interaction.guild_id != int(ADMIN_GUILD_ID):  # guild-scoped already; this stays as a second lock
            await interaction.response.send_message("❌ This command isn't available in this server.", ephemeral=True)
            return
        await SkinGalleryView(interaction.user.id).start(interaction)

    @avatarskins.error
    async def avatarskins_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.MissingPermissions):
            await interaction.response.send_message("❌ You need **Administrator** permissions to run `/avatarskins`.", ephemeral=True)
        else:
            logger.exception("Unhandled error in /avatarskins", exc_info=error)

    @bot.tree.command(
        name="customservers",
        description="List servers added with /addserver that aren't in INITIAL_SERVERS in events/data.py yet.",
        guild=discord.Object(id=int(ADMIN_GUILD_ID)),
    )
    @app_commands.default_permissions(administrator=True)
    @app_commands.checks.has_permissions(administrator=True)
    async def customservers(interaction: discord.Interaction):
        """Reminder list: servers (or corrected dates) that exist only in the database, as lines ready to paste into data.py."""
        if interaction.guild_id != int(ADMIN_GUILD_ID):
            await interaction.response.send_message("❌ This command isn't available in this server.", ephemeral=True)
            return
        custom = {sid: date for sid, date in sorted(SERVERS.items()) if INITIAL_SERVERS.get(sid) != date}
        if not custom:
            await interaction.response.send_message("✅ Every server is already in `INITIAL_SERVERS`. Nothing to add.", ephemeral=True)
            return
        lines = [f'    {sid}: "{date}",' + (f"  # was {INITIAL_SERVERS[sid]}" if sid in INITIAL_SERVERS else "") for sid, date in custom.items()]
        await interaction.response.send_message(
            f"📋 **{len(custom)}** server(s) exist only in the database. Optionally paste into `INITIAL_SERVERS` in `events/data.py` "
            "so a fresh database starts with them:\n```python\n" + "\n".join(lines) + "\n```",
            ephemeral=True,
        )

    @customservers.error
    async def customservers_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.MissingPermissions):
            await interaction.response.send_message("❌ You need **Administrator** permissions to run `/customservers`.", ephemeral=True)
        else:
            logger.exception("Unhandled error in /customservers", exc_info=error)


@bot.tree.command(name="rolesettings", description="Choose the roles allowed to use /stats, /playerstats and uploads, and the reminder ping role.")
@app_commands.default_permissions(administrator=True)
@app_commands.checks.has_permissions(administrator=True)
async def rolesettings(interaction: discord.Interaction):
    """Admin-only: choose the roles allowed to use /stats and /playerstats (default: everyone) and the uploads (default: admins)."""
    view = SettingsView(interaction.guild, uploads=interaction.guild_id in SPECIAL_GUILD_IDS)
    await interaction.response.send_message(embed=await view.build_embed(), view=view, ephemeral=True)
    view.message = await interaction.original_response()


@sync.error
async def sync_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message(
            "❌ You need **Administrator** permissions to run `/sync`.",
            ephemeral=True,
        )
    else:
        logger.exception("Unhandled error in /sync", exc_info=error)
        if interaction.response.is_done():
            await interaction.followup.send("❌ An unexpected error occurred.", ephemeral=True)
        else:
            await interaction.response.send_message("❌ An unexpected error occurred.", ephemeral=True)

@eventreminders.error
async def eventreminders_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message(
            "❌ You need **Administrator** permissions to change event reminders.",
            ephemeral=True,
        )
    else:
        logger.exception("Unhandled error in /eventreminders", exc_info=error)
        if interaction.response.is_done():
            await interaction.followup.send("❌ An unexpected error occurred.", ephemeral=True)
        else:
            await interaction.response.send_message("❌ An unexpected error occurred.", ephemeral=True)

@setupeventpanel.error
async def setupeventpanel_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message(
            "❌ You need **Administrator** permissions to set up the event panel.",
            ephemeral=True,
        )
    else:
        logger.exception("Unhandled error in /setupeventpanel", exc_info=error)
        if interaction.response.is_done():
            await interaction.followup.send("❌ An unexpected error occurred.", ephemeral=True)
        else:
            await interaction.response.send_message("❌ An unexpected error occurred.", ephemeral=True)

@setupsyncpanel.error
async def setupsyncpanel_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message(
            "❌ You need **Administrator** permissions to set up the sync panel.",
            ephemeral=True,
        )
    else:
        logger.exception("Unhandled error in /setupsyncpanel", exc_info=error)
        if interaction.response.is_done():
            await interaction.followup.send("❌ An unexpected error occurred.", ephemeral=True)
        else:
            await interaction.response.send_message("❌ An unexpected error occurred.", ephemeral=True)


@setserver.error
async def setserver_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message(
            "❌ You need **Administrator** permissions to set the server number.",
            ephemeral=True,
        )
    else:
        logger.exception("Unhandled error in /setserver", exc_info=error)
        if interaction.response.is_done():
            await interaction.followup.send("❌ An unexpected error occurred.", ephemeral=True)
        else:
            await interaction.response.send_message("❌ An unexpected error occurred.", ephemeral=True)


if __name__ == '__main__':
    bot.run(TOKEN)