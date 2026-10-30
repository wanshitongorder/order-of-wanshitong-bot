"""
Event scheduling data, including server release dates, event definitions, and milestone data for the Chronicle of
Harmony.
"""
from __future__ import annotations

from typing import Optional, TypedDict, Union

# --- Servers -----------------------------------------------------------
# The live server list is stored in the database (servers table, managed with /addserver) and loaded into SERVERS at
# startup. INITIAL_SERVERS is only a baseline inserted into a database that doesn't have those servers yet; it never
# overwrites a date already in the database, so there is no need to edit it when a new server opens.
# id -> release date (YYYY-MM-DD, UTC). Source: src/events/data/servers.ts
INITIAL_SERVERS: dict[int, str] = {
    1001: "2024-04-17", 1002: "2024-06-12", 1003: "2024-08-07", 1004: "2024-10-16",
    1005: "2024-12-04", 1006: "2025-02-12", 1007: "2025-03-05", 1008: "2025-03-05",
    1009: "2025-03-17", 1010: "2025-03-17", 1011: "2025-03-17", 1012: "2025-03-19",
    1013: "2025-03-20", 1014: "2025-03-22", 1015: "2025-03-23", 1016: "2025-03-25",
    1017: "2025-03-27", 1018: "2025-03-29", 1019: "2025-03-30", 1020: "2025-03-31",
    1021: "2025-04-03", 1022: "2025-04-05", 1023: "2025-04-07", 1024: "2025-04-10",
    1025: "2025-04-13", 1026: "2025-04-16", 1027: "2025-04-19", 1028: "2025-04-22",
    1029: "2025-04-26", 1030: "2025-04-29", 1031: "2025-05-03", 1032: "2025-05-07",
    1033: "2025-05-12", 1034: "2025-05-17", 1035: "2025-05-22", 1036: "2025-05-25",
    1037: "2025-05-30", 1038: "2025-06-05", 1039: "2025-06-11", 1040: "2025-06-17",
    1041: "2025-06-24", 1042: "2025-07-01", 1043: "2025-07-08", 1044: "2025-07-15",
    1045: "2025-07-20", 1046: "2025-07-25", 1047: "2025-07-31", 1048: "2025-08-07",
    1049: "2025-08-14", 1050: "2025-08-21", 1051: "2025-08-27", 1052: "2025-09-03",
    1053: "2025-09-10", 1054: "2025-09-17", 1055: "2025-09-24", 1056: "2025-10-01",
    1057: "2025-10-08", 1058: "2025-10-15", 1059: "2025-10-22", 1060: "2025-11-05",
    1061: "2025-11-14", 1062: "2025-11-21", 1063: "2025-11-28", 1064: "2025-12-05",
    1065: "2025-12-12", 1066: "2025-12-19", 1067: "2025-12-26", 1068: "2026-01-02",
    1069: "2026-01-09", 1070: "2026-01-16", 1071: "2026-01-23", 1072: "2026-01-30",
    1073: "2026-02-06", 1074: "2026-02-13", 1075: "2026-02-20", 1076: "2026-02-27",
    1077: "2026-03-06", 1078: "2026-03-13", 1079: "2026-03-20", 1080: "2026-03-27",
    1081: "2026-04-03", 1082: "2026-04-10", 1083: "2026-04-17", 1084: "2026-04-24",
    1085: "2026-05-01", 1086: "2026-05-08", 1087: "2026-05-15", 1088: "2026-05-22",
    1089: "2026-05-29", 1090: "2026-06-05", 1091: "2026-06-12", 1092: "2026-06-19",
    1093: "2026-06-26", 1094: "2026-07-03", 1095: "2026-07-10", 1096: "2026-07-17",
    1097: "2026-07-24", 1098: "2026-07-31", 1099: "2026-08-07", 1100: "2026-08-14",
    1101: "2026-08-21", 1102: "2026-08-28", 1103: "2026-09-04", 1104: "2026-09-11",
    1105: "2026-09-18", 1106: "2026-09-25", 1107: "2026-10-02", 1108: "2026-10-09"
}

# id -> release date for every known server. Filled from the database at startup (see database.get_server_releases)
# and updated by /addserver; modules import this dict and read it at call time.
SERVERS: dict[int, str] = {}


def min_server() -> int:
    return min(SERVERS, default=0)


def max_server() -> int:
    """Highest known server; /setup accepts anything up to it."""
    return max(SERVERS, default=0)


def add_server(server_id: int, release_date: str) -> None:
    """Register (or correct) a server at runtime. Mutates SERVERS in place so modules that imported it see the change.
    """
    SERVERS[server_id] = release_date

SeedType = str  # "SEED_A" | "SEED_B" | "SEED_C" | "SEED_B2" | "SEED_C2"

# --- Chronicle of Harmony (New World Event milestones) -------------------
CHRONICLE_OF_HARMONY: list[dict] = [
    {"day": 2, "name": "Rising Dawn", "unlock": "base"},
    {"day": 3, "name": "Order of Power", "unlock": "fortress"},
    {"day": 7, "name": "A good start", "unlock": "altar"},
    {"day": 10, "name": "Beehive Removal", "unlock": "gate"},
    {"day": 13, "name": "Settlement", "unlock": "sanctum"},
    {"day": 17, "name": "Settlement", "unlock": "fortress"},
    {"day": 20, "name": "Illuminate the Darkness", "unlock": "none"},
    {"day": 22, "name": "Who's Next?", "unlock": "gate"},
    {"day": 26, "name": "Open the Door!", "unlock": "base"},
    {"day": 28, "name": "Preparedness", "unlock": "fortress"},
    {"day": 32, "name": "Broad Mind", "unlock": "shrine"},
    {"day": 35, "name": "Shock and Fear", "unlock": "legacy"},
    {"day": 39, "name": "Searching for Traces", "unlock": "gate"},
    {"day": 41, "name": "Evidence", "unlock": "fortress"},
    {"day": 43, "name": "Spread Out", "unlock": "nothing"},
    {"day": 46, "name": "Judgment", "unlock": "gate"},
    {"day": 50, "name": "Final Stage", "unlock": "base"},
    {"day": 52, "name": "Achievement", "unlock": "sanctuary"},
    {"day": 56, "name": "Realization", "unlock": "fortress"},
    {"day": 61, "name": "Triumph of Harmony", "unlock": "temple"},
    {"day": 67, "name": "Father Glowworm", "unlock": "nothing"},
]


class EventDef(TypedDict, total=False):
    id: str
    name: str
    description: str
    type: str
    duration: Union[int, str]          # int days, or "Always"
    repeat: Union[int, str]            # int days, or "Seasonal"/"Unregularly"/"Unknown"
    start_date: Optional[str]          # "YYYY-MM-DD"
    seed_start_date: Optional[dict]    # {"SEED_A": "YYYY-MM-DD", ...}
    keywords: list[str]                # extra search terms for /eventinfo autocomplete


# SvS round phases: days after the round's start (glowworms-ruse start_date). The Prelude's 4 days of missions start
# on the first day of its window; the 5th day is probably idle (not confirmed by the game yet).
PRELUDE_OFFSET_DAYS = 6
PRELUDE_MISSION_DAYS = 4
SVS_PHASES = [
    {"name": "Preview", "offset": 0, "duration": 5},
    {"name": "World Grouping", "offset": 5, "duration": 1},
    {"name": "Glowworm Prelude", "offset": PRELUDE_OFFSET_DAYS, "duration": 5},
    {"name": "Land of the Abyss", "offset": 11, "duration": 14},
    {"name": "Conclusion", "offset": 25, "duration": 3},
]


# --- Events --------------------------------------------------------------
EVENTS: list[EventDef] = [
    # -- Minor (weekly/biweekly-ish alliance quests) --
    {"id": "unbreakable-will", "name": "Unbreakable Will", "description": "What matters is an unyielding determination!", "type": "MINOR", "duration": 3, "repeat": 14, "start_date": "2026-04-01"},
    {"id": "harvest-season", "name": "Harvest Season", "description": "The seasons have turned, and harvest season is upon us.", "type": "MINOR", "duration": 2, "repeat": 14, "start_date": "2026-04-02"},
    {"id": "the-dominator", "name": "The Dominator", "description": "Build a frontline in the Rift to bring peace to the raging spirits.", "type": "MINOR", "duration": 30, "repeat": 0, "start_date": None},
    {"id": "login", "name": "Login Event", "description": "Log in and get a Legendary Airbender hero.", "type": "MINOR", "duration": 30, "repeat": 0, "start_date": None},
    {"id": "melt-the-candle", "name": "Melt the Candle", "description": "Who can melt the candle first?", "type": "MINOR", "duration": 2, "repeat": 14, "start_date": "2026-04-10"},
    {"id": "build-strength", "name": "Build Strength", "description": "Strengthen your power through building upgrades, research and bender recruiting.", "type": "MINOR", "duration": 2, "repeat": 14, "start_date": "2026-04-03"},
    {"id": "stay-focused", "name": "Stay Focused", "description": "Maintain your focus!", "type": "MINOR", "duration": 2, "repeat": 14, "start_date": "2026-04-04"},
    {"id": "bortes-scheme", "name": "Borte's Scheme", "description": "High Priestess of the Shattered Skulls is seeking the throne of Murong.", "type": "MINOR", "duration": 2, "repeat": 14, "start_date": "2026-04-04"},
    {"id": "roar-of-battle", "name": "Roar of Battle", "description": "Defeat Shattered Skulls and earn points to receive rewards.", "type": "MINOR", "duration": 2, "repeat": 14, "start_date": "2026-04-07"},
    {"id": "glorious-victory", "name": "Glorious Victory", "description": "Destroy Shattered Skulls' Fortresses with your alliance and earn rewards.", "type": "MINOR", "duration": 2, "repeat": 14, "start_date": "2026-04-10"},
    {"id": "balance-and-order", "name": "Balance and Order", "description": "You are the guardians of balance and order.", "type": "MINOR", "duration": 3, "repeat": 14, "start_date": "2026-04-08"},
    {"id": "readiness", "name": "Readiness", "description": "Failure is only the opportunity to begin again.", "type": "MINOR", "duration": 2, "repeat": 14, "start_date": "2026-04-09"},
    {"id": "supply-quest", "name": "Supply Quest", "description": "Collect as many Supply Chests as possible.", "type": "MINOR", "duration": 2, "repeat": 14, "start_date": "2026-03-30"},
    {"id": "search-and-upgrade", "name": "Search & Upgrade", "description": "To achieve faster growth, observe your surroundings carefully!", "type": "MINOR", "duration": 2, "repeat": 14, "start_date": "2026-04-11"},
    {"id": "timeless", "name": "Timeless", "description": "Cherished values transcend the ages.", "type": "MINOR", "duration": 1, "repeat": 28, "start_date": "2026-04-15"},
    {"id": "beyond-limits", "name": "Beyond Limits", "description": "Keep trying and strive to surpass your limits!", "type": "MINOR", "duration": 1, "repeat": 28, "start_date": "2026-04-01"},
    {"id": "united_mind", "name": "United Mind", "description": "Join forces with the alliance to crush the enemies!", "type": "MINOR", "duration": 2, "repeat": 14, "start_date": "2026-04-06"},
    {"id": "journey-of-us", "name": "Journey of Us", "description": "Let's not forget our journey. Every step has been meaningful.", "type": "MINOR", "duration": 2, "repeat": 14, "start_date": "2026-03-30"},
    {"id": "gem-rush", "name": "Gem Rush", "description": "Everyone's friend, Gems!", "type": "MINOR", "duration": 2, "repeat": 28, "start_date": None},

    # -- Major --
    {"id": "desert-troublemakers", "name": "Desert Troublemakers / DT", "description": "Defeat Scorched Skulls!", "type": "DESERT_TROUBLEMAKERS", "duration": 3, "repeat": 14,
     "seed_start_date": {"SEED_A": "2026-04-03", "SEED_B": "2026-04-06", "SEED_C": "2026-03-30"}},
    {"id": "unalaq_pass", "name": "Unalaq Pass", "description": "Collect Pass Points to earn Unalaq.", "type": "UNALAQ_PASS", "duration": 5, "repeat": 0},
    {"id": "avatar-day-festival", "name": "Avatar Day Festival", "description": "Complete the missions to earn Aang Cookies!", "type": "BIWEEKLY", "duration": 5, "repeat": 28,
     "seed_start_date": {"SEED_A": "2026-03-30", "SEED_B": "2026-04-08", "SEED_B2": "2026-04-22", "SEED_C": "2026-04-15", "SEED_C2": "2026-04-01"}},
    {"id": "way-to-harmony", "name": "Way to Harmony", "description": "Acquire Coins of Harmony by clearing challenging missions!", "type": "BIWEEKLY", "duration": 5, "repeat": 28,
     "seed_start_date": {"SEED_A": "2026-04-13", "SEED_B": "2026-04-22", "SEED_B2": "2026-04-08", "SEED_C": "2026-04-01", "SEED_C2": "2026-04-15"}},
    {"id": "dear-fellow-lotus", "name": "Dear Fellow Lotus", "description": "Obtain Lotus Tiles with various missions.", "type": "UNIQUE", "duration": 7, "repeat": "Unregularly", "start_date": "2026-09-17"},
    {"id": "unavaatu-single", "name": "UnaVaatu", "description": "Fight the Worldboss!", "type": "WORLDBOSS_SINGLE", "duration": 2, "repeat": 7, "start_date": "2026-05-04"},
    {"id": "unavaatu-mutli", "name": "Furious UnaVaatu", "description": "Defeat Furious UnaVaatu!", "type": "WORLDBOSS_MULTI", "duration": 2, "repeat": 7, "start_date": "2026-05-04"},

    # -- TGL --
    {"id": "tgl-single", "name": "The Greatest Leader / TGL (Single Server)", "description": "Prove that you are the greatest leader!", "type": "TGL", "duration": 5, "repeat": 14,
     "seed_start_date": {"SEED_A": "2026-04-06", "SEED_B": "2026-04-01", "SEED_C": "2026-04-08"}},
    {"id": "tgl-crossserver", "name": "The Greatest Leader / TGL (Cross Server)", "description": "Prove that you are the greatest leader against other servers!", "type": "TGL_CROSSSERVER", "duration": 5, "repeat": 14,
     "seed_start_date": {"SEED_A": "2026-04-06", "SEED_B": "2026-04-01", "SEED_C": "2026-04-08"}},
    {"id": "wheel-of-fate", "name": "Wheel of Fate", "description": "Predict your fate with the Wheel of Fate!", "type": "WHEEL", "duration": 3, "repeat": 14,
     "seed_start_date": {"SEED_A": "2026-04-06", "SEED_B": "2026-04-01", "SEED_C": "2026-04-08"}},

    # -- Special --
    {"id": "into-the-fray", "name": "Into the Fray", "description": "Get ready! A Chronicle of Harmony milestone is coming up.", "type": "CHRONICLE", "duration": 1, "repeat": "Unregularly"},
    {"id": "first-anniversary", "name": "1st Anniversary", "description": "Participate in the 1st Anniversary event to earn amazing rewards.", "type": "UNIQUE", "duration": 12, "repeat": 0, "start_date": "2026-04-02"},
    {"id": "new-world", "name": "New World Event", "description": "Boost your Power to receive a limited Town Hall skin!", "type": "NEW_WORLD", "duration": 8, "repeat": 0},

    # -- PvP --
    {"id": "vault-of-murong", "name": "Vault of Murong / Vault", "description": "Capture the Vault of Murong and claim amazing rewards with your alliance!", "type": "VOM", "duration": 1, "repeat": "Unregularly", "start_date": None, "keywords": ["murong", "vom", "pvp"]},
    {"id": "murongs-grand-melee", "name": "Murong's Grand Melee / MGM", "description": "Lead your alliance's strongest into cross-server combat for the Grand Melee!", "type": "MGM", "duration": 1, "repeat": 14, "start_date": "2026-04-11", "keywords": ["murong", "mgm", "pvp"]},
    {"id": "temple-war", "name": "Temple War / TW", "description": "The fate of this land is stirring once more. Capture the Temple of Corruption and claim its rewards.", "type": "TEMPLE_WAR", "duration": 1, "repeat": 14, "start_date": "2026-03-31", "keywords": ["tw", "guardian", "trial", "pvp"]},
    {"id": "guardians-trial", "name": "Guardian's Trial / GT", "description": "Prove yourself worthy as the Guardian of Harmony. Capture and hold the Temple of Corruption.", "type": "MINOR", "duration": 1, "repeat": 28, "start_date": "2026-10-30", "keywords": ["gt", "temple", "tw", "guardian", "trial", "pvp"]},

    {"id": "glowworms-ruse", "name": "Glowworm's Ruse / SvS", "description": "Worlds clash in the Land of the Abyss to stop Father Glowworm's resurrection!", "type": "GLOWWORMS_RUSE", "duration": 28, "repeat": 56, "start_date": "2026-10-03", "keywords": ["svs", "glowworm", "abyss", "darkstone", "ruse"]},

    # -- Always available --
    {"id": "community", "name": "Community", "description": "Join our community.", "type": "ALL_TIME", "duration": "Always", "repeat": 0},
    {"id": "website", "name": "Official Website", "description": "Visit our website.", "type": "ALL_TIME", "duration": "Always", "repeat": 0},
    {"id": "purrification", "name": "Purrification", "description": "Defeat the Shattered Skulls step by step to purify the land!", "type": "ALL_TIME", "duration": "Always", "repeat": 0},
    {"id": "path-to-development", "name": "Path to Development", "description": "Upgrade the Town Hall and make your city more Powerful!", "type": "ALL_TIME", "duration": "Always", "repeat": 0},
    {"id": "link-account", "name": "Link Account", "description": "Link your account to keep your progress safe and claim a special gift!", "type": "ALL_TIME", "duration": "Always", "repeat": 0},
    {"id": "login", "name": "7-Day Login Event", "description": "Log in and get Legendary Airbender hero 'Bumi'!", "type": "ALL_TIME", "duration": "Always", "repeat": 0},
]