"""
The `/guide` page: a tabbed guide with a Discord Bot panel (Getting Started, Add Your Own Data,
Commands, plus a sticky Contents menu) and a Desktop App panel that is a coming-soon
placeholder for now.
"""
from __future__ import annotations

import os
from html import escape

from web.homepage import DISCORD_INVITE_URL, SUPPORT_EMAIL, _shell, download_button


# Hand-written, grouped like `/help` (onboarding.PUBLIC_GROUPS / ADMIN_GROUPS). Keep in sync
# when commands are added or changed. Each command is (usage, description, admin_only).
COMMAND_GROUPS: list[tuple[str, str, list[tuple[str, str, bool]]]] = [
    (
        "stats", "Stats",
        [
            ("/stats", "Interactive leaderboards and alliance metrics: power, resources, growth, and invasion damage.", False),
            ("/alliancestats <alliance>", "The /stats leaderboards for one of the alliances your server tracks with /setup.", False),
            ("/invasions [alliance]", "The stored invasions, newest first, with times and damage rankings. Pick one to see its ranking.", False),
            ("/playerstats [player]", "One player's power, resource, and invasion history. Leave player empty to use the player linked to you.", False),
            ("/invasionattendance [alliance] [count]", "Who joined each of the last invasions (up to 10) and who missed them. By default it lists the players who missed every one, with a switch to show everyone. Pick an alliance on servers that track several.", False),
            ("/inactives [alliance]", "Players who haven't moved for 2+ weeks (power, resources and PVP points unchanged) and players recovering from a power drop. Pick an alliance on servers that track several.", False),
        ],
    ),
    (
        "mgm", "MGM Teams",
        [
            ("/mgmteams <alliance>", "Build an alliance's MGM teams (Alpha, Beta, Omega, Anklebiters...) with a purpose, colour, leader and members picked from its roster, then export them as a JSON file that the MGM planner on the website opens (Share & Export, Open teams file), or import a teams or plan file saved by the planner. For administrators, or the roles chosen in /rolesettings.", True),
        ],
    ),
    (
        "events", "Events",
        [
            ("/events", "What's running now and what starts in the next 7 days on your alliance's server. Needs /setup first.", False),
            ("/eventinfo <event>", "Full details for one event: tasks, rewards, and tips.", False),
        ],
    ),
    (
        "timers", "Timers",
        [
            ("/gathertimer [resource] [hours] [minutes] [seconds] [rarity]", "Set manual gatherer timers (food, wood, stone, gold) and airship slot timers (set by slot rarity) and get a DM or channel ping when each is done. It opens a panel without arguments. It starts that timer directly if a resource argument is provided. The panel's Upload screenshots button sets the gatherer timers from Troop Management screenshots (open the troop list on the right edge of the game screen, screenshot, scroll and screenshot again with at least one troop overlapping, then upload them in order).", False),
        ],
    ),
    (
        "general", "General",
        [
            ("/ping", "Check that the bot is online and see its latency.", False),
            ("/help [command]", "Show the command menu, or detailed help for one command.", False),
        ],
    ),
    (
        "fun", "Fun",
        [
            ("/iroh <question>", "Ask Uncle Iroh a question, 8-ball style, and get his wisdom with an Iroh GIF.", False),
            ("/benderquiz", "A short quiz that reveals whether you're a Waterbender, Earthbender, Firebender or Airbender.", False),
        ],
    ),
    (
        "setup", "Setup",
        [
            ("/setup", "Pick your in-game server and the alliances the bot tracks every day, then optionally the event reminder channel and role.", True),
            ("/inputinvasion", "Enter an invasion by typing each player's damage, then pick the boss, difficulty, level and date. Undo button included.", True),
            ("/setupsyncpanel [channel]", "Pick the private channel where the bot imports sync files automatically.", True),
            ("/sync [file]", "Upload a .owstcanonical export manually to store a new snapshot.", True),
            ("/setupeventpanel <role> [channel]", "Choose the channel and role for automatic event reminders.", True),
            ("/eventreminders", "Choose which events are included in start reminders.", True),
            ("/rolesettings", "Restrict /stats and /playerstats to chosen roles, choose who may use /mgmteams, and change the role reminders ping.", True),
            ("/reportpanel", "Choose the channel for the weekly report of inactive and recovering players, which on servers that track several alliances also lists who joined or left, with buttons to copy the names. Reports are posted once a week, and only when there is something to list.", True),
        ],
    ),
    (
        "players", "Player Links",
        [
            ("/linkplayer <player> <member>", "Link an in-game player to a Discord member (a member can have several, e.g. alts).", True),
            ("/unlinkplayer <player>", "Remove a player's Discord link.", True),
            ("/playerlinks [show] [member]", "See who is linked to whom, and who still needs linking.", True),
        ],
    ),
]

