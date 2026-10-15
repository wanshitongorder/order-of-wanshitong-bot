"""
MGM team files for the web planner (/mgm, built with /mgmteams).

`build_teams_file` writes the `mgm-teams` JSON that the planner's "Open teams file" reads, applying the same cleaning
rules as web/static/mgm.js (`cleanTeam` / `cleanNames`) so a file made here opens unchanged. Keep the limits below in
step with the constants at the top of that script.
"""
from __future__ import annotations

import json
import re
from typing import Iterable

PURPOSES = {
    "rally": "Rally",
    "defend": "Defend",
    "reinforce": "Reinforce",
    "attack": "Attack",
    "harass": "Disrupt",
    "custom": "Custom",
}
PURPOSE_HINTS = {
    "rally": "Gathers and launches rallies on a target.",
    "defend": "Holds a Vault, Tower or Post.",
    "reinforce": "Sends troops to help a defended building.",
    "attack": "Pushes to capture a Tower or Post.",
    "harass": "Disrupts other teams, e.g. Anklebiters intercept enemy troops on their way to reinforce.",
    "custom": "Write your own purpose.",
}
TEAM_COLORS = ["#ee7d63", "#6fbf8a", "#7cc4e8", "#e2c07f", "#c79be8", "#f08fb4", "#8fd6c9", "#b8b8b8"]
COLOR_NAMES = ["Coral", "Green", "Sky", "Gold", "Violet", "Pink", "Teal", "Grey"]

TEAMS_MAX = 12
TEAM_NAME_MAX = 20
NAME_MAX = 24  # members, the leader and a custom purpose
NOTE_MAX = 200
MEMBERS_MAX = 40
FILE_MAX = 64 * 1024  # the planner refuses larger files too

_HEX_COLOR = re.compile(r"^#[0-9a-fA-F]{6}$")


def _cut(text: str, limit: int) -> str:
    """Cuts text to `limit` UTF-16 units, as the planner (JavaScript) counts them, without splitting a character."""
    out, used = [], 0
    for ch in text:
        width = 2 if ord(ch) > 0xFFFF else 1
        if used + width > limit:
            break
        out.append(ch)
        used += width
    return "".join(out)


def clean_name(text: object, limit: int) -> str:
    """Whitespace collapsed, trimmed and cut to `limit`."""
    return _cut(" ".join(str(text or "").split()), limit)


def team_color(index: int) -> str:
    """The planner's default colour for the team at `index`."""
    return TEAM_COLORS[index % len(TEAM_COLORS)]


def parse_color(text: str) -> str | None:
    """
    A colour typed by a person as `#rrggbb`, `rrggbb`, `#rgb` or one of the palette names (Coral, Green, Sky, Gold, Violet,
    Pink, Teal, Grey), as `#rrggbb` in lowercase; None when it is none of those.
    """
    typed = (text or "").strip().lower()
    if typed in (name.lower() for name in COLOR_NAMES):
        return TEAM_COLORS[[name.lower() for name in COLOR_NAMES].index(typed)]
    match = re.fullmatch(r"#?([0-9a-f]{3}|[0-9a-f]{6})", typed)
    if not match:
        return None
    digits = match.group(1)
    if len(digits) == 3:
        digits = "".join(c * 2 for c in digits)
    return "#" + digits


def purpose_label(purpose: str, custom: str = "") -> str:
    """How a purpose reads in Discord; a custom one shows the team's own wording."""
    if purpose == "custom":
        return custom.strip() or "Custom"
    return PURPOSES.get(purpose, PURPOSES["rally"])


def _clean_members(names: Iterable[str]) -> tuple[list[str], int, int]:
    """Cleaned member names plus how many were shortened and how many were dropped (repeats or over the limit)."""
    out, seen, shortened, dropped = [], set(), 0, 0
    for raw in names:
        collapsed = " ".join(str(raw or "").split())
        name = _cut(collapsed, NAME_MAX)
        if not name:
            continue
        key = name.lower()
        if key in seen or len(out) >= MEMBERS_MAX:
            dropped += 1
            continue
        if name != collapsed:
            shortened += 1
        seen.add(key)
        out.append(name)
    return out, shortened, dropped


