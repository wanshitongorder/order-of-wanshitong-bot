/* MGM planner (/mgm): map, buildings and a marker toolkit. Client-only; the draft lives in localStorage. */
(function () {
  'use strict';

  var NS = 'http://www.w3.org/2000/svg';
  var DRAFT_KEY = 'mgm-demo-draft-v1';
  var ZOOM_MIN = 1, ZOOM_MAX = 4, ZOOM_STEP = 0.5;
  var ICON = { vault: 64, post: 44, tower: 26 }; // building icon width in map units (the PNGs are 280x300)

  var SHIELD = 'M12 2L20 5V11C20 16 16.5 20 12 22C7.5 20 4 16 4 11V5Z'; // 24x24 icons for the types drawn as shapes
  var SWORDS = 'M20.13 3.87L19.07 7.76L11.86 14.97L9.03 12.14L16.24 4.93ZM6.2 9.31L14.69 17.8L12.85 19.64L4.36 11.15ZM7.83 14.62L9.38 16.17L6.41 19.14L4.86 17.59ZM4.22 16.95L7.05 19.78L5.28 21.55L2.45 18.72ZM3.87 3.87L7.76 4.93L14.97 12.14L12.14 14.97L4.93 7.76ZM9.31 17.8L17.8 9.31L19.64 11.15L11.15 19.64ZM14.62 16.17L16.17 14.62L19.14 17.59L17.59 19.14ZM16.95 19.78L19.78 16.95L21.55 18.72L18.72 21.55Z';
  var TYPES = {
    vault: { label: 'Vault', glyph: '♛', color: '#e2c07f' },
    tower: { label: 'Tower', glyph: '♜', color: '#a9c1d6' },
    rally: { label: 'Rally', glyph: '⚑', color: '#ee7d63' },
    reinforce: { label: 'Reinforce', glyph: '', path: SHIELD, color: '#6fbf8a' },
    move: { label: 'Movement', glyph: '→', color: '#7cc4e8' },
    intercept: { label: 'Intercept', glyph: '', path: SWORDS, scale: 1.4, color: '#c79be8' }
  };
  var TYPE_ORDER = ['vault', 'tower', 'rally', 'reinforce', 'move', 'intercept']; // new types go last: share links store the index
  var ZONES = { nw: 'Top-left', ne: 'Top-right', sw: 'Bottom-left', se: 'Bottom-right' };

  var NAME_MAX = 24, MEMBERS_MAX = 40, NOTE_MAX = 200, MARKERS_MAX = 300;
  var SNAP_R = 24, ARROW_GAP = 22, NUDGE = 2, NUDGE_BIG = 10; // snap distance, the gap an arrow keeps from a building, arrow-key step (map units)
  var TEAMS_MAX = 12, TEAM_NAME_MAX = 20, NOTE_PLAN_MAX = 500; // a short team name keeps its tag small on the map // NOTE_MAX (200) is for a team's note; the plan's own note is longer
  var BUILDING_TYPES = { vault: 1, tower: 1, post: 1 };     // static buildings a team can be assigned to (stored per region)
  var PURPOSES = { rally: 'Rally', defend: 'Defend', reinforce: 'Reinforce', attack: 'Attack', harass: 'Disrupt', custom: 'Custom' };
  var PURPOSE_HINT = {
    rally: 'Gathers and launches rallies on a target.',
    defend: 'Holds a Vault, Tower or Post.',
    reinforce: 'Sends troops to help a defended building.',
    attack: 'Pushes to capture a Tower or Post.',
    harass: 'Disrupts other teams, e.g. Anklebiters intercept enemy troops on their way to reinforce.',
    custom: 'Write your own purpose.'
  };
  var TEAM_COLORS = ['#ee7d63', '#6fbf8a', '#7cc4e8', '#e2c07f', '#c79be8', '#f08fb4', '#8fd6c9', '#b8b8b8'];
  var DEFAULT_TEAMS = [
    { name: 'Alpha', purpose: 'rally', leader: 'Zuko', members: ['Mai', 'Ty Lee', 'Azula'] },
    { name: 'Beta', purpose: 'defend', leader: 'Toph', members: ['Sokka', 'Suki', 'Haru'] },
    { name: 'Omega', purpose: 'reinforce', leader: 'Katara', members: ['Teo', 'Aang', 'Jet'] },
    { name: 'Anklebiters', purpose: 'harass', leader: 'Momo', members: ['Appa', 'Hawky', 'Bumi'] }
  ];


  var stage = document.getElementById('mgm-stage');
  var view = document.getElementById('mgm-view');
  if (!stage || !view) return;

  var el = function (id) { return document.getElementById(id); };
  var ui = {
    title: el('mgm-title'), note: el('mgm-note'), noteCount: el('mgm-note-count'), zone: el('mgm-zone'), add: el('mgm-add'), undo: el('mgm-undo'), redo: el('mgm-redo'),
    zoomIn: el('mgm-zoom-in'), zoomOut: el('mgm-zoom-out'), reset: el('mgm-reset'), snap: el('mgm-snap'), names: el('mgm-names'), list: el('mgm-list'), listStatus: el('mgm-list-status'), sample: el('mgm-sample'), clear: el('mgm-clear'), full: el('mgm-full'), layout: el('mgm-layout'), legend: el('mgm-legend'), side: el('mgm-side'),
    hint: el('mgm-hint'), types: el('mgm-add-types'), addDlg: el('mgm-add-dlg'), addX: el('mgm-add-x'),
    dlg: el('mgm-editor'), form: el('mgm-editor-form'), edLabel: el('mgm-ed-label'), edSize: el('mgm-ed-size'), edSizeVal: el('mgm-ed-size-val'),
    edTypes: el('mgm-ed-types'), edDel: el('mgm-ed-del'), edDup: el('mgm-ed-dup'), edCancel: el('mgm-ed-cancel'), edX: el('mgm-editor-x'),
    edTitle: el('mgm-editor-title'), edMarker: el('mgm-ed-marker'), edTeams: el('mgm-ed-teams'), edTeamList: el('mgm-ed-teamlist'),
    edNoTeams: el('mgm-ed-noteams'),
    helpOpen: el('mgm-help-open'), helpDlg: el('mgm-help'), helpX: el('mgm-help-x'),
    teams: el('mgm-teams'), teamAdd: el('mgm-team-add'), teamSeed: el('mgm-team-seed'), teamClear: el('mgm-team-clear'),
    tmDlg: el('mgm-team'), tmForm: el('mgm-team-form'), tmTitle: el('mgm-team-title'), tmName: el('mgm-tm-name'), tmPurpose: el('mgm-tm-purpose'),
    tmCustomWrap: el('mgm-tm-custom-wrap'), tmCustom: el('mgm-tm-custom'), tmHint: el('mgm-tm-hint'), tmColors: el('mgm-tm-colors'), tmColorPick: el('mgm-tm-colorpick'), tmCustomSwatch: el('mgm-tm-custom-swatch'), tmHex: el('mgm-tm-hex'),
    tmLeader: el('mgm-tm-leader'), tmMembers: el('mgm-tm-members'), tmNote: el('mgm-tm-note'), tmDel: el('mgm-tm-del'), tmCancel: el('mgm-tm-cancel'), tmX: el('mgm-team-x')
  };

  var size = 1000;
  var regions = [], regionById = {};
  var svg, gNames, gRegions, gStart, gBuildings, gMarkers, gDraft, gSnap;
  var namesOn = false; // on-screen aid only: not part of the plan, the undo history or the exported image
  var snapOn = true, nudgeState = null, nudgeTimer = 0;
  var markers = [];
  var teams = [];          // { id, name, purpose, custom, color, members, note }
  var buildingTeams = {};  // building region id -> [team ids]
  var undoStack = [], redoStack = [];
  var selectedId = null, nextId = 1;
  var zoom = 1;
  var zoneChoice = 'random', zone = 'nw';
  var addType = 'rally';
  var addMode = false, pending = null; // pending: first click of a movement arrow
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

  /* ---------- draft ---------- */
  function currentPlan() {
    return { title: ui.title.value, note: ui.note.value, zoneChoice: zoneChoice, zone: zone, markers: markers, teams: teams, buildingTeams: buildingTeams, nextId: nextId };
  }
  function saveDraft() {
    try { localStorage.setItem(DRAFT_KEY, JSON.stringify(currentPlan())); }
    catch (e) { /* storage unavailable: the planner still works */ }
  }
  function loadDraft() {
    try { return sanitizePlan(JSON.parse(localStorage.getItem(DRAFT_KEY) || 'null')); }
    catch (e) { return null; }
  }

  /* ---------- plan validation (drafts, share links and imported files all pass through here) ---------- */
  function finite(v, fallback) { return typeof v === 'number' && isFinite(v) ? v : fallback; }
  function cleanNames(list) {
    var seen = {}, out = [];
    (Array.isArray(list) ? list : []).forEach(function (n) {
      n = String(n).replace(/\s+/g, ' ').trim().slice(0, NAME_MAX);
      var k = n.toLowerCase();
      if (n && !seen[k] && out.length < MEMBERS_MAX) { seen[k] = 1; out.push(n); }
    });
    return out;
  }
  function syncNoteCount() { ui.noteCount.textContent = ui.note.value.length + ' / ' + NOTE_PLAN_MAX; }
  function teamColor(i) { return TEAM_COLORS[i % TEAM_COLORS.length]; }
  function cleanTeam(src, index) {
    src = src && typeof src === 'object' ? src : {};
    var purpose = PURPOSES[src.purpose] ? src.purpose : 'rally';
    var leader = String(src.leader || '').replace(/\s+/g, ' ').trim().slice(0, NAME_MAX);
    return {
      name: String(src.name || '').replace(/\s+/g, ' ').trim().slice(0, TEAM_NAME_MAX) || 'Team ' + (index + 1),
      purpose: purpose,
      custom: purpose === 'custom' ? String(src.custom || '').trim().slice(0, NAME_MAX) : '',
      color: typeof src.color === 'string' && /^#[0-9a-fA-F]{6}$/.test(src.color) ? src.color.toLowerCase() : teamColor(index),
      leader: leader,
      members: cleanNames(leader ? [leader].concat(Array.isArray(src.members) ? src.members : []) : src.members), // the leader is always a member, listed first
      note: String(src.note || '').slice(0, NOTE_MAX)
    };
  }
  function isLeader(t, name) { return !!t.leader && t.leader.toLowerCase() === name.toLowerCase(); }
  function purposeLabel(t) { return t.purpose === 'custom' ? (t.custom || 'Custom') : PURPOSES[t.purpose]; }
  function teamById(id) { for (var i = 0; i < teams.length; i++) if (teams[i].id === id) return teams[i]; return null; }
  function cleanIds(list, valid) { // team ids that exist, without repeats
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
      Object.keys(raw.buildingTeams).slice(0, 80).forEach(function (k) {
        var ids = /^[a-z0-9_-]{1,32}$/.test(k) ? cleanIds(raw.buildingTeams[k], valid) : [];
        if (ids.length) bt[k] = ids;
      });
    }
    var zc = raw.zoneChoice === 'random' || ZONES[raw.zoneChoice] ? raw.zoneChoice : 'random';
    var top = 1;
    out.forEach(function (m) { top = Math.max(top, m.id + 1); });
    tlist.forEach(function (t) { top = Math.max(top, t.id + 1); });
    return {
      title: String(raw.title === undefined ? 'Vault Campaign' : raw.title).slice(0, 40),
      note: String(raw.note || '').replace(/\r\n?/g, '\n').slice(0, NOTE_PLAN_MAX),
      zoneChoice: zc,
      zone: ZONES[raw.zone] ? raw.zone : (ZONES[zc] ? zc : 'nw'),
      markers: out,
      teams: tlist,
      buildingTeams: bt,
      nextId: Math.max(finite(raw.nextId, 1), top)
    };
  }
  /* put a validated plan on the board (a building key that is not a Vault/Tower/Post of this map is dropped) */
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
    Object.keys(p.buildingTeams).forEach(function (k) {
      var g = regionById[k];
      if (g && BUILDING_TYPES[g.type]) buildingTeams[k] = p.buildingTeams[k];
    });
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
    renderMarkers();
    renderList();
    renderTeams();
    syncButtons();
    saveDraft();
  }

  /* ---------- board ---------- */
  function build(data) {
    size = data.size;
    regions = data.regions;
    regions.forEach(function (g) { regionById[g.id] = g; });

    view.textContent = '';
    var img = document.createElement('img');
    img.className = 'mgm-map';
    img.src = stage.dataset.map;
    img.alt = 'Battlefield map of the Vault of Murong';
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
    regions.forEach(function (g) {
      if (g.type === 'start' || g.type === 'empty') return;
      var w = ICON[g.type], h = w * 300 / 280;
      svgEl('image', {
        href: stage.dataset[g.type], x: g.anchor[0] - w / 2, y: g.anchor[1] - h * 0.62, width: w, height: h, class: 'mgm-building'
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
    renderList();
  }

  function renderNames() {
    if (!gNames) return;
    gNames.textContent = '';
    if (!namesOn) return;
    regions.forEach(function (g) {
      if (!BUILDING_TYPES[g.type]) return;
      var t = svgEl('text', { x: g.anchor[0], y: g.anchor[1] + ICON[g.type] * 0.5 + 12, 'text-anchor': 'middle', class: 'mgm-bname' }, gNames);
      t.textContent = g.type === 'vault' ? 'Vault' : g.name;
    });
  }
  function setNames(on) {
    namesOn = on;
    ui.names.setAttribute('aria-pressed', on ? 'true' : 'false');
    try { localStorage.setItem('mgm-names', on ? '1' : '0'); } catch (err) { /* the toggle still works */ }
    renderNames();
  }

  /* ---------- text version of the map (for screen readers and anyone who prefers a list) ---------- */
  function compass(x, y) { // the map in thirds: "upper left", "centre", "lower right"...
    var row = y < size / 3 ? 'upper' : y > size * 2 / 3 ? 'lower' : 'middle', col = x < size / 3 ? 'left' : x > size * 2 / 3 ? 'right' : 'centre';
    return row === 'middle' && col === 'centre' ? 'centre' : row === 'middle' ? 'middle ' + col : col === 'centre' ? row + ' centre' : row + ' ' + col;
  }
  function buildingAt(x, y) { // the Vault, Tower or Post a marker sits on or near
    var best = null, bestD = 40;
    regions.forEach(function (g) {
      if (!BUILDING_TYPES[g.type]) return;
      var d = dist([x, y], g.anchor);
      if (d <= bestD) { best = g; bestD = d; }
    });
    return best;
  }
  function placeOf(x, y) { // that building's name, else the part of the map
    var g = buildingAt(x, y);
    return g ? g.name : 'the ' + compass(x, y);
  }
  /* The plan as steps: a Movement that ends where a Rally sits is one step ("Move and Rally from A to B"), shown where the first
     of the two comes in the plan. Any other marker is a step of its own, in the `rally` slot. Each Rally joins at most one Movement. placeAt(x, y) names the spot ('' when nowhere in
     particular); the list and the Discord briefing each pass their own. Returns [{ move, rally }] with either one possibly null. */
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
  function markerName(m) { return TYPES[m.type].label + (m.label && m.label !== TYPES[m.type].label ? ' "' + m.label + '"' : ''); }
  function teamNames(ids) { return teamsOf(ids).map(function (t) { return t.name; }).join(', '); }
  function listButton(li, text, onOpen) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'mgm-list-btn';
    b.textContent = text;
    b.addEventListener('click', onOpen);
    li.appendChild(b);
  }
  function listItem(text, onOpen, extraText, onExtra) { // extra: a second button on the same line (the Movement of a combined step)
    var li = document.createElement('li');
    listButton(li, text, onOpen);
    if (extraText) { li.appendChild(document.createTextNode(' ')); listButton(li, extraText, onExtra); }
    ui.list.appendChild(li);
  }
  function renderList() {
    if (!ui.list) return;
    ui.list.textContent = '';
    var at = function (x, y) { var g = buildingAt(x, y); return g ? g.name : ''; };
    var teamText = function (m) { return m.teams && m.teams.length ? ', teams: ' + teamNames(m.teams) : ''; };
    planSteps(markers, at).forEach(function (s) {
      var mv = s.move, ra = s.rally;
      if (mv && ra) { // the main button opens the Rally (it holds the teams); the small one opens the Movement
        var tag = function (m) { return m.label && m.label !== TYPES[m.type].label ? ' "' + m.label + '"' : ''; };
        listItem('Move' + tag(mv) + ' and Rally from ' + placeOf(mv.x, mv.y) + ' to ' + placeOf(mv.x2, mv.y2) + teamText(ra),
          function () { openEditor(ra.id); }, '(edit movement)', function () { openEditor(mv.id); });
      } else if (mv) {
        listItem(markerName(mv) + ' from ' + placeOf(mv.x, mv.y) + ' to ' + placeOf(mv.x2, mv.y2), function () { openEditor(mv.id); });
      } else {
        listItem(markerName(ra) + ' at ' + placeOf(ra.x, ra.y) + teamText(ra), function () { openEditor(ra.id); });
      }
    });
    var held = 0;
    regions.forEach(function (g) {
      var names = BUILDING_TYPES[g.type] && teamNames(buildingTeams[g.id]);
      if (!names) return;
      held++;
      listItem(g.name + ', teams: ' + names, function () { openRegionEditor(g.id); });
    });
    var total = markers.length + held;
    ui.listStatus.textContent = total
      ? markers.length + (markers.length === 1 ? ' marker' : ' markers') + ' and ' + held + (held === 1 ? ' building' : ' buildings') + ' with teams.'
      : 'No markers yet.';
    if (svg) svg.setAttribute('aria-label', 'Battlefield map with ' + markers.length + (markers.length === 1 ? ' marker' : ' markers') + '. The marker list in the side panel has the same information as text.');
  }

  function renderStart() {
    gStart.textContent = '';
    regions.forEach(function (g) {
      if (g.type !== 'start') return;
      var mine = g.id === zone;
      svgEl('path', { d: g.path, class: mine ? 'mgm-start-fill' : 'mgm-start-dim' }, gStart);
      if (mine) {
        svgEl('path', { d: g.outline, class: 'mgm-start-mine' }, gStart);
        var w = 112, h = 24;
        svgEl('rect', { x: g.anchor[0] - w / 2, y: g.anchor[1] - h / 2, width: w, height: h, rx: 12, class: 'mgm-badge' }, gStart);
        var t = svgEl('text', { x: g.anchor[0], y: g.anchor[1] + 5, 'text-anchor': 'middle', class: 'mgm-badge-text' }, gStart);
        t.textContent = 'YOUR START';
      }
    });
  }

  function arrowsFirst(list) { // movement arrows sit behind every other marker
    return list.filter(function (m) { return m.type === 'move'; }).concat(list.filter(function (m) { return m.type !== 'move'; }));
  }

  function renderMarkers() {
    gMarkers.textContent = '';
    Object.keys(buildingTeams).forEach(function (k) { // teams on the buildings, under the markers
      var g = regionById[k], list = g && teamsOf(buildingTeams[k]);
      if (!list || !list.length) return;
      var h = ICON[g.type] * 300 / 280, grp = svgEl('g', { 'pointer-events': 'none' }, gMarkers);
      svgEl('circle', { cx: g.anchor[0], cy: g.anchor[1] - h * 0.1, r: ICON[g.type] * 0.58, fill: list[0].color, 'fill-opacity': 0.18, stroke: list[0].color, 'stroke-width': 3 }, grp);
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
  /* name tags in the team colours, stacked upwards from bottomY */
  function teamChips(parent, cx, bottomY, list) {
    list.forEach(function (t, i) {
      var w = 10 + t.name.length * 5.4, y = bottomY - 13 - i * 15;
      svgEl('rect', { x: cx - w / 2, y: y, width: w, height: 13, rx: 6.5, fill: t.color, class: 'mgm-chip', 'pointer-events': 'none' }, parent);
      var tx = svgEl('text', { x: cx, y: y + 9.5, 'text-anchor': 'middle', class: 'mgm-chip-text', fill: inkFor(t.color), 'pointer-events': 'none' }, parent);
      tx.textContent = t.name;
    });
  }
  function labelText(parent, x, y, text) {
    var t = svgEl('text', { x: x, y: y, 'text-anchor': 'middle', class: 'mgm-label' }, parent);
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
    if (addMode) {
      e.preventDefault();
      place(pt, e);
      return;
    }
    var m = id && find(+id);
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
      var sg = snapRegion(pt, e), np = sg ? edgePoint(sg, other) : pt;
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
  function onClick(e) {
    if (addMode || suppressClick) return;
    var rid = regionOf(e.target);
    if (rid) {
      if (regionById[rid] && BUILDING_TYPES[regionById[rid].type]) openRegionEditor(rid);
    }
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
        pending = { x: pt.x, y: pt.y, reg: snapRegion(pt, e) };
        drawDraft(pending, pt);
        drawSnap(pending.reg);
        syncHint();
        svg.addEventListener('pointermove', onDraftMove);
        return;
      }
      var a = pending, bReg = snapRegion(pt, e);
      if (bReg === a.reg) bReg = null; // both ends on one building: keep the second where it was clicked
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
    props.label = props.label !== undefined ? props.label : props.type === 'move' ? '' : TYPES[props.type].label + ' ' + count; // an arrow starts untagged
    markers.push(props);
    selectedId = props.id;
    return props;
  }
  function onDraftMove(e) {
    if (!pending) return;
    var pt = mapPoint(e), bReg = snapRegion(pt, e);
    if (bReg === pending.reg) bReg = null;
    var ends = arrowEnds(pending, pending.reg, pt, bReg);
    drawDraft(ends.a, ends.b);
    drawSnap([pending.reg, bReg]);
  }
  function drawDraft(a, b) {
    gDraft.textContent = '';
    svgEl('line', { x1: a.x, y1: a.y, x2: b.x, y2: b.y, class: 'mgm-line mgm-draft', 'marker-end': 'url(#mgm-arrow)' }, gDraft);
  }
  function setAdding(on) {
    addMode = on;
    pending = null;
    gDraft.textContent = '';
    drawSnap(null);
    if (svg) svg.removeEventListener('pointermove', onDraftMove);
    stage.classList.toggle('adding', on);
    ui.add.setAttribute('aria-pressed', on ? 'true' : 'false');
    ui.add.textContent = on ? 'Cancel' : 'Add marker';
    syncHint();
  }
  function stopAdding() { setAdding(false); }
  function syncHint() {
    var t = TYPES[addType].label;
    if (!addMode) ui.hint.textContent = 'Drag markers to move them. Click one to edit, duplicate or delete it.';
    else if (addType === 'move') ui.hint.textContent = pending ? 'Click the map to set where the movement ends.' : 'Click the map to set where the movement starts.';
    else ui.hint.textContent = 'Click the map to place a ' + t + ' marker. Esc cancels.';
  }

  /* ---------- snap to buildings and arrow-key nudging ---------- */
  function snapRegion(pt, e) { // the nearest Vault / Tower / Post within reach, unless snapping is off or Alt is held
    if (!snapOn || (e && e.altKey)) return null;
    var best = null, bestD = SNAP_R;
    regions.forEach(function (g) {
      if (!BUILDING_TYPES[g.type]) return;
      var d = dist([pt.x, pt.y], g.anchor);
      if (d <= bestD) { best = g; bestD = d; }
    });
    return best;
  }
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
    drawSnap(addMode ? snapRegion(mapPoint(e), e) : null);
  }
  function setSnap(on) {
    snapOn = on;
    ui.snap.setAttribute('aria-pressed', on ? 'true' : 'false');
    ui.snap.title = 'Snap to buildings: ' + (on ? 'on' : 'off') + ' (hold Alt to place freely)';
    try { localStorage.setItem('mgm-snap', on ? '1' : '0'); } catch (err) { /* the toggle still works */ }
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
  function samplePlan() {
    var start = regionById[zone], at = start.anchor;
    var towers = regions.filter(function (g) { return g.type === 'tower'; })
      .sort(function (a, b) { return dist(a.anchor, at) - dist(b.anchor, at); });
    var posts = regions.filter(function (g) { return g.type === 'post'; });
    var vault = regions.filter(function (g) { return g.type === 'vault'; })[0];
    var key = towers[0], second = towers[1];
    var post = posts.sort(function (a, b) { return dist(a.anchor, key.anchor) - dist(b.anchor, key.anchor); })[0];

    var before = snap();
    var segment = function (from, to, label) { // an arrow between two anchors, trimmed so it clears the markers at each end
      var d = dist(from, to), k = 22 / d;
      addMarker({ type: 'move', x: from[0] + (to[0] - from[0]) * k, y: from[1] + (to[1] - from[1]) * k,
                  x2: to[0] - (to[0] - from[0]) * k, y2: to[1] - (to[1] - from[1]) * k, label: label });
    };
    markers = [];
    buildingTeams = {};
    if (!teams.length) DEFAULT_TEAMS.forEach(function (d, i) { var t = cleanTeam(d, i); t.id = nextId++; teams.push(t); });
    var give = function (m, purpose) { // the first team with that purpose takes the marker
      var t = teams.filter(function (x) { return x.purpose === purpose; })[0];
      if (t) m.teams = [t.id];
    };
    segment(at, key.anchor, '');
    give(addMarker({ type: 'tower', x: key.anchor[0], y: key.anchor[1], label: 'Key tower' }), 'defend');
    segment(key.anchor, post.anchor, '');
    give(addMarker({ type: 'rally', x: post.anchor[0], y: post.anchor[1], label: 'Rally here' }), 'rally');
    give(addMarker({ type: 'reinforce', x: second.anchor[0], y: second.anchor[1], label: 'Hold' }), 'reinforce');
    give(addMarker({ type: 'intercept', x: (second.anchor[0] + post.anchor[0]) / 2, y: (second.anchor[1] + post.anchor[1]) / 2, label: 'Cut off' }), 'harass');
    segment(post.anchor, vault.anchor, '');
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
  function typeButton(key, onClick) {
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
    b.appendChild(document.createTextNode(TYPES[key].label));
    b.addEventListener('click', onClick);
    return b;
  }
  /* Add marker: a popup to pick the type (like the editor), then click the map; pressing the button again cancels */
  function openAddDialog() {
    if (addMode) { setAdding(false); return; }
    if (!ui.addDlg.showModal) { setAdding(true); return; }
    syncTypes();
    ui.addDlg.showModal();
  }
  function buildTypeControls() {
    TYPE_ORDER.forEach(function (key) {
      ui.types.appendChild(typeButton(key, function () {
        addType = key;
        syncTypes();
        ui.addDlg.close();
        setAdding(true);
      }));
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
    ui.edTeams.hidden = ed.type === 'move'; // an arrow has no team
  }
  /* the Teams section: one checkbox per team, so a marker or building can carry several (e.g. a defend team and a reinforce team) */
  function fillTeams(ids) {
    ui.edTeamList.textContent = '';
    ui.edNoTeams.hidden = teams.length > 0;
    teams.forEach(function (t) {
      var row = document.createElement('label');
      row.className = 'mgm-check';
      var box = document.createElement('input');
      box.type = 'checkbox';
      box.value = t.id;
      box.checked = (ids || []).indexOf(t.id) >= 0;
      var dot = document.createElement('i');
      dot.className = 'mgm-dot';
      dot.style.background = t.color;
      var name = document.createElement('span');
      name.textContent = t.name;
      var why = document.createElement('small');
      why.textContent = purposeLabel(t);
      row.appendChild(box);
      row.appendChild(dot);
      row.appendChild(name);
      row.appendChild(why);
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
    ui.edMarker.hidden = false;
    ui.edDup.hidden = false;
    ui.edDel.textContent = 'Delete';
    ui.edLabel.value = m.label || '';
    ui.edSize.value = m.size || 1;
    ui.edSizeVal.textContent = Math.round((m.size || 1) * 100) + '%';
    fillTeams(m.teams);
    markEditorType();
    ui.dlg.showModal();
    ui.edLabel.select();
  }
  function openRegionEditor(rid) {
    flushNudge(); // the teams on a Vault, Tower or Post
    var g = regionById[rid];
    if (!g || !BUILDING_TYPES[g.type] || !ui.dlg.showModal) return;
    ed = { id: null, region: rid, before: snap(), type: g.type };
    ui.edTitle.textContent = g.name;
    ui.edMarker.hidden = true;
    ui.edDup.hidden = true;
    ui.edDel.textContent = 'Clear';
    fillTeams(buildingTeams[rid]);
    ui.edTeams.hidden = false;
    ui.dlg.showModal();
  }
  function closeEditor() { if (ui.dlg.open) ui.dlg.close(); }
  function saveEditor() {
    if (ed && ed.region) {
      var ids = readTeams(), before0 = ed.before, rid = ed.region;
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

  /* ---------- team editor (popup) ---------- */
  var tm = null; // { id (null for a new team), before, color }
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
  function inkFor(hex) { // dark text on a light team colour, white on a dark one
    var n = parseInt(String(hex).slice(1), 16), r = n >> 16 & 255, g = n >> 8 & 255, b = n & 255;
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255 > 0.58 ? '#10160f' : '#ffffff';
  }
  function buildTeamControls() {
    Object.keys(PURPOSES).forEach(function (k) {
      var o = document.createElement('option');
      o.value = k;
      o.textContent = PURPOSES[k];
      ui.tmPurpose.appendChild(o);
    });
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
    ui.tmPurpose.addEventListener('change', syncPurpose);
    ui.tmColorPick.addEventListener('input', function () { if (tm) pickColor(ui.tmColorPick.value); });
    ui.tmHex.addEventListener('input', function () {
      var hex = normalizeHex(ui.tmHex.value);
      if (hex && tm) pickColor(hex, true);
      else ui.tmHex.setAttribute('aria-invalid', ui.tmHex.value.trim() ? 'true' : 'false');
    });
    ui.tmHex.addEventListener('blur', function () { if (tm) ui.tmHex.value = tm.color; });
  }
  function syncPurpose() {
    ui.tmCustomWrap.hidden = ui.tmPurpose.value !== 'custom';
    ui.tmHint.textContent = PURPOSE_HINT[ui.tmPurpose.value] || '';
  }
  function openTeamEditor(id) {
    if (!ui.tmDlg.showModal) return;
    var t = id === null ? null : teamById(id);
    if (id !== null && !t) return;
    if (!t && teams.length >= TEAMS_MAX) return;
    tm = { id: id, before: snap(), color: t ? t.color : teamColor(teams.length) };
    ui.tmTitle.textContent = t ? 'Edit team' : 'New team';
    ui.tmName.value = t ? t.name : '';
    ui.tmPurpose.value = t ? t.purpose : 'rally';
    ui.tmCustom.value = t ? t.custom : '';
    ui.tmLeader.value = t ? t.leader : '';
    ui.tmMembers.value = t ? t.members.join('\n') : '';
    ui.tmNote.value = t ? t.note : '';
    ui.tmDel.hidden = !t;
    pickColor(tm.color);
    syncPurpose();
    ui.tmDlg.showModal();
    ui.tmName.focus();
  }
  function saveTeam() {
    if (!tm) return;
    var before = tm.before;
    var c = cleanTeam({
      name: ui.tmName.value, purpose: ui.tmPurpose.value, custom: ui.tmCustom.value, color: tm.color, leader: ui.tmLeader.value,
      members: ui.tmMembers.value.split(/\r?\n/), note: ui.tmNote.value
    }, tm.id === null ? teams.length : teams.indexOf(teamById(tm.id)));
    if (tm.id === null) { c.id = nextId++; teams.push(c); }
    else {
      var t = teamById(tm.id);
      if (t) { t.name = c.name; t.purpose = c.purpose; t.custom = c.custom; t.color = c.color; t.leader = c.leader; t.members = c.members; t.note = c.note; }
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
  function clearTeams() { // every team and where it was sent; undo brings them back
    if (!teams.length) return;
    var before = snap();
    teams.slice().forEach(function (t) { removeTeam(t.id); });
    commit(before);
  }
  function seedTeams() { // Alpha, Beta, Omega and Anklebiters as a starting set
    if (teams.length) return;
    var before = snap();
    DEFAULT_TEAMS.forEach(function (d, i) {
      var t = cleanTeam(d, i);
      t.id = nextId++;
      teams.push(t);
    });
    commit(before);
  }

  /* ---------- teams card ---------- */
  function targetsOf(teamId) { // names of the markers and buildings a team is assigned to
    var out = [];
    regions.forEach(function (g) { if ((buildingTeams[g.id] || []).indexOf(teamId) >= 0) out.push(g.name); });
    markers.forEach(function (m) { if ((m.teams || []).indexOf(teamId) >= 0) out.push(m.label || TYPES[m.type].label); });
    return out;
  }
  function teamData() {
    var by = {};
    teams.forEach(function (t) {
      t.members.forEach(function (n) {
        var k = n.toLowerCase();
        by[k] = by[k] || { name: n, teams: [] };
        by[k].teams.push(t.name);
      });
    });
    var warnings = [];
    Object.keys(by).forEach(function (k) { // one player, two teams
      if (by[k].teams.length > 1) warnings.push(by[k].name + ' is in ' + by[k].teams.join(' and '));
    });
    return {
      teams: teams.map(function (t) { return { team: t, purpose: purposeLabel(t), targets: targetsOf(t.id) }; }),
      warnings: warnings
    };
  }
  function renderTeams() {
    if (!ui.teams) return;
    var s = teamData();
    ui.teams.textContent = '';
    if (!teams.length) {
      var p = document.createElement('p');
      p.className = 'mgm-muted';
      p.textContent = 'No teams yet. Add a team (Alpha, Beta, Omega...), give it a purpose and members, then assign it to markers and buildings.';
      ui.teams.appendChild(p);
    }
    if (s.warnings.length) {
      var warn = document.createElement('ul');
      warn.className = 'mgm-warn';
      s.warnings.forEach(function (w) {
        var li = document.createElement('li');
        li.textContent = w;
        warn.appendChild(li);
      });
      ui.teams.appendChild(warn);
    }
    s.teams.forEach(function (it) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'mgm-sum-row';
      var top = document.createElement('strong');
      var dot = document.createElement('i');
      dot.className = 'mgm-dot';
      dot.style.background = it.team.color;
      top.appendChild(dot);
      top.appendChild(document.createTextNode(it.team.name + ' · ' + it.purpose + (it.team.members.length ? ' · ' + it.team.members.length : '')));
      b.appendChild(top);
      var lines = [];
      if (it.team.members.length) lines.push(it.team.members.map(function (n) { return isLeader(it.team, n) ? '\u2605 ' + n : n; }).join(', '));
      lines.forEach(function (l) {
        var span = document.createElement('span');
        span.textContent = l;
        b.appendChild(span);
      });
      b.addEventListener('click', function () { openTeamEditor(it.team.id); });
      ui.teams.appendChild(b);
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
    else stage.parentNode.insertBefore(ui.legend, stage.nextSibling);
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
    ui.addX.addEventListener('click', function () { ui.addDlg.close(); });
    ui.addDlg.addEventListener('click', function (e) { if (e.target === ui.addDlg) ui.addDlg.close(); });
    ui.undo.addEventListener('click', undo);
    ui.redo.addEventListener('click', redo);
    ui.zoomIn.addEventListener('click', function () { setZoom(zoom + ZOOM_STEP); });
    ui.zoomOut.addEventListener('click', function () { setZoom(zoom - ZOOM_STEP); });
    ui.reset.addEventListener('click', resetView);
    try { setSnap(localStorage.getItem('mgm-snap') !== '0'); } catch (err) { setSnap(true); }
    ui.snap.addEventListener('click', function () { setSnap(!snapOn); });
    try { setNames(localStorage.getItem('mgm-names') === '1'); } catch (err) { setNames(false); }
    ui.names.addEventListener('click', function () { setNames(!namesOn); });    stage.addEventListener('scroll', syncButtons);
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
      if (ui.dlg.open || ui.tmDlg.open || ui.helpDlg.open || ui.addDlg.open) return; // the dialogs handle their own keys
      var typing = /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName);
      if (!typing && e.key === '?') { e.preventDefault(); if (ui.helpDlg.showModal) ui.helpDlg.showModal(); return; }
      if (e.key === 'Escape') {
        if (addMode) stopAdding();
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
     Arrays instead of objects, team and type indexes instead of ids, whole-number coordinates and no default values, so a link
     stays short. unpackPlan() returns the shape sanitizePlan() takes (ids are renumbered), so everything still gets validated. */
  var DEFAULT_TITLE = 'Vault Campaign';
  function trimTail(a, required) { // drop trailing default values ('', 1, [])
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
    var out = { v: 2 };
    if (p.title !== DEFAULT_TITLE) out.t = p.title;
    if (p.note) out.n = p.note;
    out.z = p.zoneChoice === p.zone ? p.zone : [p.zoneChoice, p.zone];
    if (p.teams.length) {
      out.T = p.teams.map(function (t) {
        var ci = TEAM_COLORS.indexOf(t.color);
        return trimTail([t.name, t.purpose, t.custom || '', ci >= 0 ? ci : t.color, t.leader || '', t.members.join('\n'), t.note || ''], 4);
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
    if (!o || typeof o !== 'object' || o.v !== 2) return null;
    var ids = function (list) { return (Array.isArray(list) ? list : []).map(function (i) { return +i + 1; }); };
    var z = Array.isArray(o.z) ? o.z : [o.z, o.z];
    var tlist = (Array.isArray(o.T) ? o.T : []).map(function (a, i) {
      a = Array.isArray(a) ? a : [];
      return {
        id: i + 1, name: a[0], purpose: a[1], custom: a[2] || '', color: typeof a[3] === 'number' ? TEAM_COLORS[a[3]] : a[3],
        leader: a[4] || '', members: String(a[5] || '').split('\n'), note: a[6] || ''
      };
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

  /* ---------- plan and teams files (the buttons live in mgm-io.js, which talks to this through window.MGM) ---------- */
  function replacePlan(p) {
    var before = snap();
    applyPlan(p);
    if (before !== snap()) {
      undoStack.push(before);
      if (undoStack.length > 100) undoStack.shift();
      redoStack = [];
    }
    changed();
  }
  function exportTeams() {
    return {
      kind: 'mgm-teams', v: 1,
      teams: teams.map(function (t) { return { name: t.name, purpose: t.purpose, custom: t.custom, color: t.color, leader: t.leader, members: t.members, note: t.note }; })
    };
  }
  function sanitizeTeams(raw) {
    if (!raw || typeof raw !== 'object' || raw.kind !== 'mgm-teams' || !Array.isArray(raw.teams)) return null;
    var list = raw.teams.slice(0, TEAMS_MAX).filter(function (t) { return t && typeof t === 'object'; })
      .map(function (t, i) { return cleanTeam(t, i); });
    return list.length ? { teams: list } : null;
  }
  /* Teams are matched by name (ignoring case) so the markers and buildings they are assigned to keep them. 'merge' adds the
     file's members to a team that exists and appends the rest; 'replace' swaps the whole list and drops assignments to teams
     the file does not have. Returns { added, removed }. */
  function applyTeams(file, mode) {
    var before = snap(), added = 0, removed = 0;
    var find1 = function (name) { return teams.filter(function (t) { return t.name.toLowerCase() === name.toLowerCase(); })[0]; };
    if (mode === 'replace') {
      var keep = [];
      file.teams.forEach(function (c) {
        var old = find1(c.name);
        c.id = old ? old.id : nextId++;
        if (!old) added++;
        keep.push(c);
      });
      teams.slice().forEach(function (t) { if (!keep.some(function (k) { return k.id === t.id; })) { removed++; removeTeam(t.id); } });
      teams = keep;
    } else {
      file.teams.forEach(function (c) {
        var old = find1(c.name);
        if (old) {
          old.members = cleanNames(old.members.concat(c.members));
          old.purpose = c.purpose; old.custom = c.custom; old.color = c.color;
          if (c.leader) old.leader = c.leader;
          if (c.note) old.note = c.note;
        } else if (teams.length < TEAMS_MAX) {
          c.id = nextId++;
          teams.push(c);
          added++;
        }
      });
    }
    commit(before);
    return { added: added, removed: removed };
  }

  window.MGM = {
    ready: false,
    plan: currentPlan,
    sanitizePlan: sanitizePlan,
    pack: function () { return packPlan(currentPlan()); },
    unpack: unpackPlan,
    replacePlan: replacePlan,
    exportTeams: exportTeams,
    sanitizeTeams: sanitizeTeams,
    applyTeams: applyTeams,
    summary: teamData,
    planSteps: planSteps,
    state: function () {
      return {
        size: size, regions: regions, zone: zone, zoneName: ZONES[zone], note: ui.note.value.trim(), markers: markers, teams: teams, buildingTeams: buildingTeams,
        types: TYPES, icon: ICON, title: ui.title.value
      };
    }
  };
    function markReady() {
    window.MGM.ready = true;
    document.dispatchEvent(new CustomEvent('mgm:ready'));
  }

  /* ---------- start ---------- */
  buildTypeControls();
  buildTeamControls();
  bindControls();
  syncButtons();

  fetch(stage.dataset.regions)
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (data) {
      var draft = loadDraft();
      if (draft && regionIdKnown(data, draft.zone)) {
        build(data);
        applyPlan(draft);
        changed();
      } else {
        setZone('random');
        build(data);
        samplePlan();
        undoStack = [];
        syncButtons();
      }
      markReady();
    })
    .catch(function () {
      view.innerHTML = '<p class="mgm-loading">The map could not be loaded. Try refreshing the page.</p>';
    });

  function regionIdKnown(data, id) {
    return data.regions.some(function (g) { return g.id === id && g.type === 'start'; });
  }
})();
