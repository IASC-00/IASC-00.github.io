// home.js: plays the silent clips only while they are on screen. Nothing moves for people who ask for less motion.
(function () {
  var btns = document.querySelectorAll('.motion-btn'), vids = document.querySelectorAll('video[data-loop]');
  if (!btns.length || !('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var on = true, seen = new Set();
  function sync() {
    document.documentElement.classList.toggle('motion', on);
    btns.forEach(function (b) { b.textContent = on ? 'Pause motion' : 'Play motion'; });
    vids.forEach(function (v) { if (on && seen.has(v)) { v.play().catch(function () {}); } else { v.pause(); } });
  }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) seen.add(e.target); else seen.delete(e.target); });
    sync();
  }, { rootMargin: '100px' });
  vids.forEach(function (v) { io.observe(v); });
  btns.forEach(function (b) { b.hidden = false; b.addEventListener('click', function () { on = !on; sync(); }); });
  sync();
})();
