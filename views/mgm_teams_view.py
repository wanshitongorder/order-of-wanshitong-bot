"""
/mgmteams: builds an alliance's MGM teams (name, purpose, colour, leader, members) and exports them as a teams file for
the planner on the website. The command names the alliance on servers that track several, so the teams and the players
suggested for them belong to it; on a /sync-only server it is the guild's own members. Members are picked from the
current roster (the sweep and /sync data), so the names are exact. The panel is private to whoever opened it; every
change saves immediately.
"""
from __future__ import annotations

import io

import discord

import database
from utils import mgm_teams as mt
from views.stats_view import VIEW_TIMEOUT_SECONDS

SELECT_LIMIT = 25  # a select menu holds at most 25 options
ROSTER_LIMIT = 500  # how many roster names one alliance / search can list
OUTSIDE_SHOWN = 15  # names listed after an import that are not in the roster
COLOR_EMOJI = ["🟠", "🟢", "🔵", "🟡", "🟣", "🩷", "🩵", "⚪"]  # one per colour in mt.TEAM_COLORS


def dot(color: str) -> str:
    """A coloured circle for a team colour."""
    return COLOR_EMOJI[mt.TEAM_COLORS.index(color)] if color in mt.TEAM_COLORS else "⚫"


def team_line(team: dict) -> str:
    """One team in the list: colour, name, purpose, size and leader."""
    size = len(team["members"])
    leader = f" · leader **{team['leader_name']}**" if team["leader_name"] else ""
    return f"{dot(team['color'])} **{team['name']}** · {mt.purpose_label(team['purpose'], team['custom'])} · {size} member{'s' if size != 1 else ''}{leader}"


async def _fail(interaction: discord.Interaction, text: str) -> None:
    await interaction.response.send_message(f"❌ {text}", ephemeral=True)


class Action(discord.ui.Button):
    """A button that calls `handler(interaction)`."""

    def __init__(self, label: str, handler, *, style=discord.ButtonStyle.secondary, row: int | None = None, disabled: bool = False):
        super().__init__(label=label, style=style, row=row, disabled=disabled)
        self._handler = handler

    async def callback(self, interaction: discord.Interaction) -> None:
        await self._handler(interaction)


class Choice(discord.ui.Select):
    """A select menu that calls `handler(interaction, values)`."""

    def __init__(self, handler, options: list[discord.SelectOption], *, placeholder: str, min_values: int = 1,
                 max_values: int = 1, row: int | None = None):
        super().__init__(placeholder=placeholder, options=options, min_values=min_values, max_values=max_values, row=row)
        self._handler = handler

    async def callback(self, interaction: discord.Interaction) -> None:
        await self._handler(interaction, self.values)


class TeamModal(discord.ui.Modal):
    """Popup for a team's name, purpose, colour and note (a new team when `team` is None)."""

    def __init__(self, view: "TeamsView", team: dict | None):
        super().__init__(title="Edit team" if team else "New team")
        self.panel = view
        self.team = team
        self.name = discord.ui.TextInput(default=team["name"] if team else None, placeholder="Alpha", max_length=mt.TEAM_NAME_MAX)
        self.purpose = discord.ui.Select(options=[
            discord.SelectOption(label=label, value=key, description=mt.PURPOSE_HINTS[key][:100],
                                 default=(team["purpose"] if team else "rally") == key)
            for key, label in mt.PURPOSES.items()
        ])
        self.color = discord.ui.TextInput(
            default=team["color"] if team else mt.team_color(len(view.teams)), placeholder="#ee7d63", min_length=3, max_length=7)
        self.custom = discord.ui.TextInput(default=(team["custom"] or None) if team else None, required=False, max_length=mt.NAME_MAX)
        self.note = discord.ui.TextInput(
            default=(team["note"] or None) if team else None, required=False, max_length=mt.NOTE_MAX, style=discord.TextStyle.paragraph)
        self.add_item(discord.ui.Label(text="Team name", description=f"Up to {mt.TEAM_NAME_MAX} characters, it is shown on the map.", component=self.name))
        self.add_item(discord.ui.Label(text="Purpose", component=self.purpose))
        self.add_item(discord.ui.Label(
            text="Colour", description="A hex code like #ee7d63, or Coral, Green, Sky, Gold, Violet, Pink, Teal, Grey", component=self.color))
        self.add_item(discord.ui.Label(text="Your own purpose", description="Only used when the purpose is Custom.", component=self.custom))
        self.add_item(discord.ui.Label(text="Note", component=self.note))

    async def on_submit(self, interaction: discord.Interaction) -> None:
        panel = self.panel
        name = mt.clean_name(self.name.value, mt.TEAM_NAME_MAX)
        if not name:
            await _fail(interaction, "A team needs a name.")
            return
        team_id = self.team["id"] if self.team else None
        if await database.mgm_team_name_taken(panel.guild_id, name, team_id, panel.alliance or ""):
            await _fail(interaction, f"There is already a team called **{name}**. The planner matches teams by name, so pick another.")
            return
        purpose = self.purpose.values[0]
        color = mt.parse_color(self.color.value)
        if color is None:
            await _fail(interaction, "The colour should be a hex code like `#ee7d63` (Discord has no colour picker, but any hex "
                                     "code works) or one of: " + ", ".join(mt.COLOR_NAMES) + ".")
            return
        custom = mt.clean_name(self.custom.value, mt.NAME_MAX) if purpose == "custom" else ""
        note = (self.note.value or "").strip()[:mt.NOTE_MAX]
        if team_id is None:
            team_id = await database.create_mgm_team(panel.guild_id, name, purpose, custom, color, note, panel.alliance or "")
            if team_id is None:
                await _fail(interaction, f"A server can have {database.MGM_TEAMS_MAX} teams, which is all the planner holds. Delete one first.")
                return
        else:
            await database.update_mgm_team(panel.guild_id, team_id, name=name, purpose=purpose, custom=custom, color=color, note=note)
        panel.team_id = team_id
        await panel.show(interaction, "team")


