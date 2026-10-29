"""
Matches player names read from screenshots to the guild's stored players. OCR confuses look-alike characters (0/O,
1/l/I, 5/S), so names are compared by a normalized key. Pure functions; no Discord and no database access.
"""
from __future__ import annotations

import difflib
import re
import unicodedata

FUZZY_CUTOFF = 0.82  # a fuzzy match needs at least this ratio...
FUZZY_MARGIN = 0.06  # ...and this lead over the runner-up, otherwise it is left for the admin
SUGGEST_CUTOFF = 0.5
SUGGESTIONS = 10
ACTIVE_BONUS = 0.02  # tie-break: a current member beats a departed one

_ZERO_WIDTH = dict.fromkeys(map(ord, "​‌‍⁠﻿"))
_LOOKALIKES = str.maketrans({"0": "o", "1": "l", "i": "l", "|": "l", "5": "s", "8": "b"})


def normalize(name: str) -> str:
    """Case, spacing and look-alike characters folded away, so `GODMC` and `G0DMC` share a key."""
    text = unicodedata.normalize("NFKC", name).translate(_ZERO_WIDTH).casefold()
    text = re.sub(r"\s+", " ", text).strip()
    return text.replace("rn", "m").replace("vv", "w").translate(_LOOKALIKES)


def build_index(players: list[dict], aliases: dict[str, int]) -> dict:
    """players: {player_id, player_name, active}; aliases: normalized read name -> player_id."""
    by_id = {p["player_id"]: p for p in players}
    keyed: dict[str, list[dict]] = {}
    for p in players:
        keyed.setdefault(normalize(p["player_name"]), []).append(p)
    # An alias whose name now belongs to another player (a freed name taken by someone else) is stale.
    live = {k: v for k, v in aliases.items()
            if v in by_id and (k not in keyed or any(p["player_id"] == v for p in keyed[k]))}
    return {"players": players, "by_id": by_id, "keyed": keyed, "aliases": live}


def _is_active(player: dict) -> bool:
    return str(player.get("active") or "").lower() not in ("historical", "no")


def _result(status: str, player: dict | None, alternatives: list[dict]) -> dict:
    return {"status": status, "player_id": player["player_id"] if player else None,
            "name": player["player_name"] if player else None, "alternatives": alternatives}


def suggest(name: str, index: dict, limit: int = SUGGESTIONS) -> list[dict]:
    """Best candidates by similarity: [{player_id, player_name, active, ratio}], best first."""
    key = normalize(name)
    best: dict[int, dict] = {}
    # A player is compared under its current name and every earlier one (the aliases), so a misread old name still finds it.
    for other, p in [(normalize(p["player_name"]), p) for p in index["players"]] + [(k, index["by_id"][v]) for k, v in index["aliases"].items()]:
        matcher = difflib.SequenceMatcher(None, key, other)
        if matcher.real_quick_ratio() < SUGGEST_CUTOFF or matcher.quick_ratio() < SUGGEST_CUTOFF:
            continue
        ratio = round(matcher.ratio(), 3)
        if ratio >= SUGGEST_CUTOFF and ratio > best.get(p["player_id"], {}).get("ratio", 0):
            best[p["player_id"]] = {**p, "ratio": ratio}
    scored = list(best.values())
    scored.sort(key=lambda c: (c["ratio"] + (ACTIVE_BONUS if _is_active(c) else 0), c["player_name"]), reverse=True)
    return scored[:limit]


def match_row(name: str, index: dict) -> dict:
    """{status, player_id, name, alternatives}. status: exact, confident (corrected automatically), review (admin picks)
    or none.
    """
    key = normalize(name)
    alias = index["aliases"].get(key)
    if alias is not None:
        return _result("confident", index["by_id"][alias], [])
    exact = [p for p in index["players"] if p["player_name"] == name]
    if len(exact) == 1:
        return _result("exact", exact[0], [])
    same_key = index["keyed"].get(key, [])
    if len(same_key) == 1:
        p = same_key[0]
        return _result("exact" if p["player_name"].casefold() == name.casefold() else "confident", p, [])
    candidates = same_key and [{**p, "ratio": 1.0} for p in same_key] or suggest(name, index)
    if len(same_key) > 1:
        return _result("review", None, candidates[:SUGGESTIONS])  # look-alike names: only a person can tell
    if candidates:
        scored = [c["ratio"] + (ACTIVE_BONUS if _is_active(c) else 0) for c in candidates]
        runner_up = scored[1] if len(scored) > 1 else 0.0
        if candidates[0]["ratio"] >= FUZZY_CUTOFF and scored[0] - runner_up >= FUZZY_MARGIN:
            return _result("confident", candidates[0], candidates[1:])
        return _result("review", None, candidates)
    return _result("none", None, [])


def match_rows(names: list[str], index: dict) -> list[dict]:
    """match_row for every name, then a one-to-one pass: when two rows resolve to the same player, only the first keeps
    it.
    """
    results = [match_row(n, index) for n in names]
    seen: dict[int, int] = {}
    for i, res in enumerate(results):
        pid = res["player_id"]
        if pid is None:
            continue
        if pid in seen:
            keep = seen[pid]
            loser = i if (results[keep]["status"] == "exact" or results[i]["status"] != "exact") else keep
            winner = keep if loser == i else i
            results[loser] = {"status": "review", "player_id": None, "name": None,
                              "alternatives": suggest(names[loser], index)}
            seen[pid] = winner
        else:
            seen[pid] = i
    return results
