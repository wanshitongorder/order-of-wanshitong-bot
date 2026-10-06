/* MGM planner demo (/mgm): map, buildings and a marker toolkit. Client-only; the draft lives in localStorage. */
(function () {
  'use strict';

  var NS = 'http://www.w3.org/2000/svg';
  var DRAFT_KEY = 'mgm-demo-draft-v1';
  var ZOOM_MIN = 1, ZOOM_MAX = 3, ZOOM_STEP = 0.5;
  var ICON = { vault: 64, post: 44, tower: 26 }; // building icon width in map units (the PNGs are 280x300)

  var TYPES = {
    vault: { label: 'Vault', glyph: '♛', color: '#e2c07f' },
    tower: { label: 'Tower', glyph: '♜', color: '#a9c1d6' },
    rally: { label: 'Rally', glyph: '⚑', color: '#ee7d63' },
    reinforce: { label: 'Reinforce', glyph: '', shield: true, color: '#6fbf8a' },
    move: { label: 'Movement', glyph: '→', color: '#7cc4e8' }
  };
  var TYPE_ORDER = ['vault', 'tower', 'rally', 'reinforce', 'move'];
  var ZONES = { nw: 'Top-left', ne: 'Top-right', sw: 'Bottom-left', se: 'Bottom-right' };
  var BLURB = {
    start: 'A start zone. Your alliance is placed in one of the four corners.',
    vault: 'The central objective of the battlefield.',
    post: 'One of four Posts around the Vault. Capture at least two to gain Vault access.',
    tower: 'A neutral Tower between the start zones and the Posts.',
    empty: 'A territory with no building.'
  };

  var SHIELD = 'M12 2L20 5V11C20 16 16.5 20 12 22C7.5 20 4 16 4 11V5Z'; // 24x24 shield

  var stage = document.getElementById('mgm-stage');
  var view = document.getElementById('mgm-view');
  if (!stage || !view) return;

  var el = function (id) { return document.getElementById(id); };
  var ui = {
    title: el('mgm-title'), zone: el('mgm-zone'), add: el('mgm-add'), undo: el('mgm-undo'), redo: el('mgm-redo'),
    zoomIn: el('mgm-zoom-in'), zoomOut: el('mgm-zoom-out'), sample: el('mgm-sample'), clear: el('mgm-clear'), full: el('mgm-full'), layout: el('mgm-layout'), legend: el('mgm-legend'), side: el('mgm-side'),
    hint: el('mgm-hint'), types: el('mgm-types'), territory: el('mgm-territory'),
    dlg: el('mgm-editor'), form: el('mgm-editor-form'), edLabel: el('mgm-ed-label'), edSize: el('mgm-ed-size'), edSizeVal: el('mgm-ed-size-val'),
    edTypes: el('mgm-ed-types'), edDel: el('mgm-ed-del'), edDup: el('mgm-ed-dup'), edCancel: el('mgm-ed-cancel'), edX: el('mgm-editor-x')
  };

  var size = 1000;
  var regions = [], regionById = {};
  var svg, gRegions, gStart, gBuildings, gMarkers, gDraft;
  var markers = [];
  var undoStack = [], redoStack = [];
  var selectedId = null, nextId = 1;
  var zoom = 1;
  var zoneChoice = 'random', zone = 'nw';
  var addType = 'rally';
  var addMode = false, pending = null; // pending: first click of a movement arrow
  var pinnedRegion = null, drag = null;
  var ed = null; // the marker being edited: { id, before, type }

  function svgEl(name, attrs, parent) {
    var node = document.createElementNS(NS, name);
    for (var k in attrs) node.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(node);
    return node;
  }
  function snap() { return JSON.stringify(markers); }
  function clamp(v) { return Math.max(0, Math.min(size, v)); }
  function find(id) { for (var i = 0; i < markers.length; i++) if (markers[i].id === id) return markers[i]; return null; }
  function mapPoint(e) {
    var r = svg.getBoundingClientRect();
    return { x: clamp((e.clientX - r.left) / r.width * size), y: clamp((e.clientY - r.top) / r.height * size) };
  }
  function dist(a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1]); }

  /* ---------- draft ---------- */
  function saveDraft() {
    try {
      localStorage.setItem(DRAFT_KEY, JSON.stringify({
        title: ui.title.value, zoneChoice: zoneChoice, zone: zone, markers: markers, nextId: nextId
      }));
    } catch (e) { /* storage unavailable: the demo still works */ }
  }
  function loadDraft() {
    try {
      var d = JSON.parse(localStorage.getItem(DRAFT_KEY) || 'null');
      if (!d || !Array.isArray(d.markers)) return null;
      return d;
    } catch (e) { return null; }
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
    markers = JSON.parse(json);
    if (!find(selectedId)) selectedId = null;
    changed();
  }
  function undo() { if (!undoStack.length) return; redoStack.push(snap()); restore(undoStack.pop()); }
  function redo() { if (!redoStack.length) return; undoStack.push(snap()); restore(redoStack.pop()); }
  function changed() {
    renderMarkers();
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

    svg = svgEl('svg', { viewBox: '0 0 ' + size + ' ' + size, class: 'mgm-svg' }, view);
    var defs = svgEl('defs', {}, svg);
    var head = svgEl('marker', { id: 'mgm-arrow', viewBox: '0 0 10 10', refX: 8, refY: 5, markerWidth: 5, markerHeight: 5, orient: 'auto-start-reverse' }, defs);
    svgEl('path', { d: 'M0 0L10 5L0 10z', fill: TYPES.move.color }, head);

    gRegions = svgEl('g', {}, svg);
    gStart = svgEl('g', { 'pointer-events': 'none' }, svg);
    gBuildings = svgEl('g', { 'pointer-events': 'none' }, svg);
    gMarkers = svgEl('g', {}, svg);
    gDraft = svgEl('g', { 'pointer-events': 'none' }, svg);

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
    svg.addEventListener('pointermove', onHover);
    svg.addEventListener('pointerleave', function () { showTerritory(pinnedRegion); });
    svg.addEventListener('click', onClick);
    renderStart();
    renderMarkers();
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

  function renderMarkers() {
    gMarkers.textContent = '';
    markers.forEach(function (m) {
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
      svgEl('circle', { cx: m.x, cy: m.y, r: 17 * sz, class: 'mgm-pin', stroke: t.color, 'data-id': m.id }, g);
      if (t.shield) {
        svgEl('path', { d: SHIELD, fill: t.color, transform: 'translate(' + (m.x - 11 * sz) + ' ' + (m.y - 11.5 * sz) + ') scale(' + 0.92 * sz + ')', 'pointer-events': 'none' }, g);
      } else {
        var glyph = svgEl('text', { x: m.x, y: m.y + 7 * sz, 'text-anchor': 'middle', class: 'mgm-glyph', fill: t.color, style: 'font-size:' + 21 * sz + 'px', 'data-id': m.id }, g);
        glyph.textContent = t.glyph;
      }
      if (m.label) labelText(g, m.x, m.y + 17 * sz + 19, m.label);
    });
  }
  function labelText(parent, x, y, text) {
    var t = svgEl('text', { x: x, y: y, 'text-anchor': 'middle', class: 'mgm-label' }, parent);
    t.textContent = text;
  }

  /* ---------- territory panel ---------- */
  function showTerritory(id) {
    var g = id && regionById[id];
    ui.territory.textContent = '';
    var p = document.createElement('p');
    if (!g) {
      p.className = 'mgm-muted';
      p.textContent = 'Hover or click a territory on the map.';
      ui.territory.appendChild(p);
      return;
    }
    var name = document.createElement('strong');
    name.textContent = g.name + (g.id === zone ? ' (your start)' : '');
    p.appendChild(name);
    p.appendChild(document.createElement('br'));
    p.appendChild(document.createTextNode(BLURB[g.type]));
    ui.territory.appendChild(p);
  }
  function regionOf(target) {
    return target && target.getAttribute && target.getAttribute('data-region');
  }
  function onHover(e) {
    if (drag) return;
    var id = regionOf(e.target);
    if (id) showTerritory(id);
  }

  /* ---------- pointer handling ---------- */
  function onPointerDown(e) {
    if (e.button !== 0 && e.pointerType === 'mouse') return;
    var id = e.target.getAttribute && e.target.getAttribute('data-id');
    var pt = mapPoint(e);
    if (addMode) {
      e.preventDefault();
      place(pt);
      return;
    }
    if (!id) return;
    var m = find(+id);
    if (!m) return;
    e.preventDefault();
    selectedId = m.id;
    drag = { id: m.id, end: e.target.getAttribute('data-end'), last: pt, before: snap(), moved: false };
    window.addEventListener('pointermove', onDrag);
    window.addEventListener('pointerup', onDragEnd);
    window.addEventListener('pointercancel', onDragEnd);
    renderMarkers();
  }
  function onDrag(e) {
    if (!drag) return;
    var m = find(drag.id), pt = mapPoint(e);
    var dx = pt.x - drag.last.x, dy = pt.y - drag.last.y;
    if (!dx && !dy) return;
    drag.moved = true;
    if (m.type === 'move' && drag.end === 'a') { m.x = pt.x; m.y = pt.y; }
    else if (m.type === 'move' && drag.end === 'b') { m.x2 = pt.x; m.y2 = pt.y; }
    else {
      if (m.type === 'move') { // drag the whole arrow, keeping both ends on the map
        dx = Math.max(-Math.min(m.x, m.x2), Math.min(size - Math.max(m.x, m.x2), dx));
        dy = Math.max(-Math.min(m.y, m.y2), Math.min(size - Math.max(m.y, m.y2), dy));
        m.x2 += dx; m.y2 += dy;
      }
      m.x += dx; m.y += dy;
    }
    drag.last = pt;
    renderMarkers();
  }
  function onDragEnd() {
    window.removeEventListener('pointermove', onDrag);
    window.removeEventListener('pointerup', onDragEnd);
    window.removeEventListener('pointercancel', onDragEnd);
    var clicked = drag && !drag.moved ? drag.id : null;
    if (drag && drag.moved) commit(drag.before);
    drag = null;
    if (clicked !== null) openEditor(clicked);
    // a swallowed click (drag ended over a region) must not also pin a territory
    suppressClick = true;
    setTimeout(function () { suppressClick = false; }, 0);
  }
  var suppressClick = false;
  function onClick(e) {
    if (addMode || suppressClick) return;
    var rid = regionOf(e.target);
    if (rid) {
      pinnedRegion = rid;
      showTerritory(rid);
    }
    if (!(e.target.getAttribute && e.target.getAttribute('data-id'))) {
      selectedId = null;
      renderMarkers();
    }
  }

  /* ---------- editing ---------- */
  function place(pt) {
    if (addType === 'move') {
      if (!pending) {
        pending = pt;
        drawDraft(pt, pt);
        syncHint();
        svg.addEventListener('pointermove', onDraftMove);
        return;
      }
      var a = pending;
      if (dist([a.x, a.y], [pt.x, pt.y]) < 14) pt = { x: clamp(a.x + 70), y: a.y };
      var before = snap();
      addMarker({ type: 'move', x: a.x, y: a.y, x2: pt.x, y2: pt.y });
      stopAdding();
      commit(before);
      return;
    }
    var b = snap();
    addMarker({ type: addType, x: pt.x, y: pt.y });
    stopAdding();
    commit(b);
  }
  function addMarker(props) {
    var count = markers.filter(function (m) { return m.type === props.type; }).length + 1;
    props.id = nextId++;
    props.label = props.label !== undefined ? props.label : TYPES[props.type].label + ' ' + count;
    markers.push(props);
    selectedId = props.id;
    return props;
  }
  function onDraftMove(e) { if (pending) drawDraft(pending, mapPoint(e)); }
  function drawDraft(a, b) {
    gDraft.textContent = '';
    svgEl('line', { x1: a.x, y1: a.y, x2: b.x, y2: b.y, class: 'mgm-line mgm-draft', 'marker-end': 'url(#mgm-arrow)' }, gDraft);
  }
  function setAdding(on) {
    addMode = on;
    pending = null;
    gDraft.textContent = '';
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

  function deleteSelected() {
    if (selectedId === null) return;
    var before = snap();
    markers = markers.filter(function (m) { return m.id !== selectedId; });
    selectedId = null;
    commit(before);
  }
  function duplicateSelected() {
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
    if (!markers.length) return;
    var before = snap();
    markers = [];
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
    segment(at, key.anchor, '');
    addMarker({ type: 'tower', x: key.anchor[0], y: key.anchor[1], label: 'Key tower' });
    segment(key.anchor, post.anchor, '');
    addMarker({ type: 'rally', x: post.anchor[0], y: post.anchor[1], label: 'Rally here' });
    addMarker({ type: 'reinforce', x: second.anchor[0], y: second.anchor[1], label: 'Hold' });
    segment(post.anchor, vault.anchor, '');
    selectedId = null;
    commit(before);
  }

  /* ---------- side panel ---------- */
  function syncButtons() {
    ui.undo.disabled = !undoStack.length;
    ui.redo.disabled = !redoStack.length;
    ui.clear.disabled = !markers.length;
    ui.zoomIn.disabled = zoom >= ZOOM_MAX;
    ui.zoomOut.disabled = zoom <= ZOOM_MIN;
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
    if (TYPES[key].shield) g.innerHTML = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="' + SHIELD + '" fill="currentColor"/></svg>';
    else g.textContent = TYPES[key].glyph;
    b.appendChild(g);
    b.appendChild(document.createTextNode(TYPES[key].label));
    b.addEventListener('click', onClick);
    return b;
  }
  function buildTypeControls() {
    TYPE_ORDER.forEach(function (key) {
      ui.types.appendChild(typeButton(key, function () {
        addType = key;
        syncTypes();
        if (addMode) { pending = null; gDraft.textContent = ''; syncHint(); } else setAdding(true);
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
  }
  function openEditor(id) {
    var m = find(id);
    if (!m || !ui.dlg.showModal) return;
    ed = { id: id, before: snap(), type: m.type };
    ui.edLabel.value = m.label || '';
    ui.edSize.value = m.size || 1;
    ui.edSizeVal.textContent = Math.round((m.size || 1) * 100) + '%';
    markEditorType();
    ui.dlg.showModal();
    ui.edLabel.select();
  }
  function closeEditor() { if (ui.dlg.open) ui.dlg.close(); }
  function saveEditor() {
    var m = ed && find(ed.id);
    if (!m) { closeEditor(); return; }
    var next = ed.type, before = ed.before, old = m.type;
    var oldDefault = m.label === TYPES[old].label || new RegExp('^' + TYPES[old].label + ' \\d+$').test(m.label || '');
    if (next === 'move' && old !== 'move') { m.x2 = clamp(m.x + 70); m.y2 = m.y; }
    if (next !== 'move' && old === 'move') { delete m.x2; delete m.y2; }
    m.type = next;
    m.size = +ui.edSize.value;
    m.label = ui.edLabel.value.trim() === '' && oldDefault ? TYPES[next].label : ui.edLabel.value;
    closeEditor();
    commit(before);
  }

  function setZoom(next) {
    next = Math.max(ZOOM_MIN, Math.min(ZOOM_MAX, next));
    var cx = (stage.scrollLeft + stage.clientWidth / 2) / view.offsetWidth;
    var cy = (stage.scrollTop + stage.clientHeight / 2) / view.offsetHeight;
    zoom = next;
    view.style.width = zoom * 100 + '%';
    stage.scrollLeft = cx * view.offsetWidth - stage.clientWidth / 2;
    stage.scrollTop = cy * view.offsetHeight - stage.clientHeight / 2;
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
    ui.full.textContent = on ? 'Exit full screen' : 'Full screen';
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
    if (pinnedRegion) showTerritory(pinnedRegion);
    saveDraft();
  }

  function bindControls() {
    ui.add.addEventListener('click', function () { setAdding(!addMode); });
    ui.undo.addEventListener('click', undo);
    ui.redo.addEventListener('click', redo);
    ui.zoomIn.addEventListener('click', function () { setZoom(zoom + ZOOM_STEP); });
    ui.zoomOut.addEventListener('click', function () { setZoom(zoom - ZOOM_STEP); });
    ui.sample.addEventListener('click', samplePlan);
    ui.clear.addEventListener('click', clearAll);
    ui.full.addEventListener('click', function () { setFull(!isFull()); });
    document.addEventListener('fullscreenchange', function () {
      if (!document.fullscreenElement && isFull()) setFull(false); // the browser's own Esc / exit
    });
    ui.form.addEventListener('submit', function (e) { e.preventDefault(); saveEditor(); });
    ui.edCancel.addEventListener('click', closeEditor);
    ui.edX.addEventListener('click', closeEditor);
    ui.edDel.addEventListener('click', function () { closeEditor(); deleteSelected(); });
    ui.edDup.addEventListener('click', function () { closeEditor(); duplicateSelected(); });
    ui.edSize.addEventListener('input', function () { ui.edSizeVal.textContent = Math.round(ui.edSize.value * 100) + '%'; });
    ui.dlg.addEventListener('close', function () { ed = null; });
    ui.dlg.addEventListener('click', function (e) { if (e.target === ui.dlg) closeEditor(); }); // the backdrop
    ui.title.addEventListener('input', saveDraft);
    ui.zone.addEventListener('change', function () { setZone(ui.zone.value); });

    document.addEventListener('keydown', function (e) {
      if (ui.dlg.open) return; // the dialog handles its own keys
      var typing = /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName);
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
      }
    });
  }

  /* ---------- start ---------- */
  buildTypeControls();
  bindControls();
  syncButtons();

  fetch(stage.dataset.regions)
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (data) {
      var draft = loadDraft();
      if (draft && regionIdKnown(data, draft.zone)) {
        ui.title.value = draft.title || ui.title.value;
        zoneChoice = ZONES[draft.zoneChoice] || draft.zoneChoice === 'random' ? draft.zoneChoice : 'random';
        zone = draft.zone;
        ui.zone.value = zoneChoice;
        markers = draft.markers.filter(function (m) { return TYPES[m.type]; });
        nextId = Math.max(draft.nextId || 1, markers.reduce(function (n, m) { return Math.max(n, m.id + 1); }, 1));
        build(data);
        changed();
      } else {
        setZone('random');
        build(data);
        samplePlan();
        undoStack = [];
        syncButtons();
      }
    })
    .catch(function () {
      view.innerHTML = '<p class="mgm-loading">The map could not be loaded. Try refreshing the page.</p>';
    });

  function regionIdKnown(data, id) {
    return data.regions.some(function (g) { return g.id === id && g.type === 'start'; });
  }
})();
