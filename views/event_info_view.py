"""
/eventinfo: full details (tasks, rewards, tips) for a single event, sourced from events/content.py, with a live
active/upcoming status badge computed from events/schedule.py when the guild has a server configured.
"""
from __future__ import annotations

import logging
from pathlib import Path

import discord

import database
from events.content import EVENT_CONTENT
from events.data import EVENTS, SERVERS
from events.format import format_duration, format_repeat
from events.schedule import Server, create_context, get_event_status
from views.stats_view import VIEW_TIMEOUT_SECONDS

logger = logging.getLogger("arc-alliance-bot")

MAX_FIELD_CHARS = 950
MAX_TABLE_TOTAL_CHARS = 5200
MAX_TABLE_FIELDS = 20

ICON_DIR = Path(__file__).resolve().parent.parent / "assets" / "images" / "events" / "icons"

EVENTS_BY_ID = {e["id"]: e for e in EVENTS}


def _event_icon_file(image_name: str | None) -> discord.File | None:
    """Build a discord.File for a local event icon, or None if there is no icon for this event or the asset is missing
    on disk.
    """
    if not image_name:
        return None
    path = ICON_DIR / image_name
    if not path.is_file():
        logger.warning("Missing local event icon asset: %s", path)
        return None
    return discord.File(path, filename=image_name)


def _search_text(value: str) -> str:
    return value.lower().replace("'", "").replace("’", "")


def _event_matches(event: dict, query: str) -> bool:
    terms = [event["name"], *event.get("keywords", [])]
    return any(query in _search_text(t) for t in terms)


async def event_autocomplete(interaction: discord.Interaction, current: str) -> list[discord.app_commands.Choice[str]]:
    current = _search_text(current.strip())
    matches = [e for e in EVENTS if _event_matches(e, current)] if current else list(EVENTS)
    matches.sort(key=lambda e: (not _search_text(e["name"]).startswith(current), e["name"]))
    return [discord.app_commands.Choice(name=e["name"][:100], value=e["id"]) for e in matches[:25]]


def _chunk_lines(lines: list[str], max_chars: int = MAX_FIELD_CHARS) -> list[list[str]]:
    """Split a list of lines into groups that each fit a Discord embed field (<=1024 chars)."""
    if not lines:
        return [[]]
    chunks: list[list[str]] = []
    current: list[str] = []
    current_len = 0
    for line in lines:
        line_len = len(line) + 1
        if current and current_len + line_len > max_chars:
            chunks.append(current)
            current, current_len = [], 0
        current.append(line)
        current_len += line_len
    if current:
        chunks.append(current)
    return chunks


DESCRIPTION_LIMIT = 4096


def _add_multi_field(embed: discord.Embed, name: str, lines: list[str], max_chars: int = MAX_FIELD_CHARS) -> None:
    """Add one or more fields to an embed, splitting the lines into multiple fields if necessary to stay under the
    max_chars limit.
    """
    if not lines:
        return
    for i, chunk in enumerate(_chunk_lines(lines, max_chars)):
        field_name = name if i == 0 else "\u200b"
        embed.add_field(name=field_name[:256], value=("\n".join(chunk) or "—")[:max_chars], inline=False)


class EventInfoState:
    def __init__(self, event_id: str):
        self.event_id = event_id
        self.section = "overview"  # "overview" | "tasks" | "rewards" | "guide" | "page:<key>" (content["pages"])
        self.table_index = 0
        self.chunk_index = 0

    def set_section(self, section: str) -> None:
        self.section = section
        self.table_index = 0
        self.chunk_index = 0

    def set_table(self, index: int) -> None:
        self.table_index = index
        self.chunk_index = 0


async def _status_badge(guild_id: int, event_id: str) -> str:
    event_def = EVENTS_BY_ID.get(event_id)
    if event_def is None or event_def.get("type") == "ALL_TIME":
        return "🌐 Always Available"

    server_number = await database.get_server_number(guild_id)
    if server_number is None:
        return ""
    release_date = SERVERS.get(server_number)
    if release_date is None:
        return ""

    server = Server(id=server_number, release_date=release_date)
    ctx = create_context(server)
    status = get_event_status(event_def, server, ctx=ctx)

    if status.is_disabled:
        return "⚪ Not available on your server right now"
    if status.is_active:
        end_ts = (ctx.now + status.remaining_time) // 1000
        return f"🟢 Active now — ends <t:{end_ts}:R>"
    if status.next_start is not None:
        return f"🔜 Starts <t:{status.next_start // 1000}:R>"
    return ""


