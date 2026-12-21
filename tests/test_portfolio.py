"""
iswain.dev Portfolio — Playwright smoke tests
Run: python3 tests/test_portfolio.py
Requires: pip install playwright && python3 -m playwright install chromium
"""

import sys
import time
import threading
import http.server
import functools
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

PORT = 8787
BASE = f"http://localhost:{PORT}"

# ── Local server ──────────────────────────────────────────────────────────────


def start_server():
    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=str(Path(__file__).resolve().parent.parent)
    )
    server = http.server.HTTPServer(("127.0.0.1", PORT), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.3)
    return server


# ── Test runner ───────────────────────────────────────────────────────────────

PASS = "✓"
FAIL = "✗"
results = []


def check(label, fn):
    try:
        # A check written as a bare expression (lambda: x in body) used to pass when it
        # returned False; only exceptions counted. A False result now fails too.
        if fn() is False:
            raise AssertionError("check returned False")
        print(f"  {PASS}  {label}")
        results.append((True, label))
    except Exception as e:
        print(f"  {FAIL}  {label}")
        print(f"       {e}")
        results.append((False, label))


# ── Tests ─────────────────────────────────────────────────────────────────────


def test_hamburger_nav(page):
    """Mobile hamburger opens/closes nav menu."""
    page.set_viewport_size({"width": 390, "height": 844})  # iPhone 14
    page.goto(BASE)
    page.wait_for_load_state("networkidle")

    hamburger = page.locator("#nav-hamburger")
    menu = page.locator("#nav-mobile")

    check("hamburger button is visible on mobile", lambda: hamburger.is_visible())

    check(
        "mobile menu is hidden initially",
        lambda: (
            (not menu.is_visible())
            or ("open" not in (menu.get_attribute("class") or ""))
        ),
    )

    def open_menu():
        hamburger.click()
        page.wait_for_timeout(200)
        assert menu.is_visible(), "menu did not open after hamburger click"
        assert "open" in (hamburger.get_attribute("class") or ""), (
            "hamburger missing .open class"
        )
        assert hamburger.get_attribute("aria-expanded") == "true", (
            "aria-expanded not set to true"
        )

    check("clicking hamburger opens menu", open_menu)

    def close_menu():
        hamburger.click()
        page.wait_for_timeout(200)
        assert "open" not in (menu.get_attribute("class") or ""), "menu did not close"
        assert hamburger.get_attribute("aria-expanded") == "false", (
            "aria-expanded not reset"
        )

    check("clicking hamburger again closes menu", close_menu)

    def menu_link_closes():
        hamburger.click()
        page.wait_for_timeout(150)
        menu.locator("a").first.click()
        page.wait_for_timeout(200)
        assert "open" not in (menu.get_attribute("class") or ""), (
            "menu did not close on link click"
        )

    check("clicking a menu link closes menu", menu_link_closes)


def test_contact_form(page):
    """Contact form has required fields, honeypot, and submit button."""
    page.set_viewport_size({"width": 1280, "height": 900})
    page.goto(BASE + "#contact")
    page.wait_for_load_state("networkidle")

    check(
        "name input is present and required",
        lambda: (
            page.locator("#n").is_visible()
            and page.locator("#n").get_attribute("required") is not None
        ),
    )

    check(
        "email input is present and required",
        lambda: (
            page.locator("#e").is_visible()
            and page.locator("#e").get_attribute("required") is not None
        ),
    )

    check(
        "message textarea is present and required",
        lambda: (
            page.locator("#m").is_visible()
            and page.locator("#m").get_attribute("required") is not None
        ),
    )

    check("service dropdown is present", lambda: page.locator("#svc").is_visible())

    check(
        "honeypot field is hidden",
        lambda: not page.locator('input[name="_gotcha"]').is_visible(),
    )

    check(
        "submit button is present",
        lambda: page.locator("button.form-submit").is_visible(),
    )

    def form_validates_empty():
        # Fill nothing, try submitting — browser validation should block it
        btn = page.locator("button.form-submit")
        btn.click()
        # If the page didn't navigate away, validation kicked in
        assert page.url.startswith(BASE), (
            "form submitted without required fields filled"
        )

    check("empty form does not submit (browser validation)", form_validates_empty)


def test_demo_links_have_aria_labels(page):
    """All 'Try the demo →' links have unique aria-labels."""
    page.set_viewport_size({"width": 1280, "height": 900})
    page.goto(BASE)
    page.wait_for_load_state("networkidle")

    generic_texts = ["try the demo", "try the demo →"]

    def check_aria_labels():
        links = page.locator("a").all()
        violations = []
        for link in links:
            text = (link.inner_text() or "").strip().lower()
            if text in generic_texts:
                aria = link.get_attribute("aria-label")
                if not aria:
                    href = link.get_attribute("href") or ""
                    violations.append(f"link to {href} has no aria-label")
        assert not violations, "\n  ".join(violations)

    check("all generic demo links have aria-labels", check_aria_labels)

    def no_duplicate_aria_labels():
        links = page.locator("a[aria-label]").all()
        seen = {}
        dups = []
        for link in links:
            label = link.get_attribute("aria-label")
            href = link.get_attribute("href") or ""
            if label in seen and seen[label] != href:
                dups.append(label)
            seen[label] = href
        assert not dups, f"duplicate aria-labels: {dups}"

    check(
        "no duplicate aria-labels across different destinations",
        no_duplicate_aria_labels,
    )


