"""
Turns Invasion Rankings screenshots into rows for /inputinvasion (special guilds): OCR.space reads each page, a page that still looks
wrong is re-read with Gemini (when configured), the pages are merged by rank and checked, and the names are matched to
the guild's players.
"""
from __future__ import annotations

import asyncio
import logging
import os

import database
from utils import gemini_ocr, groq_ocr, huggingface_ocr, name_history, name_match, ocrspace_ocr

logger = logging.getLogger("wan-shi-tong-bot.invasion_reader")

PAGE_DELAY = 1.0  # seconds between two screenshots
COMMAND = "uploadinvasion"  # how reader_log names this reader
LLM_READERS = (  # (name, module, its error, the key that enables it), tried in this order after OCR.space
    ("Groq", groq_ocr, groq_ocr.GroqError, "GROQ_API_KEY"),
    ("Hugging Face", huggingface_ocr, huggingface_ocr.HuggingFaceError, "HUGGING_FACE_API_KEY"),
    ("Gemini", gemini_ocr, gemini_ocr.GeminiError, "GEMINI_API_KEY"),
)


class ReadError(Exception):
    """The screenshots couldn't be read at all; the message is safe to show to the admin."""


def page_problems(rows: list[dict]) -> list[str]:
    """What looks wrong inside one screenshot: no rows, ranks that skip, a score that rises down the list."""
    if not rows:
        return ["no rows found"]
    problems = []
    ranks = [r["rank"] for r in rows]
    if ranks != list(range(ranks[0], ranks[0] + len(ranks))):
        problems.append("ranks are not consecutive")
    if any(b["score"] > a["score"] for a, b in zip(rows, rows[1:])):
        problems.append("a score is higher than the one above it")
    return problems


async def read_page(image: bytes, mime: str, guild_id: int | None = None) -> tuple[list[dict], list[str], dict]:
    """One screenshot: OCR.space first; Groq, Hugging Face, then Gemini, when OCR.space is missing, failed, produced a suspicious page
    or found no Invasion Rankings title or headers. A page that no reader recognises as Invasion Rankings comes back with
    no rows. Returns (rows, notes, report), the report being {reader, problems, not_invasion}: who produced the rows, what
    still looks wrong with them and whether the page was rejected. Every reader attempt is recorded in reader_log.
    """
    notes: list[str] = []
    rows: list[dict] | None = None
    reader = "OCR.space"
    verified: bool | None = None  # did OCR.space see the Invasion Rankings title or headers? None: it didn't run
    not_invasion = False
    failure = "No reader is configured. Set OCRSPACE_API_KEY (or GROQ_API_KEY / HUGGING_FACE_API_KEY / GEMINI_API_KEY) on the bot."
    if os.getenv("OCRSPACE_API_KEY"):
        try:
            rows, notes, verified = await ocrspace_ocr.read_page(image)
        except ocrspace_ocr.OcrSpaceError as exc:
            failure = str(exc)
            await database.log_reader_event(guild_id, COMMAND, "OCR.space", "error", str(exc))
    problems = page_problems(rows) if rows is not None else ["unreadable"]
    if rows is not None:
        await database.log_reader_event(guild_id, COMMAND, "OCR.space", "suspicious" if (problems or verified is False) else "ok")
    consulted = False
    for label, module, error, key in LLM_READERS:
        if not (problems or verified is False) or not os.getenv(key):
            continue
        try:
            llm_rows = await module.read_image(image, mime)
        except error as exc:
            failure = f"{failure} {exc}" if rows is None else failure
            await database.log_reader_event(guild_id, COMMAND, label, "error", str(exc))
            continue
        consulted = True
        await database.log_reader_event(guild_id, COMMAND, label, "ok" if llm_rows else "suspicious")
        if verified is False:  # OCR.space found no title or headers: the model has to recognise the page
            if not llm_rows:
                not_invasion = True
                break
            rows, notes, reader, verified = llm_rows, [], label, True
            problems = page_problems(rows)
            logger.info("A screenshot without a recognised title was confirmed as Invasion Rankings by %s", label)
        elif rows is None and not llm_rows:  # OCR.space didn't run and the model found no invasion rows on it
            not_invasion = True
            break
        else:
            if rows is None or len(page_problems(llm_rows)) < len(problems):
                rows, notes, reader = llm_rows, [], label  # shown per screenshot in the report, not as a warning
                logger.info("A screenshot was re-read with %s", label)
                problems = page_problems(rows)
    if not_invasion:
        logger.info("A screenshot was rejected: it isn't an Invasion Rankings page")
        return [], [], {"reader": reader, "problems": [], "not_invasion": True}
    if rows is None:
        raise ReadError(failure)
    if verified is False and not consulted:
        notes = notes + ["Couldn't confirm that a screenshot is an Invasion Rankings page (no title or column headers found)."]
    return rows, notes, {"reader": reader, "problems": page_problems(rows), "not_invasion": False}


