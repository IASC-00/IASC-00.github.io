// home.js: the home page's moving parts. Every part reads fine without it: the picture shows whole,
// the rows show open, the numbers show their final values. Nothing moves for people who ask for less motion.

(function () {
  // Order is the order I would usually suggest. Generic good practice, not a promise.
  var steps = {
    website: {
      h: "First, a website that's yours.",
      body: "A few pages: what you do, where you are, how to reach you. Social apps change their rules. Your own site doesn't, and everything else can point back to it.",
      short: "a website that's yours"
    },
    google: {
      h: "Next, get on the map.",
      body: "Set up your free Google business profile. It's often the first thing people see when they look you up. Add your hours, a few real photos and a link to your site.",
      short: "a Google business profile, so people find you on the map"
    },
    reviews: {
      h: "Next, make asking for reviews a habit.",
      body: "Give every customer a short review link at the end of the job, and answer every review, good or rough. People read your replies as closely as the stars.",
      short: "a habit of asking for reviews"
    },
    social: {
      h: "Pick one or two social accounts, not six.",
      body: "Go where your customers already are and post on a schedule you can keep. A steady account beats a busy one that goes quiet.",
      short: "one or two social accounts on a steady schedule"
    },
    newsletter: {
      h: "Start a small newsletter.",
      body: "Add a sign-up form to your site and send a short email once or twice a month. It lands in people's inboxes, not at the mercy of a feed.",
      short: "a small newsletter"
    }
  };
  var order = ["website", "google", "reviews", "social", "newsletter"];

  var form = document.getElementById("check");
  if (!form) return;
  var boxes = form.querySelectorAll('input[name="have"]');
  var count = document.getElementById("count");
  var kicker = document.getElementById("kicker");
  var h = document.getElementById("result-h");
  var body = document.getElementById("result-body");
  var then = document.getElementById("result-then");
  var bars = form.querySelectorAll(".meter i");
  var scene = form.querySelector(".scene");
  var pieces = scene ? scene.querySelectorAll(".pc") : [];

  function update() {
    var have = {};
    var n = 0;
    boxes.forEach(function (b) {
      have[b.value] = b.checked;
      if (b.checked) n++;
      b.closest("li").classList.toggle("on", b.checked);
    });
    count.textContent = n;
    bars.forEach(function (bar, i) { bar.classList.toggle("on", i < n); });
    pieces.forEach(function (p) { p.classList.toggle("on", !!have[p.getAttribute("data-k")]); });
    if (scene) scene.classList.toggle("all", n === 5);

    var missing = order.filter(function (k) { return !have[k]; });
    if (missing.length === 0) {
      kicker.textContent = "You have the basics";
      h.textContent = "Now keep them fresh.";
      body.textContent = "New photos, posts on a schedule you stick to, and a quick monthly look at what's bringing people in. That's the part I take off your plate.";
      then.hidden = true;
      return;
    }
    kicker.textContent = n === 0 ? "Where I'd start" : "What I'd do next";
    var first = steps[missing[0]];
    h.textContent = first.h;
    body.textContent = first.body;
    if (missing[1]) {
      then.hidden = false;
      then.textContent = "After that: " + steps[missing[1]].short + ".";
    } else {
      then.hidden = true;
    }
  }

  form.addEventListener("change", update);
  update();
  var note = document.getElementById("check-note");
  if (note) note.textContent = "Tick what you have and I'll suggest a next step.";
})();