async def build_event_info_embed(guild_id: int, state: EventInfoState) -> tuple[discord.Embed, dict, discord.File | None]:
    """Returns (embed, layout, icon_file) where layout describes which selects/buttons to show, and icon_file (if not
    None) must be sent/edited alongside the embed.
    """
    content = EVENT_CONTENT.get(state.event_id)
    if content is None:
        return discord.Embed(title="Event not found", color=discord.Color.orange()), {}, None

    embed = discord.Embed(title=content["name"], color=discord.Color.dark_gold())
    icon_file = _event_icon_file(content.get("image"))
    if icon_file is not None:
        embed.set_thumbnail(url=f"attachment://{icon_file.filename}")

    badge = await _status_badge(guild_id, state.event_id)
    desc_lines = [content["description"]] if content.get("description") else []
    if badge:
        desc_lines.append(badge)
    embed.description = "\n".join(desc_lines) or None

    has_tasks = bool(content["tasks"])
    has_rewards = bool(content["rewards"])
    from views.reminder_actions import has_guide as event_has_guide  # lazy: circular import

    has_guide = event_has_guide(state.event_id, await database.get_server_number(guild_id))
    pages = content.get("pages") or []
    layout = {
        "has_tasks": has_tasks,
        "has_rewards": has_rewards,
        "has_guide": has_guide,
        "pages": [(f"page:{pg['key']}", pg["label"]) for pg in pages],
        "tables": [],
    }

    if state.section == "tasks" and not has_tasks:
        state.set_section("overview")
    if state.section == "rewards" and not has_rewards:
        state.set_section("overview")
    if state.section == "guide" and not has_guide:
        state.set_section("overview")

    page = next((pg for pg in pages if f"page:{pg['key']}" == state.section), None)
    if state.section.startswith("page:") and page is None:
        state.set_section("overview")

    if page is not None:
        # Extra sections for events whose overview would be too long (e.g. the SvS rules): one block per page.
        block = f"**{page['title']}**\n" + "\n".join(page["lines"])
        if len(block) <= DESCRIPTION_LIMIT:
            embed.description = block
        else:
            _add_multi_field(embed, page["title"], page["lines"])

    elif state.section == "guide":
        # Imported lazily: event_reminder_actions imports EventInfoView from this module.
        from views.reminder_actions import build_guide_embeds

        blocks = [f"**{e.title}**\n{e.description}" for e in await build_guide_embeds(guild_id, state.event_id)]
        embed.description = "\n\n".join(blocks)[:DESCRIPTION_LIMIT] or "ℹ️ No guide is available for this event right now."

    elif state.section == "overview":
        duration = content.get("duration")
        repeat = content.get("repeat")
        if duration is not None and repeat is not None:
            embed.add_field(name="Schedule", value=f"⏳ {format_duration(duration)} • 🔁 {format_repeat(repeat)}", inline=False)

        overflow_sections: list[tuple[str, list[str]]] = []

        def _try_pack(label: str, lines: list[str]) -> None:
            if not lines:
                return
            block = f"**{label}**\n" + "\n".join(lines)
            candidate = f"{embed.description}\n\n{block}" if embed.description else block
            if len(candidate) <= DESCRIPTION_LIMIT:
                embed.description = candidate
            else:
                overflow_sections.append((label, lines))

        _try_pack("📖 Details", content["details_lines"])
        _try_pack("💡 Pro Tips", [f"• {t}" for t in content["tips"]])

        # Information and Disclaimer are always short in practice, but use
        # the same multi-field helper defensively in case that changes.
        _add_multi_field(embed, "ℹ️ Information", [f"• {i}" for i in content["informations"]])
        if content.get("disclaimer"):
            _add_multi_field(embed, "Disclaimer", content["disclaimer"].split("\n"))

        for label, lines in overflow_sections:
            _add_multi_field(embed, label, lines)

        has_overview_content = bool(
            (duration is not None and repeat is not None)
            or content["details_lines"]
            or content["informations"]
            or content["tips"]
            or content.get("disclaimer")
        )
        if not has_overview_content:
            embed.add_field(name="No further details yet", value="Nothing more has been documented for this event.", inline=False)

    else:
        tables = content[state.section]
        layout["tables"] = [t.get("title") or f"Table {i + 1}" for i, t in enumerate(tables)]
        state.table_index = max(0, min(state.table_index, len(tables) - 1))
        table = tables[state.table_index]

        description_len = len(table["description"]) + 2 if table.get("description") else 0
        base_name = table.get("title") or ("📋 Tasks" if state.section == "tasks" else "🏆 Rewards")
        total_chars = sum(len(line) for line in table["lines"]) + description_len

        # Prefer rendering the whole table as one continuous embed
        # description instead of splitting it across several embed fields:
        # Discord always shows visible spacing between non-inline fields,
        # which reads as choppy/broken-up for long tiered reward lists even
        # though the data itself has no gaps. A single description block has
        # no such separators, so use it whenever the table fits within
        # Discord's 4096-char description limit.
        whole_value_lines = ([table["description"], ""] if table.get("description") else []) + table["lines"]
        whole_text = f"**{base_name}**\n" + "\n".join(whole_value_lines)
        fits_as_description = len(whole_text) <= DESCRIPTION_LIMIT

        if fits_as_description:
            embed.description = whole_text
            state.chunk_index = 0
            chunks, needs_paging = [], False
        else:
            # Reserve room for the description (plus the blank-line separator
            # after it) so it never pushes a field's value past MAX_FIELD_CHARS
            # and gets silently cut off.
            chunks = _chunk_lines(table["lines"], max_chars=MAX_FIELD_CHARS - description_len)
            needs_paging = len(chunks) > 1 and (total_chars > MAX_TABLE_TOTAL_CHARS or len(chunks) > MAX_TABLE_FIELDS)

        if needs_paging:
            state.chunk_index = max(0, min(state.chunk_index, len(chunks) - 1))
            chunk = chunks[state.chunk_index]
            field_name = f"{base_name} (page {state.chunk_index + 1}/{len(chunks)})"
            value_lines = ([table["description"], ""] if table.get("description") else []) + chunk
            embed.add_field(name=field_name[:256], value=("\n".join(value_lines) or "—")[:MAX_FIELD_CHARS], inline=False)
            layout["chunk_count"] = len(chunks)
        elif not fits_as_description:
            state.chunk_index = 0
            for i, chunk in enumerate(chunks):
                if i == 0:
                    field_name = base_name
                    value_lines = ([table["description"], ""] if table.get("description") else []) + chunk
                else:
                    field_name = "\u200b"  # continuation field; Discord requires a non-empty name
                    value_lines = chunk
                embed.add_field(name=field_name[:256], value=("\n".join(value_lines) or "—")[:MAX_FIELD_CHARS], inline=False)

    embed.set_footer(text="Event data is community-sourced and may not be 100% accurate.")
    return embed, layout, icon_file


