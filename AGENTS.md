# AGENTS.md: iswain.dev

Read docs/brief_ian_2026-12-14.md first (owner's words and final picks at the bottom).

## Home design: "AB2" (Ian approved 21 Dec 2026; replaced the Known Orbits-heavy home)
Ian's ask: forward-looking, less Known Orbits, "more interactive and more visually stimulating".
Wording is direction A's (with Ian's 21 Dec edits); design is direction B's. Order on the page:
1. Hero: tagline h1, small round photo, Ian's intro line ("You handle the customers. I handle how
   they find you: ..."), the answer-first line (Philadelphia, clients anywhere by video call and
   email: a test pins it), one "Start a project" button.
2. The check (`#check`): five real checkboxes (website, Google profile, reviews, social,
   newsletter). Ticking one builds a flat SVG picture of a small shop piece by piece (browser
   window, map pin, stars, phone, envelope) and shows the one next step I'd suggest, with
   "Start a project" and "Book a call". Suggestions are generic good practice, not promises, and
   the page says so. Pure front end: nothing is sent. Copy lives in home.js (`steps`).
3. What I do (`#services`): nine rows. Rows with a real example are buttons (aria-expanded) that
   open on a screenshot or the festival numbers; rows without one are plain. `#tune-up` is a row.
4. Selected work (`#work`): a scroll-snap strip of real screenshots (keyboard reachable, Previous /
   Next buttons), then the five items. Known Orbits is named once on home, in this list.
   OPERARI is Ian's and is named and linked (operarihq.com, /work/operari.html).
5. How it works (`#how`): a marigold band; the line and the step numbers fill as you scroll.
6. Plain answers (`#faq`): kept because the FAQPage JSON-LD must match visible text word for word.
7. Start a project (`#contact`): an ink band with the email, the buttons and the Formspree form.
Motion rules: no inline script. home.js adds `home-ready` to <html> only after its handlers and
observers are set up, and every hidden or animated starting state is written under `.home-ready`.
Without home.js (or JS): headings visible, the whole picture shown, a note linking the project form
instead of the live suggestion, service examples open under plain headings (home.js makes the
buttons), strip Prev/Next hidden (`hidden` in HTML), final numbers, steps fully readable. Steps never
fade (contrast on marigold); only the line and the numbers fill. Counters keep the final value in
an `.sr-only` span; only aria-hidden digits move. The live region wraps the suggestion text only.
Under prefers-reduced-motion nothing moves; in print everything shows.
FAQ: each JSON-LD Question.name equals its visible heading word for word (a test checks the pairs).
Colors on home: paper base, one marigold band, one ink band, teal (#2F6F73) only inside the picture.

## Structure (14 Dec 2026, restyled 21 Dec 2026)
- `/` (index.html) = the ISDev services business (see Home design above). home.css + home.js are home only.
  Contact wiring: Formspree mzdaldva (no browser auto-reply: removed 2026-12-14 as a mail-relay risk), Calendly, contact@iswain.dev, /intake.html.
- `/career/` = résumé front door (iswaindev@proton.me), Known Orbits flagship, festival
  promotion, the full portfolio index, experience. Full résumé at /resume.html + resume.pdf,
  resume-operations.pdf. Case studies at /work/ (generated, see below).
- Every page carries the same header (seal + "ISDev", Services, How it works, Work, Career,
  "Start a project") and footer (full lockup + every link). Menu script: /site.js. Without it the
  header links stay visible on phones; site.js adds `nav-ready`, then the menu button takes over.
  Escape closes the menu and returns focus to the button.
- 21 Dec 2026 restyle: every page shares the AB2 look through site.css: solid paper header 72px,
  ink links with a marigold underline on hover, 2px-border buttons (48px), Bricolage at full width
  (no condensed `font-stretch` anywhere), weight 700 headings, 19px Newsreader body, footer links
  underlined in marigold. The FAQ rows (`.faq-*`) moved from home.css to site.css (home and the
  tune-up page use them; the tune-up page no longer loads home.css).
- Inner pages (notes/, privacy, terms, intake, full-intake, thank-you, tools/roi-calculator) are on the
  light brand since 14 Dec 2026 (second pass): they use site.css's `pg-*` classes (reading column,
  `.prose`, rows, numbered steps, form choices) and have no page CSS of their own. Demos (demos/*.html)
  keep a small page style for their app chrome, on the same tokens. body.legacy and style.css are gone.

## Brand (rebrand of 14 Dec 2026, Ian picked option B)
- Logo: the seal (a ringing bell with Franklin's key as clapper; rim "ISDEV · PHILADELPHIA" /
  "WEB · SOCIAL · PROMOTION"). Files in brand/, never redrawn:
  - `seal-small.svg` header mark (38px), `seal.svg` large use (home hero), `*-dark.svg` on dark.
  - `lockup-light.svg` footer and light backgrounds, `lockup-dark.svg` on dark backgrounds.
  - Meta: `favicon.ico`, `favicon-32.png`, `apple-touch-icon-180.png`, `og-image-1200x630.png`
    (also copied to /favicon.ico). Banners in brand/banners/.
- Tagline: "Websites, social and promotion, done for you."
- Mission: "I help small businesses and organizations get found and stay busy. I build the
  website, set up the social accounts and the newsletter, keep them posting on schedule, and
  tell you plainly what's working."
- Colors (tokens in site.css): ink #16181D, paper #F6F7F4, graphite #545A61, marigold #E8A33D
  (`--accent`, about 10% of any screen), rule #D3D5D0, tint #ECEDE8 (contact band),
  night #05070C (Known Orbits spread only). The old green (#2C6646 / #A3CF9B) is retired.
- Marigold is never body text on paper (contrast too low): use it for underlines, rules, dots,
  button hover fills (ink text on marigold), numerals at display size, and text on dark.
  Focus rings are ink.
- Type: Bricolage Grotesque (display, wordmark at 800, self-hosted in /fonts) and Newsreader
  (reading text). No monospace labels, no all-caps eyebrows.
- Corners 3px on buttons and fields, 0 elsewhere. No shadows, no gradients.
- CSS cache: bump the `?v=` on every stylesheet and script link when CSS or JS changes (current: 20261221a).
  Work pages are generated: bump it in work-templates/ and rerun build_work.py.
- The swan logo is retired; do not use images/swan-logo.png on new pages.

## Words
- First person, short sentences, US English. No em dashes, no exclamation marks, no question-shaped
  copy, no hype words (leverage, seamless, elevate, robust, unlock, stunning).
- Every number must trace to the two résumé files in ~/job-search-tracker/data/.
- Known Fossils never appears. Client work is "a local artist", "a local service business".
- Never name AI tools or vendors in copy. No prices. No invented results, stats or clients.

## Lessons (from ~/gemini-strategic-agy/AGENTS.md)
- No card walls, no pills, no callout boxes, no hover lift, no logo as bullet.

## Checks before showing Ian
- python3 tests/test_portfolio.py (Playwright, serves this checkout) and python3 -m pytest -q tests
- python3 ~/scripts/sites/site_look_check.py on a copy of the changed pages (--ignore '^\.dot ')
- /work pages are generated: edit work/*.md, then run build_work.py. Case-study copy has no
  stack, vendor or framework names and no commit counts (`stack: []`).
- No em dashes in any deployable page (grep for it).
