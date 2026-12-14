# iswain.dev rebrand: design notes (14 Dec 2026)

Brief: résumé + services + portfolio for Ian Swain, Philadelphia marketing and operations job hunt.
Employers arrive from a résumé link and have about 10 seconds.

## Moves borrowed (each with its source)

1. **Date-indexed rows instead of cards.** Experience and the work index are rows: a fixed-width
   year column so the dashes align, the title in the strong weight, the detail in a quieter grey.
   Hierarchy from weight and a grey ladder, nothing boxed or shadowed.
   Source: Minsang Choi, "a quiet index of years and work", https://devdojo.com/inspiration/minsangchoi
   (site: https://minsangchoi.com)

2. **CV one-pager touches: availability dot beside the contact line and a clean PDF download.**
   The "open to roles" line carries a small green status dot; the résumé page offers the PDFs as
   plain, obvious links, not a modal.
   Source: Luciano Pereira, One Page Love award, https://onepagelove.com/luciano-pereira

3. **Editorial layout with a two-colour discipline.** Magazine-style spreads, a restrained palette
   (Yasin uses olive #505B44 on dark #2C2922), navigation that reads like a contents page.
   I use one ink, one paper and one deep green, with a single night spread for the flagship case.
   Source: Brandon Yasin, Awwwards SOTD 24 Oct 2026, https://www.awwwards.com/sites/brandon-yasin

4. **Typography as the hero image.** The name set very large and condensed as the opening image,
   one orchestrated load moment (lines rise into place once), then everything stays still.
   Source: Erika Moreira portfolio, Awwwards SOTD ("hero typography loading animation"),
   https://www.awwwards.com/sites/erika-moreira-portfolio, and Gilles Tossoukpé
   ("hero typeface", minimal freelance layout), https://www.awwwards.com/sites/rubxkub

5. **One full-bleed image spread for the work that has real imagery.** Christen Dijoux (Awwwards
   Honorable Mention) pins a single strong visual and lets the case study run off it. Here the
   Known Orbits Solar System wallpaper (real Webb imagery, CC BY 4.0, credited) carries the
   flagship case on a night panel; the rest of the site stays on paper.
   Source: https://www.awwwards.com/sites/christen-dijoux-portfolio

Also looked at: Charlie Le Maignan (SOTD, motion + typography), Maria Vasilyeva (SOTD 9 Oct 2026,
annotations as UI), p.cv (single-typeface CV, https://opendesignmd.com/designs/p-cv/),
Sean O'Shea (text-only grid CV, https://onepagelove.com/sean-oshea).

## Plan

- Colour: paper #F6F7F4 (cool, not cream), ink #16181D, graphite #545A61 (6.5:1), swan green
  #2C6646 (6.3:1, links and the status dot), rule #CDD2CB, night #05070C for the Known Orbits
  spread with the old brand green #A3CF9B (11.5:1) as its accent. Keeps a thread to the old site.
- Type: Bricolage Grotesque (variable, width + optical size axes) for display and interface,
  condensed at the top end; Newsreader (text serif, optical sizes) for reading copy and the
  résumé body. Self-hosted, Latin subset. No mono labels, no all-caps eyebrows, no arrows on links.
- Grid: 12 columns, 1320 max, left aligned throughout. Hero = name across the full width, then
  three columns: what I do / open to roles / contact.
- Motion: one load moment on the name. Nothing on scroll. Reduced motion = none.
- Résumé page: two-column editorial (sticky rail with name, contact, downloads; body with the
  10-second summary first), print stylesheet to two Letter pages.

## Checked against the generic defaults
- Old site was near-black + one acid green + mono labels (default #2 and #5). Moved to paper.
- Cream + serif + terracotta (default #1): avoided; paper is cool grey-green, accent is green.
- Card kit (default #4): no cards; rows and one image spread.
- Big-number-with-label hero: avoided. Known Orbits figures sit in a ledger table, not stat tiles.