class SectionSelect(discord.ui.Select):
    def __init__(self, state: EventInfoState, has_tasks: bool, has_rewards: bool, has_guide: bool):
        # Overview stays selected while one of its child pages (content["pages"]) is shown.
        in_overview = state.section == "overview" or state.section.startswith("page:")
        options = [discord.SelectOption(label="📖 Overview", value="overview", default=in_overview)]
        if has_tasks:
            options.append(discord.SelectOption(label="📋 Tasks", value="tasks", default=(state.section == "tasks")))
        if has_rewards:
            options.append(discord.SelectOption(label="🏆 Rewards", value="rewards", default=(state.section == "rewards")))
        if has_guide:
            options.append(discord.SelectOption(label="🧭 Guide", value="guide", default=(state.section == "guide")))
        super().__init__(placeholder="Section...", options=options, min_values=1, max_values=1, row=0)

    async def callback(self, interaction: discord.Interaction):
        view: EventInfoView = self.view
        view.state.set_section(self.values[0])
        await view.refresh(interaction)


class PageSelect(discord.ui.Select):
    """Child pages of the Overview: the summary itself plus each of the event's content["pages"]."""

    def __init__(self, state: EventInfoState, pages: list[tuple[str, str]]):
        options = [discord.SelectOption(label="📖 Summary", value="overview", default=(state.section == "overview"))]
        for value, label in pages:
            options.append(discord.SelectOption(label=label[:100], value=value, default=(state.section == value)))
        super().__init__(placeholder="Overview part...", options=options, min_values=1, max_values=1, row=1)

    async def callback(self, interaction: discord.Interaction):
        view: EventInfoView = self.view
        view.state.set_section(self.values[0])
        await view.refresh(interaction)


