// site.js: the shared mobile menu. Every page works without it; the menu just stays closed.
(function () {
  var b = document.getElementById('nav-hamburger'), m = document.getElementById('nav-mobile');
  if (!b || !m) return;
  function set(open) {
    m.classList.toggle('open', open); b.classList.toggle('open', open);
    b.setAttribute('aria-expanded', open ? 'true' : 'false');
    b.setAttribute('aria-label', open ? 'Close navigation menu' : 'Open navigation menu');
  }
  b.addEventListener('click', function () { set(!m.classList.contains('open')); });
  m.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', function () { set(false); }); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') set(false); });
})();