def merge_and_validate(pages: list[list[dict]]) -> tuple[list[dict], list[str]]:
    """Merge the pages by rank (screenshots overlap) and return (rows sorted by rank, warnings)."""
    warnings: list[str] = []
    by_rank: dict[int, dict] = {}
    for number, page in enumerate(pages, start=1):
        for raw in page:
            try:
                row = {"rank": int(raw["rank"]), "name": str(raw["name"]).strip(), "score": int(raw["score"]), "page": number}
            except (KeyError, TypeError, ValueError):
                continue
            if row["rank"] < 1 or not row["name"]:
                continue
            seen = by_rank.get(row["rank"])
            if seen is None:
                by_rank[row["rank"]] = row
            elif seen["score"] != row["score"]:  # a name read differently is left to the name matching
                warnings.append(
                    f"Rank {row['rank']} was read differently in screenshots {seen['page']} and {row['page']}: **{seen['name']}** {seen['score']:,} vs **{row['name']}** {row['score']:,} (kept the first)."
                )
    rows = [by_rank[r] for r in sorted(by_rank)]
    if not rows:
        return rows, ["No ranking rows were found in the images."]

    missing = [r for r in range(rows[0]["rank"], rows[-1]["rank"] + 1) if r not in by_rank]
    if missing:
        warnings.append("Missing ranks: " + ", ".join(map(str, missing)) + ".")
    if rows[0]["rank"] != 1:
        warnings.append(f"The list starts at rank {rows[0]['rank']}, not 1.")
    for above, below in zip(rows, rows[1:]):
        if below["score"] > above["score"]:
            warnings.append(f"Rank {below['rank']} ({below['score']:,}) scores higher than rank {above['rank']} ({above['score']:,}); one of them was misread.")
    names = [r["name"].lower() for r in rows]
    for name in sorted({n for n in names if names.count(n) > 1}):
        warnings.append(f"The name **{name}** appears more than once.")
    return rows, warnings


async def match_names(guild_id: int, rows: list[dict]) -> None:
    """Add status, read_name, player_id, alternatives to each row; a confident match also replaces the name with the
    stored one.
    """
    index = name_match.build_index(await database.list_guild_player_names(guild_id), await database.get_aliases(guild_id))
    names = [r["name"] for r in rows]
    results = await name_history.resolve_renames(guild_id, names, name_match.match_rows(names, index), index)
    for row, res in zip(rows, results):
        row["read_name"] = row["name"]
        row["status"] = res["status"]
        row["player_id"] = res["player_id"]
        row["alternatives"] = res["alternatives"]
        if res["name"]:
            row["name"] = res["name"]


async def read_pages(images: list[tuple[bytes, str]], guild_id: int | None = None) -> tuple[list[list[dict]], list[str], list[dict]]:
    """Read the screenshots one at a time (the free plans of both services rate limit bursts): (pages of rows, notes,
    one report per screenshot).
    """
    pages: list[list[dict]] = []
    reports: list[dict] = []
    notes: list[str] = []
    for i, (body, mime) in enumerate(images):
        if i:
            await asyncio.sleep(PAGE_DELAY)
        rows, page_notes, report = await read_page(body, mime, guild_id)
        pages.append(rows)
        reports.append(report)
        notes.extend(page_notes)
    return pages, list(dict.fromkeys(notes)), reports


async def assemble(guild_id: int, pages: list[list[dict]], notes: list[str], previous: list[dict] | None = None) -> tuple[list[dict], list[str]]:
    """Merge all pages read so far and match the names: (rows, warnings), each row {rank, name, score, read_name,
    status, player_id, alternatives}. Names the admin already resolved or skipped in `previous` stay that way when
    more screenshots are added.
    """
    rows, warnings = merge_and_validate(pages)
    if rows:
        await match_names(guild_id, rows)
        kept = {name_match.normalize(r["read_name"]): r for r in previous or [] if r.get("picked") or r.get("skipped")}
        used = {r["player_id"] for r in rows if r.get("player_id")}
        for row in rows:
            old = kept.get(name_match.normalize(row["read_name"]))
            if old is None or row["status"] in ("exact", "confident") and row.get("player_id"):
                continue
            if old.get("picked") and old["player_id"] not in used:
                row.update(player_id=old["player_id"], name=old["name"], status="confident", picked=True)
                used.add(old["player_id"])
            elif old.get("skipped"):
                row["skipped"] = True
    return rows, notes + warnings