class ImportModal(discord.ui.Modal, title="Import teams"):
    """Popup for a teams file (or plan file) saved by the planner, merged into the teams or replacing them."""

    def __init__(self, view: "TeamsView"):
        super().__init__()
        self.panel = view
        self.file = discord.ui.FileUpload(min_values=1, max_values=1)
        self.mode = discord.ui.Select(options=[
            discord.SelectOption(label="Merge", value="merge", default=True,
                                 description="Add the file's members to teams that exist and add new teams."),
            discord.SelectOption(label="Replace", value="replace",
                                 description="Make the teams match the file; teams that are not in it are deleted."),
        ])
        self.add_item(discord.ui.Label(text="Teams file", description="The .json saved by the planner (Share & Export).", component=self.file))
        self.add_item(discord.ui.Label(text="What to do with the teams you have", component=self.mode))

    async def on_submit(self, interaction: discord.Interaction) -> None:
        panel = self.panel
        attachment = self.file.values[0]
        if attachment.size > mt.FILE_MAX:
            await _fail(interaction, f"That file is too large ({mt.FILE_MAX // 1024} KB is the limit).")
            return
        try:
            teams, warnings = mt.parse_teams_file(await attachment.read())
        except ValueError as error:
            await _fail(interaction, str(error))
            return
        counts = await database.apply_mgm_import(panel.guild_id, panel.alliance or "", teams, self.mode.values[0])
        parts = [f"{counts[k]} {label}" for k, label in (("added", "added"), ("updated", "updated"), ("removed", "removed")) if counts[k]]
        notice = "✅ Imported: " + (", ".join(parts) or "nothing changed") + "."
        if counts["skipped"]:
            notice += f" {counts['skipped']} team{'s' if counts['skipped'] != 1 else ''} did not fit in the {database.MGM_TEAMS_MAX}-team limit."
        if counts["outside"]:
            shown = counts["outside"][:OUTSIDE_SHOWN]
            more = len(counts["outside"]) - len(shown)
            roster = f"{panel.alliance}'s" if panel.alliance else "your"
            notice += (
                f"\n⚠️ Not in {roster} roster, kept as written: "
                + ", ".join(shown) + (f" and {more} more" if more else "") + "."
            )
        for warning in warnings[:3]:
            notice += f"\n{warning}"
        panel.notice = notice
        await panel.show(interaction, "list")
        panel.notice = ""