def build_teams_file(teams: list[dict]) -> tuple[bytes, list[str]]:
    """
    The planner teams file for the guild's teams (as list_mgm_teams returns them), and a list of warnings about anything
    the planner's limits changed (shortened names, dropped members or teams).
    """
    warnings: list[str] = []
    out = []
    for index, team in enumerate(teams[:TEAMS_MAX]):
        name = clean_name(team.get("name"), TEAM_NAME_MAX) or f"Team {index + 1}"
        if name != " ".join(str(team.get("name") or "").split()):
            warnings.append(f"Team name \"{team.get('name')}\" was shortened to {TEAM_NAME_MAX} characters.")
        purpose = team.get("purpose") if team.get("purpose") in PURPOSES else "rally"
        color = str(team.get("color") or "")
        leader = clean_name(team.get("leader_name"), NAME_MAX)
        names = [m["player_name"] for m in team.get("members", [])]
        members, shortened, dropped = _clean_members(([leader] if leader else []) + names)
        if shortened:
            warnings.append(f"{name}: {shortened} member name{'s' if shortened != 1 else ''} longer than {NAME_MAX} characters {'were' if shortened != 1 else 'was'} shortened.")
        if len(names) + (1 if leader else 0) > MEMBERS_MAX and dropped:
            warnings.append(f"{name}: only the first {MEMBERS_MAX} members fit in the planner.")
        out.append({
            "name": name,
            "purpose": purpose,
            "custom": clean_name(team.get("custom"), NAME_MAX) if purpose == "custom" else "",
            "color": color.lower() if _HEX_COLOR.match(color) else team_color(index),
            "leader": leader,
            "members": members,
            "note": str(team.get("note") or "")[:NOTE_MAX],
        })
    if len(teams) > TEAMS_MAX:
        warnings.append(f"Only the first {TEAMS_MAX} teams fit in the planner.")
    data = {"kind": "mgm-teams", "v": 1, "teams": out}
    return json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8"), warnings


def parse_teams_file(data: bytes) -> tuple[list[dict], list[str]]:
    """
    Reads a teams file saved by the planner (kind `mgm-teams`), or the teams inside a plan file (`mgm-plan`), and returns
    the teams cleaned by the planner's own rules (name, purpose, custom, color, leader, members, note) plus warnings
    (teams skipped for a repeated name or because more than TEAMS_MAX came). Raises ValueError with a message for the
    person when the file can't be used.
    """
    if len(data) > FILE_MAX:
        raise ValueError(f"That file is too large ({FILE_MAX // 1024} KB is the limit).")
    try:
        raw = json.loads(data.decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError):
        raise ValueError("That file isn't valid JSON.") from None
    if not isinstance(raw, dict) or raw.get("kind") not in ("mgm-teams", "mgm-plan") or not isinstance(raw.get("teams"), list):
        raise ValueError("That isn't a teams file or plan file saved by the MGM planner.")
    warnings: list[str] = []
    out: list[dict] = []
    seen: set[str] = set()
    items = [t for t in raw["teams"] if isinstance(t, dict)]
    if len(items) > TEAMS_MAX:
        warnings.append(f"Only the first {TEAMS_MAX} teams were read.")
    for index, team in enumerate(items[:TEAMS_MAX]):
        name = clean_name(team.get("name"), TEAM_NAME_MAX) or f"Team {index + 1}"
        if name.lower() in seen:
            warnings.append(f"A second team called {name} was skipped.")
            continue
        seen.add(name.lower())
        purpose = team.get("purpose") if team.get("purpose") in PURPOSES else "rally"
        color = str(team.get("color") or "")
        leader = clean_name(team.get("leader"), NAME_MAX)
        listed = team.get("members") if isinstance(team.get("members"), list) else []
        members, _, _ = _clean_members(([leader] if leader else []) + [str(m) for m in listed])
        out.append({
            "name": name,
            "purpose": purpose,
            "custom": clean_name(team.get("custom"), NAME_MAX) if purpose == "custom" else "",
            "color": color.lower() if _HEX_COLOR.match(color) else team_color(index),
            "leader": leader,
            "members": members,
            "note": str(team.get("note") or "")[:NOTE_MAX],
        })
    if not out:
        raise ValueError("That file has no teams in it.")
    return out, warnings


def filename(guild_name: str) -> str:
    """`<server-name>.mgmteams.json`, with the server name reduced to letters, digits and hyphens."""
    slug = re.sub(r"[^a-z0-9]+", "-", (guild_name or "").lower()).strip("-")[:40] or "mgm"
    return f"{slug}.mgmteams.json"
