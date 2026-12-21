// site.js: the shared mobile menu. Without it the header links stay visible on phones (no .nav-ready);
// with it the links fold into the menu button.
(function () {
  var b = document.getElementById('nav-hamburger'), m = document.getElementById('nav-mobile');
  if (!b || !m) return;
  function isOpen() { return m.classList.contains('open'); }
  function set(open) {
    m.classList.toggle('open', open); b.classList.toggle('open', open);
    b.setAttribute('aria-expanded', open ? 'true' : 'false');
    b.setAttribute('aria-label', open ? 'Close navigation menu' : 'Open navigation menu');
  }
  b.addEventListener('click', function () { set(!isOpen()); });
  m.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', function () { set(false); }); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && isOpen()) { set(false); b.focus(); }
  });
  document.documentElement.classList.add('nav-ready');
})();