class SearchModal(discord.ui.Modal, title="Filter players"):
    """Popup asking for part of a name; the suggestions then show only the matching players."""

    def __init__(self, view: "TeamsView"):
        super().__init__()
        self.panel = view
        self.query = discord.ui.TextInput(label="Part of the player's name", min_length=1, max_length=40, default=view.query or None)
        self.add_item(self.query)

    async def on_submit(self, interaction: discord.Interaction) -> None:
        panel = self.panel
        previous = panel.query
        panel.query = self.query.value.strip()
        panel.page = 0
        if not await panel.search():
            panel.query = previous
            await panel.search()
            await _fail(interaction, "No current member matches that (or they are all on the team already). Try fewer letters.")
            return
        await panel.show(interaction, "add")


class TeamsView(discord.ui.View):
    """The /mgmteams panel: the list of teams, then one team at a time (details, add / remove members, leader, delete)."""

    def __init__(self, guild: discord.Guild, alliance: str | None):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.guild = guild
        self.guild_id = guild.id
        self.alliance = alliance  # the swept alliance the command named; None on a /sync-only server
        self.teams: list[dict] = []
        self.team_id: int | None = None
        self.mode = "list"  # list, team, add, remove, leader or delete
        self.query = ""  # filters the suggestions by part of a name
        self.page = 0
        self.found: list[dict] = []  # the players who can still be added, all pages
        self.notice = ""
        self.message: discord.Message | None = None

    # ----- data -----
    async def load(self) -> None:
        self.teams = await database.list_mgm_teams(self.guild_id, self.alliance or "")

    @property
    def team(self) -> dict | None:
        return next((t for t in self.teams if t["id"] == self.team_id), None)

    @property
    def pages(self) -> int:
        return max(1, -(-len(self.found) // SELECT_LIMIT))

    async def search(self) -> bool:
        """Loads the suggestions: current members of the alliance (all current members on a /sync server) who are not
        on this team yet, narrowed by the name filter. False when nothing is left to pick."""
        self.found = []
        taken = {m["player_name"].casefold() for m in (self.team or {}).get("members", [])}
        found = await database.search_roster(self.guild_id, self.query, self.alliance, ROSTER_LIMIT)
        self.found = [p for p in found if p["player_name"].casefold() not in taken]
        self.page = min(self.page, self.pages - 1)
        return bool(self.found)

    async def show(self, interaction: discord.Interaction, mode: str) -> None:
        """Reloads the teams and redraws the panel in `mode` (a team that is gone sends you back to the list)."""
        await self.load()
        if mode != "list" and self.team is None:
            mode, self.team_id = "list", None
        self.mode = mode
        await interaction.response.edit_message(embed=self.embed(), view=self.rebuild())

    # ----- drawing -----
    def embed(self) -> discord.Embed:
        team = self.team
        if self.mode == "list" or team is None:
            lines = [team_line(t) for t in self.teams]
            body = "\n".join(lines) if lines else (
                "No teams yet. Press **Add team**, then open it to add a leader and members from your roster, or "
                "**Import JSON** to bring in teams from the planner."
            )
            if self.notice:
                body = f"{self.notice}\n\n{body}"
            title = f"⚔️ MGM Teams · {self.alliance}" if self.alliance else "⚔️ MGM Teams"
            embed = discord.Embed(title=title, description=body, color=discord.Color.gold())
            embed.set_footer(text=f"{len(self.teams)}/{database.MGM_TEAMS_MAX} teams · Export JSON → planner: Share & Export → Open teams file")
            return embed
        count = len(team["members"])
        names = ", ".join(f"★ {m['player_name']}" if m["player_name"] == team["leader_name"] else m["player_name"] for m in team["members"])
        embed = discord.Embed(
            title=f"{dot(team['color'])} {team['name']}",
            description=mt.PURPOSE_HINTS.get(team["purpose"], ""),
            color=discord.Color(int(team["color"].lstrip("#"), 16)),
        )
        embed.add_field(name="Purpose", value=mt.purpose_label(team["purpose"], team["custom"]), inline=True)
        embed.add_field(name="Leader", value=team["leader_name"] or "—", inline=True)
        embed.add_field(name=f"Members ({count}/{database.MGM_TEAM_MEMBERS_MAX})", value=(names or "None yet")[:1020], inline=False)
        if team["note"]:
            embed.add_field(name="Note", value=team["note"][:1020], inline=False)
        hints = {
            "add": self.add_hint(),
            "remove": "Pick the members to take off the team." + (f" The first {SELECT_LIMIT} are listed; remove some to reach the rest." if count > SELECT_LIMIT else ""),
            "leader": "Pick the team's leader. The leader is always one of the members.",
            "delete": f"Delete **{team['name']}**? This can't be undone.",
        }
        if self.mode in hints:
            embed.add_field(name="​", value=hints[self.mode], inline=False)
        return embed

    def add_hint(self) -> str:
        """What the add-members screen says: which players are listed and how to narrow them."""
        where = f"**{self.alliance}**" if self.alliance else "your roster"
        filtered = f" matching “{self.query}”" if self.query else ""
        if not self.found:
            text = f"No players left to add from {where}{filtered}."
        else:
            text = f"{len(self.found)} player{'s' if len(self.found) != 1 else ''} in {where}{filtered} · page {self.page + 1}/{self.pages}. Tick the ones to add."
        if self.notice:
            text = f"{self.notice}\n{text}"
        return text

    def rebuild(self) -> "TeamsView":
        """Rebuilds the buttons and menus for the current mode."""
        self.clear_items()
        team = self.team
        if self.mode == "list" or team is None:
            if self.teams:
                options = [discord.SelectOption(label=t["name"], value=str(t["id"]), emoji=COLOR_EMOJI[mt.TEAM_COLORS.index(t["color"])]
                                                if t["color"] in mt.TEAM_COLORS else None,
                                                description=mt.purpose_label(t["purpose"], t["custom"])) for t in self.teams]
                self.add_item(Choice(self.pick_team, options, placeholder="Open a team", row=0))
            self.add_item(Action("Add team", self.new_team, style=discord.ButtonStyle.primary, row=1,
                                 disabled=len(self.teams) >= database.MGM_TEAMS_MAX))
            self.add_item(Action("Export JSON", self.export, row=1, disabled=not self.teams))
            self.add_item(Action("Import JSON", self.import_file, row=1))
            return self
        members = team["members"]
        if self.mode == "team":
            self.add_item(Action("Edit details", self.edit_team, row=0))
            self.add_item(Action("Add members", self.start_add, style=discord.ButtonStyle.primary, row=0,
                                 disabled=len(members) >= database.MGM_TEAM_MEMBERS_MAX))
            self.add_item(Action("Remove members", self.start_remove, row=0, disabled=not members))
            self.add_item(Action("Set leader", self.start_leader, row=0, disabled=not members))
            self.add_item(Action("Delete team", self.ask_delete, style=discord.ButtonStyle.danger, row=1))
            self.add_item(Action("Back", self.back_to_list, row=1))
        elif self.mode == "add":
            if self.found:
                start = self.page * SELECT_LIMIT
                options = [discord.SelectOption(label=p["player_name"][:100], value=str(p["player_id"]),
                                                description=" · ".join(x for x in (p.get("alliance_tag") or p.get("alliance"), p.get("active")) if x)[:100] or None)
                           for p in self.found[start:start + SELECT_LIMIT]]
                room = database.MGM_TEAM_MEMBERS_MAX - len(members)
                self.add_item(Choice(self.add_selected, options, placeholder="Pick players to add", min_values=1,
                                     max_values=max(1, min(len(options), room)), row=0))
            self.add_item(Action("◀", self.prev_page, row=1, disabled=self.page <= 0))
            self.add_item(Action("▶", self.next_page, row=1, disabled=self.page >= self.pages - 1))
            if self.query:
                self.add_item(Action("Clear filter", self.clear_filter, row=1))
            self.add_item(Action("Filter by name", self.filter_names, row=1))
            self.add_item(Action("Back", self.back_to_team, row=1))
        elif self.mode == "remove":
            options = [discord.SelectOption(label=m["player_name"][:100], value=m["player_name"][:100]) for m in members[:SELECT_LIMIT]]
            self.add_item(Choice(self.remove_selected, options, placeholder="Pick members to remove", min_values=1,
                                 max_values=len(options), row=0))
            self.add_item(Action("Back", self.back_to_team, row=1))
        elif self.mode == "leader":
            ordered = sorted(members, key=lambda m: m["player_name"] != team["leader_name"])[:SELECT_LIMIT]
            options = [discord.SelectOption(label=m["player_name"][:100], value=m["player_name"][:100],
                                            default=m["player_name"] == team["leader_name"]) for m in ordered]
            self.add_item(Choice(self.leader_selected, options, placeholder="Pick the leader", row=0))
            self.add_item(Action("No leader", self.clear_leader, row=1, disabled=not team["leader_name"]))
            self.add_item(Action("Back", self.back_to_team, row=1))
        elif self.mode == "delete":
            self.add_item(Action("Yes, delete it", self.delete_team, style=discord.ButtonStyle.danger, row=0))
            self.add_item(Action("Keep it", self.back_to_team, row=0))
        return self

    # ----- list -----
    async def pick_team(self, interaction: discord.Interaction, values: list[str]) -> None:
        self.team_id = int(values[0])
        await self.show(interaction, "team")

    async def new_team(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_modal(TeamModal(self, None))

    async def import_file(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_modal(ImportModal(self))

    async def back_to_list(self, interaction: discord.Interaction) -> None:
        self.team_id = None
        await self.show(interaction, "list")

    async def export(self, interaction: discord.Interaction) -> None:
        await self.load()
        data, warnings = mt.build_teams_file(self.teams)
        lines = ["Open it in the planner: **Share & Export → Open teams file**."]
        if warnings:
            lines.append("The planner's limits changed a few things:")
            lines += [f"• {w}" for w in warnings[:10]]
        await interaction.response.send_message(
            "\n".join(lines),
            file=discord.File(io.BytesIO(data), filename=mt.filename(f"{self.guild.name} {self.alliance or ''}")),
            ephemeral=True,
        )

    # ----- one team -----
    async def back_to_team(self, interaction: discord.Interaction) -> None:
        self.found, self.notice = [], ""
        await self.show(interaction, "team")

    async def edit_team(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_modal(TeamModal(self, self.team))

    async def start_add(self, interaction: discord.Interaction) -> None:
        """Opens the add-members screen with the alliance's players suggested, ready to tick."""
        self.query, self.page, self.notice = "", 0, ""
        await self.search()
        await self.show(interaction, "add")

    async def filter_names(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_modal(SearchModal(self))

    async def clear_filter(self, interaction: discord.Interaction) -> None:
        self.query, self.page = "", 0
        await self.search()
        await self.show(interaction, "add")

    async def prev_page(self, interaction: discord.Interaction) -> None:
        self.page = max(0, self.page - 1)
        await self.show(interaction, "add")

    async def next_page(self, interaction: discord.Interaction) -> None:
        self.page = min(self.pages - 1, self.page + 1)
        await self.show(interaction, "add")

    async def add_selected(self, interaction: discord.Interaction, values: list[str]) -> None:
        team = self.team
        chosen = {int(v) for v in values}
        added = [p for p in self.found if p["player_id"] in chosen]
        members = [(m["player_name"], m["player_id"]) for m in team["members"]]
        members += [(p["player_name"], p["player_id"]) for p in added]
        await database.set_mgm_team_members(self.guild_id, team["id"], members)
        await self.load()
        await self.search()  # the added players leave the suggestions; stay here to pick more
        self.notice = f"✅ Added {', '.join(p['player_name'] for p in added)}."
        await self.show(interaction, "add")
        self.notice = ""

    async def start_remove(self, interaction: discord.Interaction) -> None:
        await self.show(interaction, "remove")

    async def remove_selected(self, interaction: discord.Interaction, values: list[str]) -> None:
        team = self.team
        gone = {v.casefold() for v in values}
        keep = [(m["player_name"], m["player_id"]) for m in team["members"] if m["player_name"].casefold() not in gone]
        await database.set_mgm_team_members(self.guild_id, team["id"], keep)
        if team["leader_name"].casefold() in gone:
            await database.update_mgm_team(self.guild_id, team["id"], leader_name="")
        await self.show(interaction, "team")

    async def start_leader(self, interaction: discord.Interaction) -> None:
        await self.show(interaction, "leader")

    async def leader_selected(self, interaction: discord.Interaction, values: list[str]) -> None:
        await database.update_mgm_team(self.guild_id, self.team_id, leader_name=values[0])
        await self.show(interaction, "team")

    async def clear_leader(self, interaction: discord.Interaction) -> None:
        await database.update_mgm_team(self.guild_id, self.team_id, leader_name="")
        await self.show(interaction, "team")

    async def ask_delete(self, interaction: discord.Interaction) -> None:
        await self.show(interaction, "delete")

    async def delete_team(self, interaction: discord.Interaction) -> None:
        await database.delete_mgm_team(self.guild_id, self.team_id)
        self.team_id = None
        await self.show(interaction, "list")

    async def on_timeout(self) -> None:
        for item in self.children:
            item.disabled = True
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass
