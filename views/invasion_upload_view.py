"""
/inputinvasion: the form shown once the players were read from screenshots (special guilds) or typed. The admin picks boss, difficulty and level, enters the date
and time, resolves names the matcher wasn't sure about, checks the rows and confirms; the result is stored as an
invasion (invasions + invasion_players), the same tables /sync fills. The MVP is the player with the highest damage.
Names picked by hand are remembered as aliases so the same misread resolves by itself next time.
"""
from __future__ import annotations

import datetime
import logging
import statistics

import discord

import database
from utils import invasion_reader, name_history
from utils.name_match import normalize

logger = logging.getLogger("wan-shi-tong-bot.invasion_upload_view")

VIEW_TIMEOUT_SECONDS = 900
FIELD_LIMIT = 1024  # Discord's embed field value limit
SELECT_LIMIT = 25  # Discord's select menu limit
MEDALS = {1: "🥇", 2: "🥈", 3: "🥉"}
BOSSES = ("Dragon Eel", "Hei Bai", "Wan Shi Tong", "General Old Iron", "Goat Gorilla")
BOSS_NOTES = {"Goat Gorilla": "SvS only"}  # shown beside the boss in the dropdown; the stored name stays plain
DIFFICULTIES = ("Normal", "Hard", "Very Hard", "Expert")
LEVELS = tuple(range(1, 11))
SPECIAL_BOSS = "Goat Gorilla"  # always fought on "Special" difficulty at level 1
IMAGE_TYPES = {"image/png", "image/jpeg", "image/webp"}
MAX_IMAGE_BYTES = 15 * 1024 * 1024
UPLOAD_LIMIT = 10  # Discord's file upload field takes at most 10 files per submit
MAX_PAGES = 30  # screenshots per import, to protect the free OCR quotas
NEAR_HOURS = 6  # another stored invasion this close to the chosen time is flagged
OUTLIER_MIN_HISTORY = 3  # earlier invasions (of the same kind: Goat Gorilla or not) a player needs before their damage is compared with their usual
OUTLIER_LOW, OUTLIER_HIGH = 0.25, 4.0  # damage under 25% or over 400% of the player's median is flagged
OUTLIER_LIMIT = 10  # listed outliers before "and N more"


def _lines(rows: list[dict]) -> str:
    out = []
    for r in rows:
        badge = MEDALS.get(r["rank"]) or f"`{r['rank']:>2}`"
        if r.get("player_id"):
            read = r.get("read_name")
            tag = f" *(read “{read}”)*" if read and read != r["name"] else ""
            out.append(f"{badge} **{r['name']}**{tag} — {r['score']:,}")
        else:
            why = "skipped, not saved" if r.get("skipped") else "needs a name"
            out.append(f"{badge} ⚠️ **{r.get('read_name') or r['name']}** — {r['score']:,} *({why})*")
    return "\n".join(out)


def _clip(lines: list[str]) -> str:
    text = "\n".join(lines)
    return text if len(text) <= FIELD_LIMIT else text[: FIELD_LIMIT - 1].rsplit("\n", 1)[0] + "\n…"


def invasion_id(date: str, time: str) -> str:
    """Same id format the game exports use, so a later /sync of this invasion updates the same rows."""
    return f"INV-{date.replace('-', '')}-{time.replace(':', '')}"


def build_result_embed(meta: dict, rows: list[dict]) -> discord.Embed:
    level = f" · Level {meta['level']}" if meta.get("level") else ""
    embed = discord.Embed(
        title=f"{meta['boss']} — {meta['difficulty']}{level}",
        description=_lines([r for r in rows if r.get("player_id")])[:4096],
        color=discord.Color.orange(),
    )
    embed.add_field(name="When (UTC)", value=meta["date_utc"].replace("T", " "), inline=True)
    embed.add_field(name="Players", value=f"{meta['participants']}", inline=True)
    embed.add_field(name="Total damage", value=f"{meta['total_damage']:,}", inline=True)
    embed.add_field(name="MVP", value=f"**{meta['mvp_name']}** — {meta['mvp_damage']:,}", inline=False)
    return embed


