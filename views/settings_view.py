"""
/rolesettings: lets an admin restrict /stats and /playerstats to a role, and change the role event reminders ping. Unset means everyone can use the command.
Administrators always pass the check, so a deleted or mistaken role can never lock them out.
"""
from __future__ import annotations

import discord

import database
from views.stats_view import VIEW_TIMEOUT_SECONDS

COMMAND_LABELS = {"stats": "/stats", "playerstats": "/playerstats"}
DENIED_MESSAGE = "❌ You need the {role} role to use `/{command}`. Ask an admin if you think you should have access."


async def can_view(interaction: discord.Interaction, command: str) -> bool:
    """True if this member may use `command`. Fails closed if the configured role no longer exists."""
    user = interaction.user
    if not isinstance(user, discord.Member):
        return False
    if user.guild_permissions.administrator:
        return True
    role_id = (await database.get_view_roles(interaction.guild_id))[command]
    return role_id is None or any(r.id == role_id for r in user.roles)


async def deny(interaction: discord.Interaction, command: str) -> None:
    role_id = (await database.get_view_roles(interaction.guild_id))[command]
    role = interaction.guild.get_role(role_id) if role_id else None
    await interaction.response.send_message(
        DENIED_MESSAGE.format(role=role.mention if role else "required", command=command),
        ephemeral=True,
        allowed_mentions=discord.AllowedMentions.none(),
    )


class ViewerRoleModal(discord.ui.Modal):
    """Popup with one role picker. Leaving it empty opens the command to everyone."""

    def __init__(self, view: SettingsView, command: str, current: discord.Role | None):
        super().__init__(title=f"Who can use {COMMAND_LABELS[command]}?")
        self.settings_view = view
        self.command = command
        self.select = discord.ui.RoleSelect(
            placeholder="Leave empty to allow everyone",
            min_values=0,
            max_values=1,
            required=False,
            default_values=[current] if current else [],
        )
        self.add_item(discord.ui.Label(
            text="Allowed role",
            description="Members without it can't use the command. Administrators always can.",
            component=self.select,
        ))

    async def on_submit(self, interaction: discord.Interaction):
        role = self.select.values[0] if self.select.values else None
        await database.set_view_role(self.settings_view.guild_id, self.command, role.id if role else None)
        await self.settings_view.refresh(interaction)


class ChangeAccessButton(discord.ui.Button):
    def __init__(self, command: str):
        super().__init__(label=f"Change {COMMAND_LABELS[command]} access", style=discord.ButtonStyle.primary)
        self.command = command

    async def callback(self, interaction: discord.Interaction):
        view: SettingsView = self.view
        role_id = (await database.get_view_roles(view.guild_id))[self.command]
        await interaction.response.send_modal(ViewerRoleModal(view, self.command, view.guild.get_role(role_id) if role_id else None))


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
    def __init__(self, guild: discord.Guild):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.guild = guild
        self.guild_id = guild.id
        self.message: discord.Message | None = None
        self.add_item(ChangeAccessButton("stats"))
        self.add_item(ChangeAccessButton("playerstats"))
        self.add_item(ChangePingRoleButton())

    async def build_embed(self) -> discord.Embed:
        roles = await database.get_view_roles(self.guild_id)
        lines = []
        for command, label in COMMAND_LABELS.items():
            role_id = roles[command]
            if role_id is None:
                who = "everyone"
            elif (role := self.guild.get_role(role_id)) is None:
                who = "⚠️ a role that no longer exists (only administrators can use it) — pick a new one"
            else:
                who = f"members with {role.mention} (and administrators)"
            lines.append(f"**{label}** — {who}")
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