def test_images_have_alt_text(page):
    """Content images have non-empty alt text."""
    page.set_viewport_size({"width": 1280, "height": 900})
    page.goto(BASE)
    page.wait_for_load_state("networkidle")

    def no_missing_alt():
        imgs = page.locator("img").all()
        missing = []
        for img in imgs:
            src = img.get_attribute("src") or ""
            alt = img.get_attribute("alt")
            # hero swan and decorative images are allowed empty alt
            if alt is None:
                missing.append(src)
        assert not missing, f"images missing alt attribute: {missing}"

    check("no images missing alt attribute entirely", no_missing_alt)

    def content_images_have_descriptive_alt():
        # Card images (demo screenshots) should have non-empty alt
        imgs = page.locator(".card-img img").all()
        empty_alt = []
        for img in imgs:
            src = img.get_attribute("src") or ""
            alt = img.get_attribute("alt") or ""
            if not alt.strip():
                empty_alt.append(src)
        assert not empty_alt, f"card images with empty alt: {empty_alt}"

    check(
        "all demo card images have descriptive alt text",
        content_images_have_descriptive_alt,
    )


def test_resume_front_door(page):
    """An employer landing on /career/ finds the role line, contact and résumé.
    (Home became the services business on 14 Dec 2026; the résumé front door moved to /career/.)"""
    page.set_viewport_size({"width": 1280, "height": 900})
    page.goto(BASE + "/career/")
    page.wait_for_load_state("networkidle")
    body = page.locator("body").inner_text()

    check(
        "open-to-roles line is on the career page",
        lambda: "Open to full-time marketing and operations roles in Philadelphia" in body,
    )
    check("email shown", lambda: "iswaindev@proton.me" in body)
    check("phone kept off the public page (PDF only)", lambda: "868-1192" not in body and "tel:" not in body)

    def resume_button_above_fold():
        btn = page.locator('.hero a[href="/resume.html"]').first
        box = btn.bounding_box()
        assert box and box["y"] + box["height"] <= 900, f"résumé button not above the fold: {box}"

    check("résumé button is above the fold", resume_button_above_fold)

    def pdfs_served():
        for path in ("/resume.pdf", "/resume-operations.pdf"):
            r = page.request.get(BASE + path)
            assert r.status == 200, f"{path} -> {r.status}"
            assert r.headers.get("content-type", "").startswith("application/pdf"), path

    check("both résumé PDFs are served", pdfs_served)


def test_services_home(page):
    """Home is the services business: tagline, mission, ways to start, career link."""
    page.set_viewport_size({"width": 1280, "height": 900})
    page.goto(BASE)
    page.wait_for_load_state("networkidle")
    body = page.locator("body").inner_text()
    check("tagline is the h1", lambda: "done for you" in page.locator("h1").inner_text())
    check("answer-first hero line shown", lambda: "work with clients anywhere by video call and email" in body)
    check("business email shown", lambda: "contact@iswain.dev" in body)
    check("project form linked", lambda: page.locator('a[href="/intake.html"]').count() > 0)
    check("call booking linked", lambda: page.locator('a[href="https://calendly.com/iswain-dev"]').count() > 0)
    check("career page linked from the header", lambda: page.locator('.nav a[href="/career/"]').count() == 1)
    check("form posts to Formspree", lambda: page.locator('form[action="https://formspree.io/f/mzdaldva"]').count() == 1)


def test_banned_content(page):
    """Known Fossils stays off the site; old freelance-only lines stay cut."""
    banned = ["Known Fossils", "knownfossils", "Business cybersecurity", "so you don't have to", "GitHub Pages"]
    for path in ("/", "/career/", "/resume.html", "/work/", "/work/iswain-dev.html", "/notes/", "/google-profile-tune-up/"):
        page.goto(BASE + path)
        page.wait_for_load_state("networkidle")
        html = page.content()

        def none_banned(html=html, path=path):
            hits = [b for b in banned if b.lower() in html.lower()]
            assert not hits, f"{path}: {hits}"

        check(f"no banned phrases on {path}", none_banned)


def test_no_sideways_scroll_on_phone(page):
    """Nothing scrolls sideways at 375px (footer links used to overflow)."""
    page.set_viewport_size({"width": 375, "height": 812})
    for path in ("/", "/career/", "/resume.html", "/work/", "/work/operari.html", "/notes/", "/intake.html", "/privacy-policy.html", "/google-profile-tune-up/"):
        page.goto(BASE + path)
        page.wait_for_load_state("networkidle")

        def fits(path=path):
            sw = page.evaluate("document.documentElement.scrollWidth")
            assert sw <= 375, f"{path} scrollWidth {sw}"

        check(f"{path} fits a 375px screen", fits)


