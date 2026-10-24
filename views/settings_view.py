"""
/rolesettings: lets an admin choose which roles may use /stats, /playerstats, /mgmteams and the uploads (/inputinvasion,
and in the special guilds the other uploads), and change the role event reminders ping. /stats and /playerstats stay open to everyone until a role is chosen;
/mgmteams and the uploads are for administrators only until then. Administrators always pass the check, so a deleted or
mistaken role can never lock them out.
"""
from __future__ import annotations

import discord

import database
from views.stats_view import VIEW_TIMEOUT_SECONDS

COMMAND_LABELS = {"stats": "/stats", "playerstats": "/playerstats", "mgmteams": "/mgmteams", "upload": "uploads"}
COMMAND_DETAILS = {"upload": " (`/inputinvasion`)"}
SPECIAL_UPLOAD_DETAILS = " (`/inputinvasion`, `/uploadplayerstats`, `/uploadlog`)"
OPEN_BY_DEFAULT = {"stats", "playerstats"}  # with no role chosen: everyone may use these; the rest need an administrator
MAX_ROLES = 25  # a role select menu holds at most 25 roles


async def can_view(interaction: discord.Interaction, command: str) -> bool:
    """True if this member may use `command`. Fails closed if every configured role no longer exists."""
    user = interaction.user
    if not isinstance(user, discord.Member):
        return False
    if user.guild_permissions.administrator:
        return True
    role_ids = (await database.get_command_roles(interaction.guild_id))[command]
    if not role_ids:
        return command in OPEN_BY_DEFAULT
    return any(r.id in role_ids for r in user.roles)


async def deny(interaction: discord.Interaction, command: str) -> None:
    role_ids = (await database.get_command_roles(interaction.guild_id))[command]
    roles = [r for r in (interaction.guild.get_role(i) for i in role_ids) if r is not None]
    if roles:
        needed = "one of these roles: " + ", ".join(r.mention for r in roles)
    else:
        needed = "an administrator"
    names = "/inputinvasion, /uploadplayerstats and /uploadlog" if command == "upload" else f"/{command}"
    await interaction.response.send_message(
        f"❌ You need {needed} to use `{names}`. Ask an admin if you think you should have access.",
        ephemeral=True,
        allowed_mentions=discord.AllowedMentions.none(),
    )


class ViewerRoleModal(discord.ui.Modal):
    """Popup with a role picker (several roles allowed). Leaving it empty clears the choice."""

    def __init__(self, view: SettingsView, command: str, current: list[discord.Role]):
        super().__init__(title=f"Who can use {COMMAND_LABELS[command]}?")
        self.settings_view = view
        self.command = command
        everyone = "allow everyone" if command in OPEN_BY_DEFAULT else "allow administrators only"
        self.select = discord.ui.RoleSelect(
            placeholder=f"Leave empty to {everyone}",
            min_values=0,
            max_values=MAX_ROLES,
            required=False,
            default_values=current,
        )
        self.add_item(discord.ui.Label(
            text="Allowed roles",
            description="Members with any of these roles can use it. Administrators always can.",
            component=self.select,
        ))

    async def on_submit(self, interaction: discord.Interaction):
        await database.set_command_roles(self.settings_view.guild_id, self.command, [r.id for r in self.select.values])
        await self.settings_view.refresh(interaction)


class ChangeAccessButton(discord.ui.Button):
    def __init__(self, command: str):
        super().__init__(label=f"Change {COMMAND_LABELS[command]} access", style=discord.ButtonStyle.primary)
        self.command = command

    async def callback(self, interaction: discord.Interaction):
        view: SettingsView = self.view
        role_ids = (await database.get_command_roles(view.guild_id))[self.command]
        current = [r for r in (view.guild.get_role(i) for i in role_ids) if r is not None]
        await interaction.response.send_modal(ViewerRoleModal(view, self.command, current[:MAX_ROLES]))


