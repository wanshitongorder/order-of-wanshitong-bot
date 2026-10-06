"""
Public demo of the desktop app's MGM war planner (`/mgm`): the battlefield map with its buildings and a marker
toolkit. Everything runs in the browser (web/static/mgm.js); nothing is sent to or saved on the server.
"""
from __future__ import annotations

from web.homepage import _shell

_MGM_BODY = """  <section class="mgm">
    <div class="mgm-head">
      <div>
        <div class="section-eyebrow">MURONG'S GRAND MELEE &middot; MGM WAR &middot; DEMO</div>
        <h1 class="section-title">Plan the battle before the Vault opens.</h1>
      </div>
      <div class="mgm-fields">
        <label class="mgm-field">PLAN TITLE
          <input id="mgm-title" type="text" maxlength="40" value="Vault Campaign" autocomplete="off">
        </label>
        <label class="mgm-field">WARZONE
          <select id="mgm-zone">
            <option value="random">Random (re-roll)</option>
            <option value="nw">Top-left</option>
            <option value="ne">Top-right</option>
            <option value="sw">Bottom-left</option>
            <option value="se">Bottom-right</option>
          </select>
        </label>
      </div>
    </div>

    <div class="mgm-layout" id="mgm-layout">
      <div class="mgm-board">
        <div class="mgm-toolbar">
          <div class="mgm-board-title"><span class="mgm-eyebrow">MAP BOARD</span><strong>Vault of Murong</strong></div>
          <div class="mgm-actions">
            <button class="mgm-btn mgm-btn-primary" id="mgm-add" type="button" aria-pressed="false">Add marker</button>
            <button class="mgm-btn" id="mgm-undo" type="button">Undo</button>
            <button class="mgm-btn" id="mgm-redo" type="button">Redo</button>
            <button class="mgm-btn mgm-btn-icon" id="mgm-zoom-out" type="button" aria-label="Zoom out">&minus;</button>
            <button class="mgm-btn mgm-btn-icon" id="mgm-zoom-in" type="button" aria-label="Zoom in">+</button>
            <button class="mgm-btn" id="mgm-sample" type="button">Sample plan</button>
            <button class="mgm-btn" id="mgm-clear" type="button">Clear all</button>
            <button class="mgm-btn" id="mgm-full" type="button" aria-pressed="false">Full screen</button>
          </div>
        </div>
        <div class="mgm-stage" id="mgm-stage"
             data-map="/static/img/mgm/mgm_map_rebuilt.png"
             data-vault="/static/img/mgm/building_vault.png"
             data-post="/static/img/mgm/building_post.png"
             data-tower="/static/img/mgm/building_tower.png"
             data-regions="/static/mgm/regions.json">
          <div class="mgm-view" id="mgm-view"><p class="mgm-loading">Loading the map&hellip;</p></div>
        </div>
        <div class="mgm-legend" id="mgm-legend" aria-label="Legend">
          <span><i class="lg lg-vault">&#9819;</i>Vault</span>
          <span><i class="lg lg-tower">&#9820;</i>Tower</span>
          <span><i class="lg lg-rally">&#9873;</i>Rally</span>
          <span><i class="lg lg-reinforce"><svg viewBox="0 0 24 24" width="17" height="17" aria-hidden="true"><path d="M12 2L20 5V11C20 16 16.5 20 12 22C7.5 20 4 16 4 11V5Z" fill="currentColor"/></svg></i>Reinforce</span>
          <span><i class="lg lg-move">&rarr;</i>Movement</span>
        </div>
      </div>

      <aside class="mgm-side" id="mgm-side">
        <div class="mgm-card">
          <div class="mgm-eyebrow">MARKER TYPE</div>
          <div class="mgm-types" id="mgm-types" role="radiogroup" aria-label="Marker type"></div>
        </div>
        <div class="mgm-card">
          <div class="mgm-eyebrow">TERRITORY</div>
          <div id="mgm-territory"><p class="mgm-muted">Hover or click a territory on the map.</p></div>
        </div>
        <div class="mgm-card">
          <div class="mgm-eyebrow">HOW TO USE</div>
          <p class="mgm-muted mgm-lead">Pick your start corner, drop markers and sketch your routes. Nothing is saved on our server.</p>
          <ul class="mgm-facts">
            <li><b>Add marker</b>, pick a type, then click the map.</li>
            <li><b>Drag</b> a marker to move it. <b>Click</b> it to rename, resize, duplicate or delete.</li>
            <li><b>Ctrl+Z</b> / <b>Ctrl+Y</b> undo and redo, <b>Delete</b> removes the selected marker, <b>Esc</b> cancels.</li>
          </ul>
        </div>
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
          <p class="mgm-muted mgm-dialog-note">Teams, team colours, phases and notes are part of the desktop planner.</p>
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
    </div>

    <div class="cta mgm-cta">
      <div class="name">Want the full planner?</div>
      <div class="desc">
        The desktop app adds phases, team builder, versioned snapshots, Discord briefings and after-action reviews.
      </div>
      <div class="cta-actions">
        <a class="btn btn-secondary" href="/#features">See the features</a>
        <a class="btn btn-secondary" href="/guide">Read the guide</a>
      </div>
    </div>
  </section>
  <script src="/static/mgm.js" defer></script>
"""


def render_mgm() -> str:
    return _shell(
        title="MGM Planner Demo · Order of Wan Shi Tong",
        description="Try a demo of the MGM war planner: pick your start zone, place markers on the Vault of Murong map and sketch your routes.",
        body=_MGM_BODY,
    )