def test_internal_links_resolve(page):
    """Every same-site link on the main pages returns 200."""
    page.set_viewport_size({"width": 1280, "height": 900})
    seen = set()
    for path in ("/", "/career/", "/resume.html", "/work/", "/notes/", "/google-profile-tune-up/"):
        page.goto(BASE + path)
        page.wait_for_load_state("networkidle")
        hrefs = page.eval_on_selector_all(
            "a[href]", "els => els.map(e => e.getAttribute('href'))"
        )
        for h in hrefs:
            if h.startswith(("/", "#")) and not h.startswith("//"):
                seen.add(h.split("#")[0] or None)
    seen.discard(None)

    def all_ok():
        bad = []
        for h in sorted(seen):
            r = page.request.get(BASE + h)
            if r.status != 200:
                bad.append(f"{h} -> {r.status}")
        assert not bad, bad

    check(f"{len(seen)} internal links return 200", all_ok)


def test_nav_links_visible_desktop(page):
    """Nav links are visible on desktop, hamburger hidden."""
    page.set_viewport_size({"width": 1280, "height": 900})
    page.goto(BASE)
    page.wait_for_load_state("networkidle")

    check(
        "nav links visible on desktop", lambda: page.locator(".nav-links").is_visible()
    )

    check(
        "hamburger hidden on desktop",
        lambda: not page.locator("#nav-hamburger").is_visible(),
    )


def test_answer_first_faq(page):
    """FAQ markup matches the page word for word; visible headings carry no question marks."""
    import json
    import re
    page.set_viewport_size({"width": 1280, "height": 900})
    for path in ("/", "/google-profile-tune-up/"):
        page.goto(BASE + path)
        page.wait_for_load_state("networkidle")
        page.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
        blocks = [json.loads(t) for t in page.eval_on_selector_all(
            'script[type="application/ld+json"]', "els => els.map(e => e.textContent)")]
        faq = [b for b in blocks if b.get("@type") == "FAQPage"]
        visible = re.sub(r"\s+", " ", page.locator("main").inner_text())

        def one_faq(faq=faq):
            assert len(faq) == 1, f"{len(faq)} FAQPage blocks"

        def answers_visible(faq=faq, visible=visible, path=path):
            missing = [q["name"] for q in faq[0]["mainEntity"] if q["acceptedAnswer"]["text"] not in visible]
            assert not missing, f"{path}: {missing}"

        def names_match_headings(faq=faq, path=path):
            # Each Question.name is the visible heading above its answer, word for word, in order.
            heads = [re.sub(r"\s+", " ", h).strip() for h in page.eval_on_selector_all(
                ".faq-item > h3, .faq-item > h4", "els => els.map(e => e.textContent)")]
            names = [q["name"] for q in faq[0]["mainEntity"]]
            assert len(heads) == len(names), f"{path}: {len(names)} names, {len(heads)} headings"
            pairs = [(n, h) for n, h in zip(names, heads) if n != h]
            assert not pairs, f"{path}: name/heading mismatches {pairs}"

        def no_question_headings(path=path):
            heads = page.eval_on_selector_all("h1,h2,h3,h4,h5,h6,summary", "els => els.map(e => e.innerText)")
            bad = [h for h in heads if "?" in h]
            assert not bad, f"{path}: {bad}"

        check(f"{path} has one FAQPage block", one_faq)
        check(f"{path} FAQ names equal the visible headings, in order", names_match_headings)
        check(f"{path} FAQ answers appear on the page", answers_visible)
        check(f"{path} headings are statements", no_question_headings)
    page.goto(BASE)
    check("home links the tune-up page", lambda: page.locator('a[href="/google-profile-tune-up/"]').count() > 0)


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    server = start_server()
    print(f"\niswain.dev portfolio tests — {BASE}\n")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        print("── Hamburger Nav ─────────────────────────────")
        test_hamburger_nav(page)

        print("\n── Contact Form ──────────────────────────────")
        test_contact_form(page)

        print("\n── Demo Link Aria-Labels ─────────────────────")
        test_demo_links_have_aria_labels(page)

        print("\n── Image Alt Text ────────────────────────────")
        test_images_have_alt_text(page)

        print("\n── Résumé front door ─────────────────────────")
        test_resume_front_door(page)

        print("\n── Services home ─────────────────────────────")
        test_services_home(page)

        print("\n── Banned content ────────────────────────────")
        test_banned_content(page)

        print("\n── Phone width ───────────────────────────────")
        test_no_sideways_scroll_on_phone(page)

        print("\n── Internal links ────────────────────────────")
        test_internal_links_resolve(page)

        print("\n── Answer-first FAQ ──────────────────────────")
        test_answer_first_faq(page)

        print("\n── Desktop Nav ───────────────────────────────")
        test_nav_links_visible_desktop(page)

        browser.close()

    server.shutdown()

    passed = sum(1 for ok, _ in results if ok)
    failed = sum(1 for ok, _ in results if not ok)
    print(f"\n{'─' * 46}")
    print(f"  {passed} passed  ·  {failed} failed  ·  {len(results)} total")
    if failed:
        print("\n  Failed:")
        for ok, label in results:
            if not ok:
                print(f"    {FAIL} {label}")
    print()
    sys.exit(0 if failed == 0 else 1)
