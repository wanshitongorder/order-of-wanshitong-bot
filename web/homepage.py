"""
Public pages for the web API's subdomain (web/webapi.py handles `/api/*`; this handles
`/`, `/privacy`, and `/terms`).
"""
from __future__ import annotations

import os

# Falls back to "#" if unset, so a missing env var doesn't crash rendering
DISCORD_INVITE_URL = os.getenv("DISCORD_INVITE_URL", "#")

BOT_FEATURES = [
    ("📊", "Alliance Stats", "Interactive leaderboards for power, resources, and invasion damage (all-time, weekly, or by date)."),
    ("🔔", "Event Reminders", "One combined, role-pinged post whenever new in-game events start, for only the events your alliance cares about."),
    ("🧭", "Event Guide", "Look up any event by name for its full tasks, rewards, and timing."),
    ("🪪", "Player Profiles", "Search any member by name to see their power, resource, and invasion history over time."),
]

TOOL_FEATURES = [
    ("📈", "Stat Graphs", "Visualize alliance and player power/resource trends over time."),
    ("⚔️", "MGM Tools", "Planning for Murong's Grand Melee."),
    ("🗡️", "Invasion Entries", "Log invasion results directly, then sync them to the bot."),
    ("👥", "Member Management", "Manage your roster: activity, ranks, and Discord status."),
]

LAST_UPDATED = "September 28, 2026"

_NAV = """  <header class="nav">
    <a class="nav-brand" href="/">
      <img src="/static/img/icon.png" alt="">
      <span>ORDER OF WAN SHI TONG</span>
    </a>
    <nav class="nav-links">
      <a href="/#features" class="nav-link">FEATURES</a>
      <a href="/#showcase" class="nav-link">SHOWCASE</a>
      <span class="nav-link disabled">GUIDE <span class="nav-tag">SOON</span></span>
      <a href="/#support" class="nav-link">SUPPORT</a>
    </nav>
  </header>
"""

_FOOTER = """  <footer>
    <div class="legal-links">
      <a href="/privacy">Privacy Policy</a><span class="sep">·</span><a href="/terms">Terms of Service</a>
    </div>
    Made by CDXX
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
</head>
<body>
__NAV__
__BODY__
__FOOTER__
</body>
</html>
"""


def _shell(title: str, description: str, body: str) -> str:
    return (
        _SHELL
        .replace("__TITLE__", title)
        .replace("__DESCRIPTION__", description)
        .replace("__NAV__", _NAV)
        .replace("__BODY__", body)
        .replace("__FOOTER__", _FOOTER)
    )


_FEATURE_TILE = """      <div class="tile">
        <div class="icon">__ICON__</div>
        <div class="name">__NAME__</div>
        <div class="desc">__DESC__</div>
      </div>
"""


def _feature_tiles(features: list[tuple[str, str, str]]) -> str:
    return "".join(
        _FEATURE_TILE.replace("__ICON__", icon).replace("__NAME__", name).replace("__DESC__", desc)
        for icon, name, desc in features
    )


# The following are used to render the "See it in action" section of the homepage.
# Each row is a command, its blurb, the color of the embed, the title of the embed,
# a list of fields (name, value, inline), and a footer.
SHOWCASE_ROWS: list[tuple[str, str, str, str, list[tuple[str, str, bool]], str]] = [
    (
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
        "/playerstats player:[Player Name]",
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
        "Week 37 · 2026 &middot; Week 36 of 37 tracked &middot; vs. previous recorded week",
    ),
    (
        "/events",
        "See what's live right now and what's coming in the next 7 days, "
        "more time window than what the game allows.",
        "#5865F2",
        "📅 SmokingCabbages &mdash; Events &mdash; Server 1081",
        [
            ("🟢 Active Now", "Murong's Grand Melee &mdash; ends in 23 hours", False),
            ("🔜 Upcoming (next 7 days)", "Temple War (TW) &mdash; starts in 3 days", False),
        ],
        "Schedule data is community-sourced and may not be 100% accurate.",
    ),
]

_SHOWCASE_FIELD = """                <div class="discord-mock__field discord-mock__field--__STYLE__">
                  <div class="discord-mock__field-name">__NAME__</div>
                  <div class="discord-mock__field-value">__VALUE__</div>
                </div>
"""

