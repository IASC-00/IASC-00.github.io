"""Build logos4.html + round4/*.svg from marks.json."""

import json, os, html

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", ".."))
M = json.load(open(os.path.join(HERE, "marks.json")))
COL = {
    "green": ("#2C6646", "#A3CF9B"),
    "gold": ("#E8A33D", "#E8A33D"),
    "brick": ("#B8432F", "#E5735A"),
}
INK, PAPER = "#16181D", "#F6F7F4"
LINE = "Websites, marketing and promotion"
WM_W, SUB_W = 228.7, 378.4
MH = 164  # mark height in every lockup

# key, file slug, accent, title, copy, small-size key
KEPT = [
    (
        "seal",
        "makers-seal",
        "gold",
        "Maker's seal",
        "A round maker's seal, the kind a print shop stamps on its work: three rowhouses with one window lit, the sun coming up behind them, and the trade around the rim. It looks like an established local shop and it is a ready-made profile picture. The lettering is too small for a browser tab, so the small copy here is the seal without its words. The words on the rim can change.",
        "seal_icon",
    ),
    (
        "swan_waves",
        "swan-ripples",
        "gold",
        "Swan and ripples",
        "The swan from your old logo, drawn as a whole swan this time, not bent into a letter, with marigold ripples spreading out from it: making waves. It keeps your history and it is the most graceful of the eight. On its own it says nothing about Philadelphia or websites, and the ripples get thin at browser-tab size.",
        None,
    ),
    (
        "bell3",
        "liberty-bell",
        "gold",
        "Liberty Bell, ringing",
        "The Liberty Bell on its own, no longer standing in for a letter: black bell, marigold yoke, the crack drawn as a small lightning bolt, and sound arcs on both sides for getting the word out. You liked the bell best last round. Plenty of Philadelphia businesses use the bell, so it is the least surprising one here.",
        None,
    ),
    (
        "firefly2",
        "firefly",
        "gold",
        "Firefly",
        "A firefly with its light on. It is Pennsylvania's state insect, and it is the job in one picture: a small thing that gets seen. Nobody near you will have the same one. At a quick glance some people will read beetle before they read firefly.",
        None,
    ),
    (
        "kite3",
        "kite-and-key",
        "green",
        "Kite and key",
        "Franklin's kite and key, the Philadelphia experiment: the kite up top and the key hanging on the line. A local nod that is not the bell. The line and the key are thin, so at browser-tab size only the kite survives, and the diagonal shape leaves two empty corners.",
        None,
    ),
    (
        "belfry2",
        "bell-in-arch",
        "green",
        "Bell in the arch",
        "The bell hanging in a stone arch, with the keystone at the top in the same green as the bell (Pennsylvania is the Keystone State). The green reads as old bronze. It is the sturdiest of the eight at small sizes and makes a strong square icon. It says historic building before it says marketing.",
        None,
    ),
    (
        "star2",
        "barn-star",
        "brick",
        "Barn star",
        "A Pennsylvania barn star, the painted good-luck sign from the sides of old barns: eight points, each split into two tones, with raindrops between them. It is the one abstract mark here, all geometry, and it holds up at any size. It belongs to Lancaster and Berks County more than to Philadelphia, and at a glance it can pass for a compass.",
        None,
    ),
    (
        "lantern2",
        "street-lantern",
        "gold",
        "Street lantern",
        "A lit four-pane street lantern, the kind Franklin worked out for Philadelphia's streets: a light left on so people can find you. Clean and easy to read at every size. It is the most familiar picture of the eight and the closest to a stock icon.",
        None,
    ),
]
DROPPED = [
    (
        "swan_vane3",
        "swan-weathervane",
        "green",
        "Swan weathervane: the swan fought with the arrow for attention.",
    ),
    (
        "swan_rays",
        "swan-fanned-wings",
        "gold",
        "Swan with fanned wings: read as a turkey.",
    ),
    (
        "rowhouses",
        "rowhouses",
        "gold",
        "Rowhouses alone: looked like a realtor. They work better inside the seal.",
    ),
    (
        "arch",
        "keystone-arch",
        "gold",
        "Keystone arch alone: too plain until the bell went in.",
    ),
    (
        "plan",
        "penn-street-grid",
        "green",
        "Penn's street grid with its five squares: turned to static when small.",
    ),
    ("quill", "quill", "green", "Quill: generic."),
]


