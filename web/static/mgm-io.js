/* MGM planner (/mgm): image export, share link, plan and teams files and the Discord briefing. Client-only; talks to mgm.js through window.MGM. */
(function () {
  'use strict';

  var FILE_MAX = 64 * 1024;        // largest plan or teams file / decoded share link we accept
  var HASH_MAX = 60000;            // longest share link payload we try to decode
  var SCALE = 2;                   // the exported PNG is drawn at 2x by default so it stays sharp when pasted into Discord; the picker can drop it to 1x
  var SCALE_KEY = 'mgm-img-scale';
  var HEAD = 84, PAD = 28;
  var MAP_K = 1.2;                 // the map is drawn this much bigger than its 1000 units
  var LEG_ROW = 32;                // height of one legend row
  var LEG_COLS = 2;                // the legend is laid out in this many columns
  var MOVE_COLOR = '#7cc4e8';

  var M = window.MGM;
  var stage = document.getElementById('mgm-stage');
  if (!M || !stage) return;

  var el = function (id) { return document.getElementById(id); };
  var ui = {
    imgScale: el('mgm-img-scale'), imgCopy: el('mgm-img-copy'), imgSave: el('mgm-img-save'), link: el('mgm-link'), text: el('mgm-text'),
    planSelect: el('mgm-plan-select'), planNew: el('mgm-plan-new'), planDup: el('mgm-plan-dup'), planDel: el('mgm-plan-del'),
    planSave: el('mgm-plan-save'), planOpen: el('mgm-plan-open'), teamsSave: el('mgm-teams-save'), teamsOpen: el('mgm-teams-open'),
    file: el('mgm-file'), toast: el('mgm-toast'),
    dlg: el('mgm-import'), dlgKind: el('mgm-import-kind'), dlgTitle: el('mgm-import-title'), dlgText: el('mgm-import-text'),
    dlgMerge: el('mgm-import-merge'), dlgReplace: el('mgm-import-replace'), dlgCancel: el('mgm-import-cancel')
  };

  try { if (localStorage.getItem(SCALE_KEY) === '1') SCALE = 1; } catch (e) {}
  ui.imgScale.value = String(SCALE);
  ui.imgScale.addEventListener('change', function () {
    SCALE = ui.imgScale.value === '1' ? 1 : 2;
    try { localStorage.setItem(SCALE_KEY, String(SCALE)); } catch (e) {}
  });

  /* ---------- small helpers ---------- */
  var toastTimer = 0;
  function toast(msg) {
    ui.toast.textContent = msg;
    ui.toast.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { ui.toast.hidden = true; }, 4200);
  }
  function slug() {
    return (M.plan().title || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40) || 'mgm-plan';
  }
  /* Save as: the browser's Save dialog (rename, pick the folder) where it has one, a plain download elsewhere. Resolves false if cancelled. */
  function saveBlob(blob, name) {
    var ext = (/\.[a-z0-9]+$/i.exec(name) || ['.bin'])[0];
    if (window.showSaveFilePicker) {
      var accept = {};
      accept[blob.type || 'application/octet-stream'] = [ext];
      return window.showSaveFilePicker({ suggestedName: name, types: [{ description: ext === '.png' ? 'PNG image' : 'JSON file', accept: accept }] })
        .then(function (handle) { return handle.createWritable(); })
        .then(function (w) { return w.write(blob).then(function () { return w.close(); }); })
        .then(function () { return true; }, function (e) {
          if (e && e.name === 'AbortError') return false; // the person closed the dialog
          downloadBlob(blob, name);
          return true;
        });
    }
    downloadBlob(blob, name);
    return Promise.resolve(true);
  }
  function downloadBlob(blob, name) {
    var a = document.createElement('a');
    var url = URL.createObjectURL(blob);
    a.href = url;
    a.download = name;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
  }
  function saveJson(obj, name) {
    return saveBlob(new Blob([JSON.stringify(obj, null, 2)], { type: 'application/json' }), name).then(function (ok) { if (ok) toast('Saved ' + name); });
  }
  function copyText(text) {
    var fallback = function () {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.cssText = 'position:fixed;top:0;left:0;opacity:0';
      document.body.appendChild(ta);
      ta.select();
      var ok = false;
      try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
      ta.remove();
      return ok;
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text).then(function () { return true; }, function () { return fallback(); });
    }
    return Promise.resolve(fallback());
  }
  function cssVar(name, fallback) {
    return getComputedStyle(document.documentElement).getPropertyValue(name).trim() || fallback;
  }
  function loadImage(url) {
    return new Promise(function (resolve, reject) {
      var img = new Image();
      img.onload = function () { resolve(img); };
      img.onerror = function () { reject(new Error('image ' + url)); };
      img.src = url;
    });
  }

  /* ---------- PNG export ---------- */
  function arrowsFirst(list) { // movement arrows sit behind every other marker
    return list.filter(function (m) { return m.type === 'move'; }).concat(list.filter(function (m) { return m.type !== 'move'; }));
  }
  function rr(ctx, x, y, w, h, r) { // rounded rectangle path (roundRect is not everywhere yet)
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }
  function wrap(ctx, text, maxW) {
    var words = text.split(' '), lines = [], line = '';
    words.forEach(function (w) {
      var test = line ? line + ' ' + w : w;
      if (line && ctx.measureText(test).width > maxW) { lines.push(line); line = w; } else line = test;
    });
    if (line) lines.push(line);
    return lines;
  }
  function teamsOf(st, ids) {
    return (ids || []).map(function (id) { return st.teams.filter(function (t) { return t.id === id; })[0]; }).filter(Boolean);
  }
  function inkFor(hex) { // dark text on a light team colour, white on a dark one (same rule as the page)
    var n = parseInt(String(hex).slice(1), 16), r = n >> 16 & 255, g = n >> 8 & 255, b = n & 255;
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255 > 0.58 ? '#10160f' : '#ffffff';
  }
  function drawChips(ctx, cx, bottomY, list) { // name tags in the team colours, stacked upwards from bottomY
    ctx.font = '700 9px Inter, sans-serif';
    ctx.textAlign = 'center';
    list.forEach(function (t, i) {
      var w = 10 + t.name.length * 5.4, y = bottomY - 13 - i * 15;
      rr(ctx, cx - w / 2, y, w, 13, 6.5);
      ctx.fillStyle = t.color;
      ctx.fill();
      ctx.lineWidth = 1.2;
      ctx.strokeStyle = 'rgba(10,19,16,0.85)';
      ctx.stroke();
      ctx.fillStyle = inkFor(t.color);
      ctx.fillText(t.name, cx, y + 9.5);
    });
  }
  function outlinedLabel(ctx, text, x, y) {
    ctx.font = '600 16px Inter, sans-serif';
    ctx.textAlign = 'center';
    ctx.lineJoin = 'round';
    ctx.lineWidth = 4;
    ctx.strokeStyle = 'rgba(0,0,0,0.85)';
    ctx.strokeText(text, x, y);
    ctx.fillStyle = '#fff';
    ctx.fillText(text, x, y);
  }

  /* the text under the map: the teams (purpose, members, where they are sent) and any duplicate-name warnings */
  function followers(t) { // the members without the leader, who is named once in the heading
    return t.members.filter(function (n) { return !t.leader || n.toLowerCase() !== t.leader.toLowerCase(); });
  }
  function summaryBlocks(s, note, phaseNote, phaseName) {
    var blocks = [];
    if (s.teams.length) blocks.push({ head: 'TEAMS' });
    s.teams.forEach(function (it) {
      var t = it.team;
      blocks.push({
        color: t.color,
        text: t.name + ' \u00b7 ' + it.purpose + (t.leader ? ' (leader: ' + t.leader + ')' : '') + ': ' + (followers(t).join(', ') || '-') +
          (t.note ? '  \u2014 ' + t.note : '')
      });
    });
    if (note) {
      blocks.push({ head: 'NOTES' });
      note.split('\n').forEach(function (line) { if (line.trim()) blocks.push({ text: line.trim() }); });
    }
    if (phaseNote) {
      blocks.push({ head: phaseName.toUpperCase() + ' NOTE' });
      phaseNote.split('\n').forEach(function (line) { if (line.trim()) blocks.push({ text: line.trim() }); });
    }
    if (s.warnings.length) {
      blocks.push({ head: 'CHECK', warn: true });
      s.warnings.forEach(function (w) { blocks.push({ text: w, warn: true }); });
    }
    return blocks;
  }

  function renderCanvas() {
    var st = M.state(), s = M.summary();
    var urls = { map: stage.dataset.map, vault: stage.dataset.vault, post: stage.dataset.post, tower: stage.dataset.tower };
    var fonts = document.fonts && document.fonts.load ? Promise.all([document.fonts.load('600 16px Inter'), document.fonts.load('600 30px Cinzel')]).catch(function () {}) : Promise.resolve();
    return Promise.all([fonts, loadImage(urls.map), loadImage(urls.vault), loadImage(urls.post), loadImage(urls.tower)]).then(function (r) {
      var imgs = { map: r[1], vault: r[2], post: r[3], tower: r[4] };
      var gold = cssVar('--gold-bright', '#e2c07f'), muted = cssVar('--muted', '#90a59a'), text = cssVar('--text', '#eef2ee');
      var panel = cssVar('--panel', '#0f1c17'), bg = cssVar('--bg', '#0a1310');

      // the teams go in a column to the right of the map; measure it first so the canvas is tall enough
      var MAPW = Math.round(st.size * MAP_K), scratch = document.createElement('canvas').getContext('2d');
      var blocks = summaryBlocks(s, st.note, (st.phaseNotes[st.viewPhase - 1] || '').trim(), st.phases[st.viewPhase]), SIDE = 480, W = MAPW + SIDE, sumH = 0;
      scratch.font = '18px Inter, sans-serif';
      blocks.forEach(function (b) {
        if (b.head) { b.gap = sumH ? 22 : 0; b.h = 34 + b.gap; sumH += b.h; return; } // a gap above every heading but the first
        b.lines = wrap(scratch, b.text, SIDE - PAD * 2 - (b.color ? 20 : 0));
        b.h = b.lines.length * 26 + 8;
        sumH += b.h;
      });

      var legendRows = Math.ceil(Object.keys(st.types).length / LEG_COLS), legendH = 34 + legendRows * LEG_ROW; // the legend sits under the text at the bottom of the side column
      var H = HEAD + Math.max(MAPW, PAD + sumH + PAD + legendH + PAD);
      var canvas = document.createElement('canvas');
      canvas.width = Math.round(W * SCALE);
      canvas.height = Math.round(H * SCALE);
      var ctx = canvas.getContext('2d');
      ctx.scale(SCALE, SCALE);
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, W, H);

      // header strip
      ctx.fillStyle = panel;
      ctx.fillRect(0, 0, W, HEAD);
      ctx.fillStyle = gold;
      ctx.fillRect(0, HEAD - 2, W, 2);
      ctx.textAlign = 'left';
      ctx.fillStyle = text;
      ctx.font = '600 30px Cinzel, serif';
      ctx.fillText(st.title || 'MGM plan', PAD, 44);
      ctx.fillStyle = muted;
      ctx.font = '500 15px Inter, sans-serif';
      ctx.fillText('Start: ' + st.zoneName + (st.viewPhase ? '  ·  ' + st.phases[st.viewPhase] + ' phase' : '') + '  ·  ' + st.visibleMarkers.length + (st.visibleMarkers.length === 1 ? ' marker' : ' markers'), PAD, 68);
      ctx.textAlign = 'right';
      ctx.fillStyle = gold;
      ctx.font = '600 12px Inter, sans-serif';
      ctx.fillText('ORDER OF WAN SHI TONG  ·  MGM PLAN', W - PAD, 44);

      // map, with its own origin so the marker maths matches the on-page SVG
      ctx.save();
      ctx.translate(0, HEAD);
      ctx.scale(MAP_K, MAP_K);
      ctx.drawImage(imgs.map, 0, 0, st.size, st.size);

      st.regions.forEach(function (g) {
        if (g.type !== 'start') return;
        var mine = g.id === st.zone;
        ctx.fillStyle = mine ? 'rgba(226,192,127,0.16)' : 'rgba(0,0,0,0.38)';
        ctx.fill(new Path2D(g.path));
        if (mine) {
          ctx.lineWidth = 5;
          ctx.lineCap = 'square';
          ctx.strokeStyle = gold;
          ctx.stroke(new Path2D(g.outline));
          rr(ctx, g.anchor[0] - 56, g.anchor[1] - 12, 112, 24, 12);
          ctx.fillStyle = 'rgba(10,19,16,0.88)';
          ctx.fill();
          ctx.lineWidth = 1.5;
          ctx.stroke();
          ctx.fillStyle = gold;
          ctx.font = '600 11px Inter, sans-serif';
          ctx.textAlign = 'center';
          ctx.fillText('YOUR START', g.anchor[0], g.anchor[1] + 4);
        }
      });
      st.regions.forEach(function (g) {
        var img = imgs[g.type];
        if (!img || g.type === 'start' || g.type === 'empty') return;
        var w = st.icon[g.type], h = w * 300 / 280;
        ctx.save();
        ctx.shadowColor = 'rgba(0,0,0,0.55)';
        ctx.shadowBlur = 3;
        ctx.shadowOffsetY = 2;
        ctx.drawImage(img, g.anchor[0] - w / 2, g.anchor[1] - h * 0.62, w, h);
        ctx.restore();
      });
      st.regions.forEach(function (g) {
        var list = teamsOf(st, st.buildingTeams[g.id]);
        if (!list.length) return;
        var h = st.icon[g.type] * 300 / 280;
        ctx.beginPath();
        ctx.arc(g.anchor[0], g.anchor[1] - h * 0.1, st.icon[g.type] * 0.58, 0, Math.PI * 2);
        ctx.fillStyle = list[0].color + '2e';
        ctx.fill();
        ctx.lineWidth = 3;
        ctx.strokeStyle = list[0].color;
        ctx.stroke();
        drawChips(ctx, g.anchor[0], g.anchor[1] - h * 0.62 - 4, list);
      });

      var shapes = {}; // one Path2D per icon path
      var shapeOf = function (t) { return shapes[t.path] || (shapes[t.path] = new Path2D(t.path)); };
      arrowsFirst(st.visibleMarkers).forEach(function (m) {
        var t = st.types[m.type], sz = m.size || 1;
        if (m.type === 'move') {
          var lw = 4 * sz, dx = m.x2 - m.x, dy = m.y2 - m.y, len = Math.hypot(dx, dy) || 1, ux = dx / len, uy = dy / len;
          ctx.lineCap = 'round';
          ctx.lineWidth = lw;
          ctx.strokeStyle = MOVE_COLOR;
          ctx.beginPath();
          ctx.moveTo(m.x, m.y);
          ctx.lineTo(m.x2, m.y2);
          ctx.stroke();
          var tx = m.x2 + ux * lw, ty = m.y2 + uy * lw, bx = tx - ux * 5 * lw, by = ty - uy * 5 * lw; // arrow head, as the SVG marker draws it
          ctx.fillStyle = MOVE_COLOR;
          ctx.beginPath();
          ctx.moveTo(tx, ty);
          ctx.lineTo(bx - uy * 2.5 * lw, by + ux * 2.5 * lw);
          ctx.lineTo(bx + uy * 2.5 * lw, by - ux * 2.5 * lw);
          ctx.closePath();
          ctx.fill();
          [[m.x, m.y], [m.x2, m.y2]].forEach(function (p) {
            ctx.beginPath();
            ctx.arc(p[0], p[1], 6 * sz, 0, Math.PI * 2);
            ctx.fillStyle = MOVE_COLOR;
            ctx.fill();
            ctx.lineWidth = 2;
            ctx.strokeStyle = 'rgba(10,19,16,0.9)';
            ctx.stroke();
          });
          if (m.label) outlinedLabel(ctx, m.label, (m.x + m.x2) / 2, (m.y + m.y2) / 2 - 10);
          return;
        }
        var mine = teamsOf(st, m.teams);
        ctx.beginPath();
        ctx.arc(m.x, m.y, 17 * sz, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(10,19,16,0.92)';
        ctx.fill();
        ctx.lineWidth = 2.5;
        ctx.strokeStyle = mine.length ? mine[0].color : t.color;
        ctx.stroke();
        if (t.path) {
          ctx.save();
          var is = 0.92 * sz * (t.scale || 1); // icon scale: 1 for the shield, bigger for the swords
          ctx.translate(m.x - 12 * is, m.y - 12 * is - (t.scale ? 0 : 0.46 * sz));
          ctx.scale(is, is);
          ctx.fillStyle = t.color;
          ctx.fill(shapeOf(t));
          ctx.restore();
        } else {
          ctx.font = '600 ' + 21 * sz + 'px Inter, "Segoe UI Symbol", sans-serif';
          ctx.textAlign = 'center';
          ctx.fillStyle = t.color;
          ctx.fillText(t.glyph, m.x, m.y + 7 * sz);
        }
        if (mine.length) drawChips(ctx, m.x, m.y - 17 * sz - 6, mine);
        if (m.label) outlinedLabel(ctx, m.label, m.x, m.y + 17 * sz + 19);
      });
      ctx.restore();

      // the teams column
      if (SIDE) {
        ctx.fillStyle = panel;
        ctx.fillRect(MAPW, HEAD, SIDE, H - HEAD);
        ctx.fillStyle = 'rgba(201,168,106,0.25)';
        ctx.fillRect(MAPW, HEAD, 1.5, H - HEAD);
        var y = HEAD + PAD;
        blocks.forEach(function (b) {
          var tx = MAPW + PAD;
          if (b.head) {
            ctx.font = '600 14px Inter, sans-serif';
            ctx.fillStyle = b.warn ? '#f0c27f' : gold;
            ctx.textAlign = 'left';
            ctx.fillText(b.head, tx, y + b.gap + 16);
            y += b.h;
            return;
          }
          if (b.color) {
            ctx.beginPath();
            ctx.arc(tx + 6, y + 11, 6, 0, Math.PI * 2);
            ctx.fillStyle = b.color;
            ctx.fill();
            tx += 20;
          }
          ctx.font = '18px Inter, sans-serif';
          ctx.fillStyle = b.warn ? '#f0c27f' : text;
          ctx.textAlign = 'left';
          b.lines.forEach(function (line, i) { ctx.fillText(line, tx, y + 17 + i * 26); });
          y += b.h;
        });
      }
      // legend, at the bottom of the side column
      var lx0 = MAPW + PAD, ly = H - PAD - legendH, lx = lx0;
      ctx.font = '600 14px Inter, sans-serif';
      ctx.fillStyle = gold;
      ctx.textAlign = 'left';
      ctx.fillText('LEGEND', lx0, ly + 16);
      Object.keys(st.types).forEach(function (k, i) {
        var t = st.types[k], cy = ly + 34 + (i % legendRows) * LEG_ROW + 13;
        lx = lx0 + Math.floor(i / legendRows) * Math.floor((SIDE - PAD * 2) / LEG_COLS); // fills a column top to bottom, then the next
        ctx.beginPath();
        ctx.arc(lx + 11, cy, 11, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(10,19,16,0.92)';
        ctx.fill();
        ctx.lineWidth = 2;
        ctx.strokeStyle = t.color;
        ctx.stroke();
        if (t.path) {
          ctx.save();
          var ls = 0.6 * (t.scale || 1);
          ctx.translate(lx + 11 - 12 * ls, cy - 12 * ls - (t.scale ? 0 : 0.3));
          ctx.scale(ls, ls);
          ctx.fillStyle = t.color;
          ctx.fill(shapeOf(t));
          ctx.restore();
        } else {
          ctx.font = '600 13px Inter, "Segoe UI Symbol", sans-serif';
          ctx.textAlign = 'center';
          ctx.fillStyle = t.color;
          ctx.fillText(t.glyph, lx + 11, cy + 4.5);
        }
        ctx.font = '500 14px Inter, sans-serif';
        ctx.textAlign = 'left';
        ctx.fillStyle = text;
        ctx.fillText(t.label, lx + 30, cy + 5);
      });
      return canvas;
    });
  }
  function canvasBlob(canvas) {
    return new Promise(function (resolve, reject) {
      canvas.toBlob(function (b) { if (b) resolve(b); else reject(new Error('toBlob')); }, 'image/png');
    });
  }
  function downloadImage() {
    return renderCanvas().then(canvasBlob).then(function (blob) { return saveBlob(blob, slug() + '.png'); }).then(function (ok) { if (ok) toast('PNG saved.'); });
  }
  function copyImage() {
    var work = renderCanvas().then(canvasBlob);
    if (!(navigator.clipboard && navigator.clipboard.write && window.ClipboardItem)) {
      return work.then(function (blob) { saveBlob(blob, slug() + '.png'); toast('Copying images is not available here, so the PNG was downloaded.'); });
    }
    // the promise goes into the ClipboardItem so the click's permission is still valid while the canvas is drawn
    return navigator.clipboard.write([new ClipboardItem({ 'image/png': work })]).then(
      function () { toast('Image copied. Paste it into Discord or any editor.'); },
      function () {
        return work.then(function (blob) { saveBlob(blob, slug() + '.png'); toast('The clipboard was blocked, so the PNG was downloaded instead.'); });
      });
  }

  /* ---------- share link ---------- */
  function toB64(bytes) {
    var bin = '';
    for (var i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
    return btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  }
  function fromB64(str) {
    str = str.replace(/-/g, '+').replace(/_/g, '/');
    while (str.length % 4) str += '=';
    var bin = atob(str), out = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }
  function pipe(bytes, stream) {
    var w = stream.writable.getWriter();
    w.write(bytes);
    w.close();
    var reader = stream.readable.getReader(), chunks = [], total = 0;
    return (function pump() {
      return reader.read().then(function (r) {
        if (r.done) {
          var out = new Uint8Array(total), at = 0;
          chunks.forEach(function (c) { out.set(c, at); at += c.length; });
          return out;
        }
        total += r.value.length;
        if (total > FILE_MAX * 4) { reader.cancel(); throw new Error('too large'); }
        chunks.push(r.value);
        return pump();
      });
    })();
  }
  function encodePlan() {
    // the compact form (arrays, whole-number coordinates, no defaults), deflated: 'Z' deflated, 'J' plain. Older 'z' / 'j' links still open.
    var bytes = new TextEncoder().encode(JSON.stringify(M.pack()));
    if (typeof CompressionStream === 'function') {
      return pipe(bytes, new CompressionStream('deflate-raw')).then(function (z) { return 'Z' + toB64(z); });
    }
    return Promise.resolve('J' + toB64(bytes));
  }
  function decodePlan(payload) {
    if (payload.length > HASH_MAX) return Promise.reject(new Error('too long'));
    var bytes = fromB64(payload.slice(1));
    var raw;
    var kind = payload[0];
    if ((kind === 'z' || kind === 'Z') && typeof DecompressionStream === 'function') raw = pipe(bytes, new DecompressionStream('deflate-raw'));
    else if (kind === 'j' || kind === 'J') raw = Promise.resolve(bytes);
    else return Promise.reject(new Error('unsupported'));
    return raw.then(function (b) {
      if (b.length > FILE_MAX) throw new Error('too large');
      var obj = JSON.parse(new TextDecoder().decode(b));
      return kind === 'Z' || kind === 'J' ? M.unpack(obj) : obj;
    });
  }
  function copyLink() {
    return encodePlan().then(function (payload) {
      var url = location.origin + location.pathname + '#p=' + payload;
      return copyText(url).then(function (ok) {
        toast(ok ? 'Link copied. It holds your whole plan, so anyone with it can open it.' : 'Could not copy the link.');
      });
    });
  }
  function openFromHash() {
    var m = /^#p=(.+)$/.exec(location.hash);
    if (!m) return;
    var payload = m[1];
    history.replaceState(null, '', location.pathname + location.search);
    decodePlan(payload).then(function (raw) {
      var plan = M.sanitizePlan(raw);
      if (!plan) throw new Error('invalid');
      if (!M.plans.add(plan)) throw new Error('full');
      toast('Opened the shared plan as a new plan.');
    }).catch(function (e) { toast(e && e.message === 'full' ? 'You already have ' + M.plans.max + ' plans. Delete one, then open the link again.' : 'That share link is damaged or too large, so it was ignored.'); });
  }

  /* ---------- plan and teams files ---------- */
  function savePlanFile() {
    var p = M.plan();
    saveJson({ kind: 'mgm-plan', v: 1, title: p.title, note: p.note, phaseNotes: p.phaseNotes, zoneChoice: p.zoneChoice, zone: p.zone, markers: p.markers, teams: p.teams, buildingTeams: p.buildingTeams, nextId: p.nextId }, slug() + '.mgmplan.json');
  }
  function saveTeamsFile() {
    var r = M.exportTeams();
    if (!r.teams.length) { toast('No teams to save yet. Add a team first.'); return; }
    saveJson(r, slug() + '.mgmteams.json');
  }
  var pickKind = null;
  function pickFile(kind) {
    pickKind = kind;
    ui.file.value = '';
    ui.file.click();
  }
  function readFile(file) {
    if (file.size > FILE_MAX) return Promise.reject(new Error('That file is too large for the planner (64 KB limit).'));
    return file.text().then(function (t) {
      try { return JSON.parse(t); } catch (e) { throw new Error('That file is not valid JSON.'); }
    });
  }
  /* ask Replace / Merge / Cancel; resolves 'replace', 'merge' or null */
  function ask(kind, title, text, canMerge, yes) {
    return new Promise(function (resolve) {
      ui.dlgKind.textContent = kind;
      ui.dlgTitle.textContent = title;
      ui.dlgText.textContent = text;
      ui.dlgMerge.hidden = !canMerge;
      ui.dlgReplace.textContent = yes || 'Replace';
      var answer = null;
      var done = function (a) { answer = a; ui.dlg.close(); };
      var onMerge = function () { done('merge'); }, onReplace = function () { done('replace'); }, onCancel = function () { done(null); };
      var onClose = function () {
        ui.dlgMerge.removeEventListener('click', onMerge);
        ui.dlgReplace.removeEventListener('click', onReplace);
        ui.dlgCancel.removeEventListener('click', onCancel);
        ui.dlg.removeEventListener('close', onClose);
        resolve(answer);
      };
      ui.dlgMerge.addEventListener('click', onMerge);
      ui.dlgReplace.addEventListener('click', onReplace);
      ui.dlgCancel.addEventListener('click', onCancel);
      ui.dlg.addEventListener('close', onClose);
      ui.dlg.showModal();
    });
  }
  function onFile() {
    var file = ui.file.files && ui.file.files[0], kind = pickKind;
    if (!file) return;
    readFile(file).then(function (raw) {
      if (kind === 'plan') {
        var plan = raw && raw.kind === 'mgm-plan' ? M.sanitizePlan(raw) : null;
        if (!plan) throw new Error('That is not a plan file saved by this planner.');
        if (!M.plans.add(plan)) throw new Error('You already have ' + M.plans.max + ' plans. Delete one, then open the file again.');
        toast('Opened "' + plan.title + '" as a new plan.');
        return;
      }
      var tf = M.sanitizeTeams(raw);
      if (!tf) throw new Error('That is not a teams file saved by this planner.');
      var text = tf.teams.length + (tf.teams.length === 1 ? ' team' : ' teams') + ' (' + tf.teams.map(function (t) { return t.name; }).join(', ') +
        '). Merge adds the members to teams with the same name and adds the rest. Replace swaps the whole list, and markers sent to a team the file does not have lose it.';
      return ask('OPEN TEAMS FILE', 'Merge or replace the teams?', text, true).then(function (a) {
        if (!a) return;
        var r = M.applyTeams(tf, a);
        toast((a === 'merge' ? 'Teams merged.' : 'Teams replaced.') + (r.added ? ' ' + r.added + ' added.' : '') + (r.removed ? ' ' + r.removed + ' removed.' : ''));
      });
    }).catch(function (e) { toast(e.message || 'Could not read that file.'); });
  }

  /* ---------- Discord briefing ---------- */
  function briefing() {
    var st = M.state(), s = M.summary();
    var probe = document.createElement('canvas').getContext('2d');
    var paths = st.regions.filter(function (g) { return g.type !== 'empty'; }).map(function (g) {
      return { name: g.type === 'start' ? (g.id === st.zone ? 'your start' : g.name + ' start') : g.name, path: new Path2D(g.path) };
    });
    var where = function (x, y) {
      for (var i = 0; i < paths.length; i++) if (probe.isPointInPath(paths[i].path, x, y)) return paths[i].name;
      return '';
    };
    var names = function (ids) { return teamsOf(st, ids).map(function (t) { return t.name; }); };
    var lines = ['**' + (st.title || 'MGM plan') + '** \u00b7 start: ' + st.zoneName];
    if (s.teams.length) {
      lines.push('', '**Teams**');
      s.teams.forEach(function (it) {
        var t = it.team;
        lines.push('- ' + t.name + ' (' + it.purpose + (t.leader ? ', leader: ' + t.leader : '') + '): ' + (followers(t).join(', ') || '-') + (t.note ? ' \u2014 ' + t.note : ''));
      });
    }
    if (st.note) lines.push('', '**Notes**', st.note);
    var pnotes = st.phaseNotes.map(function (n) { return n.trim(); });
    if (st.markers.length || pnotes.some(Boolean)) {
      lines.push('', '**Plan**');
      var tagOf = function (m) {
        var t = st.types[m.type], named = m.label && m.label !== t.label && !new RegExp('^' + t.label + ' \\d+$').test(m.label);
        return named ? ' "' + m.label + '"' : '';
      };
      var spot = function (x, y) { return where(x, y) || 'open ground'; };
      var count = 0;
      var planLines = function (group) { // the steps of one group, numbered on from the previous one
        M.planSteps(group, where).forEach(function (s) {
          var n = (++count) + '. ', mv = s.move, ra = s.rally, who = ra ? names(ra.teams) : [];
          var teamText = who.length ? ' [' + who.join(', ') + ']' : '';
          if (mv && ra) { // a Movement that ends on a Rally reads as one line
            lines.push(n + 'Move' + tagOf(mv) + ' and Rally from ' + spot(mv.x, mv.y) + ' to ' + spot(mv.x2, mv.y2) + teamText);
          } else if (mv) {
            var a = where(mv.x, mv.y), b = where(mv.x2, mv.y2);
            lines.push(n + 'Move' + tagOf(mv) + (a || b ? ': ' + spot(mv.x, mv.y) + ' → ' + spot(mv.x2, mv.y2) : ''));
          } else {
            var at = where(ra.x, ra.y);
            lines.push(n + st.types[ra.type].label + tagOf(ra) + (at ? ' at ' + at : '') + teamText);
          }
        });
      };
      if (!st.markers.some(function (m) { return M.phaseOf(m); }) && !pnotes.some(Boolean)) planLines(st.markers); // no phases used: one plain list
      else [[0, 'Any phase'], [1, st.phases[1]], [2, st.phases[2]], [3, st.phases[3]]].forEach(function (g) {
        var group = st.markers.filter(function (m) { return M.phaseOf(m) === g[0]; });
        var pn = g[0] ? pnotes[g[0] - 1] : '';
        if (!group.length && !pn) return;
        lines.push('*' + g[1] + '*');
        if (pn) lines.push(pn);
        planLines(group);
      });
    }
    var held = Object.keys(st.buildingTeams).map(function (k) {
      var g = st.regions.filter(function (r) { return r.id === k; })[0];
      return g && names(st.buildingTeams[k]).length ? g.name + ' [' + names(st.buildingTeams[k]).join(', ') + ']' : '';
    }).filter(Boolean);
    if (held.length) lines.push('', '**Buildings**', held.map(function (h) { return '- ' + h; }).join('\n'));
    if (s.warnings.length) {
      lines.push('', '**Check**');
      s.warnings.forEach(function (w) { lines.push('- ' + w); });
    }
    return lines.join('\n');
  }
  function copyBriefing() {
    var text = briefing();
    return copyText(text).then(function (ok) {
      if (!ok) toast('Could not copy the text.');
      else toast(text.length > 2000 ? 'Copied, but it is over Discord’s 2,000 character limit, so post it in two parts.' : 'Briefing copied. Paste it into your channel.');
    });
  }

  /* ---------- wiring ---------- */
  function guard(fn) {
    return function () {
      Promise.resolve().then(fn).catch(function () { toast('Something went wrong. Try again.'); });
    };
  }
  ui.imgCopy.addEventListener('click', guard(copyImage));
  ui.imgSave.addEventListener('click', guard(downloadImage));
  ui.link.addEventListener('click', guard(copyLink));
  ui.text.addEventListener('click', guard(copyBriefing));
  ui.planSave.addEventListener('click', savePlanFile);
  ui.planOpen.addEventListener('click', function () { pickFile('plan'); });
  ui.teamsSave.addEventListener('click', saveTeamsFile);
  ui.teamsOpen.addEventListener('click', function () { pickFile('teams'); });
  ui.file.addEventListener('change', onFile);

  /* ---------- plans ---------- */
  function renderPlans() {
    var list = M.plans.list(), seen = {};
    ui.planSelect.textContent = '';
    list.forEach(function (p) {
      var o = document.createElement('option');
      seen[p.title] = (seen[p.title] || 0) + 1;
      o.value = p.id;
      o.textContent = (p.title || 'Untitled') + (seen[p.title] > 1 ? ' (' + seen[p.title] + ')' : '') + ' \u00b7 ' + p.markers + (p.markers === 1 ? ' marker' : ' markers');
      ui.planSelect.appendChild(o);
    });
    ui.planSelect.value = M.plans.currentId();
    ui.planNew.disabled = ui.planDup.disabled = list.length >= M.plans.max;
    ui.planDel.disabled = !list.length;
  }
  ui.planSelect.addEventListener('change', function () { M.plans.switchTo(ui.planSelect.value); });
  ui.planNew.addEventListener('click', function () { if (!M.plans.create()) toast('You already have ' + M.plans.max + ' plans. Delete one first.'); });
  ui.planDup.addEventListener('click', function () { if (!M.plans.duplicate()) toast('You already have ' + M.plans.max + ' plans. Delete one first.'); });
  ui.planDel.addEventListener('click', function () {
    var id = M.plans.currentId(), cur = M.plans.list().filter(function (p) { return p.id === id; })[0];
    ask('DELETE PLAN', 'Delete "' + (cur ? cur.title : 'this plan') + '"?', 'This removes the plan from this browser and cannot be undone. Save a plan file first if you want a copy.', false, 'Delete')
      .then(function (a) { if (a) { M.plans.remove(id); toast('Plan deleted.'); } });
  });
  document.addEventListener('mgm:plans', renderPlans);
  document.addEventListener('mgm:savefail', function () { toast('Could not save in this browser (storage is full or blocked). Save a plan file to keep your work.'); });
  renderPlans();

  if (M.ready) openFromHash(); else document.addEventListener('mgm:ready', openFromHash, { once: true });
})();