class DateTimeModal(discord.ui.Modal, title="Invasion date and time (UTC)"):
    def __init__(self, form: "InvasionUploadView"):
        super().__init__()
        self.form = form
        today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
        self.date = discord.ui.TextInput(label="Date (YYYY-MM-DD)", default=form.date or today, min_length=10, max_length=10)
        self.time = discord.ui.TextInput(label="Time (HH:MM, 24-hour)", default=form.time or None, placeholder="14:00", min_length=4, max_length=5)
        self.add_item(self.date)
        self.add_item(self.time)

    async def on_submit(self, interaction: discord.Interaction) -> None:
        try:
            date = datetime.date.fromisoformat(self.date.value.strip()).isoformat()
            time = datetime.datetime.strptime(self.time.value.strip(), "%H:%M").strftime("%H:%M")
        except ValueError:
            await interaction.response.send_message("❌ Use a date like `2026-10-09` and a time like `14:00`.", ephemeral=True)
            return
        self.form.date, self.form.time = date, time
        self.form.exists = await database.invasion_exists(self.form.guild_id, invasion_id(date, time))
        await self.form.refresh_checks()
        await interaction.response.edit_message(embed=self.form.embed(), view=self.form.rebuild())


class SearchModal(discord.ui.Modal, title="Search players"):
    def __init__(self, step: "ResolveNamesView"):
        super().__init__()
        self.step = step
        self.query = discord.ui.TextInput(label="Part of the player's name", min_length=2, max_length=40)
        self.add_item(self.query)

    async def on_submit(self, interaction: discord.Interaction) -> None:
        found = await database.search_players(self.step.form.guild_id, self.query.value, SELECT_LIMIT)
        used = self.step.form.used_ids()
        renamed = await name_history.guild_player_by_history(self.step.form.guild_id, self.query.value.strip())
        if renamed and renamed["player_id"] not in {p["player_id"] for p in found}:
            found.insert(0, renamed)
        found = [p for p in found if p["player_id"] not in used]
        if not found:
            await interaction.response.send_message("❌ No unused player matches that. Try fewer letters.", ephemeral=True)
            return
        self.step.options = [
            {"player_id": p["player_id"], "player_name": p["player_name"],
             "note": " · ".join(x for x in (p.get("alliance_tag"), p.get("active")) if x)}
            for p in found
        ]
        await interaction.response.edit_message(embed=self.step.embed(), view=self.step.rebuild())


class AddScreenshotsModal(discord.ui.Modal, title="Add screenshots"):
    """File upload pop-up; it can be opened as often as needed, each batch is read and merged into the list."""

    def __init__(self, form: "InvasionUploadView"):
        super().__init__()
        self.form = form
        self.files = discord.ui.FileUpload(min_values=1, max_values=UPLOAD_LIMIT)
        self.add_item(discord.ui.Label(
            text="Invasion Rankings screenshots",
            description=f"Up to {UPLOAD_LIMIT} images at a time. Press Add screenshots again for more.",
            component=self.files,
        ))

    async def on_submit(self, interaction: discord.Interaction) -> None:
        form = self.form
        form.busy = True
        await interaction.response.edit_message(embed=form.embed(), view=form.rebuild())  # shows "reading", buttons off
        error = None
        try:
            error = await form.add_attachments(list(self.files.values))
        except Exception:
            logger.exception("Unexpected error reading invasion screenshots")
            error = "Something went wrong reading the screenshots. This has been logged."
        finally:
            form.busy = False
        await interaction.edit_original_response(embed=form.embed(), view=form.rebuild())
        if error:
            await interaction.followup.send(f"❌ {error}", ephemeral=True)