def symbol(key):
    m = M[key]
    paths = "".join(f'<path d="{d}" fill="var(--{r})"/>' for r, d in m["layers"])
    return f'<symbol id="m-{key}" viewBox="0 0 {m["w"]} 200">{paths}</symbol>'


def standalone(key, accent, title):
    m = M[key]
    a = COL[accent][0]
    paths = "".join(
        f'<path d="{d}" fill="{a if r == "a" else INK}"/>' for r, d in m["layers"]
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {m["w"]} 200" role="img" aria-label="{html.escape(title)}">'
        f"<title>{html.escape(title)}</title>{paths}</svg>\n"
    )


def lockup(key, accent, dark):
    m = M[key]
    mw = m["w"] * MH / 200
    total = mw + 26 + SUB_W
    x0 = (640 - total) / 2
    tx = x0 + mw + 26
    cls = ("dark " if dark else "light ") + accent
    lab = "dark" if dark else "light"
    return (
        f'<svg class="{cls}" viewBox="0 0 640 200" role="img" aria-label="ISDev logo option, {lab} background">'
        f'<use href="#m-{key}" x="{x0:.1f}" y="18" width="{mw:.1f}" height="{MH}"/>'
        f'<text x="{tx:.1f}" y="104" class="wm">ISDev</text>'
        f'<text x="{tx + 2:.1f}" y="146" class="sub">{LINE}</text></svg>'
    )


def fitbox(key, box):
    m = M[key]
    s = min(box / m["w"], box / 200)
    return m["w"] * s, 200 * s


def tiny(key, accent):
    w, h = fitbox(key, 32)
    return (
        f'<span class="tiny light {accent}" title="32 pixels"><svg viewBox="0 0 {w:.2f} {h:.2f}" width="{w:.2f}" height="{h:.2f}" aria-hidden="true">'
        f'<use href="#m-{key}" width="{w:.2f}" height="{h:.2f}"/></svg></span>'
    )


def pfp(key, accent, dark):
    w, h = fitbox(key, 46)
    cls = ("dark " if dark else "light ") + accent
    return (
        f'<span class="pfp {cls}" title="64 pixel profile picture"><svg viewBox="0 0 {w:.2f} {h:.2f}" width="{w:.2f}" height="{h:.2f}" aria-hidden="true">'
        f'<use href="#m-{key}" width="{w:.2f}" height="{h:.2f}"/></svg></span>'
    )


keys = [k[0] for k in KEPT] + [k[5] for k in KEPT if k[5]] + [d[0] for d in DROPPED]
symbols = "\n".join(symbol(k) for k in keys)

body = []
for i, (key, slug, accent, title, copy, small) in enumerate(KEPT, 1):
    sk = small or key
    body.append(f"""<!-- {i}: {slug} -->
<div class="opt">
 <div>{lockup(key, accent, False)}</div>
 <div class="dark">{lockup(key, accent, True)}</div>
</div>
<div class="label"><div class="sizes">{tiny(sk, accent)}{pfp(sk, accent, False)}{pfp(sk, accent, True)}</div><p><b>{i}</b><strong>{html.escape(title)}.</strong> {html.escape(copy)}</p></div>""")

drops = []
for key, slug, accent, why in DROPPED:
    w, h = fitbox(key, 84)
    drops.append(
        f'<figure><span class="light {accent}"><svg viewBox="0 0 {w:.2f} {h:.2f}" width="{w:.2f}" height="{h:.2f}" aria-hidden="true"><use href="#m-{key}" width="{w:.2f}" height="{h:.2f}"/></svg></span><figcaption>{html.escape(why)}</figcaption></figure>'
    )

page = f"""<!DOCTYPE html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>ISDev logo options, round 4</title>
<style>
@font-face {{ font-family: 'Bricolage Grotesque'; src: url('../../fonts/bricolage.woff2') format('woff2'); font-weight: 200 800; font-stretch: 75% 100%; }}
@font-face {{ font-family: 'Newsreader'; src: url('../../fonts/newsreader.woff2') format('woff2'); font-weight: 400 600; }}
body {{ margin: 0; background: #F6F7F4; color: #16181D; font: 18px/1.5 'Newsreader', serif; }}
main {{ max-width: 1180px; margin: 0 auto; padding: 48px 24px 96px; }}
h1 {{ font: 700 44px/1.05 'Bricolage Grotesque', sans-serif; font-stretch: 85%; margin: 0 0 8px; }}
h2 {{ font: 700 26px/1.1 'Bricolage Grotesque', sans-serif; font-stretch: 85%; margin: 56px 0 8px; }}
p.note {{ color: #545A61; margin: 0 0 32px; max-width: 760px; }}
.opt {{ display: grid; grid-template-columns: 1fr 1fr; border-top: 1px solid #CDD2CB; }}
.opt > div {{ height: 230px; display: flex; align-items: center; justify-content: center; }}
.opt .dark {{ background: #16181D; }}
.opt svg {{ width: 94%; height: 190px; }}
.label {{ display: flex; gap: 18px; align-items: flex-start; padding: 14px 0 32px; font-size: 16px; color: #545A61; }}
.label p {{ margin: 0; max-width: 820px; }}
.label b {{ color: #16181D; font: 700 20px 'Bricolage Grotesque', sans-serif; margin-right: 8px; }}
.label strong {{ color: #16181D; font-weight: 600; }}
.sizes {{ display: flex; gap: 10px; align-items: center; flex: 0 0 auto; }}
.tiny {{ width: 32px; height: 32px; display: flex; align-items: center; justify-content: center; }}
.pfp {{ width: 64px; height: 64px; display: flex; align-items: center; justify-content: center; background: #F6F7F4; box-shadow: inset 0 0 0 1px #CDD2CB; }}
.pfp.dark {{ background: #16181D; box-shadow: none; }}
.light {{ --k: #16181D; --w: #F6F7F4; --s: #545A61; }}
.dark {{ --k: #F6F7F4; --w: #16181D; --s: #AEB4BA; }}
.light.green {{ --a: #2C6646; }}
.dark.green {{ --a: #A3CF9B; }}
.gold {{ --a: #E8A33D; }}
.light.brick {{ --a: #B8432F; }}
.dark.brick {{ --a: #E5735A; }}
.wm {{ font: 800 82px 'Bricolage Grotesque', sans-serif; fill: var(--k); }}
.sub {{ font: 500 22px 'Bricolage Grotesque', sans-serif; fill: var(--s); }}
.cut {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 20px; border-top: 1px solid #CDD2CB; padding-top: 24px; }}
.cut figure {{ margin: 0; font-size: 14px; line-height: 1.35; color: #545A61; }}
.cut figure span {{ display: flex; height: 92px; align-items: center; }}
.cut figcaption {{ margin-top: 8px; }}
@media (max-width: 800px) {{
  .opt {{ grid-template-columns: 1fr; }}
  .label {{ flex-direction: column; gap: 10px; }}
  .cut {{ grid-template-columns: repeat(2, 1fr); }}
  h1 {{ font-size: 34px; }}
}}
</style>
</head>
<body>
<main>
<h1>ISDev logos, round 4</h1>
<p class="note">Your note on round 3: it still does not look very good overall, try other options, it does not have to be IS related. So the letters are gone. These are eight pictures instead: a maker's seal, two creatures, four objects that mean Philadelphia or getting seen, and one abstract star. Every mark is drawn at the same height beside the same size name, so you can compare them fairly. Five use marigold, two use the site green and one uses brick red. The name is plain ink this round so the mark carries the color. Under each lockup, left to right: the mark at 32 pixels (a browser tab) and as a 64 pixel profile picture on light and on dark. Fourteen were drawn and six were cut; those are at the bottom with the reason. Pick one, or two to blend. Colors can change after the pick.</p>

<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
{symbols}
</defs></svg>

{chr(10).join(body)}

<h2>Cut from this round</h2>
<p class="note">Six drafts that did not make it, so you can see what was tried.</p>
<div class="cut">
{chr(10).join(drops)}
</div>
</main>
</body>
</html>
"""
open(os.path.join(OUT, "logos4.html"), "w").write(page)

os.makedirs(os.path.join(OUT, "round4", "dropped"), exist_ok=True)
for i, (key, slug, accent, title, copy, small) in enumerate(KEPT, 1):
    open(os.path.join(OUT, "round4", f"{i:02d}-{slug}.svg"), "w").write(
        standalone(key, accent, "ISDev mark: " + title)
    )
    if small:
        open(os.path.join(OUT, "round4", f"{i:02d}-{slug}-small.svg"), "w").write(
            standalone(small, accent, "ISDev mark: " + title + ", small size")
        )
for key, slug, accent, why in DROPPED:
    open(os.path.join(OUT, "round4", "dropped", f"{slug}.svg"), "w").write(
        standalone(key, accent, "ISDev draft: " + slug)
    )
print("wrote", len(page), "bytes")