_CMD = """            <div class="cmd reveal" data-kind="__KIND__" style="--i:__INDEX__">
              <div class="cmd-top">
                <span class="cmd-usage">__USAGE__</span>
                <span class="badge badge--__KIND__">__BADGE__</span>
              </div>
              <p class="cmd-desc">__DESC__</p>
            </div>
"""

_CMD_GROUP = """        <div class="cmd-group" id="cmd-__KEY__" data-group="__KEY__">
          <h3 class="cmd-group-title reveal">__TITLE__</h3>
          <div class="cmd-grid">
__CMDS__
          </div>
        </div>
"""


def _usage_html(usage: str) -> str:
    name, _, args = usage.partition(" ")
    return escape(name) + (f' <span class="cmd-arg">{escape(args)}</span>' if args else "")


def _command_groups() -> str:
    out = []
    for key, title, commands in COMMAND_GROUPS:
        cmds = "".join(
            _CMD.replace("__KIND__", "admin" if admin else "public")
            .replace("__BADGE__", "ADMIN" if admin else "PUBLIC")
            .replace("__INDEX__", str(i))
            .replace("__USAGE__", _usage_html(usage))
            .replace("__DESC__", escape(desc))
            for i, (usage, desc, admin) in enumerate(commands)
        )
        out.append(_CMD_GROUP.replace("__KEY__", key).replace("__TITLE__", escape(title)).replace("__CMDS__", cmds))
    return "".join(out)


def _toc_sub_links() -> str:
    return "".join(
        f'            <li><a class="toc-link" href="#cmd-{key}" data-group="{key}">{escape(title)}</a></li>\n'
        for key, title, _ in COMMAND_GROUPS
    )


_GUIDE_BODY = """  <section class="guide">
    <div class="section-eyebrow">GUIDE</div>
    <div class="section-title">How to use Order of Wan Shi Tong</div>

    <div class="guide-tabs" role="tablist">
      <a class="guide-tab active" id="tab-bot" role="tab" href="#bot" data-tab="bot" aria-selected="true" aria-controls="panel-bot">Discord Bot</a>
      <a class="guide-tab" id="tab-desktop" role="tab" href="#desktop" data-tab="desktop" aria-selected="false" aria-controls="panel-desktop">Desktop App <span class="nav-tag">SOON</span></a>
      <span class="guide-tab-ink" aria-hidden="true"></span>
    </div>

    <div class="guide-panel" id="panel-bot" role="tabpanel" aria-labelledby="tab-bot">
      <div class="guide-layout">
        <div class="guide-main">

          <div class="guide-section" id="getting-started">
            <h2 class="guide-h reveal"><span class="guide-num">01</span>Getting Started</h2>
            <p class="guide-lede reveal">
              The bot reads your alliance's stats from the game's public rankings every day, so there is nothing to
              install or upload. Follow these three steps in order.
            </p>
            <ol class="steps">
              <li class="step reveal" style="--i:0">
                <div class="step-num">1</div>
                <div class="step-body">
                  <h3>Add the bot to your Discord server</h3>
                  <p>Invite the bot to the server where your alliance talks. You need to be an administrator there.</p>
                  <a class="btn btn-primary" href="__INVITE_URL__">Add to Discord</a>
                </div>
              </li>
              <li class="step reveal" style="--i:1">
                <div class="step-num">2</div>
                <div class="step-body">
                  <h3>Run /setup</h3>
                  <p>
                    Type your in-game server number (for example <code>1081</code>), then pick the alliances of that
                    server the bot should follow. A server can follow several alliances, and you can run
                    <code>/setup</code> again at any time to change them.
                  </p>
                </div>
              </li>
              <li class="step reveal" style="--i:2">
                <div class="step-num">3</div>
                <div class="step-body">
                  <h3>Use the stats</h3>
                  <p>
                    The first roster arrives with the next daily update (the bot checks every hour). After that, commands like
                    <code>/stats</code>, <code>/playerstats</code> and <code>/inactives</code> fill in on their own.
                  </p>
                </div>
              </li>
            </ol>
            <div class="callout reveal">
              <strong>NOTE:</strong> your server number is also what event schedules and reminders use, so
              <code>/setup</code> sets up <code>/events</code> too.
            </div>
          </div>

          <div class="guide-section" id="upload-sync">
            <h2 class="guide-h reveal"><span class="guide-num">02</span>Add Your Own Data <span class="nav-tag">OPTIONAL</span></h2>
            <p class="guide-lede reveal">
              The daily update covers power, resources and PVP points. For more, such as the history your alliance
              already keeps, create a sync file in the desktop app: a single
              <code>.owstcanonical</code> file holding your members, weekly power and resources, and invasion history.
              Both ways of getting it into the bot need a server administrator.
            </p>
            <div class="option-grid">
              <div class="option reveal" style="--i:0">
                <span class="badge badge--admin">RECOMMENDED</span>
                <h3>Automatic: a sync channel</h3>
                <ol>
                  <li>In a private officer channel, run <code>/setupsyncpanel</code>. Pick a channel, or leave it empty to use the current one.</li>
                  <li>Drop your <code>.owstcanonical</code> file into that channel.</li>
                  <li>The bot replies and imports it automatically.</li>
                </ol>
                <p class="option-why">
                  <strong>Why we recommend it:</strong> after the one-time setup, syncing is just dropping a
                  file in the channel, with no command to run. The bot's reply is visible to everyone in the
                  channel, so officers can see when the data was last updated, and every export stays in one place.
                </p>
              </div>
              <div class="option reveal" style="--i:1">
                <span class="badge badge--public">ANY CHANNEL</span>
                <h3>Manual: /sync</h3>
                <ol>
                  <li>Run <code>/sync</code>.</li>
                  <li>Attach your <code>.owstcanonical</code> file in the <code>file</code> option.</li>
                  <li>The result is shown only to you.</li>
                </ol>
                <p class="option-why">
                  <strong>Best for:</strong> a one-off upload when you don't want to set up a channel.
                </p>
              </div>
            </div>

            <div class="discord-mock guide-mock reveal">
              <div class="discord-mock__message">
                <div class="discord-mock__avatar"></div>
                <div class="discord-mock__message-body">
                  <span class="discord-mock__username">Officer</span>
                  <div class="discord-mock__file">
                    <span class="discord-mock__file-icon">📎</span>
                    <div>
                      <div class="discord-mock__file-name">alliance_master.owstcanonical</div>
                      <div class="discord-mock__file-size">184 KB</div>
                    </div>
                  </div>
                </div>
              </div>
              <div class="discord-mock__message discord-mock__reply">
                <div class="discord-mock__avatar discord-mock__avatar--bot"></div>
                <div class="discord-mock__message-body">
                  <span class="discord-mock__username discord-mock__username--bot">Wan Shi Tong</span>
                  <span class="discord-mock__bot-tag">APP</span>
                  <div class="gm-status">
                    <div class="gm-processing discord-mock__field-value">⏳ Processing alliance export...</div>
                    <div class="gm-done discord-mock__field-value">
                      ✅ <strong>Auto-Sync Complete:</strong> SmokingCabbages [CDXX]<br>
                      • 72 players | 37 weeks | 9 invasions
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <ul class="notes reveal">
              <li>Only <code>.owstcanonical</code> files are read. Other files posted in the sync channel are ignored.</li>
              <li>Re-uploading an identical export does nothing. The bot will notify you if it was already synced.</li>
              <li>No sync file for an invasion? <code>/inputinvasion</code> lets you type its damage in by hand.</li>
              <li>Then try <code>/stats</code> to see your alliance.</li>
            </ul>
          </div>

          <div class="guide-section" id="commands">
            <h2 class="guide-h reveal"><span class="guide-num">03</span>Commands</h2>
            <p class="guide-lede reveal">
              Everything the bot can do. <code>&lt;angle&gt;</code> options are required and
              <code>[square]</code> options are optional. Admin commands only appear for administrators.
            </p>
            <div class="guide-filter reveal" role="group" aria-label="Filter commands">
              <button class="chip-btn active" type="button" data-filter="all">All</button>
              <button class="chip-btn" type="button" data-filter="public">Public</button>
              <button class="chip-btn" type="button" data-filter="admin">Admin</button>
            </div>
__COMMAND_GROUPS__
          </div>

        </div>

        <aside class="guide-toc" aria-label="Contents">
          <div class="toc-title">CONTENTS</div>
          <div class="toc-progress" aria-hidden="true"><span></span></div>
          <ul class="toc-list">
            <li><a class="toc-link" href="#getting-started">Getting Started</a></li>
            <li><a class="toc-link" href="#upload-sync">Add Your Own Data</a></li>
            <li>
              <a class="toc-link" href="#commands">Commands</a>
              <ul class="toc-sub">
__TOC_SUB_LINKS__
              </ul>
            </li>
          </ul>
        </aside>
      </div>
    </div>

    <div class="guide-panel" id="panel-desktop" role="tabpanel" aria-labelledby="tab-desktop" hidden>
      <div class="soon-card">
        <div class="soon-orb"><img src="/static/img/icon.png" alt="" width="48" height="48"></div>
        <div class="section-eyebrow">COMING SOON</div>
        <h2 class="guide-h guide-h--center">The Desktop App guide is on its way</h2>
        <p class="guide-lede">
          The desktop app is still being finished. Once it's ready, its guide will live here. In the
          meantime the Discord Bot guide shows how everything connects.
        </p>
        <a class="btn btn-secondary" href="#bot" data-tab="bot">Read the Discord Bot guide</a>
      </div>
    </div>
  </section>

  <section id="help">
    <div class="section-eyebrow reveal">SUPPORT</div>
    <div class="section-title reveal">Need more help?</div>
    <div class="cta reveal">
      <div class="name">Stuck on a step?</div>
      <div class="desc">
__SUPPORT_TEXT__
      </div>
      <div class="cta-actions">
__SUPPORT_BUTTON__
        <a class="btn btn-secondary" href="/">Back to home</a>
      </div>
    </div>
  </section>
  <script src="/static/guide.js" defer></script>
"""


def _support_button() -> str:
    return f'        <a class="btn btn-primary" href="mailto:{escape(SUPPORT_EMAIL, quote=True)}">Email us</a>'


def _support_text() -> str:
    return (
        "        Whether it's a /setup question, a sync file that won't upload, a command that isn't behaving, or an idea "
        f"for the bot, email us at <a href=\"mailto:{escape(SUPPORT_EMAIL, quote=True)}\">{escape(SUPPORT_EMAIL)}</a> "
        "and we'll get back to you."
    )


def render_guide() -> str:
    body = (
        _GUIDE_BODY
        .replace("__COMMAND_GROUPS__", _command_groups())
        .replace("__TOC_SUB_LINKS__", _toc_sub_links())
        .replace("__INVITE_URL__", DISCORD_INVITE_URL)
        .replace("__SUPPORT_TEXT__", _support_text())
        .replace("__SUPPORT_BUTTON__", _support_button())
        .replace("__DOWNLOAD_BUTTON__", download_button("btn-primary", "Download"))
    )
    return _shell(
        title="Guide · Order of Wan Shi Tong",
        description="How to set up and use the Order of Wan Shi Tong Discord bot: getting started with /setup, adding your own data, and every command.",
        body=body,
    )