class ResolveNamesView(discord.ui.View):
    """One unresolved row at a time: pick a suggested player, search by name, or skip the row."""

    def __init__(self, form: "InvasionUploadView"):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.form = form
        self.queue = form.unresolved()
        self.index = 0
        self.options: list[dict] = []
        self._load()
        self.rebuild()

    @property
    def row(self) -> dict | None:
        return self.queue[self.index] if self.index < len(self.queue) else None

    def _load(self) -> None:
        row = self.row
        used = self.form.used_ids()
        self.options = [
            {"player_id": a["player_id"], "player_name": a["player_name"],
             "note": f"{round(a['ratio'] * 100)}% match" + (f" · {a['active']}" if a.get("active") else "")}
            for a in (row["alternatives"] if row else []) if a["player_id"] not in used
        ][:SELECT_LIMIT]

    def rebuild(self) -> "ResolveNamesView":
        self.clear_items()
        if self.options:
            select = discord.ui.Select(
                placeholder="Pick the player", row=0,
                options=[
                    discord.SelectOption(label=o["player_name"][:100], value=str(o["player_id"]), description=(o["note"] or None))
                    for o in self.options[:SELECT_LIMIT]
                ],
            )
            select.callback = self._pick(select)
            self.add_item(select)
        for label, style, callback in (
            ("Search…", discord.ButtonStyle.primary, self._search),
            ("Skip row", discord.ButtonStyle.secondary, self._skip),
            ("Back to form", discord.ButtonStyle.secondary, self._back),
        ):
            button = discord.ui.Button(label=label, style=style, row=1)
            button.callback = callback
            self.add_item(button)
        return self

    def embed(self) -> discord.Embed:
        row = self.row
        embed = discord.Embed(
            title=f"Resolve name {self.index + 1}/{len(self.queue)}",
            description=f"Rank **{row['rank']}** · read **{row['read_name']}** · {row['score']:,}",
            color=discord.Color.blurple(),
        )
        embed.set_footer(text="Pick a suggested player or search. Skip leaves this row out. Picks are remembered for next time.")
        if not self.options:
            embed.add_field(name="Suggestions", value="No close match. Use Search… or skip.", inline=False)
        return embed

    def _pick(self, select: discord.ui.Select):
        async def callback(interaction: discord.Interaction) -> None:
            chosen = next((o for o in self.options if str(o["player_id"]) == select.values[0]), None)
            if chosen is not None:
                row = self.row
                row.update(player_id=chosen["player_id"], name=chosen["player_name"], status="confident", picked=True, skipped=False)
            await self._advance(interaction)
        return callback

    async def _search(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_modal(SearchModal(self))

    async def _skip(self, interaction: discord.Interaction) -> None:
        self.row["skipped"] = True
        await self._advance(interaction)

    async def _advance(self, interaction: discord.Interaction) -> None:
        self.index += 1
        if self.row is None:
            await self._back(interaction)
            return
        self._load()
        await interaction.response.edit_message(embed=self.embed(), view=self.rebuild())

    async def _back(self, interaction: discord.Interaction) -> None:
        self.stop()
        await self.form.refresh_checks()
        await interaction.response.edit_message(embed=self.form.embed(), view=self.form.rebuild())

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        return await self.form.interaction_check(interaction)

    async def on_timeout(self) -> None:
        await self.form.on_timeout()


class InvasionUploadView(discord.ui.View):
    command_name = "/inputinvasion"  # shown when someone else presses the buttons

    def __init__(self, owner_id: int, guild_id: int):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.owner_id = owner_id
        self.guild_id = guild_id
        self.pages: list[list[dict]] = []  # rows of every screenshot read so far
        self.reports: list[dict] = []  # per screenshot: filename, reader, problems
        self.notes: list[str] = []
        self.rows: list[dict] = []  # the merged, name-matched list
        self.warnings: list[str] = []
        self.checks: list[str] = []  # warnings about the chosen time and the damage numbers, see refresh_checks
        self.busy = False  # screenshots are being read: buttons are off
        self.date: str | None = None
        self.time: str | None = None
        self.boss: str | None = None
        self.difficulty: str | None = None
        self.level: int | None = None
        self.exists = False
        self.message: discord.WebhookMessage | None = None
        self.rebuild()

    @property
    def saved_rows(self) -> list[dict]:
        """Rows that can be stored: invasion_players needs a known player id, so unresolved names are skipped."""
        return [r for r in self.rows if r.get("player_id")]

    def unresolved(self) -> list[dict]:
        return [r for r in self.rows if not r.get("player_id") and not r.get("skipped")]

    def used_ids(self) -> set[int]:
        return {r["player_id"] for r in self.rows if r.get("player_id")}

    @property
    def all_warnings(self) -> list[str]:
        return self.warnings + self.checks

    async def refresh_checks(self) -> None:
        """Compare the upload with what is stored: another invasion close to the chosen time, an existing one with a
        different boss, difficulty or level, and players whose damage is far from their usual. Advisory only.
        """
        checks: list[str] = []
        if self.date and self.time:
            inv_id = invasion_id(self.date, self.time)
            when = f"{self.date}T{self.time}"
            stored = await database.get_stored_invasion(self.guild_id, inv_id)
            if stored:
                differs = [
                    f"{label} {old} → {new}"
                    for label, old, new in (("boss", stored["boss"], self.boss), ("difficulty", stored["difficulty"], self.difficulty), ("level", stored["level"], self.level))
                    if new and old != new
                ]
                if differs:
                    checks.append(f"This time is already stored and Confirm would change it: {', '.join(differs)}.")
            for near in await database.get_invasions_near(self.guild_id, when, NEAR_HOURS, inv_id):
                level = f" L{near['level']}" if near.get("level") else ""
                checks.append(f"Another invasion is stored close to this time: {near['boss']}{level} at {near['date_utc'].replace('T', ' ')} UTC.")
            ids = [r["player_id"] for r in self.saved_rows]
            history = await database.get_player_damage_history(self.guild_id, ids, inv_id, boss=self.boss)
            odd = []
            for row in self.saved_rows:
                past = history.get(row["player_id"], [])
                if self.boss is None or len(past) < (2 if self.boss == SPECIAL_BOSS else OUTLIER_MIN_HISTORY):
                    continue
                usual = statistics.median(past)
                if usual > 0 and not OUTLIER_LOW * usual <= row["score"] <= OUTLIER_HIGH * usual:
                    odd.append(f"**{row['name']}** {row['score']:,} (usually about {int(usual):,})")
            checks += [f"Damage far from the player's usual: {text}." for text in odd[:OUTLIER_LIMIT]]
            if len(odd) > OUTLIER_LIMIT:
                checks.append(f"…and {len(odd) - OUTLIER_LIMIT} more players with unusual damage.")
        self.checks = checks

    @property
    def has_source(self) -> bool:
        """True once the rows have been read from screenshots (the manual form overrides this)."""
        return bool(self.pages)

    @property
    def ready(self) -> bool:
        return bool(self.has_source and self.date and self.time and self.boss and self.difficulty and self.level and self.saved_rows and not self.busy)

    async def add_attachments(self, attachments: list[discord.Attachment]) -> str | None:
        """Read the screenshots and merge them into the list. Returns an error message (safe to show), or None on
        success.
        """
        if len(self.pages) + len(attachments) > MAX_PAGES:
            return f"At most {MAX_PAGES} screenshots per import ({len(self.pages)} read so far)."
        mimes = []
        for a in attachments:
            mime = (a.content_type or "").split(";")[0]
            if mime not in IMAGE_TYPES:
                return f"`{a.filename}` isn't a PNG, JPEG or WebP image."
            if a.size > MAX_IMAGE_BYTES:
                return f"`{a.filename}` is too large (max {MAX_IMAGE_BYTES // (1024 * 1024)} MB)."
            mimes.append(mime)
        try:
            images = [(await a.read(), mime) for a, mime in zip(attachments, mimes)]
        except discord.HTTPException:
            return "Couldn't download the attachments. Try again."
        try:
            pages, notes, reports = await invasion_reader.read_pages(images, self.guild_id)
        except invasion_reader.ReadError as exc:
            return str(exc)
        self.pages.extend(pages)
        self.reports.extend({**report, "filename": a.filename} for report, a in zip(reports, attachments))
        self.notes = list(dict.fromkeys(self.notes + notes))
        self.rows, self.warnings = await invasion_reader.assemble(self.guild_id, self.pages, self.notes, self.rows)
        await self.refresh_checks()
        self.warnings += [
            f"Screenshot {n} (`{r['filename']}`) isn't an Invasion Rankings page, so it was ignored."
            for n, r in enumerate(self.reports, start=1) if r.get("not_invasion")
        ]
        return None

    def source_button(self) -> discord.ui.Button:
        """The button that supplies the rows: here it opens the screenshot pop-up."""
        add = discord.ui.Button(
            label="Add screenshots" if self.pages else "Add screenshots (start here)", emoji="📷", row=3,
            style=discord.ButtonStyle.secondary if self.pages else discord.ButtonStyle.primary,
        )

        async def open_upload(interaction: discord.Interaction) -> None:
            await interaction.response.send_modal(AddScreenshotsModal(self))

        add.callback = open_upload
        return add

    def source_buttons(self) -> list[discord.ui.Button]:
        """The buttons that supply the rows (one here; the typed form adds the screenshot button next to its own)."""
        return [self.source_button()]

    def _select(self, placeholder: str, values, current, on_pick, row: int) -> discord.ui.Select:
        select = discord.ui.Select(
            placeholder=placeholder, row=row,
            options=[
                discord.SelectOption(
                    label=f"{v} ({BOSS_NOTES[v]})" if v in BOSS_NOTES else str(v), value=str(v), default=(v == current)
                )
                for v in values
            ],
        )

        async def callback(interaction: discord.Interaction) -> None:
            on_pick(select.values[0])
            await self.refresh_checks()
            await interaction.response.edit_message(embed=self.embed(), view=self.rebuild())

        select.callback = callback
        return select

    def _pick_boss(self, boss: str) -> None:
        self.boss = boss
        if boss == SPECIAL_BOSS:
            self.difficulty, self.level = "Special", 1
        elif self.difficulty == "Special":
            self.difficulty, self.level = None, None

    def rebuild(self) -> "InvasionUploadView":
        self.clear_items()
        self.add_item(self._select("Boss", BOSSES, self.boss, self._pick_boss, 0))
        special = self.boss == SPECIAL_BOSS
        self.add_item(self._select("Difficulty", ("Special",) if special else DIFFICULTIES, self.difficulty, lambda v: setattr(self, "difficulty", v), 1))
        self.add_item(self._select("Level (1-10)", (1,) if special else LEVELS, self.level, lambda v: setattr(self, "level", int(v)), 2))

        for button in self.source_buttons():
            self.add_item(button)

        when =discord.ui.Button(
            label="Change date & time" if self.date else "Set date & time", row=3,
            style=discord.ButtonStyle.primary if not self.date else discord.ButtonStyle.secondary,
        )

        async def open_modal(interaction: discord.Interaction) -> None:
            await interaction.response.send_modal(DateTimeModal(self))

        when.callback = open_modal
        self.add_item(when)

        pending = len(self.unresolved())
        if pending:
            resolve = discord.ui.Button(label=f"Resolve names ({pending})", row=3, style=discord.ButtonStyle.primary)

            async def open_resolve(interaction: discord.Interaction) -> None:
                step = ResolveNamesView(self)
                await interaction.response.edit_message(embed=step.embed(), view=step.rebuild())

            resolve.callback = open_resolve
            self.add_item(resolve)

        confirm = discord.ui.Button(
            label="Save anyway" if (self.all_warnings or pending) else "Confirm", row=4, disabled=not self.ready,
            style=discord.ButtonStyle.danger if (self.all_warnings or pending) else discord.ButtonStyle.success,
        )
        confirm.callback = self._confirm
        cancel = discord.ui.Button(label="Cancel", row=4, style=discord.ButtonStyle.secondary)
        cancel.callback = self._cancel
        self.add_item(confirm)
        self.add_item(cancel)
        if self.busy:
            for item in self.children:
                item.disabled = True
        return self

    def _screenshot_lines(self) -> str:
        """One line per screenshot: its rank range, which reader produced it and what looks wrong with it. When the list
        is too long for a field, only the screenshots with problems are listed.
        """
        lines, flagged = [], []
        for n, (page, report) in enumerate(zip(self.pages, self.reports), start=1):
            if report.get("not_invasion"):
                line = f"❌ **{n}.** `{report['filename']}` — not an Invasion Rankings page, ignored"
                lines.append(line)
                flagged.append(line)
                continue
            ranks = [r["rank"] for r in page if isinstance(r.get("rank"), int)]
            span = f"ranks {min(ranks)}–{max(ranks)} ({len(page)} rows)" if ranks else "no rows found"
            problems = report["problems"] if ranks else ["no rows found"]
            mark = "⚠️" if problems else "✅"
            line = f"{mark} **{n}.** `{report['filename']}` — {span} · {report['reader']}"
            if problems and ranks:
                line += " · " + ", ".join(problems)
            lines.append(line)
            if problems:
                flagged.append(line)
        text = "\n".join(lines)
        if len(text) <= FIELD_LIMIT:
            return text
        extra = f"\n*{len(lines) - len(flagged)} other screenshot(s) read fine.*"
        return _clip(flagged or ["✅ all screenshots read fine"])[: FIELD_LIMIT - len(extra)] + (extra if flagged else "")

    def embed(self) -> discord.Embed:
        saved = self.saved_rows
        top = max(saved, key=lambda r: r["score"]) if saved else None
        unresolved = [r for r in self.rows if not r.get("player_id")]
        if self.rows:
            description = _lines(self.rows)[:4096]
        elif self.pages:
            description = "No ranking rows were found in the screenshots. Add clearer ones."
        else:
            description = self.empty_hint()
        embed = discord.Embed(
            title="Invasion import",
            description=description,
            color=discord.Color.orange() if (self.all_warnings or unresolved) else discord.Color.green(),
        )
        embed.add_field(name="When (UTC)", value=f"{self.date} {self.time}" if self.date else "not set", inline=True)
        embed.add_field(name="Boss", value=self.boss or "not set", inline=True)
        embed.add_field(name="Difficulty / level", value=f"{self.difficulty or 'not set'} / {self.level or 'not set'}", inline=True)
        embed.add_field(name="MVP (highest damage)", value=f"**{top['name']}** — {top['score']:,}" if top else "none", inline=False)
        if self.reports:
            embed.add_field(name="📷 Screenshots", value=self._screenshot_lines(), inline=False)
        if self.all_warnings:
            embed.add_field(name="⚠️ Check these", value=_clip(["• " + w for w in self.all_warnings]), inline=False)
        footer = f"{self.source_summary()} • {len(saved)} of {len(self.rows)} players will be saved"
        if self.busy:
            footer = "⏳ Reading the screenshots, this takes a few seconds per image…"
        if self.exists:
            footer += " • this invasion already exists; these players' damage is updated"
        embed.set_footer(text=footer)
        return embed

    def empty_hint(self) -> str:
        return f"No screenshots yet. Press **Add screenshots** to upload the Invasion Rankings images (up to {UPLOAD_LIMIT} at a time, as often as you need)."

    def source_summary(self) -> str:
        return f"{len(self.pages)} screenshot(s) read"

    def result_view(self, summary: dict) -> discord.ui.View | None:
        """A view to attach to the posted result, if any (the manual form adds an Undo button)."""
        return None

    async def _confirm(self, interaction: discord.Interaction) -> None:
        meta = {
            "invasion_id": invasion_id(self.date, self.time), "date_utc": f"{self.date}T{self.time}",
            "boss": self.boss, "difficulty": self.difficulty, "level": self.level,
        }
        summary = await database.save_invasion(
            self.guild_id, meta, self.saved_rows, interaction.user.id, interaction.user.display_name)
        await database.save_aliases(
            self.guild_id,
            [(normalize(r["read_name"]), r["player_id"]) for r in self.rows if r.get("picked") and r.get("read_name")],
            interaction.user.id,
        )
        self.stop()
        await interaction.response.edit_message(content=f"✅ Saved **{summary['boss']}** invasion of {meta['date_utc'].replace('T', ' ')} UTC.", embed=None, view=None)
        extra = {"view": view} if (view := self.result_view(summary)) else {}
        await interaction.followup.send(embed=build_result_embed(summary, self.saved_rows), ephemeral=False, **extra)

    async def _cancel(self, interaction: discord.Interaction) -> None:
        self.stop()
        await interaction.response.edit_message(content="Cancelled. Nothing was saved.", embed=None, view=None)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message(f"❌ This isn't your import. Run `{self.command_name}` yourself.", ephemeral=True)
            return False
        return True

    async def on_timeout(self) -> None:
        if self.message:
            try:
                await self.message.edit(content="⌛ Timed out. Nothing was saved.", embed=None, view=None)
            except discord.HTTPException:
                pass

    async def start(self, interaction: discord.Interaction) -> None:
        """Send the form as the reply to an already deferred interaction."""
        self.message = await interaction.followup.send(embed=self.embed(), view=self, ephemeral=True)
