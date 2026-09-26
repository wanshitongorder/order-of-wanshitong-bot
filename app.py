import os
import logging

from dotenv import load_dotenv
load_dotenv(os.getenv("ENV_FILE", ".env"))

import discord
from discord import app_commands
from discord.ext import commands

import database
from database import DuplicateSyncError
from parser import parse_owstcanonical, OwstcanonicalParseError
from views.stats_view import StatsView
from views.player_stats_view import PlayerStatsView
from views.event_view import EventView, build_event_embed
from views.event_info_view import EventInfoView, event_autocomplete
from views.reminder_actions import ReminderActionsView
from events.reminders import start_reminder_loop, send_test_reminders
from views.reminder_settings import EventReminderSettingsView, NO_SERVER_MESSAGE

TOKEN = os.getenv('DISCORD_TOKEN')
DEV_GUILD_ID = os.getenv("DEV_GUILD_ID")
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
        if DEV_GUILD_ID:
            logger.info("Dev mode: skipping automatic command sync; run !syncdev to sync.")
        else:
            synced = await self.tree.sync()
            logger.info(f"Synced {len(synced)} slash command(s).")
        self.add_view(ReminderActionsView())
        start_reminder_loop(self)


bot = AllianceBot(command_prefix='!', intents=intents)

if DEV_GUILD_ID:
    # Dev build only serves the dev guild, even if its commands were ever synced globally.
    async def _dev_guild_only(interaction: discord.Interaction) -> bool:
        if interaction.guild_id == int(DEV_GUILD_ID):
            return True
        await interaction.response.send_message("This is the development bot and is not available in this server.", ephemeral=True)
        return False

    bot.tree.interaction_check = _dev_guild_only


@bot.event
async def on_ready():
    logger.info(f'Logged in as {bot.user.name} (ID: {bot.user.id})')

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
    if message.author.bot or not message.attachments:
        return

    # Check if this is the registered sync channel
    sync_channel_id = await database.get_sync_channel(message.guild.id)
    if not sync_channel_id or message.channel.id != sync_channel_id:
        return

    # Look for the .owstcanonical file
    target_file = next((att for att in message.attachments if att.filename.lower().endswith(".owstcanonical")), None)
    if not target_file:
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


@bot.tree.command(name="ping", description="Responds with Pong and the bot latency!")
async def ping(interaction: discord.Interaction):
    """Slash command that replies with Pong! and latency."""
    latency = round(bot.latency * 1000)
    await interaction.response.send_message(f'Pong! 🏓 (`{latency}ms`)')


@bot.tree.command(name="stats", description="View alliance stats: power/resource leaderboards, invasion damage, and more.")
async def stats(interaction: discord.Interaction):
    """
    Public, read-only command. Opens on the power leaderboard with dropdowns
    to switch stat/time-range and buttons to page through results 10 at a
    time. Anyone in the channel can use the controls, not just the person
    who ran the command.
    """
    await interaction.response.defer(thinking=True)

    view = StatsView(guild_id=interaction.guild_id)
    try:
        embed = await view.initial_embed()
    except Exception:
        logger.exception("Unexpected error building initial /stats embed")
        await interaction.followup.send("❌ Something went wrong loading stats. This has been logged.")
        return

    await interaction.followup.send(embed=embed, view=view)
    view.message = await interaction.original_response()


async def player_autocomplete(interaction: discord.Interaction, current: str) -> list[app_commands.Choice[str]]:
    """
    Live-filters players by name as the user types. Choice values are the
    numeric player_id (unambiguous even if two players share a display
    name); Choice names are what's shown in the dropdown.
    """
    if interaction.guild_id is None:
        return []
    matches = await database.search_players(interaction.guild_id, current, limit=25)
    choices = []
    for m in matches:
        suffix = " (departed)" if m["active"] == "Historical" else ""
        name = f"{m['player_name']}{suffix}"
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
@app_commands.describe(player="Start typing a player's name to search")
@app_commands.autocomplete(player=player_autocomplete)
async def playerstats(interaction: discord.Interaction, player: str):
    """
    Public, read-only command, same visibility model as /stats. `player` is
    normally a player_id string supplied by the autocomplete list above.
    """
    await interaction.response.defer(thinking=True) 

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

    await interaction.followup.send(embed=embed, view=view)
    view.message = await interaction.original_response()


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
    view = await EventReminderSettingsView.create(interaction.guild_id)
    if view is None:
        await interaction.response.send_message(
            f"{success}\n\n⚠️ {NO_SERVER_MESSAGE} Then run `/eventreminders` to choose which events get reminders.",
            ephemeral=True,
        )
        return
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
@app_commands.describe(number="The server/state number (1001-1104)")
@app_commands.default_permissions(administrator=True)
@app_commands.checks.has_permissions(administrator=True)
async def setserver(interaction: discord.Interaction, number: app_commands.Range[int, 1001, 1104]):
    """Officer/Admin-only command: records the alliance's game server number, since it's not present in .owstcanonical exports."""
    await database.set_server_number(interaction.guild_id, number)
    await interaction.response.send_message(
        f"✅ Server number set to **{number}**.",
        ephemeral=True,
    )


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