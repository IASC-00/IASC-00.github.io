# AGENTS.md: iswain.dev

Read docs/brief_ian_2026-12-14.md first. Ian's personal site: résumé, portfolio, services.

## Brand (rebrand of 14 Dec 2026)
- Colors (tokens in site.css): paper #F6F7F4, ink #16181D, graphite #545A61, green #2C6646,
  rule #CDD2CB, night #05070C (Known Orbits spread only), night green #A3CF9B.
- Type: Bricolage Grotesque (display, self-hosted in /fonts, condensed at large sizes) and
  Newsreader (reading text). No monospace labels, no all-caps eyebrows.
- Corners 3px on buttons and fields, 0 elsewhere. No shadows except the status dot ring.
- The swan logo is a dark glowing image and is not used on the light pages; favicon only.

## Words
- First person, short sentences, US English. No em dashes, no exclamation marks, no question-shaped
  copy, no hype words (leverage, seamless, elevate, robust, unlock, stunning).
- Every number must trace to the two résumé files in ~/job-search-tracker/data/.
- Known Fossils never appears. Client work is "a local artist", "a local service business".
- Never name AI tools or vendors in copy.

## Lessons (from ~/gemini-strategic-agy/AGENTS.md)
- No card walls, no pills, no callout boxes, no hover lift, no logo as bullet.

## Checks before showing Ian
- python3 tests/test_portfolio.py (Playwright) and python3 -m pytest -q tests
- python3 ~/scripts/sites/site_look_check.py on a copy of the changed pages (--ignore '^\.dot ')
- /work pages are generated: edit work/*.md, then run build_work.py.