_SHOWCASE_ROW = """    <div class="showcase-row__REVERSE__">
      <div class="showcase-text">
        <div class="showcase-command">__COMMAND__</div>
        <p class="showcase-blurb">__BLURB__</p>
      </div>
      <div class="showcase-mock">
        <div class="discord-mock">
          <div class="discord-mock__message">
            <div class="discord-mock__avatar"></div>
            <div class="discord-mock__message-body">
              <span class="discord-mock__username">You</span>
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


def _showcase_rows(rows: list[tuple[str, str, str, str, list[tuple[str, str, bool]], str]]) -> str:
    return "".join(
        _SHOWCASE_ROW
        .replace("__REVERSE__", " showcase-row--reverse" if i % 2 == 1 else "")
        .replace("__COMMAND__", command)
        .replace("__BLURB__", blurb)
        .replace("__COLOR__", color)
        .replace("__TITLE__", title)
        .replace("__FIELDS__", _showcase_fields(fields))
        .replace("__FOOTER__", footer)
        for i, (command, blurb, color, title, fields, footer) in enumerate(rows)
    )


# The event reminders row is a special case, since it has 
# a more complex mockup than the other rows.
REMINDER_SHOWCASE_BLURB = (
    "When new events start or current ones are about to end, everyone with the reminder role gets one "
    "combined ping, with buttons to pull up full event info or a guide, so your alliance never misses "
    "an event again."
)

_SHOWCASE_REMINDER_ROW = """    <div class="showcase-row showcase-row--reverse">
      <div class="showcase-text">
        <div class="showcase-command">Event Reminders</div>
        <p class="showcase-blurb">__BLURB__</p>
      </div>
      <div class="showcase-mock">
        <div class="discord-mock">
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
                      <div class="discord-mock__field-value">Temple War / TW &mdash; ends in 21 hours</div>
                    </div>
                    <div class="discord-mock__card-section">
                      <div class="discord-mock__field-name">⏳ Ending Soon</div>
                      <div class="discord-mock__field-value">Furious UnaVaatu &mdash; ends in 21 hours<br>Journey of Us &mdash; ends in 21 hours<br>Supply Quest &mdash; ends in 21 hours</div>
                    </div>
                  </div>
                  <div class="discord-mock__card-thumb"><img src="/static/img/events.png" alt="" width="44" height="44"></div>
                </div>
                <div class="discord-mock__separator"></div>
                <div class="discord-mock__buttons">
                  <span class="discord-mock__button discord-mock__button--primary">📖 Event Info</span>
                  <span class="discord-mock__button discord-mock__button--secondary">🧭 Event Guide</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
"""


def _showcase_reminder_row() -> str:
    return _SHOWCASE_REMINDER_ROW.replace("__BLURB__", REMINDER_SHOWCASE_BLURB)


_HOME_BODY = """  <div class="hero">
    <div>
      <span class="hero-pill">ARC COMPANION BOT FOR DISCORD</span>
      <h1>Track your alliance.<br>Never miss an event.</h1>
      <p class="lede">
        Order of Wan Shi Tong is a fan-made desktop tool and Discord bot built for <em>Avatar: Realms
        Collide</em> alliances. The desktop tool tracks and graphs your alliance's stats, handles MGM
        registration and planning, and logs invasions and member management. The Discord bot brings
        leaderboards, player profiles, and event reminders straight into your server.
      </p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="__INVITE_URL__">Add to Discord</a>
        <a class="btn btn-secondary" href="#features">See features</a>
      </div>
    </div>
    <div class="hero-art">
      <div class="hero-art-panel">
        <img src="/static/img/emblem.png" alt="Order of Wan Shi Tong emblem">
      </div>
    </div>
  </div>

  <section id="features">
    <div class="section-eyebrow">FEATURES</div>
    <div class="section-title">Everything your alliance needs</div>

    <div class="subsection">
      <div class="subsection-title">DESKTOP TOOL</div>
      <div class="grid">
__TOOL_FEATURE_TILES__
      </div>
    </div>

    <div class="subsection">
      <div class="subsection-title">DISCORD BOT</div>
      <div class="grid">
__BOT_FEATURE_TILES__
      </div>
    </div>
  </section>

  <section id="showcase">
    <div class="section-eyebrow">SEE IT IN ACTION</div>
    <div class="section-title">Commands to manage your alliance</div>
__SHOWCASE_ROWS__
    <p class="showcase-more">...and many more!</p>
  </section>

  <section id="support">
    <div class="section-eyebrow">SUPPORT</div>
    <div class="section-title">Getting set up</div>
    <div class="cta">
      <div class="name">Want it in your alliance?</div>
      <div class="desc">
        Click <strong>Add to Discord</strong> above to invite the bot to your server, then run <code>/sync</code>
        with an alliance export to get started.
      </div>
    </div>
  </section>
"""


def render_home() -> str:
    body = (
        _HOME_BODY
        .replace("__BOT_FEATURE_TILES__", _feature_tiles(BOT_FEATURES))
        .replace("__TOOL_FEATURE_TILES__", _feature_tiles(TOOL_FEATURES))
        .replace("__SHOWCASE_ROWS__", _showcase_rows(SHOWCASE_ROWS) + _showcase_reminder_row())
        .replace("__INVITE_URL__", DISCORD_INVITE_URL)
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
      We may send you messages via Discord direct messages (DMs) for reminder timers for gatherers. You can
      control DM notifications by adjusting your Discord privacy settings. This feature is planned and not
      yet available.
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
      the bot's operator deletes it directly. Removing the bot from your server does not, by itself, delete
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
      event schedules, and player profiles through Discord slash commands, plus (for the desktop app only,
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
