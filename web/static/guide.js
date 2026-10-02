// Guide page: tab switching, Contents scroll-spy + progress, and the command filter.
// Progressive enhancement only; no storage, no network.
(function () {
  var root = document.documentElement;
  var nav = document.querySelector('.nav');
  var tabsBar = document.querySelector('.guide-tabs');
  var tabs = document.querySelectorAll('.guide-tab');
  var panels = { bot: document.getElementById('panel-bot'), desktop: document.getElementById('panel-desktop') };
  var current = 'bot';

  // Sticky offsets depend on the real nav height.
  function setNavHeight() {
    if (nav) root.style.setProperty('--nav-h', nav.offsetHeight + 'px');
  }
  setNavHeight();
  window.addEventListener('resize', setNavHeight);

  // --- Tabs ---
  function moveInk() {
    var active = document.querySelector('.guide-tab.active');
    if (!active || !tabsBar) return;
    tabsBar.style.setProperty('--ink-x', active.offsetLeft + 'px');
    tabsBar.style.setProperty('--ink-w', active.offsetWidth + 'px');
  }
  function showTab(name, updateHash) {
    if (!panels[name]) return;
    current = name;
    Object.keys(panels).forEach(function (key) { panels[key].hidden = key !== name; });
    tabs.forEach(function (t) {
      var on = t.getAttribute('data-tab') === name;
      t.classList.toggle('active', on);
      t.setAttribute('aria-selected', on ? 'true' : 'false');
    });
    moveInk();
    if (updateHash && history.replaceState) history.replaceState(null, '', '#' + name);
    onScroll();
  }
  document.querySelectorAll('[data-tab]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      e.preventDefault();
      showTab(el.getAttribute('data-tab'), true);
      window.scrollTo({ top: 0 });
    });
  });
  window.addEventListener('resize', moveInk);
  if (tabsBar) {
    // Wait for the web font so the ink measures the final tab widths.
    var ready = function () { moveInk(); tabsBar.classList.add('ready'); };
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(ready); else ready();
    moveInk();
    tabsBar.classList.add('ready');
  }
  if (location.hash === '#desktop') showTab('desktop', false);

  // --- Contents scroll-spy + progress ---
  var list = document.querySelector('.toc-list');
  var progress = document.querySelector('.toc-progress span');
  var links = Array.prototype.slice.call(document.querySelectorAll('.toc-link'));
  var targets = links.map(function (a) { return document.querySelector(a.getAttribute('href')); });
  var ticking = false;

  function setActive(link) {
    links.forEach(function (a) { a.classList.toggle('active', a === link); });
    if (list && link) {
      list.style.setProperty('--y', link.offsetTop + 'px');
      list.style.setProperty('--h', link.offsetHeight + 'px');
    }
  }
  function onScroll() {
    ticking = false;
    if (current !== 'bot') return;
    var line = (nav ? nav.offsetHeight : 0) + 120;
    var active = links[0];
    links.forEach(function (a, i) {
      var t = targets[i];
      if (t && t.offsetParent !== null && t.getBoundingClientRect().top <= line) active = a;
    });
    setActive(active);
    var main = document.querySelector('.guide-main');
    if (progress && main) {
      var r = main.getBoundingClientRect();
      var total = r.height - window.innerHeight * 0.5;
      var p = total > 0 ? Math.min(1, Math.max(0, (-r.top + line) / total)) : 0;
      progress.parentNode.style.setProperty('--p', p.toFixed(3));
    }
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
  }, { passive: true });
  window.addEventListener('resize', onScroll);
  onScroll();

  // --- Command filter ---
  var filters = document.querySelectorAll('[data-filter]');
  var cmds = document.querySelectorAll('.cmd');
  var groups = document.querySelectorAll('.cmd-group');
  filters.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var kind = btn.getAttribute('data-filter');
      filters.forEach(function (b) { b.classList.toggle('active', b === btn); });
      cmds.forEach(function (c) {
        c.hidden = kind !== 'all' && c.getAttribute('data-kind') !== kind;
      });
      groups.forEach(function (g) {
        var any = g.querySelector('.cmd:not([hidden])');
        g.hidden = !any;
        var link = document.querySelector('.toc-link[data-group="' + g.getAttribute('data-group') + '"]');
        if (link && link.parentNode) link.parentNode.hidden = !any;
      });
      onScroll();
    });
  });
})();
