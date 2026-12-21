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
      body: "Hand happy customers a short link at the end of the job, and answer every review, good or rough. People read your replies as closely as the stars.",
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
  var narrow = window.matchMedia("(max-width: 720px)");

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
    if (scene) {
      scene.classList.toggle("all", n === 5);
      // On a phone, before anything is ticked, crop the empty sky above the shop.
      scene.setAttribute("viewBox", n === 0 && narrow.matches ? "0 150 640 250" : "0 0 640 400");
    }

    var missing = order.filter(function (k) { return !have[k]; });
    if (missing.length === 0) {
      kicker.textContent = "You have the basics";
      h.textContent = "Now keep them fresh.";
      body.textContent = "New photos, posts on a schedule you stick to, and a quick monthly look at what's bringing people in. That's the part most businesses let slide, and it's the part I take off your plate.";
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
  if (narrow.addEventListener) narrow.addEventListener("change", update);
  update();
})();

(function () {
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var io = "IntersectionObserver" in window;

  // Service rows: real buttons with aria-expanded. Panels are open without JS.
  document.querySelectorAll(".svc-btn").forEach(function (btn) {
    var panel = document.getElementById(btn.getAttribute("aria-controls"));
    panel.hidden = true;
    btn.addEventListener("click", function () {
      var open = btn.getAttribute("aria-expanded") === "true";
      btn.setAttribute("aria-expanded", String(!open));
      panel.hidden = open;
      btn.closest(".svc").classList.toggle("open", !open);
    });
  });

  // Work strip: Previous / Next scroll one item.
  var strip = document.getElementById("strip");
  document.querySelectorAll(".strip-nav button").forEach(function (b) {
    b.addEventListener("click", function () {
      var item = strip.querySelector("li");
      var step = item ? item.getBoundingClientRect().width + 24 : 400;
      strip.scrollBy({ left: step * Number(b.getAttribute("data-dir")), behavior: reduce ? "auto" : "smooth" });
    });
  });

  // Heading reveal.
  var reveals = document.querySelectorAll(".reveal");
  if (reduce || !io) {
    reveals.forEach(function (el) { el.classList.add("in"); });
  } else {
    var ro = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); ro.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -10% 0px" });
    reveals.forEach(function (el) { ro.observe(el); });
  }

  // Festival numbers count up once. Without JS or with reduced motion they show the final value.
  var counts = document.querySelectorAll(".count");
  if (!reduce && io) {
    counts.forEach(function (el) { el.textContent = el.getAttribute("data-from"); });
    var co = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        co.unobserve(e.target);
        var el = e.target, from = +el.getAttribute("data-from"), to = +el.getAttribute("data-to");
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
    counts.forEach(function (el) { co.observe(el); });
  }

  // How it works: the line fills step by step as the section scrolls past.
  var wrap = document.querySelector(".steps-wrap");
  var fill = document.querySelector(".track .fill");
  var stepEls = document.querySelectorAll(".steps li");
  if (wrap && fill) {
    if (reduce) {
      fill.style.setProperty("--p", 1);
      stepEls.forEach(function (s) { s.classList.add("lit"); });
    } else {
      var maxLit = 0;
      var onScroll = function () {
        var r = wrap.getBoundingClientRect(), vh = window.innerHeight;
        var p = (vh * 0.85 - r.top) / (r.height + vh * 0.35);
        p = Math.max(0, Math.min(1, p));
        var lit = Math.min(stepEls.length, Math.floor(p * stepEls.length + 0.0001) + (p > 0 ? 1 : 0));
        if (p >= 1) lit = stepEls.length;
        // The line only grows: once a step is lit it stays lit.
        lit = Math.max(lit, maxLit); maxLit = lit;
        fill.style.setProperty("--p", lit / stepEls.length);
        stepEls.forEach(function (s, i) { s.classList.toggle("lit", i < lit); });
      };
      window.addEventListener("scroll", onScroll, { passive: true });
      window.addEventListener("resize", onScroll);
      onScroll();
    }
  }
})();