class TableSelect(discord.ui.Select):
    def __init__(self, state: EventInfoState, titles: list[str]):
        options = [
            discord.SelectOption(label=title[:100], value=str(i), default=(i == state.table_index))
            for i, title in enumerate(titles[:25])
        ]
        super().__init__(placeholder="Table...", options=options, min_values=1, max_values=1, row=1)

    async def callback(self, interaction: discord.Interaction):
        view: EventInfoView = self.view
        view.state.set_table(int(self.values[0]))
        await view.refresh(interaction)


class PrevChunkButton(discord.ui.Button):
    def __init__(self, disabled: bool):
        super().__init__(label="◀ Prev", style=discord.ButtonStyle.secondary, row=2, disabled=disabled)

    async def callback(self, interaction: discord.Interaction):
        view: EventInfoView = self.view
        view.state.chunk_index = max(0, view.state.chunk_index - 1)
        await view.refresh(interaction)


class NextChunkButton(discord.ui.Button):
    def __init__(self, disabled: bool):
        super().__init__(label="Next ▶", style=discord.ButtonStyle.secondary, row=2, disabled=disabled)

    async def callback(self, interaction: discord.Interaction):
        view: EventInfoView = self.view
        view.state.chunk_index += 1
        await view.refresh(interaction)


class EventInfoView(discord.ui.View):
    def __init__(self, guild_id: int, event_id: str):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.guild_id = guild_id
        self.state = EventInfoState(event_id)
        self.message: discord.Message | None = None

    async def _rebuild_items(self) -> tuple[discord.Embed, discord.File | None]:
        embed, layout, icon_file = await build_event_info_embed(self.guild_id, self.state)

        self.clear_items()
        if layout:
            self.add_item(SectionSelect(self.state, layout["has_tasks"], layout["has_rewards"], layout["has_guide"]))
            if layout["pages"] and (self.state.section == "overview" or self.state.section.startswith("page:")):
                self.add_item(PageSelect(self.state, layout["pages"]))
            if len(layout["tables"]) > 1:
                self.add_item(TableSelect(self.state, layout["tables"]))
            if layout.get("chunk_count", 1) > 1:
                self.add_item(PrevChunkButton(disabled=(self.state.chunk_index == 0)))
                self.add_item(NextChunkButton(disabled=(self.state.chunk_index == layout["chunk_count"] - 1)))

        return embed, icon_file

    async def refresh(self, interaction: discord.Interaction) -> None:
        try:
            embed, icon_file = await self._rebuild_items()
        except Exception:
            logger.exception("Failed to refresh /eventinfo view (event_id=%s)", self.state.event_id)
            await interaction.response.send_message(
                "❌ Something went wrong loading that view. This has been logged.", ephemeral=True
            )
            return
        
        attachments = [icon_file] if icon_file is not None else []
        await interaction.response.edit_message(embed=embed, view=self, attachments=attachments)

    async def initial_embed(self) -> tuple[discord.Embed, discord.File | None]:
        """Build the initial embed and view for this EventInfoView. This is called once when the view is first created,
        before the message is sent. After that, the view is updated in-place via refresh() whenever the user
        interacts with it.
        """
        return await self._rebuild_items()

    async def on_timeout(self) -> None:
        for item in self.children:
            item.disabled = True
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass