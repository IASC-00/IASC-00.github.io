# Portfolio Site

Live at https://www.iswain.dev — served from the Hetzner VPS since 1 Nov 2026 (Caddy; cron */5 pulls GitHub master via /opt/apps/iswain-deploy.sh). Repo: IASC-00/IASC-00.github.io. Deploy = push to master.

## Deploy
```bash
git add -A && git commit -m "..." && git push
# Changes are live in ~60 seconds
```

## Key files
- `index.html` — home, the "AB2" design of 21 Dec 2026 (hero, the check, What I do, Selected work, How it works, Plain answers, Start a project); `home.css` + `home.js` home only. See AGENTS.md.
- `site.css` — shared styles: tokens, header, footer, form fields, inner pages (`pg-*`); `home.css` home only (style.css deleted 2026-12-14)
- `script.js` — legacy interactions; the home contact form script is inline in index.html (Formspree, 20 s timeout)
- `intake.html` — 7-step pre-qual form
- `full-intake.html` — full intake after pre-qual
- `privacy-policy.html`, `terms.html` — legal pages
- `demos/` — static demo pages (appointment-booking, audit-sample, maintenance-intake, rental-generator, security-lab). Cut 18 Oct 2026: crypto/trading demos, LinkedIn post generator, automation quiz, MLS listing generator, job pages.

## Payments
No Stripe links or deposit text on the public site. Payment handled via invoice or prior agreement only.

## Forms
- **Contact form**: Formspree mzdaldva (notifies Ian). The browser-side EmailJS auto-reply was removed 2026-12-14: anyone could use it to send mail to any address. If a reply is wanted, use Formspree's own autoresponse.
- **EmailJS**: retired from the site 2026-12-14 (account: service_sq9pa4c, template_ri4lgfr)
- **Calendly**: calendly.com/iswain-dev

## Content rules
- All project/service names are plain English — no tech brand names visible to clients
- Location: **Philadelphia, PA** — relocation complete. Hero, résumé and JSON-LD all say Philadelphia; `terms.html` governing law is Pennsylvania (Court of Common Pleas of Philadelphia County / E.D. Pa.) as of 2026-07-26. "United States" is correct only inside the JSON-LD `Country` field.
- Contact email: contact@iswain.dev (portfolio) / iswaindev@proton.me (resume/professional)

## Do not
- Add Google Analytics or Google Drive — never used
- Use paid hosting — GitHub Pages only
- Expose tech stack names in client-facing copy (say "AI-powered tool" not "Claude API")
- Make any GitHub repos public without auditing for personal info first

## Philadelphia move — DONE (closed 2026-07-26)
- Hero, résumé and structured data say Philadelphia. Done before 07-26.
- `terms.html` §9 governing law switched Virginia → Pennsylvania on 2026-07-26
  (Commonwealth of Pennsylvania · Court of Common Pleas of Philadelphia County ·
  E.D. Pa.), and the page's "Last updated" moved to that date.
- **The contract templates this checklist pointed at no longer exist.** The paths
  (`Desktop/ClaudeCode/Business/Project Contract Template.{md,html}`) are
  pre-migration and gone; a sweep of `ISDev_Projects`, `upwield` and `omaha` on
  2026-07-26 found no surviving template carrying a governing-law clause. If a
  client contract gets written, its venue clause has to be authored fresh — do not
  assume an old template is being reused and is already correct.