(function () {
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var io = "IntersectionObserver" in window;

  // Service rows with an example: the button is made here, so without JS the rows stay open as
  // plain headings. aria-expanded is set at the same moment the panel is hidden.
  document.querySelectorAll(".svc.has-ex").forEach(function (row) {
    var panel = row.querySelector(".svc-panel");
    var name = row.querySelector(".svc-name");
    var line = row.querySelector(".svc-line");
    var h = row.querySelector(".svc-h");
    if (!panel || !name || !h) return;
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "svc-btn";
    btn.setAttribute("aria-controls", panel.id);
    btn.setAttribute("aria-labelledby", name.id);
    if (line && line.id) btn.setAttribute("aria-describedby", line.id);
    var icon = document.createElement("span");
    icon.className = "svc-icon";
    icon.setAttribute("aria-hidden", "true");
    h.insertBefore(btn, name);
    btn.appendChild(name);
    btn.appendChild(icon);
    btn.setAttribute("aria-expanded", "false");
    panel.hidden = true;
    btn.addEventListener("click", function () {
      var open = btn.getAttribute("aria-expanded") === "true";
      btn.setAttribute("aria-expanded", String(!open));
      panel.hidden = open;
      row.classList.toggle("open", !open);
    });
  });

  // Work strip: Previous / Next scroll one item; each is disabled at its end.
  var strip = document.getElementById("strip");
  var nav = document.querySelector(".strip-nav");
  if (strip && nav) {
    var prev = nav.querySelector('[data-dir="-1"]'), next = nav.querySelector('[data-dir="1"]');
    var ends = function () {
      var max = strip.scrollWidth - strip.clientWidth;
      prev.disabled = strip.scrollLeft <= 2;
      next.disabled = strip.scrollLeft >= max - 2;
    };
    nav.querySelectorAll("button").forEach(function (b) {
      b.addEventListener("click", function () {
        var item = strip.querySelector("li");
        var step = item ? item.getBoundingClientRect().width + 24 : 400;
        strip.scrollBy({ left: step * Number(b.getAttribute("data-dir")), behavior: reduce ? "auto" : "smooth" });
      });
    });
    strip.addEventListener("scroll", ends, { passive: true });
    window.addEventListener("resize", ends);
    nav.hidden = false;
    ends();
  }

  // Heading reveal (the hidden start lives under .home-ready in site.css).
  var reveals = document.querySelectorAll(".reveal");
  if (reduce || !io) {
    reveals.forEach(function (el) { el.classList.add("in"); });
  } else {
    var ro = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); ro.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -10% 0px" });
    reveals.forEach(function (el) { ro.observe(el); });
    // Anything already on screen shows at once.
    reveals.forEach(function (el) { if (el.getBoundingClientRect().top < window.innerHeight * 0.9) el.classList.add("in"); });
  }

  // Festival numbers count up once, when seen. The final value stays in the page for screen
  // readers (.sr-only); only the aria-hidden digits move, and only once the animation starts.
  if (!reduce && io) {
    var co = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        co.unobserve(e.target);
        var el = e.target.querySelector(".count-n");
        if (!el) return;
        var from = +e.target.getAttribute("data-from"), to = +e.target.getAttribute("data-to");
        var dur = to - from > 5 ? 1200 : 700, t0 = null;
        function tick(t) {
          if (!t0) t0 = t;
          var p = Math.min(1, (t - t0) / dur);
          el.textContent = Math.round(from + (to - from) * (1 - Math.pow(1 - p, 3)));
          if (p < 1) requestAnimationFrame(tick);
        }
        requestAnimationFrame(tick);
      });
    }, { threshold: 0.6 });
    document.querySelectorAll(".count").forEach(function (el) { co.observe(el); });
  }

  // How it works: the line and the step numbers fill as the section scrolls past. The steps
  // themselves never fade. Once a step is lit it stays lit.
  var wrap = document.querySelector(".steps-wrap");
  var fill = document.querySelector(".track .fill");
  var stepEls = document.querySelectorAll(".steps li");
  if (wrap && fill) {
    var maxLit = 0;
    var paint = function (lit) {
      fill.style.setProperty("--p", lit / stepEls.length);
      stepEls.forEach(function (s, i) { s.classList.toggle("lit", i < lit); });
    };
    if (reduce) {
      paint(stepEls.length);
    } else {
      var onScroll = function () {
        var r = wrap.getBoundingClientRect(), vh = window.innerHeight;
        var p = (vh * 0.85 - r.top) / (r.height + vh * 0.35);
        p = Math.max(0, Math.min(1, p));
        var lit = p >= 1 ? stepEls.length : Math.min(stepEls.length, Math.floor(p * stepEls.length) + (p > 0 ? 1 : 0));
        lit = Math.max(lit, maxLit); maxLit = lit;
        paint(lit);
      };
      window.addEventListener("scroll", onScroll, { passive: true });
      window.addEventListener("resize", onScroll);
      onScroll();
    }
  }

  // Everything is wired: from here the starting states under .home-ready apply.
  document.documentElement.classList.add("home-ready");
})();
