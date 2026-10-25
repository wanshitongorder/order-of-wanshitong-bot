"""
/setup: lets an admin enter the game server number first, then the alliances of that server the daily sweep keeps up to
date, and optionally the channel and role for event reminders.
"""
from __future__ import annotations

import discord

import database
from events.data import max_server, min_server
from events.sweep import server_alliances
from views.reminder_settings import EventReminderSettingsView, NO_SERVER_MESSAGE, register_event_panel
from views.stats_view import VIEW_TIMEOUT_SECONDS

PAGE_SIZE = 25  # a select menu holds 25 options


def display_name(name: str, tag: str) -> str:
    """The alliance as players know it: "[CDXX] SmokingCabbages" (just the name when it has no tag)."""
    return f"[{tag}] {name}" if tag else name


class SetupView(discord.ui.View):
    def __init__(self, guild: discord.Guild, server: int, alliances: list[dict], selected: set[str]):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.guild = guild
        self.server = server
        self.alliances = alliances  # every alliance on the server ({name, tag}), strongest first
        self.tags = {a["name"]: a["tag"] for a in alliances}
        self.selected = selected
        self.query = ""
        self.page = 0
        self.message: discord.Message | None = None
        self.rebuild()

    def label(self, name: str) -> str:
        return display_name(name, self.tags.get(name, ""))

    @property
    def shown(self) -> list[dict]:
        """The alliances matching the search, which looks at the tag as well as the name (cdxx finds [CDXX] Smoking...)."""
        query = self.query.lower()
        return [a for a in self.alliances if query in display_name(a["name"], a["tag"]).lower()] if query else self.alliances

    def rebuild(self) -> None:
        self.clear_items()
        shown = self.shown
        pages = max(1, -(-len(shown) // PAGE_SIZE))
        self.page = min(self.page, pages - 1)
        chunk = shown[self.page * PAGE_SIZE:(self.page + 1) * PAGE_SIZE]
        if chunk:
            self.add_item(AllianceSelect(chunk, self.selected))
        self.add_item(PageButton("◀", -1, disabled=self.page == 0))
        self.add_item(PageButton("▶", 1, disabled=self.page >= pages - 1))
        self.add_item(SearchButton())
        self.add_item(SaveButton())
        self.add_item(ChangeServerButton())

    def build_embed(self) -> discord.Embed:
        chosen = sorted(self.selected, key=str.lower)
        embed = discord.Embed(
            title="⚙️ Setup — step 2: tracked alliances",
            description=f"Server **{self.server}**. The bot refreshes the roster of the alliances you pick once a day, which "
                        "powers `/stats`, `/playerstats`, `/inactives` and the weekly report without uploading exports. "
                        "Pick them below (use the search button for long lists), then press **Save**.",
            color=discord.Color.blurple(),
        )
        embed.add_field(
            name=f"Selected ({len(chosen)})", value=("\n".join(f"• {self.label(n)}" for n in chosen) or "— none yet")[:1024], inline=False
        )
        shown = self.shown
        pages = max(1, -(-len(shown) // PAGE_SIZE))
        filter_text = f' matching "{self.query}"' if self.query else ""
        embed.set_footer(text=f"{len(shown)} alliances{filter_text} · page {self.page + 1}/{pages}"[:2048])
        return embed

    async def refresh(self, interaction: discord.Interaction) -> None:
        self.rebuild()
        await interaction.response.edit_message(embed=self.build_embed(), view=self)

    async def on_timeout(self) -> None:
        for item in self.children:
            item.disabled = True
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass


class ServerPickView(discord.ui.View):
    """Step 1: type the game server's number; a valid one opens the alliance step."""

    def __init__(self, guild: discord.Guild, current: int | None):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.guild = guild
        self.current = current
        self.message: discord.Message | None = None
        self.add_item(EnterServerButton(primary=current is None))
        if current:
            self.add_item(KeepServerButton(current))

    def build_embed(self) -> discord.Embed:
        embed = discord.Embed(
            title="⚙️ Setup — step 1: your server",
            description="Enter the in-game server number your alliances play on, e.g. `1081`. Event schedules and reminders "
                        "use it too. Next you choose which alliances of that server to track.",
            color=discord.Color.blurple(),
        )
        embed.add_field(name="Current server", value=str(self.current) if self.current else "— not set", inline=False)
        embed.set_footer(text=f"Servers {min_server()}–{max_server()}")
        return embed

    async def open_alliances(self, interaction: discord.Interaction, server: int) -> None:
        """Show a loading message, load the server's alliances (slow the first time) and replace this step with the
        alliance picker. Takes an interaction that has not been answered yet.
        """
        loading = discord.Embed(
            title="⚙️ Setup — loading…",
            description=f"⏳ Loading the alliances of server **{server}**. This can take a few seconds.",
            color=discord.Color.blurple(),
        )
        await interaction.response.edit_message(embed=loading, view=None)
        alliances = await server_alliances(server)
        if not alliances:
            await interaction.edit_original_response(embed=self.build_embed(), view=self)  # back to the number input
            await interaction.followup.send(
                f"❌ Couldn't read the alliances of server {server} right now. Check the number and try again later.", ephemeral=True)
            return
        # The old alliances only carry over when the server stays the same.
        stored = await database.get_server_number(self.guild.id)
        selected = set(await database.get_tracked_alliances(self.guild.id)) if server == stored else set()
        step = SetupView(self.guild, server, alliances, selected)
        step.message = self.message
        self.stop()
        await interaction.edit_original_response(embed=step.build_embed(), view=step)

    async def on_timeout(self) -> None:
        for item in self.children:
            item.disabled = True
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass


class EnterServerButton(discord.ui.Button):
    def __init__(self, primary: bool):
        super().__init__(label="Enter server number", style=discord.ButtonStyle.primary if primary else discord.ButtonStyle.secondary)

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.send_modal(ServerModal(self.view))


class KeepServerButton(discord.ui.Button):
    def __init__(self, server: int):
        super().__init__(label=f"Keep {server}", style=discord.ButtonStyle.primary)
        self.server = server

    async def callback(self, interaction: discord.Interaction):
        await self.view.open_alliances(interaction, self.server)


class ServerModal(discord.ui.Modal, title="Your server"):
    def __init__(self, view: ServerPickView):
        super().__init__()
        self.pick_view = view
        self.number = discord.ui.TextInput(
            label="Server number", placeholder="1081", default=str(view.current) if view.current else None, min_length=1, max_length=6,
        )
        self.add_item(self.number)

    async def on_submit(self, interaction: discord.Interaction) -> None:
        text = self.number.value.strip()
        if not text.isdigit() or not min_server() <= int(text) <= max_server():
            await interaction.response.send_message(
                f"❌ Server number must be between {min_server()} and {max_server()}.", ephemeral=True)
            return
        await self.pick_view.open_alliances(interaction, int(text))


class ChangeServerButton(discord.ui.Button):
    def __init__(self):
        super().__init__(label="Change server", style=discord.ButtonStyle.secondary, row=4)

    async def callback(self, interaction: discord.Interaction):
        view: SetupView = self.view
        step = ServerPickView(view.guild, view.server)
        step.message = view.message
        view.stop()
        await interaction.response.edit_message(embed=step.build_embed(), view=step)


class AllianceSelect(discord.ui.Select):
    def __init__(self, alliances: list[dict], selected: set[str]):
        options = [
            discord.SelectOption(label=display_name(a["name"], a["tag"])[:100], value=a["name"][:100], default=a["name"] in selected)
            for a in alliances
        ]
        super().__init__(placeholder="Alliances to track", min_values=0, max_values=len(options), options=options, row=0)
        self.names = [a["name"] for a in alliances]

    async def callback(self, interaction: discord.Interaction):
        view: SetupView = self.view
        view.selected -= set(self.names)  # this page's choices replace the ones made on it before
        view.selected |= {n for n in self.names if n[:100] in self.values}
        await view.refresh(interaction)


class PageButton(discord.ui.Button):
    def __init__(self, label: str, step: int, disabled: bool):
        super().__init__(label=label, style=discord.ButtonStyle.secondary, row=1, disabled=disabled)
        self.step = step

    async def callback(self, interaction: discord.Interaction):
        view: SetupView = self.view
        view.page += self.step
        await view.refresh(interaction)


class SearchButton(discord.ui.Button):
    def __init__(self):
        super().__init__(label="Search", emoji="🔎", style=discord.ButtonStyle.secondary, row=1)

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.send_modal(SearchModal(self.view))


class SearchModal(discord.ui.Modal, title="Search alliances"):
    text = discord.ui.TextInput(label="Part of the name or tag (empty shows all)", required=False, max_length=50)

    def __init__(self, view: SetupView):
        super().__init__()
        self.setup_view = view
        self.text.default = view.query

    async def on_submit(self, interaction: discord.Interaction):
        self.setup_view.query = self.text.value.strip()
        self.setup_view.page = 0
        await self.setup_view.refresh(interaction)


class SaveButton(discord.ui.Button):
    def __init__(self):
        super().__init__(label="Save", style=discord.ButtonStyle.success, row=1)

    async def callback(self, interaction: discord.Interaction):
        view: SetupView = self.view
        if not view.selected:
            await interaction.response.send_message("❌ Pick at least one alliance to track.", ephemeral=True)
            return
        await database.set_tracked_alliances(view.guild.id, sorted(view.selected, key=str.lower), view.server)
        embed = view.build_embed()
        embed.title = "✅ Setup saved — step 3: event reminders (optional)"
        embed.color = discord.Color.green()
        embed.description = (
            f"Server **{view.server}** and your alliances are saved. The first data arrives with the next daily sync "
            "(checked hourly); run `/setup` again to change them.\n\n"
            "**Event reminders:** pick the channel and the role to ping when events start, or skip this and set it up "
            "later with `/setupeventpanel`."
        )
        embed.set_footer(text="You can also change reminders any time with /setupeventpanel and /eventreminders.")
        step = ReminderStepView(view.guild)
        step.message = view.message
        view.stop()
        await interaction.response.edit_message(embed=embed, view=step)


class ReminderStepView(discord.ui.View):
    """Step 3 (optional): the channel and role event reminders use, the same as /setupeventpanel."""

    def __init__(self, guild: discord.Guild):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.guild = guild
        self.channel: discord.abc.GuildChannel | None = None
        self.role: discord.Role | None = None
        self.message: discord.Message | None = None

    @discord.ui.select(cls=discord.ui.ChannelSelect, channel_types=[discord.ChannelType.text], placeholder="Reminder channel", row=0)
    async def pick_channel(self, interaction: discord.Interaction, select: discord.ui.ChannelSelect) -> None:
        self.channel = select.values[0]
        await interaction.response.defer()

    @discord.ui.select(cls=discord.ui.RoleSelect, placeholder="Role to ping", row=1)
    async def pick_role(self, interaction: discord.Interaction, select: discord.ui.RoleSelect) -> None:
        self.role = select.values[0]
        await interaction.response.defer()

    @discord.ui.button(label="Set up reminders", style=discord.ButtonStyle.success, row=2)
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        if self.channel is None or self.role is None:
            await interaction.response.send_message("❌ Pick both a channel and a role, or press Skip.", ephemeral=True)
            return
        channel = self.guild.get_channel(self.channel.id)
        role = self.guild.get_role(self.role.id)
        if channel is None or role is None:
            await interaction.response.send_message("❌ I can't see that channel or role any more. Pick again.", ephemeral=True)
            return
        error = await register_event_panel(self.guild, channel, role)
        if error:
            await interaction.response.send_message(error, ephemeral=True)
            return
        self.stop()
        events = await EventReminderSettingsView.create(self.guild.id)
        if events is None:
            await interaction.response.edit_message(
                content=f"✅ Reminders will be posted in {channel.mention}. {NO_SERVER_MESSAGE}", embed=None, view=None)
            return
        # Continue straight into choosing which events get reminders (same picker as /eventreminders).
        await interaction.response.edit_message(
            content=f"✅ Setup finished. Event reminders will be posted in {channel.mention}.", embed=await events.build_embed(), view=events)
        events.message = self.message

    @discord.ui.button(label="Skip", style=discord.ButtonStyle.secondary, row=2)
    async def skip(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        self.stop()
        await interaction.response.edit_message(
            content="✅ Setup finished. Set up event reminders any time with `/setupeventpanel`.", embed=None, view=None)

    async def on_timeout(self) -> None:
        for item in self.children:
            item.disabled = True
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass


async def open_setup(interaction: discord.Interaction) -> None:
    """Start /setup at the server step, with the guild's current server preselected."""
    view = ServerPickView(interaction.guild, await database.get_server_number(interaction.guild_id))
    await interaction.response.send_message(embed=view.build_embed(), view=view, ephemeral=True)
    view.message = await interaction.original_response()
