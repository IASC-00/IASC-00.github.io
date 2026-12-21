// home.js: plays the silent clips only while they are on screen. For people who ask for less motion, nothing moves until they press Play.
(function () {
  var btns = document.querySelectorAll('.motion-btn'), vids = document.querySelectorAll('video[data-loop]');
  if (!btns.length || !('IntersectionObserver' in window)) return;
  // Less motion asked for: start paused, but the button still lets a visitor play the clips.
  var mq = matchMedia('(prefers-reduced-motion: reduce)'), on = !mq.matches, seen = new Set();
  if (mq.addEventListener) mq.addEventListener('change', function (e) { if (e.matches) { on = false; sync(); } });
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
