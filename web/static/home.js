// Scroll reveals, sticky-nav state, and hero-collage parallax. Progressive enhancement only:
// without JS the `.js` class is never set, so nothing is hidden. No storage, no network.
(function () {
  var nav = document.querySelector('.nav');
  function onScroll() {
    if (nav) nav.classList.toggle('scrolled', window.scrollY > 8);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // Mobile menu: the toggle opens the overlay; it closes on link tap, Escape, or growing wide.
  var toggle = document.querySelector('.nav-toggle');
  var wide = window.matchMedia('(min-width: 640px)');
  function setMenu(open, refocus) {
    if (!nav || !toggle) return;
    nav.classList.toggle('open', open);
    document.documentElement.classList.toggle('menu-open', open);
    toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open) {
      var first = nav.querySelector('a.nav-link');
      if (first) first.focus({ preventScroll: true });
    } else if (refocus) {
      toggle.focus();
    }
  }
  if (nav && toggle) {
    toggle.addEventListener('click', function () { setMenu(!nav.classList.contains('open')); });
    nav.querySelectorAll('a.nav-link').forEach(function (a) {
      a.addEventListener('click', function () { setMenu(false); });
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) setMenu(false, true);
    });
    var onWide = function (e) { if (e.matches) setMenu(false); };
    if (wide.addEventListener) wide.addEventListener('change', onWide); else wide.addListener(onWide);
  }

  var items = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window)) {
    items.forEach(function (el) { el.classList.add('in'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('in');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
    items.forEach(function (el) { io.observe(el); });
  }

  // Light pointer parallax on the hero collage (fine pointers only, never with reduced motion).
  var collage = document.querySelector('.hero-collage');
  var canHover = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (collage && canHover && !calm) {
    collage.addEventListener('pointermove', function (e) {
      var r = collage.getBoundingClientRect();
      collage.style.setProperty('--px', (((e.clientX - r.left) / r.width) - 0.5) * 2);
      collage.style.setProperty('--py', (((e.clientY - r.top) / r.height) - 0.5) * 2);
    });
    collage.addEventListener('pointerleave', function () {
      collage.style.setProperty('--px', 0);
      collage.style.setProperty('--py', 0);
    });
  }
})();
