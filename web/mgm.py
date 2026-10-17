"""
Web version of the desktop app's MGM war planner (`/mgm`): the battlefield map with its buildings and a marker
toolkit. Everything runs in the browser (web/static/mgm.js); nothing is sent to or saved on the server.
"""
from __future__ import annotations

from web.homepage import _shell

_MGM_BODY = """  <section class="mgm">
    <div class="mgm-head">
      <div>
        <div class="section-eyebrow">MURONG'S GRAND MELEE &middot; MGM WAR</div>
        <h1 class="section-title">Plan the battle before the Vault opens.</h1>
      </div>
    </div>

    <div class="mgm-layout" id="mgm-layout">
      <div class="mgm-board">
        <div class="mgm-toolbar">
          <div class="mgm-board-title">
            <span class="mgm-eyebrow">MAP BOARD</span><strong>Vault of Murong</strong>
            <div class="mgm-meta">
            <label class="mgm-zone">PLAN TITLE
              <input id="mgm-title" type="text" maxlength="40" value="Vault Campaign" autocomplete="off">
            </label>
            <label class="mgm-zone">WARZONE
              <select id="mgm-zone" aria-label="Warzone">
                <option value="random">Random (re-roll)</option>
                <option value="nw">Top-left</option>
                <option value="ne">Top-right</option>
                <option value="sw">Bottom-left</option>
                <option value="se">Bottom-right</option>
              </select>
            </label>
            </div>
            <div class="mgm-phase-row"><span>PHASE</span>
            <div class="mgm-phases" id="mgm-phases" role="radiogroup" aria-label="Phase shown on the map" title="Show one phase of the plan (markers with no phase always show)"></div>
            </div>
          </div>
          <div class="mgm-actions">
            <button class="mgm-btn mgm-btn-primary" id="mgm-add" type="button" aria-pressed="false">Add marker</button>
            <button class="mgm-btn" id="mgm-sample" type="button">Sample plan</button>
            <button class="mgm-btn" id="mgm-names" type="button" aria-pressed="false" title="Show the names of the Vault, Posts and Towers (on screen only)">Names</button>
            <button class="mgm-btn mgm-btn-icon" id="mgm-help-open" type="button" aria-label="How to use" title="How to use (?)">
              <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm1 17h-2v-2h2zm2.07-7.75-.9.92A3.5 3.5 0 0 0 13 15h-2v-.5c0-1 .4-1.9 1.17-2.58l1.24-1.26A1.95 1.95 0 0 0 12 8a2 2 0 0 0-2 2H8a4 4 0 1 1 7.07 1.25z" fill="currentColor"/></svg>
            </button>
          </div>
        </div>
        <div class="mgm-stage-wrap" id="mgm-stage-wrap">
        <div class="mgm-stage" id="mgm-stage"
             data-map="/static/img/mgm/mgm_map_rebuilt.png"
             data-vault="/static/img/mgm/building_vault.png"
             data-post="/static/img/mgm/building_post.png"
             data-tower="/static/img/mgm/building_tower.png"
             data-regions="/static/mgm/regions.json">
          <div class="mgm-view" id="mgm-view"><p class="mgm-loading">Loading the map&hellip;</p></div>
        </div>
          <div class="mgm-add-tools" id="mgm-add-types" role="radiogroup" aria-label="Marker type" hidden></div>
          <div class="mgm-map-tools" role="group" aria-label="Map view">
            <button class="mgm-btn mgm-btn-icon mgm-fab" id="mgm-zoom-in" type="button" aria-label="Zoom in" title="Zoom in">+</button>
            <button class="mgm-btn mgm-btn-icon mgm-fab" id="mgm-zoom-out" type="button" aria-label="Zoom out" title="Zoom out">&minus;</button>
            <button class="mgm-btn mgm-btn-icon mgm-fab" id="mgm-reset" type="button" aria-label="Reset view" title="Reset view">
              <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M12 5V2L8 6l4 4V7a5 5 0 1 1-5 5H5a7 7 0 1 0 7-7z" fill="currentColor"/></svg>
            </button>
            <button class="mgm-btn mgm-btn-icon mgm-fab" id="mgm-snap" type="button" aria-pressed="true" aria-label="Snap to buildings" title="Snap to buildings: on (hold Alt to place freely)">
              <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M3 11v3a9 9 0 0 0 18 0v-3h-5v3a4 4 0 0 1-8 0v-3zM3 4h5v5H3zm13 0h5v5h-5z" fill="currentColor"/></svg>
            </button>
            <button class="mgm-btn mgm-btn-icon mgm-fab" id="mgm-undo" type="button" aria-label="Undo" title="Undo (Ctrl+Z)">
              <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M12.5 8c-2.65 0-5.05 1-6.9 2.6L2 7v9h9l-3.62-3.62A7.96 7.96 0 0 1 12.5 10c3.04 0 5.7 1.78 6.96 4.37l2.36-.78C20.3 10.2 16.8 8 12.5 8z" fill="currentColor"/></svg>
            </button>
            <button class="mgm-btn mgm-btn-icon mgm-fab" id="mgm-redo" type="button" aria-label="Redo" title="Redo (Ctrl+Y)">
              <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M11.5 8c2.65 0 5.05 1 6.9 2.6L22 7v9h-9l3.62-3.62A7.96 7.96 0 0 0 11.5 10c-3.04 0-5.7 1.78-6.96 4.37l-2.36-.78C3.7 10.2 7.2 8 11.5 8z" fill="currentColor"/></svg>
            </button>
            <button class="mgm-btn mgm-btn-icon mgm-fab" id="mgm-clear" type="button" aria-label="Clear all" title="Clear all">
              <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M6 19a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V8H6zM19 4h-3.5l-1-1h-5l-1 1H5v2h14z" fill="currentColor"/></svg>
            </button>
            <button class="mgm-btn mgm-btn-icon mgm-fab" id="mgm-full" type="button" aria-pressed="false" aria-label="Full screen" title="Full screen">
              <svg class="ic-expand" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M4 4h6v2H6v4H4zM14 4h6v6h-2V6h-4zM4 14h2v4h4v2H4zM18 14h2v6h-6v-2h4z" fill="currentColor"/></svg>
              <svg class="ic-compress" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M8 4h2v6H4V8h4zM14 4h2v4h4v2h-6zM4 14h6v6H8v-4H4zM14 14h6v2h-4v4h-2z" fill="currentColor"/></svg>
            </button>
          </div>
        </div>
        <p class="mgm-hint" id="mgm-hint"></p>
        <div class="mgm-legend" id="mgm-legend" aria-label="Legend">
          <div class="mgm-eyebrow mgm-legend-title">LEGEND</div>
          <span><i class="lg lg-vault">&#9819;</i>Vault</span>
          <span><i class="lg lg-tower">&#9820;</i>Tower</span>
          <span><i class="lg lg-rally">&#9873;</i>Rally</span>
          <span><i class="lg lg-reinforce"><svg viewBox="0 0 24 24" width="17" height="17" aria-hidden="true"><path d="M12 2L20 5V11C20 16 16.5 20 12 22C7.5 20 4 16 4 11V5Z" fill="currentColor"/></svg></i>Reinforce</span>
          <span><i class="lg lg-move">&rarr;</i>Movement</span>
          <span><i class="lg lg-intercept"><svg viewBox="0 0 24 24" width="17" height="17" aria-hidden="true"><path d="M20.13 3.87L19.07 7.76L11.86 14.97L9.03 12.14L16.24 4.93ZM6.2 9.31L14.69 17.8L12.85 19.64L4.36 11.15ZM7.83 14.62L9.38 16.17L6.41 19.14L4.86 17.59ZM4.22 16.95L7.05 19.78L5.28 21.55L2.45 18.72ZM3.87 3.87L7.76 4.93L14.97 12.14L12.14 14.97L4.93 7.76ZM9.31 17.8L17.8 9.31L19.64 11.15L11.15 19.64ZM14.62 16.17L16.17 14.62L19.14 17.59L17.59 19.14ZM16.95 19.78L19.78 16.95L21.55 18.72L18.72 21.55Z" fill="currentColor"/></svg></i>Intercept</span>
        </div>
      </div>

      <aside class="mgm-side" id="mgm-side">
        <div class="mgm-card">
          <div class="mgm-eyebrow">PLANS</div>
          <label class="mgm-field mgm-img-size">OPEN PLAN
            <select id="mgm-plan-select"></select>
          </label>
          <div class="mgm-actions mgm-team-actions">
            <button class="mgm-btn" id="mgm-plan-new" type="button" title="An empty plan with the same teams">New</button>
            <button class="mgm-btn" id="mgm-plan-dup" type="button">Duplicate</button>
            <button class="mgm-btn mgm-btn-danger" id="mgm-plan-del" type="button">Delete</button>
          </div>
          <p class="mgm-muted mgm-share-note">A plan is named by its title above the map. Plans are saved in this browser only; save a plan file to keep a copy.</p>
        </div>
        <div class="mgm-card">
          <div class="mgm-eyebrow">TEAMS</div>
          <div id="mgm-teams"></div>
          <div class="mgm-actions mgm-team-actions">
            <button class="mgm-btn" id="mgm-team-add" type="button">Add team</button>
            <button class="mgm-btn mgm-btn-danger" id="mgm-team-clear" type="button" title="Remove every team and its assignments" hidden>Clear teams</button>
            <button class="mgm-btn" id="mgm-team-seed" type="button" title="Alpha, Beta, Omega and Anklebiters">Add Sample Teams</button>
          </div>
        </div>
        <div class="mgm-card">
          <div class="mgm-eyebrow">PLAN NOTE</div>
          <label class="mgm-field mgm-note-field">
            <textarea id="mgm-note" rows="4" maxlength="500" placeholder="Timings, call signs, who opens and who holds..." spellcheck="false"></textarea>
            <span class="mgm-note-count" id="mgm-note-count">0 / 500</span>
          </label>
          <label class="mgm-field mgm-note-field">
            <span class="mgm-phase-note-title" id="mgm-pnote-title">OPENING NOTE</span>
            <textarea id="mgm-pnote" rows="5" maxlength="350" placeholder="What happens in this phase..." spellcheck="false"></textarea>
            <span class="mgm-note-count" id="mgm-pnote-count">0 / 350</span>
          </label>
          <p class="mgm-muted mgm-share-note">The plan note and the note of the phase on show appear beside the map in the exported image; the Discord text lists every phase note under its phase.</p>
        </div>
        <div class="mgm-card">
          <div class="mgm-eyebrow">SHARE &amp; EXPORT</div>
          <label class="mgm-field mgm-img-size">IMAGE SIZE
            <select id="mgm-img-scale">
              <option value="2">2x (sharper, larger file)</option>
              <option value="1">1x (smaller file)</option>
            </select>
          </label>
          <div class="mgm-share">
            <button class="mgm-btn" id="mgm-img-copy" type="button">Copy image</button>
            <button class="mgm-btn" id="mgm-img-save" type="button">Download PNG</button>
            <button class="mgm-btn" id="mgm-link" type="button">Copy link</button>
            <button class="mgm-btn" id="mgm-text" type="button">Copy as text</button>
            <button class="mgm-btn" id="mgm-plan-save" type="button">Save plan file</button>
            <button class="mgm-btn" id="mgm-plan-open" type="button">Open plan file</button>
            <button class="mgm-btn" id="mgm-teams-save" type="button">Save teams file</button>
            <button class="mgm-btn" id="mgm-teams-open" type="button">Open teams file</button>
          </div>
          <input id="mgm-file" type="file" accept=".json,application/json" hidden>
          <p class="mgm-muted mgm-share-note">The image, link and files hold your plan and names; nothing goes through our server.</p>
        </div>
        <details class="mgm-card mgm-list-card" id="mgm-list-wrap">
          <summary class="mgm-eyebrow">MARKER LIST (TEXT)</summary>
          <p class="mgm-muted mgm-share-note" id="mgm-list-status" role="status" aria-live="polite"></p>
          <ol class="mgm-list" id="mgm-list"></ol>
        </details>
      </aside>

      <dialog class="mgm-dialog" id="mgm-editor" aria-labelledby="mgm-editor-title">
        <form id="mgm-editor-form">
          <div class="mgm-dialog-head">
            <div>
              <div class="mgm-eyebrow">TACTICAL MARKER</div>
              <h2 id="mgm-editor-title">Edit marker</h2>
            </div>
            <button class="mgm-x" id="mgm-editor-x" type="button" aria-label="Close">&times;</button>
          </div>
          <div class="mgm-ed-marker" id="mgm-ed-marker">
            <label class="mgm-field">TAG NAME
              <input id="mgm-ed-label" type="text" maxlength="24" autocomplete="off">
            </label>
            <label class="mgm-field">MARKER SIZE <span id="mgm-ed-size-val">100%</span>
              <input id="mgm-ed-size" type="range" min="0.6" max="1.8" step="0.1" value="1">
            </label>
            <fieldset class="mgm-fieldset">
              <legend>Marker</legend>
              <div class="mgm-types" id="mgm-ed-types" role="radiogroup" aria-label="Marker type"></div>
            </fieldset>
            <fieldset class="mgm-fieldset">
              <legend>Phase</legend>
              <div class="mgm-types mgm-ed-phases" id="mgm-ed-phases" role="radiogroup" aria-label="Phase of the plan"></div>
            </fieldset>
          </div>
          <fieldset class="mgm-fieldset" id="mgm-ed-teams">
            <legend>Teams</legend>
            <div class="mgm-checks" id="mgm-ed-teamlist"></div>
            <p class="mgm-muted mgm-dialog-note" id="mgm-ed-noteams" hidden>No teams yet. Close this and use Add team in the side panel.</p>
          </fieldset>
          <div class="mgm-dialog-actions">
            <div class="mgm-actions">
              <button class="mgm-btn mgm-btn-danger" id="mgm-ed-del" type="button">Delete</button>
              <button class="mgm-btn" id="mgm-ed-dup" type="button">Duplicate</button>
            </div>
            <div class="mgm-actions">
              <button class="mgm-btn" id="mgm-ed-cancel" type="button">Cancel</button>
              <button class="mgm-btn mgm-btn-primary" type="submit">Save marker</button>
            </div>
          </div>
        </form>
      </dialog>

      <dialog class="mgm-dialog" id="mgm-help" aria-labelledby="mgm-help-title">
        <div class="mgm-dialog-head">
          <div>
            <div class="mgm-eyebrow">MGM PLANNER</div>
            <h2 id="mgm-help-title">How to use</h2>
          </div>
          <button class="mgm-x" id="mgm-help-x" type="button" aria-label="Close">&times;</button>
        </div>
        <p class="mgm-muted mgm-lead">Pick your warzone, drop markers and sketch your routes. Nothing is saved on our server.</p>
        <ul class="mgm-facts">
          <li><b>Add marker</b> opens the marker types; pick one, then click the map. <b>Drag</b> a marker to move it, or the empty map to pan. <b>Click</b> a marker to rename, resize, duplicate or delete it.</li>
          <li><b>Ctrl + wheel</b> or a pinch zooms around the cursor; double-click zooms in.</li>
          <li>The <b>magnet</b> button snaps markers to a nearby Vault, Tower or Post, and the ends of arrows to a nearby marker or building (hold <b>Alt</b> to place freely). <b>Arrow keys</b> nudge the selected marker, <b>Shift</b> for bigger steps.</li>
          <li><b>Names</b> labels the Vault, Posts and Towers on screen (not in the exported image). The <b>Marker list</b> in the side panel is a text version of the map: pick an entry to edit it.</li>
          <li>Tag a marker with a <b>phase</b> (Opening, Mid or Endgame) in its editor, then use the phase buttons above the map to show one phase at a time; markers with no phase show in every phase, and an arrow with none follows the marker it connects to. A new marker takes the phase being shown (one phase is always selected).</li>
          <li>The <b>Plans</b> card keeps up to 12 plans in this browser: switch between them, make a new one (it keeps your teams), duplicate or delete the open one. A plan is named by its title; opening a plan file or a shared link adds it as a new plan.</li>
          <li>Make <b>teams</b> (Alpha, Beta, Omega, Anklebiters...) with a purpose, a leader and members, then click a marker or a <b>Vault, Tower or Post</b> to assign them.</li>
          <li><b>Ctrl+Z</b> / <b>Ctrl+Y</b> undo and redo, <b>Delete</b> removes the selected marker, <b>Esc</b> cancels, <b>?</b> opens this help.</li>
        </ul>
      </dialog>

      <dialog class="mgm-dialog" id="mgm-team" aria-labelledby="mgm-team-title">
        <form id="mgm-team-form">
          <div class="mgm-dialog-head">
            <div>
              <div class="mgm-eyebrow">TEAM</div>
              <h2 id="mgm-team-title">New team</h2>
            </div>
            <button class="mgm-x" id="mgm-team-x" type="button" aria-label="Close">&times;</button>
          </div>
          <label class="mgm-field">TEAM NAME
            <input id="mgm-tm-name" type="text" maxlength="20" placeholder="Alpha" autocomplete="off">
          </label>
          <label class="mgm-field">PURPOSE
            <select id="mgm-tm-purpose"></select>
          </label>
          <label class="mgm-field" id="mgm-tm-custom-wrap" hidden>YOUR PURPOSE
            <input id="mgm-tm-custom" type="text" maxlength="24" autocomplete="off">
          </label>
          <p class="mgm-muted mgm-dialog-note" id="mgm-tm-hint"></p>
          <fieldset class="mgm-fieldset">
            <legend>Colour</legend>
            <div class="mgm-swatches" id="mgm-tm-colors" role="radiogroup" aria-label="Team colour">
              <label class="mgm-swatch mgm-swatch-custom" id="mgm-tm-custom-swatch" title="Custom colour">
                <input id="mgm-tm-colorpick" type="color" value="#ee7d63" aria-label="Pick any colour">
              </label>
              <input id="mgm-tm-hex" class="mgm-hex" type="text" maxlength="7" placeholder="#rrggbb" spellcheck="false" autocomplete="off" aria-label="Hex colour">
            </div>
          </fieldset>
          <label class="mgm-field">LEADER
            <input id="mgm-tm-leader" type="text" maxlength="24" placeholder="Optional" autocomplete="off">
          </label>
          <label class="mgm-field">MEMBERS, ONE PER LINE (THE LEADER IS ADDED AUTOMATICALLY)
            <textarea id="mgm-tm-members" rows="6" maxlength="1200" spellcheck="false" autocomplete="off"></textarea>
          </label>
          <label class="mgm-field">NOTE
            <input id="mgm-tm-note" type="text" maxlength="200" autocomplete="off">
          </label>
          <p class="mgm-muted mgm-dialog-note">Names are plain text and stay in your browser.</p>
          <div class="mgm-dialog-actions">
            <button class="mgm-btn mgm-btn-danger" id="mgm-tm-del" type="button">Delete team</button>
            <div class="mgm-actions">
              <button class="mgm-btn" id="mgm-tm-cancel" type="button">Cancel</button>
              <button class="mgm-btn mgm-btn-primary" type="submit">Save team</button>
            </div>
          </div>
        </form>
      </dialog>

      <dialog class="mgm-dialog" id="mgm-import" aria-labelledby="mgm-import-title">
        <form method="dialog" id="mgm-import-form">
          <div class="mgm-dialog-head">
            <div>
              <div class="mgm-eyebrow" id="mgm-import-kind">OPEN FILE</div>
              <h2 id="mgm-import-title">Replace the board?</h2>
            </div>
          </div>
          <p class="mgm-muted" id="mgm-import-text"></p>
          <div class="mgm-dialog-actions">
            <button class="mgm-btn" id="mgm-import-cancel" type="button">Cancel</button>
            <div class="mgm-actions">
              <button class="mgm-btn" id="mgm-import-merge" type="button">Merge</button>
              <button class="mgm-btn mgm-btn-primary" id="mgm-import-replace" type="button">Replace</button>
            </div>
          </div>
        </form>
      </dialog>
      <div class="mgm-toast" id="mgm-toast" role="status" aria-live="polite" hidden></div>
    </div>

    <div class="cta mgm-cta">
      <div class="name">Want the full planner?</div>
      <div class="desc">
        The desktop app adds a team builder, versioned snapshots, Discord briefings and after-action reviews.
      </div>
      <div class="cta-actions">
        <a class="btn btn-secondary" href="/#features">See the features</a>
        <a class="btn btn-secondary" href="/guide">Read the guide</a>
      </div>
    </div>
  </section>
  <script src="/static/mgm.js" defer></script>
  <script src="/static/mgm-io.js" defer></script>
"""


def render_mgm() -> str:
    return _shell(
        title="MGM Planner · Order of Wan Shi Tong",
        description="Try the MGM war planner: pick your start zone, place markers on the Vault of Murong map and sketch your routes.",
        body=_MGM_BODY,
    )
