# AGENTS.md: iswain.dev

Read docs/brief_ian_2026-12-14.md first (owner's words and final picks at the bottom).

## Structure (14 Dec 2026)
- `/` (index.html) = the ISDev services business: websites, social, newsletters, promotion.
  Contact wiring: Formspree mzdaldva (no browser auto-reply: removed 2026-12-14 as a mail-relay risk), Calendly, contact@iswain.dev, /intake.html.
- `/career/` = résumé front door (iswaindev@proton.me), Known Orbits flagship, festival
  promotion, the full portfolio index, experience. Full résumé at /resume.html + resume.pdf,
  resume-operations.pdf. Case studies at /work/ (generated, see below).
- Every page carries the same header (seal + "ISDev", Services, How it works, Work, Career,
  "Start a project") and footer (full lockup + every link). Menu script: /site.js.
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
- CSS cache: bump the `?v=` on every stylesheet link when CSS changes (current: 20261214c).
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
