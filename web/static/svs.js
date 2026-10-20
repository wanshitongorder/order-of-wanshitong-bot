/* SvS planner (/svs): the server-versus-server battlefield, alliances and a marker toolkit. Client-only; the draft lives in localStorage.
   Adapted from mgm.js (same ids and CSS classes, since both pages share style.css), without phases, leaders or members. */
(function () {
  'use strict';

  var NS = 'http://www.w3.org/2000/svg';
  var INDEX_KEY = 'svs-plans-v1', PLAN_PREFIX = 'svs-plan-', PLANS_MAX = 12;
  var ZOOM_MIN = 1, ZOOM_MAX = 6, ZOOM_STEP = 0.5;
  var ICON = { gate: 22, bridge: 22, post: 18, bastion: 22, tree: 22, temple: 22, oracle: 22, pantheon: 25, bazaar: 27, restorative: 22, ziggurat: 42 }; // icon width in map units (the PNGs are 280x300)

  var SHIELD = 'M12 2L20 5V11C20 16 16.5 20 12 22C7.5 20 4 16 4 11V5Z'; // 24x24 icons for the types drawn as shapes
  var SWORDS = 'M20.13 3.87L19.07 7.76L11.86 14.97L9.03 12.14L16.24 4.93ZM6.2 9.31L14.69 17.8L12.85 19.64L4.36 11.15ZM7.83 14.62L9.38 16.17L6.41 19.14L4.86 17.59ZM4.22 16.95L7.05 19.78L5.28 21.55L2.45 18.72ZM3.87 3.87L7.76 4.93L14.97 12.14L12.14 14.97L4.93 7.76ZM9.31 17.8L17.8 9.31L19.64 11.15L11.15 19.64ZM14.62 16.17L16.17 14.62L19.14 17.59L17.59 19.14ZM16.95 19.78L19.78 16.95L21.55 18.72L18.72 21.55Z';
  var TYPES = {
    rally: { label: 'Rally', glyph: '⚑', color: '#ee7d63' },
    reinforce: { label: 'Reinforce', glyph: '', path: SHIELD, color: '#6fbf8a' },
    move: { label: 'Movement', glyph: '→', color: '#7cc4e8' },
    intercept: { label: 'Intercept', glyph: '', path: SWORDS, scale: 1.4, color: '#c79be8' }
  };
  var TYPE_ORDER = ['rally', 'reinforce', 'move', 'intercept']; // new types go last: share links store the index
  var ZONES = { nw: 'Top-left', ne: 'Top-right', sw: 'Bottom-left', se: 'Bottom-right' };

  var NAME_MAX = 24, NOTE_MAX = 200, MARKERS_MAX = 300, BUILDINGS_MAX = 500;
  var SNAP_R = 18, ARROW_GAP = 20, NUDGE = 2, NUDGE_BIG = 10; // snap distance, the gap an arrow keeps from a building, arrow-key step (map units)
  var TEAMS_MAX = 12, TEAM_NAME_MAX = 20, TEAM_TAG_MAX = 6, NOTE_PLAN_MAX = 500; // a short alliance name keeps its tag small on the map
  var TEAM_COLORS = ['#ee7d63', '#6fbf8a', '#7cc4e8', '#e2c07f', '#c79be8', '#f08fb4', '#8fd6c9', '#b8b8b8'];
  var DEFAULT_TEAMS = [{ tag: 'ALP', name: 'Alpha' }, { tag: 'BRV', name: 'Bravo' }, { tag: 'CHA', name: 'Charlie' }];
  var DEFAULT_TITLE = 'SvS Campaign';

  var stage = document.getElementById('mgm-stage');
  var view = document.getElementById('mgm-view');
  if (!stage || !view) return;

  var el = function (id) { return document.getElementById(id); };
  var ui = {
    title: el('mgm-title'), note: el('mgm-note'), noteCount: el('mgm-note-count'), zone: el('mgm-zone'), add: el('mgm-add'), undo: el('mgm-undo'), redo: el('mgm-redo'),
    zoomIn: el('mgm-zoom-in'), zoomOut: el('mgm-zoom-out'), reset: el('mgm-reset'), snap: el('mgm-snap'), names: el('mgm-names'), sample: el('mgm-sample'), clear: el('mgm-clear'), full: el('mgm-full'), layout: el('mgm-layout'), legend: el('mgm-legend'), side: el('mgm-side'),
    hint: el('mgm-hint'), types: el('mgm-add-types'), addRow: el('mgm-add-types'), stageWrap: el('mgm-stage-wrap'),
    dlg: el('mgm-editor'), form: el('mgm-editor-form'), edLabel: el('mgm-ed-label'), edSize: el('mgm-ed-size'), edSizeVal: el('mgm-ed-size-val'),
    edTypes: el('mgm-ed-types'), edDel: el('mgm-ed-del'), edDup: el('mgm-ed-dup'), edCancel: el('mgm-ed-cancel'), edX: el('mgm-editor-x'),
    edTitle: el('mgm-editor-title'), edEyebrow: el('mgm-ed-eyebrow'), edSave: el('mgm-ed-save'), edMarker: el('mgm-ed-marker'), edTeams: el('mgm-ed-teams'), edTeamList: el('mgm-ed-teamlist'), edNoTeams: el('mgm-ed-noteams'),
    helpOpen: el('mgm-help-open'), helpDlg: el('mgm-help'), helpX: el('mgm-help-x'),
    teams: el('mgm-teams'), teamAdd: el('mgm-team-add'), teamSeed: el('mgm-team-seed'), teamClear: el('mgm-team-clear'),
    tmDlg: el('mgm-team'), tmForm: el('mgm-team-form'), tmTitle: el('mgm-team-title'), tmTag: el('mgm-tm-tag'), tmName: el('mgm-tm-name'),
    tmColors: el('mgm-tm-colors'), tmColorPick: el('mgm-tm-colorpick'), tmCustomSwatch: el('mgm-tm-custom-swatch'), tmHex: el('mgm-tm-hex'),
    tmNote: el('mgm-tm-note'), tmDel: el('mgm-tm-del'), tmCancel: el('mgm-tm-cancel'), tmX: el('mgm-team-x')
  };

  var size = 1000;
  var regions = [], passes = [], sites = [], regionById = {}, areas = {}; // areas: corner -> { path, outline } of its whole starting area
  var svg, gNames, gRegions, gStart, gBuildings, gMarkers, gDraft, gSnap;
  var namesOn = false; // on-screen aid only: not part of the plan, the undo history or the exported image
  var snapOn = true, nudgeState = null, nudgeTimer = 0;
  var markers = [];
  var teams = [];          // alliances: { id, tag, name, color, note }
  var buildingTeams = {};  // region id -> [the one alliance id] (a territory belongs to a single alliance)
  var undoStack = [], redoStack = [];
  var selectedId = null, nextId = 1;
  var zoom = 1;
  var zoneChoice = 'random', zone = 'nw';
  var addType = 'rally';
  var picking = false; // the type row under Add marker is open
  var addMode = false, pending = null; // pending: first click of a movement arrow
  var paintId = null; // the alliance whose territories are being assigned by clicking the map (territory picker mode)
  var drag = null;
  var pts = {}, pan = null, pinch = null; // active pointers on the map, a pan in progress, a two-finger pinch
  var ed = null; // what the editor is open on: { id, region, before, type }; region is set for a building

  function svgEl(name, attrs, parent) {
    var node = document.createElementNS(NS, name);
    for (var k in attrs) node.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(node);
    return node;
  }
  function snap() { return JSON.stringify({ m: markers, t: teams, b: buildingTeams }); }
  function clamp(v) { return Math.max(0, Math.min(size, v)); }
  function find(id) { for (var i = 0; i < markers.length; i++) if (markers[i].id === id) return markers[i]; return null; }
  function mapPoint(e) {
    var r = svg.getBoundingClientRect();
    return { x: clamp((e.clientX - r.left) / r.width * size), y: clamp((e.clientY - r.top) / r.height * size) };
  }
  function dist(a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1]); }
  function iconW(g) { return ICON[g.type] || 21; }
  function zoneRegion(z) { for (var i = 0; i < regions.length; i++) if (regions[i].start === z) return regions[i]; return null; }

  /* ---------- draft ---------- */
  function currentPlan() {
    return { title: ui.title.value, note: ui.note.value, zoneChoice: zoneChoice, zone: zone, markers: markers, teams: teams, buildingTeams: buildingTeams, nextId: nextId };
  }
  /* Plans: each lives in its own localStorage key (PLAN_PREFIX + id); the index key says which exist and which is open. */
  var planIds = [], planId = null, meta = {}, histories = {}, saveWarned = false; // meta: id -> { title, markers }; histories: id -> undo/redo
  function newPlanId() {
    var id;
    do { id = Math.random().toString(36).slice(2, 8); } while (!id || planIds.indexOf(id) >= 0);
    return id;
  }
  function store(key, value) {
    try { localStorage.setItem(key, value); return true; }
    catch (e) {
      if (!saveWarned) { saveWarned = true; document.dispatchEvent(new CustomEvent('svs:savefail')); } // the planner still works, only unsaved
      return false;
    }
  }
  function writeIndex() { store(INDEX_KEY, JSON.stringify({ current: planId, ids: planIds })); }
  function notifyPlans() { document.dispatchEvent(new CustomEvent('svs:plans')); }
  function saveDraft() {
    if (!planId) return;
    var p = currentPlan();
    store(PLAN_PREFIX + planId, JSON.stringify(p));
    meta[planId] = { title: p.title, markers: p.markers.length };
    notifyPlans();
  }
  function readPlan(id) {
    try { return sanitizePlan(JSON.parse(localStorage.getItem(PLAN_PREFIX + id) || 'null')); }
    catch (e) { return null; }
  }
  function loadPlans() { // reads the index; returns the open plan, or null when nothing usable is stored
    var idx = null;
    try { idx = JSON.parse(localStorage.getItem(INDEX_KEY) || 'null'); } catch (e) { idx = null; }
    planIds = []; meta = {}; planId = null;
    (idx && Array.isArray(idx.ids) ? idx.ids : []).slice(0, PLANS_MAX).forEach(function (id) {
      var p = typeof id === 'string' && /^[a-z0-9]{1,12}$/.test(id) && planIds.indexOf(id) < 0 ? readPlan(id) : null;
      if (p) { planIds.push(id); meta[id] = { title: p.title, markers: p.markers.length }; }
    });
    if (!planIds.length) return null;
    planId = planIds.indexOf(idx.current) >= 0 ? idx.current : planIds[0];
    return readPlan(planId);
  }

  /* ---------- plan validation (drafts, share links and imported files all pass through here) ---------- */
  function finite(v, fallback) { return typeof v === 'number' && isFinite(v) ? v : fallback; }
  function syncNoteCount() { ui.noteCount.textContent = ui.note.value.length + ' / ' + NOTE_PLAN_MAX; }
  function teamColor(i) { return TEAM_COLORS[i % TEAM_COLORS.length]; }
  function cleanTeam(src, index) {
    src = src && typeof src === 'object' ? src : {};
    var tag = String(src.tag || '').replace(/\s+/g, '').slice(0, TEAM_TAG_MAX);
    return {
      tag: tag,
      name: String(src.name || '').replace(/\s+/g, ' ').trim().slice(0, TEAM_NAME_MAX) || (tag ? '' : 'Alliance ' + (index + 1)),
      color: typeof src.color === 'string' && /^#[0-9a-fA-F]{6}$/.test(src.color) ? src.color.toLowerCase() : teamColor(index),
      note: String(src.note || '').slice(0, NOTE_MAX)
    };
  }
  function shortName(t) { return t.tag || t.name; } // on the map
  function fullName(t) { return (t.tag ? '[' + t.tag + '] ' : '') + t.name; }
  function teamById(id) { for (var i = 0; i < teams.length; i++) if (teams[i].id === id) return teams[i]; return null; }
  function cleanIds(list, valid) { // alliance ids that exist, without repeats
    var out = [];
    (Array.isArray(list) ? list : []).forEach(function (id) { if (valid[id] && out.indexOf(id) < 0) out.push(id); });
    return out;
  }
  function sanitizePlan(raw) {
    if (!raw || typeof raw !== 'object' || !Array.isArray(raw.markers)) return null;
    var used = {}, tlist = [], valid = {};
    (Array.isArray(raw.teams) ? raw.teams : []).slice(0, TEAMS_MAX).forEach(function (t) {
      if (!t || typeof t !== 'object') return;
      var c = cleanTeam(t, tlist.length), id = finite(t.id, 0);
      while (!id || valid[id]) id = (id || 0) + 1 + Math.floor(Math.random() * 1000);
      c.id = id;
      valid[id] = 1;
      tlist.push(c);
    });
    var out = [];
    raw.markers.slice(0, MARKERS_MAX).forEach(function (m) {
      if (!m || typeof m !== 'object' || !TYPES[m.type]) return;
      var c = { type: m.type, x: clamp(finite(m.x, 0)), y: clamp(finite(m.y, 0)) };
      var id = finite(m.id, 0);
      while (!id || used[id]) id = (id || 0) + 1 + Math.floor(Math.random() * 1000);
      used[id] = 1;
      c.id = id;
      c.label = String(m.label === undefined ? (m.type === 'move' ? '' : TYPES[m.type].label) : m.label).slice(0, NAME_MAX);
      c.size = Math.max(0.6, Math.min(1.8, finite(m.size, 1)));
      if (m.type === 'move') {
        c.x2 = clamp(finite(m.x2, c.x + 70));
        c.y2 = clamp(finite(m.y2, c.y));
      } else {
        var ids = cleanIds(m.teams, valid);
        if (ids.length) c.teams = ids;
      }
      out.push(c);
    });
    var bt = {};
    if (raw.buildingTeams && typeof raw.buildingTeams === 'object') {
      Object.keys(raw.buildingTeams).slice(0, BUILDINGS_MAX).forEach(function (k) {
        var ids = /^[a-z0-9_-]{1,32}$/.test(k) ? cleanIds(raw.buildingTeams[k], valid).slice(0, 1) : []; // one alliance per territory
        if (ids.length) bt[k] = ids;
      });
    }
    var zc = raw.zoneChoice === 'random' || ZONES[raw.zoneChoice] ? raw.zoneChoice : 'random';
    var top = 1;
    out.forEach(function (m) { top = Math.max(top, m.id + 1); });
    tlist.forEach(function (t) { top = Math.max(top, t.id + 1); });
    return {
      title: String(raw.title === undefined ? DEFAULT_TITLE : raw.title).slice(0, 40),
      note: String(raw.note || '').replace(/\r\n?/g, '\n').slice(0, NOTE_PLAN_MAX),
      zoneChoice: zc,
      zone: ZONES[raw.zone] ? raw.zone : (ZONES[zc] ? zc : 'nw'),
      markers: out,
      teams: tlist,
      buildingTeams: bt,
      nextId: Math.max(finite(raw.nextId, 1), top)
    };
  }
  /* put a validated plan on the board (a building key that is not a region of this map is dropped) */
  function applyPlan(p) {
    ui.title.value = p.title;
    ui.note.value = p.note;
    syncNoteCount();
    zoneChoice = p.zoneChoice;
    zone = p.zone;
    ui.zone.value = zoneChoice;
    markers = p.markers;
    teams = p.teams;
    buildingTeams = {};
    Object.keys(p.buildingTeams).forEach(function (k) { if (regionById[k]) buildingTeams[k] = p.buildingTeams[k]; });
    nextId = p.nextId;
    selectedId = null;
    if (svg) renderStart();
  }

  /* ---------- history ---------- */
  function commit(before) {
    if (before === snap()) return;
    undoStack.push(before);
    if (undoStack.length > 100) undoStack.shift();
    redoStack = [];
    changed();
  }
  function restore(json) {
    var s = JSON.parse(json);
    markers = s.m;
    teams = s.t;
    buildingTeams = s.b;
    if (!find(selectedId)) selectedId = null;
    changed();
  }
  function undo() { flushNudge(); if (!undoStack.length) return; redoStack.push(snap()); restore(undoStack.pop()); }
  function redo() { flushNudge(); if (!redoStack.length) return; undoStack.push(snap()); restore(redoStack.pop()); }
  function changed() {
    if (paintId !== null && !teamById(paintId)) { paintId = null; stage.classList.toggle('adding', addMode); syncHint(); }
    renderMarkers();
    labelMap();
    renderTeams();
    syncButtons();
    saveDraft();
  }

  /* ---------- board ---------- */
  function build(data) {
    size = data.size;
    regions = data.regions;
    passes = data.passes || []; // gates and bridges: capturable, but they have no territory (no path)
    sites = regions.concat(passes); // everything that can be captured, snapped to and named
    areas = data.areas || {};
    sites.forEach(function (g) { regionById[g.id] = g; });

    view.textContent = '';
    var img = document.createElement('img');
    img.className = 'mgm-map';
    img.src = stage.dataset.map;
    img.alt = 'Battlefield map of the SvS event';
    img.draggable = false;
    view.appendChild(img);

    svg = svgEl('svg', { viewBox: '0 0 ' + size + ' ' + size, class: 'mgm-svg', role: 'img' }, view);
    var defs = svgEl('defs', {}, svg);
    var head = svgEl('marker', { id: 'mgm-arrow', viewBox: '0 0 10 10', refX: 8, refY: 5, markerWidth: 5, markerHeight: 5, orient: 'auto-start-reverse' }, defs);
    svgEl('path', { d: 'M0 0L10 5L0 10z', fill: TYPES.move.color }, head);

    gNames = svgEl('g', { 'pointer-events': 'none' }, svg); // under the transparent hit areas, so clicking a building still works
    gRegions = svgEl('g', {}, svg);
    gStart = svgEl('g', { 'pointer-events': 'none' }, svg);
    gBuildings = svgEl('g', { 'pointer-events': 'none' }, svg);
    gMarkers = svgEl('g', {}, svg);
    gDraft = svgEl('g', { 'pointer-events': 'none' }, svg);
    gSnap = svgEl('g', { 'pointer-events': 'none' }, svg);

    regions.forEach(function (g) {
      var p = svgEl('path', { d: g.path, class: 'mgm-region mgm-region-' + g.type, 'data-region': g.id }, gRegions);
      p.setAttribute('fill-rule', 'nonzero');
    });
    passes.forEach(function (g) { // a round hit area for each gate and bridge
      svgEl('circle', { cx: g.anchor[0], cy: g.anchor[1], r: 13, class: 'mgm-region mgm-region-' + g.type, 'data-region': g.id }, gRegions);
    });
    sites.forEach(function (g) {
      if (!g.image || g.type === 'post') return; // Posts are too many to draw; their regions stay clickable and snappable
      var w = iconW(g), h = w * 300 / 280;
      svgEl('image', {
        href: stage.dataset.icons + g.image, x: g.anchor[0] - w / 2, y: g.anchor[1] - h * 0.62, width: w, height: h, class: 'mgm-building'
      }, gBuildings);
    });

    svg.addEventListener('pointerdown', onPointerDown);
    svg.addEventListener('click', onClick);
    svg.addEventListener('dblclick', onDblClick);
    svg.addEventListener('pointermove', onSnapHover);
    svg.addEventListener('pointerleave', function () { drawSnap(null); });
    renderStart();
    renderNames();
    renderMarkers();
    labelMap();
  }

  function renderNames() {
    if (!gNames) return;
    gNames.textContent = '';
    if (!namesOn) return;
    sites.forEach(function (g) {
      if (g.type === 'post') return; // Posts are not drawn, so they are not named either
      var t = svgEl('text', { x: g.anchor[0], y: g.anchor[1] + iconW(g) * 0.5 + 6, 'text-anchor': 'middle', class: 'mgm-bname', style: 'font-size:6.5px;stroke-width:2px' }, gNames);
      t.textContent = g.name;
    });
  }
  function setNames(on) {
    namesOn = on;
    ui.names.setAttribute('aria-pressed', on ? 'true' : 'false');
    try { localStorage.setItem('svs-names', on ? '1' : '0'); } catch (err) { /* the toggle still works */ }
    renderNames();
  }

  /* ---------- plan steps (used by the Discord briefing) ---------- */
  /* The plan as steps: a Movement that ends where a Rally sits is one step ("Move and Rally from A to B"), shown where the first
     of the two comes in the plan. Any other marker is a step of its own, in the `rally` slot. Each Rally joins at most one Movement.
     placeAt(x, y) gives a key for the spot ('' when nowhere in particular; equal keys = the same building); the list and the Discord
     briefing each pass their own. Returns [{ move, rally }] with either one possibly null. */
  function planSteps(list, placeAt) {
    var rallyOf = {}, moveOf = {}, done = {}, steps = [];
    list.forEach(function (m) {
      if (m.type !== 'move') return;
      var to = placeAt(m.x2, m.y2);
      if (!to) return;
      for (var i = 0; i < list.length; i++) {
        var r = list[i];
        if (r.type === 'rally' && !moveOf[r.id] && placeAt(r.x, r.y) === to) { rallyOf[m.id] = r; moveOf[r.id] = m; break; }
      }
    });
    list.forEach(function (m) {
      if (done[m.id]) return;
      var move = m.type === 'move' ? m : moveOf[m.id], rally = m.type === 'rally' ? m : rallyOf[m.id];
      if (move && rally) { done[move.id] = done[rally.id] = true; steps.push({ move: move, rally: rally }); return; }
      done[m.id] = true;
      steps.push(m.type === 'move' ? { move: m, rally: null } : { move: null, rally: m });
    });
    return steps;
  }
  function labelMap() { // the map's accessible name
    if (svg) svg.setAttribute('aria-label', 'Battlefield map with ' + markers.length + (markers.length === 1 ? ' marker' : ' markers') + '.');
  }

  function renderStart() { // the whole starting area of the chosen corner is lit, the other three are dimmed
    gStart.textContent = '';
    Object.keys(areas).forEach(function (k) {
      var mine = k === zone;
      svgEl('path', { d: areas[k].path, class: mine ? 'mgm-start-fill' : 'mgm-start-dim' }, gStart);
      if (mine) svgEl('path', { d: areas[k].outline, class: 'mgm-start-mine' }, gStart);
    });
  }

  function arrowsFirst(list) { // movement arrows sit behind every other marker
    return list.filter(function (m) { return m.type === 'move'; }).concat(list.filter(function (m) { return m.type !== 'move'; }));
  }

  function renderMarkers() {
    gMarkers.textContent = '';
    Object.keys(buildingTeams).forEach(function (k) { // alliances on the buildings, under the markers
      var g = regionById[k], list = g && teamsOf(buildingTeams[k]);
      if (!list || !list.length) return;
      var w = iconW(g), h = w * 300 / 280, grp = svgEl('g', { 'pointer-events': 'none' }, gMarkers);
      if (g.path) { // the whole territory in the first alliance's colour
        svgEl('path', { d: g.path, fill: list[0].color, 'fill-opacity': 0.4, 'shape-rendering': 'crispEdges' }, grp);
        svgEl('path', { d: g.outline, fill: 'none', stroke: list[0].color, 'stroke-width': 2.5, 'stroke-linecap': 'square' }, grp);
      } else { // a gate or bridge has no territory: a ring round the building
        svgEl('circle', { cx: g.anchor[0], cy: g.anchor[1] - h * 0.1, r: w * 0.62, fill: list[0].color, 'fill-opacity': 0.35, stroke: list[0].color, 'stroke-width': 2.5 }, grp);
      }
      teamChips(grp, g.anchor[0], g.anchor[1] - h * 0.62 - 4, list);
    });
    arrowsFirst(markers).forEach(function (m) {
      var t = TYPES[m.type], sel = m.id === selectedId, sz = m.size || 1;
      var g = svgEl('g', { class: 'mgm-marker' + (sel ? ' sel' : ''), 'data-id': m.id }, gMarkers);
      if (m.type === 'move') {
        svgEl('line', { x1: m.x, y1: m.y, x2: m.x2, y2: m.y2, class: 'mgm-hit', 'data-id': m.id }, g);
        svgEl('line', { x1: m.x, y1: m.y, x2: m.x2, y2: m.y2, class: 'mgm-line', 'marker-end': 'url(#mgm-arrow)', style: 'stroke-width:' + (sel ? 5.5 : 4) * sz }, g);
        ['a', 'b'].forEach(function (end) {
          svgEl('circle', {
            cx: end === 'a' ? m.x : m.x2, cy: end === 'a' ? m.y : m.y2, r: (sel ? 9 : 6) * sz, class: 'mgm-handle', 'data-id': m.id, 'data-end': end
          }, g);
        });
        if (m.label) labelText(g, (m.x + m.x2) / 2, (m.y + m.y2) / 2 - 10, m.label);
        return;
      }
      var mine = teamsOf(m.teams);
      svgEl('circle', { cx: m.x, cy: m.y, r: 17 * sz, class: 'mgm-pin', stroke: mine.length ? mine[0].color : t.color, 'data-id': m.id }, g);
      if (t.path) {
        svgEl('path', { d: t.path, fill: t.color, transform: 'translate(' + (m.x - 12 * 0.92 * sz * (t.scale || 1)) + ' ' + (m.y - 12 * 0.92 * sz * (t.scale || 1) - (t.scale ? 0 : 0.46 * sz)) + ') scale(' + 0.92 * sz * (t.scale || 1) + ')', 'pointer-events': 'none' }, g);
      } else {
        var glyph = svgEl('text', { x: m.x, y: m.y + 7 * sz, 'text-anchor': 'middle', class: 'mgm-glyph', fill: t.color, style: 'font-size:' + 21 * sz + 'px', 'data-id': m.id }, g);
        glyph.textContent = t.glyph;
      }
      if (mine.length) teamChips(g, m.x, m.y - 17 * sz - 6, mine);
      if (m.label) labelText(g, m.x, m.y + 17 * sz + 19, m.label);
    });
  }
  function teamsOf(ids) { return (ids || []).map(teamById).filter(Boolean); }
  /* name tags in the alliance colours, stacked upwards from bottomY */
  function teamChips(parent, cx, bottomY, list) {
    list.forEach(function (t, i) {
      var w = 10 + shortName(t).length * 5.4, y = bottomY - 13 - i * 15;
      svgEl('rect', { x: cx - w / 2, y: y, width: w, height: 13, rx: 6.5, fill: t.color, class: 'mgm-chip', 'pointer-events': 'none' }, parent);
      var tx = svgEl('text', { x: cx, y: y + 9.5, 'text-anchor': 'middle', class: 'mgm-chip-text', fill: inkFor(t.color), 'pointer-events': 'none' }, parent);
      tx.textContent = shortName(t);
    });
  }
  function labelText(parent, x, y, text) {
    var t = svgEl('text', { x: x, y: y, 'text-anchor': 'middle', class: 'mgm-label', style: 'font-size:11px;stroke-width:3px' }, parent);
    t.textContent = text;
  }

  function regionOf(target) {
    return target && target.getAttribute && target.getAttribute('data-region');
  }
  /* ---------- pointer handling ---------- */
  function onPointerDown(e) {
    if (e.button !== 0 && e.pointerType === 'mouse') return;
    pts[e.pointerId] = { x: e.clientX, y: e.clientY };
    window.addEventListener('pointermove', onViewMove);
    window.addEventListener('pointerup', onViewEnd);
    window.addEventListener('pointercancel', onViewEnd);
    if (Object.keys(pts).length === 2) { // a second finger turns whatever was happening into a pinch
      finishDrag(false);
      pan = null;
      pinch = { d: pinchDist(), z: zoom };
      return;
    }
    var id = e.target.getAttribute && e.target.getAttribute('data-id');
    var pt = mapPoint(e);
    if (addMode && paintId === null) {
      e.preventDefault();
      place(pt, e);
      return;
    }
    var m = paintId === null && id && find(+id); // markers can't be grabbed while assigning territories
    if (!m) {
      if (zoom > ZOOM_MIN) pan = { x: e.clientX, y: e.clientY, l: stage.scrollLeft, t: stage.scrollTop, moved: false };
      return;
    }
    e.preventDefault();
    selectedId = m.id;
    drag = { id: m.id, end: e.target.getAttribute('data-end'), last: pt, before: snap(), moved: false, raw: { x: m.x, y: m.y } };
    window.addEventListener('pointermove', onDrag);
    window.addEventListener('pointerup', onDragEnd);
    window.addEventListener('pointercancel', onDragEnd);
    renderMarkers();
  }
  function pinchDist() {
    var k = Object.keys(pts);
    return k.length < 2 ? 1 : Math.hypot(pts[k[0]].x - pts[k[1]].x, pts[k[0]].y - pts[k[1]].y) || 1;
  }
  function onViewMove(e) {
    if (!pts[e.pointerId]) return;
    pts[e.pointerId] = { x: e.clientX, y: e.clientY };
    var k = Object.keys(pts);
    if (pinch && k.length >= 2) {
      setZoom(pinch.z * pinchDist() / pinch.d, (pts[k[0]].x + pts[k[1]].x) / 2, (pts[k[0]].y + pts[k[1]].y) / 2);
    } else if (pan) {
      var dx = e.clientX - pan.x, dy = e.clientY - pan.y;
      if (!pan.moved && Math.hypot(dx, dy) < 4) return;
      pan.moved = true;
      stage.scrollLeft = pan.l - dx;
      stage.scrollTop = pan.t - dy;
    }
  }
  function onViewEnd(e) {
    delete pts[e.pointerId];
    if (Object.keys(pts).length < 2 && pinch) { swallowClick(); pinch = null; pan = null; }
    if (Object.keys(pts).length) return;
    window.removeEventListener('pointermove', onViewMove);
    window.removeEventListener('pointerup', onViewEnd);
    window.removeEventListener('pointercancel', onViewEnd);
    if (pan && pan.moved) swallowClick();
    pan = null;
  }
  function swallowClick() {
    suppressClick = true;
    setTimeout(function () { suppressClick = false; }, 0);
  }
  function onDrag(e) {
    if (!drag) return;
    var m = find(drag.id), pt = mapPoint(e);
    var dx = pt.x - drag.last.x, dy = pt.y - drag.last.y;
    if (!dx && !dy) return;
    drag.moved = true;
    if (m.type === 'move' && drag.end) { // an arrow end snaps to the edge of a nearby building, on the side facing the other end
      var isA = drag.end === 'a', other = isA ? { x: m.x2, y: m.y2 } : { x: m.x, y: m.y };
      var sg = snapTarget(pt, e), np = sg ? edgePoint(sg, other) : pt;
      if (isA) { m.x = np.x; m.y = np.y; } else { m.x2 = np.x; m.y2 = np.y; }
      drawSnap(sg);
    }
    else if (m.type !== 'move') { // a marker follows the pointer and snaps to a building that is close enough
      drag.raw.x = clamp(drag.raw.x + dx);
      drag.raw.y = clamp(drag.raw.y + dy);
      var g = snapRegion(drag.raw, e);
      m.x = g ? g.anchor[0] : drag.raw.x;
      m.y = g ? g.anchor[1] : drag.raw.y;
      drawSnap(g);
    } else { // drag the whole arrow, keeping both ends on the map
      dx = Math.max(-Math.min(m.x, m.x2), Math.min(size - Math.max(m.x, m.x2), dx));
      dy = Math.max(-Math.min(m.y, m.y2), Math.min(size - Math.max(m.y, m.y2), dy));
      m.x2 += dx; m.y2 += dy;
      m.x += dx; m.y += dy;
    }
    drag.last = pt;
    renderMarkers();
  }
  function onDragEnd() { finishDrag(true); }
  function finishDrag(openClicked) {
    if (!drag) return;
    window.removeEventListener('pointermove', onDrag);
    window.removeEventListener('pointerup', onDragEnd);
    window.removeEventListener('pointercancel', onDragEnd);
    drawSnap(null);
    var clicked = drag.moved ? null : drag.id;
    if (drag.moved) commit(drag.before);
    drag = null;
    if (openClicked && clicked !== null) openEditor(clicked);
    swallowClick(); // a swallowed click (drag ended over a region) must not also open a building
  }
  var suppressClick = false;
  function regionUnder(e) { // the territory under the pointer, even when a marker sits on top of it
    var all = document.elementsFromPoint ? document.elementsFromPoint(e.clientX, e.clientY) : [e.target];
    for (var i = 0; i < all.length; i++) { var r = regionOf(all[i]); if (r && regionById[r]) return r; }
    return null;
  }
  function paintRegion(rid) { // gives the territory to the alliance on the brush; clicking one it already has frees it
    flushNudge();
    var before = snap(), cur = buildingTeams[rid];
    if (cur && cur[0] === paintId) delete buildingTeams[rid]; else buildingTeams[rid] = [paintId];
    commit(before);
  }
  function setPaint(id) { // territory picker mode for one alliance; the same alliance again, or Esc, ends it
    var next = id !== null && id === paintId ? null : id;
    if (next !== null) setAdding(false);
    paintId = next;
    stage.classList.toggle('adding', paintId !== null);
    syncHint();
    renderTeams();
  }
  function onClick(e) {
    if (paintId !== null) {
      if (!suppressClick) { var hit = regionUnder(e); if (hit) paintRegion(hit); }
      return;
    }
    if (addMode || suppressClick) return;
    var rid = regionOf(e.target);
    if (rid && regionById[rid]) openRegionEditor(rid);
    if (!(e.target.getAttribute && e.target.getAttribute('data-id'))) {
      selectedId = null;
      renderMarkers();
    }
  }

  function onDblClick(e) {
    if (addMode || (e.target.getAttribute && e.target.getAttribute('data-id'))) return;
    if (zoom >= ZOOM_MAX - 0.001) resetView(); else setZoom(zoom + 1, e.clientX, e.clientY);
  }

  /* ---------- editing ---------- */
  function place(pt, e) {
    flushNudge();
    if (addType === 'move') {
      if (!pending) {
        pending = { x: pt.x, y: pt.y, reg: snapTarget(pt, e) };
        drawDraft(pending, pt);
        drawSnap(pending.reg);
        syncHint();
        svg.addEventListener('pointermove', onDraftMove);
        return;
      }
      var a = pending, bReg = snapTarget(pt, e);
      if (sameSpot(bReg, a.reg)) bReg = null; // both ends on one building: keep the second where it was clicked
      if (!a.reg && !bReg && dist([a.x, a.y], [pt.x, pt.y]) < 14) pt = { x: clamp(a.x + 70), y: a.y };
      var ends = arrowEnds(a, a.reg, pt, bReg);
      var before = snap();
      addMarker({ type: 'move', x: ends.a.x, y: ends.a.y, x2: ends.b.x, y2: ends.b.y });
      stopAdding();
      commit(before);
      return;
    }
    var g = snapRegion(pt, e);
    if (g) pt = { x: g.anchor[0], y: g.anchor[1] };
    var b = snap();
    addMarker({ type: addType, x: pt.x, y: pt.y });
    stopAdding();
    commit(b);
  }
  function addMarker(props) {
    var count = markers.filter(function (m) { return m.type === props.type; }).length + 1;
    props.id = nextId++;
    if (props.type === 'move' && props.size === undefined) props.size = 0.6; // arrows start thin
    props.label = props.label !== undefined ? props.label : props.type === 'move' ? '' : TYPES[props.type].label + ' ' + count; // an arrow starts untagged
    markers.push(props);
    selectedId = props.id;
    return props;
  }
  function onDraftMove(e) {
    if (!pending) return;
    var pt = mapPoint(e), bReg = snapTarget(pt, e);
    if (sameSpot(bReg, pending.reg)) bReg = null;
    var ends = arrowEnds(pending, pending.reg, pt, bReg);
    drawDraft(ends.a, ends.b);
    drawSnap([pending.reg, bReg]);
  }
  function drawDraft(a, b) {
    gDraft.textContent = '';
    svgEl('line', { x1: a.x, y1: a.y, x2: b.x, y2: b.y, class: 'mgm-line mgm-draft', 'marker-end': 'url(#mgm-arrow)' }, gDraft);
  }
  function setAdding(on) {
    if (on && paintId !== null) { paintId = null; renderTeams(); }
    addMode = on;
    pending = null;
    gDraft.textContent = '';
    drawSnap(null);
    if (svg) svg.removeEventListener('pointermove', onDraftMove);
    stage.classList.toggle('adding', on);
    picking = false;
    syncAddButton();
    syncHint();
  }
  function syncAddButton() { // Add marker shows the type row, which stays until a marker is placed; Cancel closes it
    var active = addMode || picking;
    ui.add.setAttribute('aria-pressed', active ? 'true' : 'false');
    ui.add.textContent = active ? 'Cancel' : 'Add marker';
    ui.addRow.hidden = !active; // stays open while placing, so the type can still be changed before the click
  }
  function stopAdding() { setAdding(false); }
  function syncHint() {
    var t = TYPES[addType].label;
    if (paintId !== null) ui.hint.textContent = 'Assigning ' + (teamById(paintId) ? fullName(teamById(paintId)) : '') + ': click a territory to give it to this alliance, click it again to free it. Esc or the alliance again to stop.';
    else if (picking) ui.hint.textContent = 'Pick the marker type, then click the map.';
    else if (!addMode) ui.hint.textContent = 'Click a building to assign alliances. Drag markers to move them; click one to edit, duplicate or delete it.';
    else if (addType === 'move') ui.hint.textContent = pending ? 'Click the map to set where the movement ends.' : 'Click the map to set where the movement starts.';
    else ui.hint.textContent = 'Click the map to place a ' + t + ' marker. Esc cancels.';
  }

  /* ---------- snap to buildings and arrow-key nudging ---------- */
  function snapRegion(pt, e) { // the nearest building within reach, unless snapping is off or Alt is held
    if (!snapOn || (e && e.altKey)) return null;
    var best = null, bestD = SNAP_R;
    sites.forEach(function (g) {
      var d = dist([pt.x, pt.y], g.anchor);
      if (d <= bestD) { best = g; bestD = d; }
    });
    return best;
  }
  function snapTarget(pt, e) { // for arrow ends: a marker (e.g. one sitting on a building) wins over the building itself
    if (!snapOn || (e && e.altKey)) return null;
    var best = null, bestD = SNAP_R;
    markers.forEach(function (m) {
      if (m.type === 'move') return;
      var d = dist([pt.x, pt.y], [m.x, m.y]);
      if (d <= bestD) { best = { anchor: [m.x, m.y] }; bestD = d; }
    });
    return best || snapRegion(pt, e);
  }
  function sameSpot(a, b) { return !!a && !!b && a.anchor[0] === b.anchor[0] && a.anchor[1] === b.anchor[1]; }
  function drawSnap(g) { // a dashed ring on each building a marker (or an arrow end) would snap to; g is one building or a list
    if (!gSnap) return;
    gSnap.textContent = '';
    [].concat(g).forEach(function (r) {
      if (r) svgEl('circle', { cx: r.anchor[0], cy: r.anchor[1], r: SNAP_R * 0.9, class: 'mgm-snap-ring' }, gSnap);
    });
  }
  /* an arrow that snaps to a building stops ARROW_GAP short of its centre, on the side facing the other end, so the arrowhead
     and the building's marker stay visible */
  function edgePoint(g, toward) {
    var dx = toward.x - g.anchor[0], dy = toward.y - g.anchor[1], d = Math.hypot(dx, dy) || 1;
    return { x: clamp(g.anchor[0] + dx / d * ARROW_GAP), y: clamp(g.anchor[1] + dy / d * ARROW_GAP) };
  }
  function arrowEnds(a, aReg, b, bReg) { // the two ends of an arrow from a to b, either of which may sit on a building
    var ac = aReg ? { x: aReg.anchor[0], y: aReg.anchor[1] } : a, bc = bReg ? { x: bReg.anchor[0], y: bReg.anchor[1] } : b;
    return { a: aReg ? edgePoint(aReg, bc) : { x: a.x, y: a.y }, b: bReg ? edgePoint(bReg, ac) : { x: b.x, y: b.y } };
  }
  function onSnapHover(e) {
    if (drag || pending) return; // while an arrow is half drawn, onDraftMove shows the rings
    drawSnap(addMode ? (addType === 'move' ? snapTarget : snapRegion)(mapPoint(e), e) : null);
  }
  function setSnap(on) {
    snapOn = on;
    ui.snap.setAttribute('aria-pressed', on ? 'true' : 'false');
    ui.snap.title = 'Snap to buildings: ' + (on ? 'on' : 'off') + ' (hold Alt to place freely)';
    try { localStorage.setItem('svs-snap', on ? '1' : '0'); } catch (err) { /* the toggle still works */ }
  }
  function nudgeSelected(e) { // arrow keys move the selected marker; a burst of presses is one undo step
    var m = find(selectedId);
    if (!m) return;
    var step = e.shiftKey ? NUDGE_BIG : NUDGE;
    var dx = e.key === 'ArrowLeft' ? -step : e.key === 'ArrowRight' ? step : 0;
    var dy = e.key === 'ArrowUp' ? -step : e.key === 'ArrowDown' ? step : 0;
    if (!nudgeState) nudgeState = { before: snap() };
    if (m.type === 'move') { // keep both ends on the map
      dx = Math.max(-Math.min(m.x, m.x2), Math.min(size - Math.max(m.x, m.x2), dx));
      dy = Math.max(-Math.min(m.y, m.y2), Math.min(size - Math.max(m.y, m.y2), dy));
      m.x2 += dx; m.y2 += dy;
    }
    m.x = clamp(m.x + dx);
    m.y = clamp(m.y + dy);
    renderMarkers();
    clearTimeout(nudgeTimer);
    nudgeTimer = setTimeout(flushNudge, 600);
  }
  function flushNudge() {
    clearTimeout(nudgeTimer);
    if (!nudgeState) return;
    var before = nudgeState.before;
    nudgeState = null;
    commit(before);
  }

  function deleteSelected() {
    flushNudge();
    if (selectedId === null) return;
    var before = snap();
    markers = markers.filter(function (m) { return m.id !== selectedId; });
    selectedId = null;
    commit(before);
  }
  function duplicateSelected() {
    flushNudge();
    var m = find(selectedId);
    if (!m) return;
    var before = snap();
    var copy = JSON.parse(JSON.stringify(m));
    copy.x = clamp(copy.x + 28); copy.y = clamp(copy.y + 28);
    if (copy.type === 'move') { copy.x2 = clamp(copy.x2 + 28); copy.y2 = clamp(copy.y2 + 28); }
    copy.id = nextId++;
    markers.push(copy);
    selectedId = copy.id;
    commit(before);
  }
  function clearAll() {
    flushNudge();
    if (!markers.length && !Object.keys(buildingTeams).length) return;
    var before = snap();
    markers = [];
    buildingTeams = {};
    selectedId = null;
    commit(before);
  }

  /* ---------- sample plan ---------- */
  var SAMPLE_NOTE = 'Sample plan: three alliances fan out from the start, each rallying along its own chain of Posts and holding the nearest temple, oracle and bastion. Everyone meets at the Ziggurat in the centre.';
  /* Laid out from the chosen corner, by distance, so it works for every start. */
  function samplePlan() {
    var home = zoneRegion(zone), at = home.anchor, before = snap();
    var segment = function (from, to) { // an arrow between two anchors, trimmed so it clears the markers at each end
      var d = dist(from, to), k = 18 / d;
      addMarker({ type: 'move', x: from[0] + (to[0] - from[0]) * k, y: from[1] + (to[1] - from[1]) * k,
                  x2: to[0] - (to[0] - from[0]) * k, y2: to[1] - (to[1] - from[1]) * k, label: '' });
    };
    markers = [];
    buildingTeams = {};
    if (!teams.length) DEFAULT_TEAMS.forEach(function (d, i) { var t = cleanTeam(d, i); t.id = nextId++; teams.push(t); });
    var near = regions.filter(function (g) { return !g.start; })
      .sort(function (a, b) { return dist(a.anchor, at) - dist(b.anchor, at); });
    var ofType = function (type, n) { return near.filter(function (g) { return g.type === type; }).slice(0, n); };
    var pin = function (type, g, label, list) {
      var m = addMarker({ type: type, x: g.anchor[0], y: g.anchor[1], label: label });
      if (list && list.length) m.teams = list.map(function (x) { return x.id; });
      return m;
    };
    var posts = ofType('post', 6), routed = {};
    teams.slice(0, 3).forEach(function (t, i) { // each alliance rallies along two Posts
      var prev = at;
      posts.slice(i * 2, i * 2 + 2).forEach(function (g) {
        routed[g.id] = true;
        segment(prev, g.anchor);
        pin('rally', g, '', [t]);
        prev = g.anchor;
      });
    });
    ['temple', 'oracle', 'bastion', 'tree'].forEach(function (type, i) { // the nearest of each kind is held by one alliance
      var g = ofType(type, 1)[0], t = teams[i % teams.length];
      if (g && t) buildingTeams[g.id] = [t.id];
    });
    var bastion = ofType('bastion', 1)[0];
    if (bastion) pin('reinforce', bastion, 'Hold', teams.slice(0, 1));
    var centre = regions.filter(function (g) { return g.type === 'ziggurat'; })[0];
    if (centre) {
      segment(posts.length ? posts[posts.length - 1].anchor : at, centre.anchor);
      pin('rally', centre, 'Final push', teams);
      pin('intercept', { anchor: [(at[0] + centre.anchor[0]) / 2, (at[1] + centre.anchor[1]) / 2] }, 'Cut off', teams.slice(0, 1));
    }
    ui.note.value = SAMPLE_NOTE;
    syncNoteCount();
    selectedId = null;
    commit(before);
  }

  /* ---------- side panel ---------- */
  function syncButtons() {
    ui.undo.disabled = !undoStack.length;
    ui.redo.disabled = !redoStack.length;
    ui.clear.disabled = !markers.length && !Object.keys(buildingTeams).length;
    ui.zoomIn.disabled = zoom >= ZOOM_MAX - 0.001;
    ui.zoomOut.disabled = zoom <= ZOOM_MIN + 0.001;
    ui.reset.disabled = zoom <= ZOOM_MIN + 0.001 && !stage.scrollLeft && !stage.scrollTop;
  }
  function syncTypes() {
    Array.prototype.forEach.call(ui.types.children, function (b) {
      var on = b.dataset.type === addType;
      b.setAttribute('aria-checked', on ? 'true' : 'false');
      b.classList.toggle('on', on);
    });
  }
  function typeButton(key, onClick, iconOnly) { // iconOnly: just the icon, named by its tooltip and aria-label
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'mgm-type';
    b.dataset.type = key;
    b.setAttribute('role', 'radio');
    var g = document.createElement('span');
    g.className = 'mgm-type-glyph';
    g.style.color = TYPES[key].color;
    if (TYPES[key].path) g.innerHTML = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="' + TYPES[key].path + '" fill="currentColor"/></svg>';
    else g.textContent = TYPES[key].glyph;
    b.appendChild(g);
    if (iconOnly) { b.title = TYPES[key].label; b.setAttribute('aria-label', TYPES[key].label); }
    else b.appendChild(document.createTextNode(TYPES[key].label));
    b.addEventListener('click', onClick);
    return b;
  }
  /* Add marker: opens a row of types, then click the map; pressing the button again cancels */
  function openAddDialog() {
    if (addMode || picking) { setAdding(false); return; }
    picking = true;
    syncTypes();
    syncAddButton();
    syncHint();
  }
  function buildTypeControls() {
    TYPE_ORDER.forEach(function (key) {
      ui.types.appendChild(typeButton(key, function () {
        addType = key;
        syncTypes();
        setAdding(true);
      }, true));
      ui.edTypes.appendChild(typeButton(key, function () { ed.type = key; markEditorType(); }));
    });
    syncTypes();
  }

  /* ---------- marker editor (popup) ---------- */
  function markEditorType() {
    Array.prototype.forEach.call(ui.edTypes.children, function (b) {
      var on = b.dataset.type === ed.type;
      b.setAttribute('aria-checked', on ? 'true' : 'false');
      b.classList.toggle('on', on);
    });
    ui.edTeams.hidden = ed.type === 'move'; // an arrow has no alliance
  }
  /* the Alliances section: one checkbox per alliance, so a marker or building can carry several */
  function fillTeams(ids, single) { // single: a territory takes one alliance, so the boxes are radio buttons
    ui.edTeamList.textContent = '';
    ui.edNoTeams.hidden = teams.length > 0;
    teams.forEach(function (t) {
      var row = document.createElement('label');
      row.className = 'mgm-check';
      var box = document.createElement('input');
      box.type = single ? 'radio' : 'checkbox';
      box.name = 'mgm-ed-alliance';
      box.value = t.id;
      box.checked = (ids || []).indexOf(t.id) >= 0;
      var dot = document.createElement('i');
      dot.className = 'mgm-dot';
      dot.style.background = t.color;
      var name = document.createElement('span');
      name.textContent = fullName(t);
      row.appendChild(box);
      row.appendChild(dot);
      row.appendChild(name);
      ui.edTeamList.appendChild(row);
    });
  }
  function readTeams() {
    return Array.prototype.filter.call(ui.edTeamList.querySelectorAll('input'), function (b) { return b.checked; })
      .map(function (b) { return +b.value; });
  }
  function openEditor(id) {
    flushNudge();
    var m = find(id);
    if (!m || !ui.dlg.showModal) return;
    ed = { id: id, region: null, before: snap(), type: m.type };
    ui.edTitle.textContent = 'Edit marker';
    ui.edEyebrow.textContent = 'TACTICAL MARKER';
    ui.edSave.textContent = 'Save marker';
    ui.edMarker.hidden = false;
    ui.edDup.hidden = false;
    ui.edDel.textContent = 'Delete';
    ui.edLabel.value = m.label || '';
    ui.edSize.value = m.size || 1;
    ui.edSizeVal.textContent = Math.round((m.size || 1) * 100) + '%';
    fillTeams(m.teams, false);
    markEditorType();
    ui.dlg.showModal();
    ui.edLabel.select();
  }
  function openRegionEditor(rid) {
    flushNudge(); // the alliances on a building
    var g = regionById[rid];
    if (!g || !ui.dlg.showModal) return;
    ed = { id: null, region: rid, before: snap(), type: g.type };
    ui.edTitle.textContent = g.start ? g.startName + ' start' : g.name;
    ui.edEyebrow.textContent = 'ASSIGN TERRITORY';
    ui.edSave.textContent = 'Save';
    ui.edMarker.hidden = true;
    ui.edDup.hidden = true;
    ui.edDel.textContent = 'Clear';
    fillTeams(buildingTeams[rid], true);
    ui.edTeams.hidden = false;
    ui.dlg.showModal();
  }
  function closeEditor() { if (ui.dlg.open) ui.dlg.close(); }
  function saveEditor() {
    if (ed && ed.region) {
      var ids = readTeams().slice(0, 1), before0 = ed.before, rid = ed.region;
      if (ids.length) buildingTeams[rid] = ids; else delete buildingTeams[rid];
      closeEditor();
      commit(before0);
      return;
    }
    var m = ed && find(ed.id);
    if (!m) { closeEditor(); return; }
    var next = ed.type, before = ed.before, old = m.type;
    var oldDefault = (old === 'move' && !m.label) || m.label === TYPES[old].label || new RegExp('^' + TYPES[old].label + ' \\d+$').test(m.label || '');
    if (next === 'move' && old !== 'move') { m.x2 = clamp(m.x + 70); m.y2 = m.y; }
    if (next !== 'move' && old === 'move') { delete m.x2; delete m.y2; }
    m.type = next;
    m.size = +ui.edSize.value;
    // an untouched default tag follows the new type (none for an arrow); a tag the user cleared stays empty
    var typed = ui.edLabel.value;
    m.label = typed === (m.label || '') && oldDefault && next !== old ? (next === 'move' ? '' : TYPES[next].label) : typed;
    var ids2 = next === 'move' ? [] : readTeams();
    if (ids2.length) m.teams = ids2; else delete m.teams;
    closeEditor();
    commit(before);
  }
  function clearFromEditor() {
    if (ed && ed.region) {
      var before = ed.before;
      delete buildingTeams[ed.region];
      closeEditor();
      commit(before);
    } else {
      closeEditor();
      deleteSelected();
    }
  }

  /* ---------- alliance editor (popup) ---------- */
  var tm = null; // { id (null for a new alliance), before, color }
  function pickColor(color, fromHex) {
    tm.color = color;
    Array.prototype.forEach.call(ui.tmColors.querySelectorAll('button[data-color]'), function (b) {
      var on = b.dataset.color === color;
      b.setAttribute('aria-checked', on ? 'true' : 'false');
      b.classList.toggle('on', on);
    });
    var custom = TEAM_COLORS.indexOf(color) < 0; // the rainbow swatch turns into the chosen colour once it is not a palette one
    ui.tmCustomSwatch.classList.toggle('on', custom);
    ui.tmCustomSwatch.style.background = custom ? color : '';
    ui.tmColorPick.value = color;
    if (!fromHex) ui.tmHex.value = color; // while typing a hex code the field is left alone
    ui.tmHex.setAttribute('aria-invalid', 'false');
  }
  function normalizeHex(text) { // "#abc", "abc", "#AABBCC" -> "#aabbcc"; null when it is not a colour
    var m = /^#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$/.exec(String(text).trim());
    if (!m) return null;
    var h = m[1].toLowerCase();
    if (h.length === 3) h = h.charAt(0) + h.charAt(0) + h.charAt(1) + h.charAt(1) + h.charAt(2) + h.charAt(2);
    return '#' + h;
  }
  function inkFor(hex) { // dark text on a light alliance colour, white on a dark one
    var n = parseInt(String(hex).slice(1), 16), r = n >> 16 & 255, g = n >> 8 & 255, b = n & 255;
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255 > 0.58 ? '#10160f' : '#ffffff';
  }
  function buildTeamControls() {
    TEAM_COLORS.forEach(function (c) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'mgm-swatch';
      b.dataset.color = c;
      b.style.background = c;
      b.setAttribute('role', 'radio');
      b.setAttribute('aria-label', 'Colour ' + c);
      b.addEventListener('click', function () { pickColor(c); });
      ui.tmColors.insertBefore(b, ui.tmCustomSwatch);
    });
    ui.tmColorPick.addEventListener('input', function () { if (tm) pickColor(ui.tmColorPick.value); });
    ui.tmHex.addEventListener('input', function () {
      var hex = normalizeHex(ui.tmHex.value);
      if (hex && tm) pickColor(hex, true);
      else ui.tmHex.setAttribute('aria-invalid', ui.tmHex.value.trim() ? 'true' : 'false');
    });
    ui.tmHex.addEventListener('blur', function () { if (tm) ui.tmHex.value = tm.color; });
  }
  function openTeamEditor(id) {
    if (!ui.tmDlg.showModal) return;
    var t = id === null ? null : teamById(id);
    if (id !== null && !t) return;
    if (!t && teams.length >= TEAMS_MAX) return;
    tm = { id: id, before: snap(), color: t ? t.color : teamColor(teams.length) };
    ui.tmTitle.textContent = t ? 'Edit alliance' : 'New alliance';
    ui.tmTag.value = t ? t.tag : '';
    ui.tmName.value = t ? t.name : '';
    ui.tmNote.value = t ? t.note : '';
    ui.tmDel.hidden = !t;
    pickColor(tm.color);
    ui.tmDlg.showModal();
    ui.tmName.focus();
  }
  function saveTeam() {
    if (!tm) return;
    var before = tm.before;
    var c = cleanTeam({ tag: ui.tmTag.value, name: ui.tmName.value, color: tm.color, note: ui.tmNote.value }, tm.id === null ? teams.length : teams.indexOf(teamById(tm.id)));
    if (tm.id === null) { c.id = nextId++; teams.push(c); }
    else {
      var t = teamById(tm.id);
      if (t) { t.tag = c.tag; t.name = c.name; t.color = c.color; t.note = c.note; }
    }
    ui.tmDlg.close();
    commit(before);
  }
  function deleteTeam() {
    if (!tm || tm.id === null) return;
    var before = tm.before, id = tm.id;
    removeTeam(id);
    ui.tmDlg.close();
    commit(before);
  }
  function removeTeam(id) {
    teams = teams.filter(function (t) { return t.id !== id; });
    markers.forEach(function (m) {
      if (!m.teams) return;
      m.teams = m.teams.filter(function (x) { return x !== id; });
      if (!m.teams.length) delete m.teams;
    });
    Object.keys(buildingTeams).forEach(function (k) {
      buildingTeams[k] = buildingTeams[k].filter(function (x) { return x !== id; });
      if (!buildingTeams[k].length) delete buildingTeams[k];
    });
  }
  function clearTeams() { // every alliance and where it was sent; undo brings them back
    if (!teams.length) return;
    var before = snap();
    teams.slice().forEach(function (t) { removeTeam(t.id); });
    commit(before);
  }
  function seedTeams() { // Alpha, Bravo and Charlie as a starting set
    if (teams.length) return;
    var before = snap();
    DEFAULT_TEAMS.forEach(function (d, i) {
      var t = cleanTeam(d, i);
      t.id = nextId++;
      teams.push(t);
    });
    commit(before);
  }

  /* ---------- alliances card ---------- */
  function targetsOf(teamId) { // names of the markers and buildings an alliance is assigned to
    var out = [];
    sites.forEach(function (g) { if ((buildingTeams[g.id] || []).indexOf(teamId) >= 0) out.push(g.name); });
    markers.forEach(function (m) { if ((m.teams || []).indexOf(teamId) >= 0) out.push(m.label || TYPES[m.type].label); });
    return out;
  }
  function teamData() {
    return { teams: teams.map(function (t) { return { team: t, targets: targetsOf(t.id) }; }) };
  }
  function renderTeams() {
    if (!ui.teams) return;
    ui.teams.textContent = '';
    if (!teams.length) {
      var p = document.createElement('p');
      p.className = 'mgm-muted';
      p.textContent = 'No alliances yet. Add the alliances of your server, then click one and click territories on the map to assign them.';
      ui.teams.appendChild(p);
    }
    teamData().teams.forEach(function (it) {
      var wrapRow = document.createElement('div');
      wrapRow.className = 'mgm-sum-wrap';
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'mgm-sum-row' + (it.team.id === paintId ? ' on' : '');
      b.title = it.team.id === paintId ? 'Stop assigning territories' : 'Assign territories to this alliance: click it, then click territories on the map';
      b.setAttribute('aria-pressed', it.team.id === paintId ? 'true' : 'false');
      var top = document.createElement('strong');
      var dot = document.createElement('i');
      dot.className = 'mgm-dot';
      dot.style.background = it.team.color;
      top.appendChild(dot);
      top.appendChild(document.createTextNode(fullName(it.team) + (it.targets.length ? ' · ' + it.targets.length + (it.targets.length === 1 ? ' target' : ' targets') : '')));
      b.appendChild(top);
      if (it.team.note) {
        var span = document.createElement('span');
        span.textContent = it.team.note;
        b.appendChild(span);
      }
      b.addEventListener('click', function () { setPaint(it.team.id); });
      var edit = document.createElement('button');
      edit.type = 'button';
      edit.className = 'mgm-btn mgm-sum-edit';
      edit.textContent = 'Edit';
      edit.setAttribute('aria-label', 'Edit ' + fullName(it.team));
      edit.addEventListener('click', function () { openTeamEditor(it.team.id); });
      wrapRow.appendChild(b);
      wrapRow.appendChild(edit);
      ui.teams.appendChild(wrapRow);
    });
    ui.teamAdd.disabled = teams.length >= TEAMS_MAX;
    ui.teamSeed.hidden = teams.length > 0;
    ui.teamClear.hidden = !teams.length;
  }

  /* zoom around a client point (default: the middle of the visible map) */
  function setZoom(next, ax, ay) {
    next = Math.max(ZOOM_MIN, Math.min(ZOOM_MAX, next));
    var sr = stage.getBoundingClientRect();
    var px = (ax === undefined ? sr.left + stage.clientWidth / 2 : ax) - sr.left;
    var py = (ay === undefined ? sr.top + stage.clientHeight / 2 : ay) - sr.top;
    var fx = (stage.scrollLeft + px) / view.offsetWidth;
    var fy = (stage.scrollTop + py) / view.offsetHeight;
    zoom = next;
    view.style.width = zoom * 100 + '%';
    stage.scrollLeft = fx * view.offsetWidth - px;
    stage.scrollTop = fy * view.offsetHeight - py;
    stage.classList.toggle('zoomed', zoom > ZOOM_MIN);
    syncButtons();
  }
  function resetView() {
    setZoom(ZOOM_MIN);
    stage.scrollLeft = 0;
    stage.scrollTop = 0;
    syncButtons();
  }

  /* full screen: a fixed overlay (covers the nav, works where the Fullscreen API doesn't) plus real fullscreen when available */
  function setFull(on) {
    ui.layout.classList.toggle('full', on);
    document.documentElement.classList.toggle('mgm-noscroll', on);
    // the legend sits under the map, or at the top of the side panel in full screen where the map takes the whole height
    if (on) ui.side.insertBefore(ui.legend, ui.side.firstChild);
    else ui.stageWrap.parentNode.insertBefore(ui.legend, ui.stageWrap.nextSibling);
    ui.full.setAttribute('aria-pressed', on ? 'true' : 'false');
    ui.full.setAttribute('aria-label', on ? 'Exit full screen' : 'Full screen');
    ui.full.title = on ? 'Exit full screen' : 'Full screen';
    var real = document.fullscreenElement === ui.layout;
    try {
      if (on && !real && ui.layout.requestFullscreen) ui.layout.requestFullscreen().catch(function () {});
      else if (!on && real) document.exitFullscreen();
    } catch (e) { /* the overlay alone is enough */ }
    setZoom(zoom);
  }
  function isFull() { return ui.layout.classList.contains('full'); }

  function setZone(choice) {
    zoneChoice = choice;
    zone = choice === 'random' ? Object.keys(ZONES)[Math.floor(Math.random() * 4)] : choice;
    ui.zone.value = choice;
    if (svg) renderStart();
    saveDraft();
  }

  function bindControls() {
    ui.add.addEventListener('click', openAddDialog);
    ui.undo.addEventListener('click', undo);
    ui.redo.addEventListener('click', redo);
    ui.zoomIn.addEventListener('click', function () { setZoom(zoom + ZOOM_STEP); });
    ui.zoomOut.addEventListener('click', function () { setZoom(zoom - ZOOM_STEP); });
    ui.reset.addEventListener('click', resetView);
    try { setSnap(localStorage.getItem('svs-snap') !== '0'); } catch (err) { setSnap(true); }
    ui.snap.addEventListener('click', function () { setSnap(!snapOn); });
    try { setNames(localStorage.getItem('svs-names') === '1'); } catch (err) { setNames(false); }
    ui.names.addEventListener('click', function () { setNames(!namesOn); });
    stage.addEventListener('scroll', syncButtons);
    stage.addEventListener('wheel', function (e) { // Ctrl/Cmd + wheel (or a trackpad pinch) zooms around the cursor
      if (!e.ctrlKey && !e.metaKey) return;
      e.preventDefault();
      setZoom(zoom * (e.deltaY < 0 ? 1.15 : 1 / 1.15), e.clientX, e.clientY);
    }, { passive: false });
    ui.sample.addEventListener('click', samplePlan);
    ui.clear.addEventListener('click', clearAll);
    ui.full.addEventListener('click', function () { setFull(!isFull()); });
    document.addEventListener('fullscreenchange', function () {
      if (!document.fullscreenElement && isFull()) setFull(false); // the browser's own Esc / exit
    });
    ui.form.addEventListener('submit', function (e) { e.preventDefault(); saveEditor(); });
    ui.edCancel.addEventListener('click', closeEditor);
    ui.edX.addEventListener('click', closeEditor);
    ui.edDel.addEventListener('click', clearFromEditor);
    ui.helpOpen.addEventListener('click', function () { if (ui.helpDlg.showModal) ui.helpDlg.showModal(); });
    ui.helpX.addEventListener('click', function () { ui.helpDlg.close(); });
    ui.helpDlg.addEventListener('click', function (e) { if (e.target === ui.helpDlg) ui.helpDlg.close(); });
    ui.teamAdd.addEventListener('click', function () { openTeamEditor(null); });
    ui.teamSeed.addEventListener('click', seedTeams);
    ui.teamClear.addEventListener('click', clearTeams);
    ui.tmForm.addEventListener('submit', function (e) { e.preventDefault(); saveTeam(); });
    ui.tmCancel.addEventListener('click', function () { ui.tmDlg.close(); });
    ui.tmX.addEventListener('click', function () { ui.tmDlg.close(); });
    ui.tmDel.addEventListener('click', deleteTeam);
    ui.tmDlg.addEventListener('close', function () { tm = null; });
    ui.tmDlg.addEventListener('click', function (e) { if (e.target === ui.tmDlg) ui.tmDlg.close(); });
    ui.edDup.addEventListener('click', function () { closeEditor(); duplicateSelected(); });
    ui.edSize.addEventListener('input', function () { ui.edSizeVal.textContent = Math.round(ui.edSize.value * 100) + '%'; });
    ui.dlg.addEventListener('close', function () { ed = null; });
    ui.dlg.addEventListener('click', function (e) { if (e.target === ui.dlg) closeEditor(); }); // the backdrop
    ui.title.addEventListener('input', saveDraft);
    ui.note.addEventListener('input', function () { // maxlength stops typing; this also covers pasted text on browsers that let it through
      if (ui.note.value.length > NOTE_PLAN_MAX) ui.note.value = ui.note.value.slice(0, NOTE_PLAN_MAX);
      syncNoteCount();
      saveDraft();
    });
    ui.zone.addEventListener('change', function () { setZone(ui.zone.value); });

    document.addEventListener('keydown', function (e) {
      if (ui.dlg.open || ui.tmDlg.open || ui.helpDlg.open) return; // the dialogs handle their own keys
      var typing = /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName);
      if (!typing && e.key === '?') { e.preventDefault(); if (ui.helpDlg.showModal) ui.helpDlg.showModal(); return; }
      if (e.key === 'Escape') {
        if (paintId !== null) setPaint(null);
        else if (addMode || picking) stopAdding();
        else if (isFull()) setFull(false);
        else if (selectedId !== null) { selectedId = null; renderMarkers(); }
      } else if (!typing && (e.key === 'Delete' || e.key === 'Backspace')) {
        if (selectedId !== null) { e.preventDefault(); deleteSelected(); }
      } else if (!typing && (e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z') {
        e.preventDefault();
        if (e.shiftKey) redo(); else undo();
      } else if (!typing && (e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'y') {
        e.preventDefault();
        redo();
      } else if (!typing && selectedId !== null && /^Arrow(Left|Right|Up|Down)$/.test(e.key)) {
        e.preventDefault();
        nudgeSelected(e);
      }
    });
  }

  /* ---------- compact form for share links ----------
     Arrays instead of objects, alliance and type indexes instead of ids, whole-number coordinates and no default values, so a link
     stays short. unpackPlan() returns the shape sanitizePlan() takes (ids are renumbered), so everything still gets validated.
     Only values that are certain defaults are trimmed from the end of a row (empty text, size 1 and an empty alliance list in
     the last places): a value that merely looks like a default, such as a colour index of 0, always stays. */
  function trimTail(a, required) {
    while (a.length > required) {
      var v = a[a.length - 1];
      if (v === '' || v === 1 || (Array.isArray(v) && !v.length)) a.pop(); else break;
    }
    return a;
  }
  function packPlan(p) {
    var tix = {}, whole = Math.round;
    p.teams.forEach(function (t, i) { tix[t.id] = i; });
    var idxs = function (ids) { return (ids || []).map(function (id) { return tix[id]; }).filter(function (i) { return i !== undefined; }); };
    var out = { v: 4 };
    if (p.title !== DEFAULT_TITLE) out.t = p.title;
    if (p.note) out.n = p.note;
    out.z = p.zoneChoice === p.zone ? p.zone : [p.zoneChoice, p.zone];
    if (p.teams.length) {
      out.T = p.teams.map(function (t) {
        var ci = TEAM_COLORS.indexOf(t.color);
        return trimTail([t.tag || '', t.name, ci >= 0 ? ci : t.color, t.note || ''], 3);
      });
    }
    if (p.markers.length) {
      out.M = p.markers.map(function (m) {
        var size = Math.round((m.size || 1) * 10) / 10, ti = TYPE_ORDER.indexOf(m.type);
        if (m.type === 'move') return trimTail([ti, whole(m.x), whole(m.y), whole(m.x2), whole(m.y2), m.label || '', size], 5);
        return trimTail([ti, whole(m.x), whole(m.y), m.label || '', size, idxs(m.teams)], 3);
      });
    }
    var bt = {};
    Object.keys(p.buildingTeams).forEach(function (k) { var l = idxs(p.buildingTeams[k]); if (l.length) bt[k] = l; });
    if (Object.keys(bt).length) out.B = bt;
    return out;
  }
  function unpackPlan(o) {
    if (!o || typeof o !== 'object' || o.v !== 4) return null;
    var ids = function (list) { return (Array.isArray(list) ? list : []).map(function (i) { return +i + 1; }); };
    var z = Array.isArray(o.z) ? o.z : [o.z, o.z];
    var tlist = (Array.isArray(o.T) ? o.T : []).map(function (a, i) {
      a = Array.isArray(a) ? a : [];
      return { id: i + 1, tag: a[0] || '', name: a[1], color: typeof a[2] === 'number' ? TEAM_COLORS[a[2]] : a[2], note: a[3] || '' };
    });
    var mlist = (Array.isArray(o.M) ? o.M : []).map(function (a, i) {
      a = Array.isArray(a) ? a : [];
      var m = { id: i + 1, type: TYPE_ORDER[a[0]], x: a[1], y: a[2] };
      if (m.type === 'move') { m.x2 = a[3]; m.y2 = a[4]; m.label = a[5] || ''; m.size = a[6] === undefined ? 1 : a[6]; }
      else { m.label = a[3] || ''; m.size = a[4] === undefined ? 1 : a[4]; m.teams = ids(a[5]); }
      return m;
    });
    var bt = {};
    if (o.B && typeof o.B === 'object') Object.keys(o.B).forEach(function (k) { bt[k] = ids(o.B[k]); });
    return {
      title: o.t === undefined ? DEFAULT_TITLE : o.t, note: o.n || '', zoneChoice: z[0], zone: z[1],
      markers: mlist, teams: tlist, buildingTeams: bt, nextId: Math.max(mlist.length, tlist.length) + 1
    };
  }

  /* ---------- plan files and plan management (the buttons live in svs-io.js, which talks to this through window.SVS) ---------- */
  function freshTitle() { // "Plan 2", "Plan 3"... the first one no plan uses
    var used = {};
    planIds.forEach(function (id) { used[(meta[id] || {}).title] = true; });
    for (var n = planIds.length + 1; ; n++) if (!used['Plan ' + n]) return 'Plan ' + n;
  }
  function dropPlan(id) {
    planIds = planIds.filter(function (x) { return x !== id; });
    delete meta[id];
    delete histories[id];
    try { localStorage.removeItem(PLAN_PREFIX + id); } catch (e) { /* nothing to clean up */ }
  }
  function leavePlan() { // keep the open plan's text and undo history before another one takes the board
    if (!planId) return;
    flushNudge();
    saveDraft();
    histories[planId] = { u: undoStack, r: redoStack };
  }
  function showPlan(p, id) { // puts plan p on the board as the open plan
    flushNudge();
    stopAdding();
    paintId = null;
    stage.classList.toggle('adding', false);
    planId = id;
    applyPlan(p);
    var h = histories[id];
    undoStack = h ? h.u : [];
    redoStack = h ? h.r : [];
    writeIndex();
    changed();
  }
  function switchPlan(id) {
    if (id === planId || planIds.indexOf(id) < 0) return false;
    var p = readPlan(id);
    if (!p) { dropPlan(id); writeIndex(); notifyPlans(); return false; } // its data is gone: forget it
    leavePlan();
    showPlan(p, id);
    return true;
  }
  function startPlan(plan) { // a new plan (already validated), opened at once; false at the cap
    if (planIds.length >= PLANS_MAX) return false;
    leavePlan();
    var id = newPlanId();
    planIds.push(id);
    showPlan(plan, id);
    return true;
  }
  function createPlan() { // empty, but with the alliances of the plan you are on: a roster rarely changes between plans
    return startPlan(sanitizePlan({
      title: freshTitle(), note: '', zoneChoice: zoneChoice, zone: zone, markers: [], teams: JSON.parse(JSON.stringify(teams)), buildingTeams: {}, nextId: nextId
    }));
  }
  function duplicatePlan() {
    var copy = JSON.parse(JSON.stringify(currentPlan()));
    copy.title = (copy.title + ' copy').slice(0, 40);
    return startPlan(sanitizePlan(copy));
  }
  function removePlan(id) {
    var at = planIds.indexOf(id);
    if (at < 0) return false;
    var wasOpen = id === planId;
    dropPlan(id);
    if (!planIds.length) { // the last plan is swapped for a fresh sample, so there is always one
      planId = newPlanId();
      planIds = [planId];
      applyPlan(sanitizePlan({ markers: [], zoneChoice: 'random', zone: 'nw' }));
      setZone('random');
      samplePlan();
      undoStack = []; redoStack = [];
      writeIndex();
      syncButtons();
    } else if (wasOpen) {
      var next = planIds[Math.min(at, planIds.length - 1)];
      showPlan(readPlan(next) || sanitizePlan({ markers: [] }), next);
    } else {
      writeIndex();
    }
    notifyPlans();
    return true;
  }

  window.SVS = {
    ready: false,
    plan: currentPlan,
    sanitizePlan: sanitizePlan,
    pack: function () { return packPlan(currentPlan()); },
    packPlan: packPlan,
    unpack: unpackPlan,
    plans: {
      list: function () { return planIds.map(function (id) { var m = meta[id] || {}; return { id: id, title: m.title || 'Plan', markers: m.markers || 0 }; }); },
      currentId: function () { return planId; }, max: PLANS_MAX,
      switchTo: switchPlan, create: createPlan, duplicate: duplicatePlan, add: startPlan, remove: removePlan
    },
    summary: teamData,
    fullName: fullName,
    shortName: shortName,
    planSteps: planSteps,
    state: function () {
      return {
        size: size, regions: regions, sites: sites, areas: areas, zone: zone, zoneName: ZONES[zone], note: ui.note.value.trim(), markers: markers, teams: teams, buildingTeams: buildingTeams,
        types: TYPES, iconWidth: iconW, title: ui.title.value
      };
    }
  };
  function markReady() {
    window.SVS.ready = true;
    document.dispatchEvent(new CustomEvent('svs:ready'));
  }

  /* ---------- start ---------- */
  buildTypeControls();
  buildTeamControls();
  bindControls();
  syncButtons();

  fetch(stage.dataset.regions)
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (data) {
      var draft = loadPlans();
      if (draft && data.regions.some(function (g) { return g.start === draft.zone; })) {
        build(data);
        applyPlan(draft);
        writeIndex();
        changed();
      } else {
        planId = newPlanId();
        planIds.push(planId);
        writeIndex();
        build(data);
        setZone('random');
        samplePlan();
        undoStack = [];
        syncButtons();
      }
      markReady();
    })
    .catch(function () {
      view.innerHTML = '<p class="mgm-loading">The map could not be loaded. Try refreshing the page.</p>';
    });
})();