class PingRoleModal(discord.ui.Modal):
    """Popup to change the role event reminders ping (the channel is only changed by /setupeventpanel)."""

    def __init__(self, view: SettingsView, channel: discord.abc.GuildChannel | None, current: discord.Role | None):
        super().__init__(title="Reminder ping role")
        self.settings_view = view
        self.channel = channel
        self.select = discord.ui.RoleSelect(
            placeholder="Role to ping", min_values=1, max_values=1, default_values=[current] if current else [],
        )
        self.add_item(discord.ui.Label(text="Role to ping", component=self.select))

    async def on_submit(self, interaction: discord.Interaction):
        role = self.select.values[0]
        # Same rule as /setupeventpanel: a non-mentionable role can only be pinged with this permission.
        if role.is_default() or not (role.mentionable or self.channel.permissions_for(interaction.guild.me).mention_everyone):
            await interaction.response.send_message(
                f"❌ I can't ping {role.mention} in {self.channel.mention}. Pick a different role, make it mentionable, "
                "or give me **Mention @everyone, @here, and All Roles**.",
                ephemeral=True,
                allowed_mentions=discord.AllowedMentions.none(),
            )
            return
        await database.set_event_role(self.settings_view.guild_id, role.id)
        await self.settings_view.refresh(interaction)


class ChangePingRoleButton(discord.ui.Button):
    def __init__(self):
        super().__init__(label="Change reminder ping role", style=discord.ButtonStyle.primary)

    async def callback(self, interaction: discord.Interaction):
        view: SettingsView = self.view
        events = await database.get_event_channel(view.guild_id)
        channel = view.guild.get_channel(events["channel_id"]) if events else None
        if channel is None:
            await interaction.response.send_message(
                "❌ No event reminder channel is set up yet. Run `/setupeventpanel` first.", ephemeral=True
            )
            return
        role = view.guild.get_role(events["role_id"]) if events["role_id"] else None
        await interaction.response.send_modal(PingRoleModal(view, channel, role))


class SettingsView(discord.ui.View):
    def __init__(self, guild: discord.Guild, uploads: bool = False):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.guild = guild
        self.guild_id = guild.id
        self.uploads = uploads  # True in the special guilds, where the screenshot upload commands exist too
        self.message: discord.Message | None = None
        self.commands = list(COMMAND_LABELS)
        for command in self.commands:
            self.add_item(ChangeAccessButton(command))
        self.add_item(ChangePingRoleButton())

    async def build_embed(self) -> discord.Embed:
        roles = await database.get_command_roles(self.guild_id)
        lines = []
        for command in self.commands:
            label = COMMAND_LABELS[command] if command != "upload" else "Uploads"
            existing = [r for r in (self.guild.get_role(i) for i in roles[command]) if r is not None]
            if not roles[command]:
                who = "everyone" if command in OPEN_BY_DEFAULT else "administrators only"
            elif not existing:
                who = "⚠️ roles that no longer exist (only administrators can use it) — pick new ones"
            else:
                who = f"members with {' or '.join(r.mention for r in existing)} (and administrators)"
            details = SPECIAL_UPLOAD_DETAILS if command == "upload" and self.uploads else COMMAND_DETAILS.get(command, "")
            lines.append(f"**{label}**{details} — {who}")
        events = await database.get_event_channel(self.guild_id)
        if events is None:
            ping = "not set up yet, run `/setupeventpanel` first"
        elif (role := self.guild.get_role(events["role_id"]) if events["role_id"] else None) is None:
            ping = "⚠️ a role that no longer exists — pick a new one"
        else:
            ping = role.mention
        lines.append(f"**Event reminder ping** — {ping}")
        return discord.Embed(
            title="🎭 Role Settings",
            description="Use the buttons to choose which roles apply. Changes save immediately.\n\n" + "\n".join(lines),
            color=discord.Color.gold(),
        )

    async def refresh(self, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(embed=await self.build_embed(), view=self)

    async def on_timeout(self) -> None:
        for item in self.children:
            item.disabled = True
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass
