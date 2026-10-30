"""
Public pages for the web API's subdomain (web/webapi.py handles `/api/*`; this handles
`/`, `/privacy`, and `/terms`; web/guide.py handles `/guide`).
"""
from __future__ import annotations

import os
from html import escape

# Falls back to "#" if unset, so a missing env var doesn't crash rendering
DISCORD_INVITE_URL = os.getenv("DISCORD_INVITE_URL", "#")
# Support contact shown in the footer of every page and in the guide's help card (a mailto link).
SUPPORT_EMAIL = os.getenv("SUPPORT_EMAIL", "wanshitongorder@protonmail.com").strip()
# Desktop app download link. Unset -> download buttons render as a disabled "coming soon" placeholder.
DESKTOP_APP_URL = os.getenv("DESKTOP_APP_URL", "")
# Where images are served from. Defaults to this server; set ASSET_BASE_URL to a CDN prefix
# that mirrors web/static/img (no trailing slash) to offload them.
ASSET_BASE_URL = os.getenv("ASSET_BASE_URL", "/static/img").rstrip("/")

LAST_UPDATED = "October 2, 2026"

_NAV = """  <header class="nav">
    <a class="nav-brand" href="/">
      <img src="/static/img/icon.png" alt="">
      <span>ORDER OF WAN SHI TONG</span>
    </a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="nav-menu" aria-label="Menu">
      <span></span><span></span><span></span>
    </button>
    <nav class="nav-links" id="nav-menu">
      <a href="/#features" class="nav-link" style="--i:0">FEATURES</a>
      <a href="/guide" class="nav-link" style="--i:2">GUIDE</a>
      <a href="/mgm" class="nav-link" style="--i:1">MGM PLANNER</a>
      <a href="/svs" class="nav-link" style="--i:4">SVS PLANNER</a>
      <a href="/#support" class="nav-link" style="--i:3">SUPPORT</a>
    </nav>
  </header>
"""

_FOOTER = """  <footer>
    <div class="legal-links">
      <a href="/privacy">Privacy Policy</a><span class="sep">·</span><a href="/terms">Terms of Service</a><span class="sep">·</span><a href="mailto:__SUPPORT_EMAIL__">Contact</a>
    </div>
    Made by [CDXX] SmokingCabbages &middot; 1081
  </footer>
"""

_SHELL = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<meta name="description" content="__DESCRIPTION__">
<link rel="icon" href="/static/img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/static/style.css">
<script>document.documentElement.classList.add('js')</script>
<script src="/static/home.js" defer></script>
</head>
<body>
__EMBERS__
__NAV__
__BODY__
__FOOTER__
</body>
</html>
"""


# Decorative rising particles: (left %, delay s, duration s, size px). Purely visual, so hidden
# from assistive tech and disabled for reduced-motion in the stylesheet.
_EMBER_SPECS = [
    (6, 0, 16, 3), (14, 5, 20, 2), (23, 9, 18, 4), (31, 2, 22, 2), (40, 12, 17, 3),
    (49, 7, 21, 2), (57, 1, 19, 4), (65, 10, 16, 3), (73, 4, 23, 2), (81, 13, 18, 3),
    (88, 6, 20, 2), (94, 3, 17, 4),
]
_EMBERS = '  <div class="embers" aria-hidden="true">' + "".join(
    f'<span class="ember" style="--x:{x}%;--delay:-{d}s;--dur:{dur}s;--size:{size}px"></span>'
    for x, d, dur, size in _EMBER_SPECS
) + "</div>"


def download_button(style: str, label: str) -> str:
    """The desktop-app download button: a real link once DESKTOP_APP_URL is set, otherwise a disabled placeholder."""
    if DESKTOP_APP_URL:
        return f'<a class="btn {style}" href="{escape(DESKTOP_APP_URL, quote=True)}">{label}</a>'
    return f'<span class="btn {style} btn-disabled" aria-disabled="true">{label} <span class="btn-tag">SOON</span></span>'


def _shell(title: str, description: str, body: str) -> str:
    return (
        _SHELL
        .replace("__EMBERS__", _EMBERS)
        .replace("__TITLE__", title)
        .replace("__DESCRIPTION__", description)
        .replace("__NAV__", _NAV)
        .replace("__BODY__", body)
        .replace("__FOOTER__", _FOOTER.replace("__SUPPORT_EMAIL__", escape(SUPPORT_EMAIL, quote=True)))
        .replace('"/static/img/', f'"{ASSET_BASE_URL}/')
    )


# The following are used to render the "See it in action" subsection of the homepage's
# Features section: real desktop-app screenshots first, then Discord command/embed mockups.
# Each row is a label, its blurb, an image path, alt text, and the image's pixel size (so the
# browser can reserve space before it lazy-loads).
DESKTOP_SHOWCASE_ROWS: list[tuple[str, str, str, str, int, int]] = [
    (
        "Growth Chronicle",
        "Every collected week gets charted automatically. Alliance power, resources, "
        "and invasion performance, tracked over time without spreadsheets.",
        "/static/img/desktop_growth.webp",
        "Growth Chronicle charts in the Order of Wan Shi Tong desktop app",
        1000,
        613,
    ),
    (
        "MGM Planner",
        "Plan Vault of Murong pushes on an interactive map board, build teams, and review "
        "outcomes, all in the desktop app.",
        "/static/img/desktop_mgm.webp",
        "MGM Planner map board in the Order of Wan Shi Tong desktop app",
        1000,
        610,
    ),
    (
        "Player Chronicle",
        "Every member gets their own chronicle: growth trends, behaviour patterns, and "
        "full week-by-week history, one click away.",
        "/static/img/desktop_player.webp",
        "Player Chronicle profile in the Order of Wan Shi Tong desktop app",
        1000,
        522,
    ),
    (
        "Member Management",
        "Keep your roster in one place: ranks, time zones, activity, reliability, and Discord "
        "status for every member, editable in a click.",
        "/static/img/desktop_member.webp",
        "Member Management roster in the Order of Wan Shi Tong desktop app",
        1000,
        638,
    ),
    (
        "Invasion Activity Tracker",
        "Log invasion results directly, then see runs, participation, and total damage by "
        "week, plus the best start time based on when your alliance members show up the most.",
        "/static/img/desktop_invasion.webp",
        "Invasion Activity Tracker in the Order of Wan Shi Tong desktop app",
        1000,
        901,
    ),
]

_SHOWCASE_IMAGE_ROW = """    <div class="showcase-row reveal__REVERSE__">
      <div class="showcase-text">
        <div class="showcase-command">__LABEL__</div>
        <p class="showcase-blurb">__BLURB__</p>
      </div>
      <div class="showcase-mock">
        <div class="showcase-image">
          <img src="__IMAGE__" alt="__ALT__" width="__W__" height="__H__" loading="lazy" decoding="async">
        </div>
      </div>
    </div>
"""


def _showcase_image_rows(rows: list[tuple[str, str, str, str, int, int]], offset: int = 0) -> str:
    return "".join(
        _SHOWCASE_IMAGE_ROW
        .replace("__REVERSE__", " showcase-row--reverse" if (i + offset) % 2 == 1 else "")
        .replace("__LABEL__", label)
        .replace("__BLURB__", blurb)
        .replace("__IMAGE__", image)
        .replace("__ALT__", alt)
        .replace("__W__", str(width))
        .replace("__H__", str(height))
        for i, (label, blurb, image, alt, width, height) in enumerate(rows)
    )


# Each row is a title, the slash command the mock user types, its blurb, the color of the embed, the title of the embed,
# a list of fields (name, value, inline), and a footer.
SHOWCASE_ROWS: list[tuple[str, str, str, str, str, list[tuple[str, str, bool]], str]] = [
    (
        "Stats",
        "/stats",
        "See your whole alliance at a glance: current strength, who's active, and how last "
        "week's growth looks, right in Discord.",
        "#5865F2",
        "SmokingCabbages [CDXX] &mdash; Server 1081",
        [
            ("Current Members", "412", True),
            ("Active", "58", True),
            ("Inactive", "2", True),
            ("All-Time Tracked", "72", True),
            ("Last synced", "2 hours ago", True),
            ("Latest week (W37)", "Power +4.2% &middot; Resources +1.8M", False),
        ],
        "Use the dropdown below to view a leaderboard.",
    ),
    (
        "Player Stats",
        "/playerstats player:Sokka",
        "Look up any member by name to see their status, power, and week-over-week growth, "
        "all in one place.",
        "#cda454",
        "📜 Sokka",
        [
            ("Status", "🟢 Active", True),
            ("Discord", "✅ Yes", True),
            ("Total Power", "58.62M", True),
            ("Weekly Growth", "+3.4%", True),
        ],
        "Week 37 &middot; 2026 &middot; Week 36 of 37 tracked &middot; vs. previous recorded week",
    ),
    (
        "Events",
        "/events",
        "See what's live right now and what's coming in the next 7 days, "
        "more time window than what the game allows.",
        "#5865F2",
        "📅 SmokingCabbages &mdash; Events &mdash; Server 1081",
        [
            ("🟢 Active Now", "Murong's Grand Melee &mdash; ends in 23 hours", False),
            ("🔜 Upcoming (next 7 days)", "Guardian&#39;s Trial (GT) &mdash; starts in 3 days", False),
        ],
        "Schedule data is community-sourced and may not be 100% accurate.",
    ),
]

_SHOWCASE_FIELD = """                <div class="discord-mock__field discord-mock__field--__STYLE__">
                  <div class="discord-mock__field-name">__NAME__</div>
                  <div class="discord-mock__field-value">__VALUE__</div>
                </div>
"""

_SHOWCASE_ROW = """    <div class="showcase-row reveal__REVERSE__">
      <div class="showcase-text">
        <div class="showcase-command">__LABEL__</div>
        <p class="showcase-blurb">__BLURB__</p>
      </div>
      <div class="showcase-mock">
        <div class="discord-mock">
          <div class="discord-mock__message">
            <div class="discord-mock__avatar"></div>
            <div class="discord-mock__message-body">
              <span class="discord-mock__username">__USER__</span>
              <span class="discord-mock__command-chip">__COMMAND__</span>
            </div>
          </div>
          <div class="discord-mock__message discord-mock__reply">
            <div class="discord-mock__avatar discord-mock__avatar--bot"></div>
            <div class="discord-mock__message-body">
              <span class="discord-mock__username discord-mock__username--bot">Wan Shi Tong</span>
              <span class="discord-mock__bot-tag">APP</span>
              <div class="discord-mock__embed" style="border-left-color: __COLOR__;">
                <div class="discord-mock__embed-title">__TITLE__</div>
                <div class="discord-mock__embed-fields">
__FIELDS__
                </div>
                <div class="discord-mock__embed-footer">__FOOTER__</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
"""


def _showcase_fields(fields: list[tuple[str, str, bool]]) -> str:
    return "".join(
        _SHOWCASE_FIELD
        .replace("__STYLE__", "inline" if inline else "block")
        .replace("__NAME__", name)
        .replace("__VALUE__", value)
        for name, value, inline in fields
    )


# Who runs the command in each mockup, by row label.
SHOWCASE_USERS = {"Stats": "Aang", "Player Stats": "Katara", "Events": "Toph"}


def _showcase_rows(rows: list[tuple[str, str, str, str, str, list[tuple[str, str, bool]], str]], offset: int = 0) -> str:
    return "".join(
        _SHOWCASE_ROW
        .replace("__REVERSE__", " showcase-row--reverse" if (i + offset) % 2 == 1 else "")
        .replace("__LABEL__", label)
        .replace("__USER__", SHOWCASE_USERS.get(label, "Aang"))
        .replace("__COMMAND__", command)
        .replace("__BLURB__", blurb)
        .replace("__COLOR__", color)
        .replace("__TITLE__", title)
        .replace("__FIELDS__", _showcase_fields(fields))
        .replace("__FOOTER__", footer)
        for i, (label, command, blurb, color, title, fields, footer) in enumerate(rows)
    )


# The event guide row: same card shape as the reminder message (see views/reminder_actions.py),
# but green, with no role ping or buttons, and shown ephemerally.
GUIDE_SHOWCASE_BLURB = (
    "Look up any event with /eventinfo, or tap Event Guide on a reminder, for its full tasks, "
    "rewards, and tips."
)

_SHOWCASE_GUIDE_ROW = """    <div class="showcase-row reveal__REVERSE__">
      <div class="showcase-text">
        <div class="showcase-command">Event Guide</div>
        <p class="showcase-blurb">__BLURB__</p>
      </div>
      <div class="showcase-mock">
        <div class="discord-mock">
          <div class="discord-mock__message">
            <div class="discord-mock__avatar discord-mock__avatar--bot"></div>
            <div class="discord-mock__message-body">
              <span class="discord-mock__username discord-mock__username--bot">Wan Shi Tong</span>
              <span class="discord-mock__bot-tag">APP</span>
              <div class="discord-mock__card" style="border-left-color: #1f8b4c;">
                <div class="discord-mock__card-body">
                  <div class="discord-mock__card-text">
                    <div class="discord-mock__card-title">Way to Harmony &mdash; General Guide</div>
                    <div class="discord-mock__card-section">
                      <div class="discord-mock__field-value">
                        🌄 Each day's goals are only available for <strong>24 hours</strong>, so don't miss them!<br>
                        🌄 Spend your Coins of Harmony in the shop at the top of the events panel.<br>
                        &boxur; Prioritise Legendary Spirit Shards and Badges.<br>
                        &boxur; Token event shops are the cheapest place to get hero talent reset items.<br>
                        &boxur; Any leftover tokens are saved and can be used next time.
                      </div>
                    </div>
                  </div>
                  <div class="discord-mock__card-thumb"><img src="/static/img/events.png" alt="" width="44" height="44" loading="lazy" decoding="async"></div>
                </div>
                <div class="discord-mock__embed-footer">Event data is community-sourced and may not be 100% accurate.</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
"""


def _showcase_guide_row(index: int = 0) -> str:
    return (
        _SHOWCASE_GUIDE_ROW
        .replace("__REVERSE__", " showcase-row--reverse" if index % 2 == 1 else "")
        .replace("__BLURB__", GUIDE_SHOWCASE_BLURB)
    )


# The event reminders row is a special case, since it has 
# a more complex mockup than the other rows.
REMINDER_SHOWCASE_BLURB = (
    "When new events start or current ones are about to end, everyone with the reminder role gets one "
    "combined ping, with buttons to pull up full event info or a guide, so your alliance never misses "
    "an event again."
)

# The bot's reminder message (role ping + Components V2 card); shared by the showcase row
# and the hero collage.
_REMINDER_MESSAGE = """          
          <div class="discord-mock__message">
            <div class="discord-mock__avatar discord-mock__avatar--bot"></div>
            <div class="discord-mock__message-body">
              <span class="discord-mock__username discord-mock__username--bot">Wan Shi Tong</span>
              <span class="discord-mock__bot-tag">APP</span>
              <div class="discord-mock__mention">@Event Reminders</div>
              <div class="discord-mock__card">
                <div class="discord-mock__card-body">
                  <div class="discord-mock__card-text">
                    <div class="discord-mock__card-title">Event Reminders</div>
                    <div class="discord-mock__card-section">
                      <div class="discord-mock__field-name">📅 New Events Started</div>
                      <div class="discord-mock__field-value">Guardian&#39;s Trial / GT &mdash; ends in 21 hours</div>
                    </div>
                    <div class="discord-mock__card-section">
                      <div class="discord-mock__field-name">⏳ Ending Soon</div>
                      <div class="discord-mock__field-value">Furious UnaVaatu &mdash; ends in 21 hours<br>Journey of Us &mdash; ends in 21 hours<br>Supply Quest &mdash; ends in 21 hours</div>
                    </div>
                  </div>
                  <div class="discord-mock__card-thumb"><img src="/static/img/events.png" alt="" width="44" height="44" loading="lazy" decoding="async"></div>
                </div>
                <div class="discord-mock__separator"></div>
                <div class="discord-mock__buttons">
                  <span class="discord-mock__button discord-mock__button--primary">📖 Event Info</span>
                  <span class="discord-mock__button discord-mock__button--secondary">🧭 Event Guide</span>
                </div>
              </div>
            </div>
          </div>"""

_SHOWCASE_REMINDER_ROW = """    <div class="showcase-row reveal__REVERSE__">
      <div class="showcase-text">
        <div class="showcase-command">Event Reminders</div>
        <p class="showcase-blurb">__BLURB__</p>
      </div>
      <div class="showcase-mock">
        <div class="discord-mock">
__REMINDER_MESSAGE__
        </div>
      </div>
    </div>
"""


def _showcase_reminder_row(index: int = 0) -> str:
    return (
        _SHOWCASE_REMINDER_ROW
        .replace("__REVERSE__", " showcase-row--reverse" if index % 2 == 1 else "")
        .replace("__BLURB__", REMINDER_SHOWCASE_BLURB)
        .replace("__REMINDER_MESSAGE__", _REMINDER_MESSAGE)
    )


_HOME_BODY = """  <div class="hero">
    <div>
      <span class="hero-pill">ARC COMPANION FOR ALLIANCE MANAGEMENT</span>
      <h1>Track your alliance.<br><span class="shimmer">Never miss an event.</span></h1>
      <p class="lede">
        Order of Wan Shi Tong is a fan-made desktop tool and Discord bot built for <em>Avatar: Realms
        Collide</em> alliances. The desktop tool tracks and graphs your alliance's stats, handles MGM
        planning, and logs invasions and member management. The Discord bot brings
        leaderboards, player profiles, and event reminders straight into your server.
      </p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="__INVITE_URL__">Add Bot to Discord</a>
        __DOWNLOAD_BUTTON__
      </div>
    </div>
    <div class="hero-art">
      <div class="hero-collage">
        <img class="hc-mark" src="/static/img/emblem.webp" alt="" aria-hidden="true" width="512" height="512" decoding="async">
        <div class="hc-item hc-item--mgm" style="--d:0.25s;--fd:7s">
          <div class="hc-tilt showcase-image" style="--rx:4deg;--ry:12deg;--rz:-5deg;--depth:6">
            <img src="/static/img/desktop_mgm.webp" width="1000" height="610" decoding="async" alt="MGM Planner map board in the desktop app">
          </div>
        </div>
        <div class="hc-item hc-item--player" style="--d:0.4s;--fd:8s">
          <div class="hc-tilt showcase-image" style="--rx:3deg;--ry:-14deg;--rz:4deg;--depth:10">
            <img src="/static/img/desktop_player.webp" width="1000" height="522" decoding="async" alt="Player Chronicle profile in the desktop app">
          </div>
        </div>
        <div class="hc-item hc-item--growth" style="--d:0.55s;--fd:6.5s">
          <div class="hc-tilt showcase-image" style="--rx:-2deg;--ry:-10deg;--rz:-2deg;--depth:14">
            <img src="/static/img/desktop_growth.webp" width="1000" height="613" decoding="async" alt="Growth Chronicle charts in the desktop app">
          </div>
        </div>
        <div class="hc-item hc-item--discord" style="--d:0.7s;--fd:7.5s">
          <div class="hc-tilt discord-mock" style="--rx:2deg;--ry:6deg;--rz:-3deg;--depth:20">
__REMINDER_MESSAGE__
          </div>
        </div>
      </div>
    </div>
  </div>

  <section id="features">
    <div class="section-eyebrow reveal">FEATURES</div>
    <div class="section-title reveal">Everything your alliance needs</div>

    <div class="subsection">
      <div class="subsection-title reveal">DESKTOP TOOL</div>
__DESKTOP_ROWS__
    </div>

    <div class="subsection">
      <div class="subsection-title reveal">DISCORD BOT</div>
__BOT_ROWS__
    </div>

    <div class="subsection" id="fun">
      <div class="showcase-text fun-text reveal">
        <div class="showcase-command">Fun Stuffs</div>
        <p class="showcase-blurb">
          Between invasions, ask Uncle Iroh for guidance or find out which kind of bender you are.
          Both come with some random avatar GIFs!
        </p>
      </div>
      <div class="fun-collage">
        <div class="fun-item fun-item--iroh reveal" style="--i:0">
          <div class="discord-mock">
            <div class="discord-mock__message">
              <div class="discord-mock__avatar"></div>
              <div class="discord-mock__message-body">
                <span class="discord-mock__username">Zuko</span>
                <span class="discord-mock__command-chip">/iroh <span class="cmd-arg">question: Should I drink more tea?</span></span>
              </div>
            </div>
            <div class="discord-mock__message discord-mock__reply">
              <div class="discord-mock__avatar discord-mock__avatar--bot"></div>
              <div class="discord-mock__message-body">
                <span class="discord-mock__username discord-mock__username--bot">Wan Shi Tong</span>
                <span class="discord-mock__bot-tag">APP</span>
                <div class="discord-mock__embed" style="border-left-color: #2ecc71;">
                  <div class="discord-mock__embed-title">🍵 Uncle Iroh says...</div>
                  <div class="discord-mock__field-name">You asked</div>
                  <div class="discord-mock__field-value">Should I drink more tea?</div>
                  <div class="discord-mock__field-name fun-gap">Iroh's answer</div>
                  <div class="discord-mock__field-value">Yes. Sometimes life needs fewer questions and more tea.</div>
                  <div class="discord-mock__gif discord-mock__gif--tea" role="img" aria-label="An Uncle Iroh GIF appears here"><span>🍵</span></div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="fun-item fun-item--bender reveal" style="--i:1">
          <div class="discord-mock">
            <div class="discord-mock__message">
              <div class="discord-mock__avatar"></div>
              <div class="discord-mock__message-body">
                <span class="discord-mock__username">Sokka</span>
                <span class="discord-mock__command-chip">/benderquiz</span>
              </div>
            </div>
            <div class="discord-mock__message discord-mock__reply">
              <div class="discord-mock__avatar discord-mock__avatar--bot"></div>
              <div class="discord-mock__message-body">
                <span class="discord-mock__username discord-mock__username--bot">Wan Shi Tong</span>
                <span class="discord-mock__bot-tag">APP</span>
                <div class="discord-mock__embed" style="border-left-color: #e74c3c;">
                  <div class="discord-mock__embed-title">🔥 Sokka, you are a Firebender!</div>
                  <div class="discord-mock__field-value">Driven and bold. You bring the energy, the ambition and the first charge into every invasion.</div>
                  <div class="discord-mock__field-name fun-gap">Your answers</div>
                  <div class="discord-mock__field-value fun-bars">
                    💧 Waterbender: ▰▰▱▱▱▱▱▱<br>
                    🪨 Earthbender: ▰▱▱▱▱▱▱▱<br>
                    🔥 Firebender: ▰▰▰▰▱▱▱▱<br>
                    💨 Airbender: ▰▱▱▱▱▱▱▱
                  </div>
                  <div class="discord-mock__gif discord-mock__gif--fire" role="img" aria-label="A bending GIF appears here"><span>🔥</span></div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <p class="showcase-more reveal">...and many more!</p>
  </section>

  <section id="support">
    <div class="section-eyebrow reveal">SUPPORT</div>
    <div class="section-title reveal">Getting set up</div>
    <div class="cta reveal">
      <div class="name">Ready to set up your alliance?</div>
      <div class="desc">
        Add the bot to your server and run <code>/setup</code> to pick your server and alliances. Sync files from
        the desktop app are optional extras. The guide covers every step.
      </div>
      <div class="cta-actions">
        __CTA_DOWNLOAD_BUTTON__
        <a class="btn btn-primary" href="__INVITE_URL__">Add to Discord</a>
        <a class="btn btn-secondary" href="/guide">Read the guide</a>
      </div>
    </div>
  </section>
"""


def render_home() -> str:
    body = (
        _HOME_BODY
        .replace("__DESKTOP_ROWS__", _showcase_image_rows(DESKTOP_SHOWCASE_ROWS))
        .replace(
            "__BOT_ROWS__",
            _showcase_rows(SHOWCASE_ROWS, offset=len(DESKTOP_SHOWCASE_ROWS))
            + _showcase_reminder_row(index=len(DESKTOP_SHOWCASE_ROWS) + len(SHOWCASE_ROWS))
            + _showcase_guide_row(index=len(DESKTOP_SHOWCASE_ROWS) + len(SHOWCASE_ROWS) + 1),
        )
        .replace("__INVITE_URL__", DISCORD_INVITE_URL)
        .replace("__DOWNLOAD_BUTTON__", download_button("btn-secondary", "Download Desktop App"))
        .replace("__CTA_DOWNLOAD_BUTTON__", download_button("btn-secondary", "Download Desktop App"))
        .replace("__REMINDER_MESSAGE__", _REMINDER_MESSAGE)
    )
    return _shell(
        title="Order of Wan Shi Tong",
        description="Desktop tool and Discord companion bot for Avatar: Realms Collide alliance management.",
        body=body,
    )


_PRIVACY_BODY = """  <section class="legal">
    <div class="section-eyebrow">LEGAL</div>
    <div class="section-title">Privacy Policy</div>
    <div class="updated">Last updated __LAST_UPDATED__</div>

    <p>
      Order of Wan Shi Tong is an unofficial, fan-made desktop tool and Discord bot for <em>Avatar: Realms Collide</em>
      alliance management. This page explains what data it handles when a server adds it, in plain terms.
    </p>

    <h2>Data Controller</h2>
    <p>
      Order of Wan Shi Tong is operated by members of the [CDXX] Smoking Cabbages alliance on server 1081.
      They are the data controller responsible for the data described in this policy.
    </p>

    <h2>What We Collect</h2>
    <ul>
      <li><strong>Server and Discord IDs.</strong> The Discord server (guild) ID the bot is added to, so
        every command and every stored record stays scoped to that one server.</li>
      <li><strong>Linked members.</strong> If an admin runs <code>/linkplayer</code>, we store the Discord
        user ID of whoever they linked, a snapshot of their Discord username and server nickname at that
        moment, which player it's linked to, who linked them, and when.</li>
      <li><strong>Alliance export data.</strong> When an admin uploads a <code>.owstcanonical</code> export via
        <code>/sync</code> (or the auto-sync channel), we store what's in it: in-game player names and IDs,
        alliance role, activity status, power/resource/invasion history, and (if the export includes it)
        the Discord display name the alliance's own tracking recorded for that player.</li>
      <li><strong>Gatherer and airship timers.</strong> If you use <code>/gathertimer</code>, we store your
        Discord user ID, the server, the timers you set (which resource or airship slot, how long, and when
        it ends), the ID of the channel you set it in, and whether you want to be notified by DM or in the
        channel.</li>
    </ul>
    <p>
      We don't read or store the text of your messages beyond checking whether one has a
      <code>.owstcanonical</code> file attached in a designated sync channel. We don't collect email
      addresses, real names, IP addresses, or payment information, since the bot has no use for any of them.
    </p>

    <h2>How It's Used</h2>
    <p>
      Stored data powers the bot's own slash commands (<code>/stats</code>, <code>/playerstats</code>,
      <code>/events</code>, and similar) inside the server that uploaded it. It is not sold or used to train
      anything.
    </p>

    <h2>Communications</h2>
    <p>
      If you set a timer with <code>/gathertimer</code>, the bot sends you a message when it finishes: by
      Discord direct message (DM) by default, or as a ping in the channel where you set it if you switch the
      panel to channel mode or your DMs are closed. It only messages you about timers you set yourself. You
      can control DMs through your Discord privacy settings or by switching the panel to channel mode.
    </p>

    <h2>Data Sharing</h2>
    <p>
      We don't sell your data or share it with advertisers. Data is only shared in these ways:
    </p>
    <ul>
      <li>Within your own Discord server, through the bot's own commands, visible to members of that server
        under that server's normal Discord permissions.</li>
      <li>Through the optional read-only api endpoint, used only by the Order of Wan
        Shi Tong desktop app to read your alliance's data. It never lists every server the bot is
        in.</li>
    </ul>

    <h2>Third-Party Services</h2>
    <p>The bot and this website rely on a few outside services to operate:</p>
    <ul>
      <li><strong>Discord.</strong> The platform the bot runs on and communicates through.</li>
      <li><strong>Google Fonts.</strong> Loads the typefaces used on this website; your browser's IP address
        is shared with Google when a page loads them.</li>
      <li><strong>Wispbyte.</strong> The hosting provider whose infrastructure runs the bot and stores its
        database.</li>
    </ul>
    <p>Each of these has its own privacy policy governing how it handles data.</p>

    <h2>Data Storage &amp; Security</h2>
    <p>
      Data lives in a local database on whatever server hosts the bot, scoped per Discord server. It's kept
      until a new <code>/sync</code> replaces it, an admin removes a link with <code>/unlinkplayer</code>, or
      the bot's operator deletes it directly. Finished or cancelled gatherer and airship timers are deleted
      automatically about 30 days after they end. Removing the bot from your server does not, by itself, delete
      data already stored for it; contact whoever operates the bot to request that.
    </p>
    <p>
      This website itself is static: it doesn't use cookies, run analytics, or store anything about visitors
      in their browser. We take reasonable measures to restrict access to the bot's stored data, but no
      storage method is completely secure.
    </p>

    <h2>Your Rights</h2>
    <ul>
      <li>Ask an admin to run <code>/unlinkplayer</code> to remove your Discord link from a player.</li>
      <li>Cancel any running timer from the <code>/gathertimer</code> panel, or ask whoever operates the bot to
        delete your timer data.</li>
      <li>Ask whoever operates the bot to delete your server's data entirely.</li>
      <li>Adjust your Discord privacy settings to control what DMs you receive from the bot.</li>
      <li>Stop using the bot at any time by having an admin remove it from your server.</li>
    </ul>

    <h2>Changes</h2>
    <p>
      If this policy changes, we'll update the date above. Continuing to use the bot after a change means
      you're okay with the update.
    </p>

    <h2>Contact</h2>
    <p>
      If you have questions about these Terms of Service, please reach out to us on our Discord server.
    </p>
  </section>
"""


def render_privacy() -> str:
    body = _PRIVACY_BODY.replace("__LAST_UPDATED__", LAST_UPDATED)
    return _shell(
        title="Privacy Policy · Order of Wan Shi Tong",
        description="What Order of Wan Shi Tong collects, why, and how long it's kept.",
        body=body,
    )


_TERMS_BODY = """  <section class="legal">
    <div class="section-eyebrow">LEGAL</div>
    <div class="section-title">Terms of Service</div>
    <div class="updated">Last updated __LAST_UPDATED__</div>

    <p>
      Order of Wan Shi Tong is an unofficial, fan-made desktop tool and Discord bot for <em>Avatar: Realms
      Collide</em> alliance management. It is not affiliated with, endorsed by, or connected to Nickelodeon,
      Avatar Studios, or the developers of <em>Avatar: Realms Collide</em>.
    </p>

    <h2>Acceptance of Terms</h2>
    <p>
      By adding this bot to a Discord server, using its commands, or visiting this website, you agree to
      these Terms of Service and the <a href="/privacy">Privacy Policy</a>. If you don't agree, don't use
      the bot or this site.
    </p>

    <h2>Eligibility</h2>
    <p>
      You must meet Discord's own minimum age and eligibility requirements to use Discord, and therefore to
      use this bot. Server admins who upload alliance data or link members with <code>/linkplayer</code> are
      responsible for confirming they have the authority to do so for their alliance.
    </p>

    <h2>Description of Service</h2>
    <p>
      The bot reads alliance export files uploaded by admins and exposes power/resource/invasion statistics,
      event schedules, and player profiles through Discord slash commands, optional personal gatherer and airship
      timers with notifications, plus (for the desktop app only,
      see the <a href="/privacy">Privacy Policy</a>) a private read-only API. It's provided free, "as is,"
      with no guarantee of uptime, accuracy, or that it will always be available. Features may change or be
      removed as it's developed further.
    </p>

    <h2>Acceptable Use</h2>
    <ul>
      <li>Server admins are responsible for what they upload with <code>/sync</code> and who they link with
        <code>/linkplayer</code>. Only upload alliance data you have the right to share with your own
        officers.</li>
      <li>Don't use the bot to abuse Discord, harass members, or violate Discord's own Terms of Service or
        Community Guidelines.</li>
      <li>Don't attempt to overload, scrape, or reverse-engineer the bot or its API beyond normal use.</li>
    </ul>

    <h2>Data</h2>
    <p>
      See the <a href="/privacy">Privacy Policy</a> for what's collected and how long it's kept. In short:
      alliance and player data you sync stays scoped to your server and is kept until replaced or deleted.
    </p>

    <h2>No warranty</h2>
    <p>
      This is an independent, unofficial fan project maintained on a best-effort basis. It comes with no
      warranty of any kind, and the operator isn't liable for lost data, missed reminders, or any other
      damages arising from using it.
    </p>

    <h2>Termination</h2>
    <p>
      The bot's operator may remove the bot from a server, disable features, or discontinue the service
      entirely at any time, for any reason.
    </p>

    <h2>Changes</h2>
    <p>
      These terms may be updated as the bot changes; the date above reflects the latest revision. Continuing
      to use the bot after a change means you accept the update.
    </p>

    <h2>Contact</h2>
    <p>
      If you have questions about these Terms of Service, please reach out to us on our Discord server.
    </p>
  </section>
"""


def render_terms() -> str:
    body = _TERMS_BODY.replace("__LAST_UPDATED__", LAST_UPDATED)
    return _shell(
        title="Terms of Service · Order of Wan Shi Tong",
        description="Terms for using the Order of Wan Shi Tong Discord tool and website.",
        body=body,
    )
