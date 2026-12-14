"""Final ISDev brand files from round 5 option 1 (seal with the ringing bell, marigold).
Writes <repo>/brand/ (SVG, PNG, ICO), <repo>/brand/banners/, and two review pages in docs/options_2026-12-14/.
Run from this folder, after marks5.py:
  uv run --with fonttools --with brotli --with uharfbuzz --with cairosvg --with pillow python brand.py
All text is outlined from the site font (Bricolage Grotesque, OFL), so the SVGs need no font."""
import html, io, json, os, re

import cairosvg
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.normpath(os.path.join(HERE, '..', '..'))
REPO = os.path.normpath(os.path.join(DOCS, '..', '..'))
BRAND = os.path.join(REPO, 'brand')
BANNERS = os.path.join(BRAND, 'banners')
os.makedirs(BANNERS, exist_ok=True)
M = json.load(open(os.path.join(HERE, 'marks.json')))

INK, PAPER, GOLD, GRAPHITE, GRAPHITE_DK = '#16181D', '#F6F7F4', '#E8A33D', '#545A61', '#AEB4BA'
LINE = 'Websites, marketing and promotion'
LINE_CITY = 'Websites, marketing and promotion · Philadelphia'
URL = 'iswain.dev'


# ---------------------------------------------------------------- outlined text
def static_font(name, wght, opsz):
    path = os.path.join(HERE, f'bric-{name}.ttf')
    if not os.path.exists(path):
        f = TTFont(os.path.join(REPO, 'fonts', 'bricolage.woff2'))
        inst = instancer.instantiateVariableFont(f, {'wght': wght, 'wdth': 100, 'opsz': opsz})
        inst.flavor = None
        inst.save(path)
    return path


_cache = {}


def outline(font_path, text, size, x=0.0, y=0.0):
    """Shape text (kerning included) and return (svg path data, width). Baseline starts at (x, y)."""
    if font_path not in _cache:
        tt = TTFont(font_path)
        _cache[font_path] = (tt, tt.getGlyphSet(), tt.getGlyphOrder(), tt['head'].unitsPerEm,
                             hb.Font(hb.Face(hb.Blob.from_file_path(font_path))))
    tt, gs, order, upm, font = _cache[font_path]
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font, buf)
    s = size / upm
    pen_x = 0
    out = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        sp = SVGPathPen(gs, ntos=lambda v: ('%.2f' % v).rstrip('0').rstrip('.'))
        tp = TransformPen(sp, (s, 0, 0, -s, x + (pen_x + pos.x_offset) * s, y - pos.y_offset * s))
        gs[order[info.codepoint]].draw(tp)
        out.append(sp.getCommands())
        pen_x += pos.x_advance
    return ''.join(out), pen_x * s


WM = static_font('wordmark-800', 800, 82)
SUB = static_font('line-500', 500, 22)
URLF = static_font('url-600', 600, 22)


# ---------------------------------------------------------------- pieces
def mark(key, dark=False, x=0.0, y=0.0, h=200.0, accent=GOLD):
    m = M[key]
    k = PAPER if dark else INK
    s = h / 200
    paths = ''.join(f'<path d="{d}" fill="{accent if r == "a" else k}"/>' for r, d in m['layers'])
    if abs(s - 1) < 1e-9 and x == 0 and y == 0:
        return paths, m['w']
    return f'<g transform="translate({x:.2f} {y:.2f}) scale({s:.5f})">{paths}</g>', m['w'] * s


def svg_doc(w, h, inner, title=None, bg=None):
    t = f'<title>{html.escape(title)}</title>' if title else ''
    b = f'<rect width="{w:.2f}" height="{h:.2f}" fill="{bg}"/>' if bg else ''
    role = f' role="img" aria-label="{html.escape(title)}"' if title else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}"{role}>{t}{b}{inner}</svg>\n'


def lockup(dark=False, city=False, key='seal_bell'):
    """Seal + ISDev + line (+ iswain.dev when city=True, for banners). Returns (inner svg, w, h); h = 164."""
    k = PAPER if dark else INK
    sub_col = GRAPHITE_DK if dark else GRAPHITE
    g, mw = mark(key, dark, 0, 0, 164)
    tx = mw + 26
    if not city:
        d1, w1 = outline(WM, 'ISDev', 82, tx, 86)
        d2, w2 = outline(SUB, LINE, 22, tx + 2, 128)
        inner = g + f'<path d="{d1}" fill="{k}"/><path d="{d2}" fill="{sub_col}"/>'
        return inner, tx + 2 + w2, 164
    d1, w1 = outline(WM, 'ISDev', 82, tx, 80)
    d2, w2 = outline(SUB, LINE_CITY, 22, tx + 2, 118)
    d3, w3 = outline(URLF, URL, 22, tx + 2, 151)
    inner = g + f'<path d="{d1}" fill="{k}"/><path d="{d2}" fill="{sub_col}"/><path d="{d3}" fill="{GOLD}"/>'
    return inner, tx + 2 + max(w2, w3), 164


def write(path, text):
    open(path, 'w').write(text)


def png(svg_text, path, w, h):
    cairosvg.svg2png(bytestring=svg_text.encode(), write_to=path, output_width=w, output_height=h)


# ---------------------------------------------------------------- SVG files
for dark in (False, True):
    inner, w, h = lockup(dark)
    write(os.path.join(BRAND, f'lockup-{"dark" if dark else "light"}.svg'),
          svg_doc(w, h, inner, f'ISDev. {LINE}'))
for key, name in (('seal_bell', 'seal'), ('seal_bell_small', 'seal-small')):
    for dark in (False, True):
        inner, w = mark(key, dark)
        write(os.path.join(BRAND, f'{name}{"-dark" if dark else ""}.svg'), svg_doc(w, 200, inner, 'ISDev seal'))


# ---------------------------------------------------------------- PNG icons
def on_disc(key, size, pad=0.0):
    """Wordless seal with a paper disc behind it, transparent outside the circle (browser tabs)."""
    inner, w = mark(key)
    s = (1 - 2 * pad)
    body = f'<g transform="translate({200 * pad:.2f} {200 * pad:.2f}) scale({s:.4f})"><circle cx="100" cy="100" r="97" fill="{PAPER}"/>{inner}</g>'
    return svg_doc(200, 200, body)


def on_square(key, bg, dark, frac):
    """Seal centred on a solid square; frac = seal diameter as a share of the square."""
    off = 100 * (1 - frac)
    g, _ = mark(key, dark, off, off, 200 * frac)
    return svg_doc(200, 200, g, bg=bg)


png(on_disc('seal_bell_small', 32), os.path.join(BRAND, 'favicon-32.png'), 32, 32)
png(on_disc('seal_bell_tiny', 16), os.path.join(BRAND, 'favicon-16.png'), 16, 16)   # fewer, fatter rays so it holds at 16
png(on_square('seal_bell_small', PAPER, False, 0.80), os.path.join(BRAND, 'apple-touch-icon-180.png'), 180, 180)
png(on_square('seal_bell_small', PAPER, False, 0.80), os.path.join(BRAND, 'icon-512.png'), 512, 512)
png(on_square('seal_bell', INK, True, 0.80), os.path.join(BRAND, 'avatar-1080.png'), 1080, 1080)
png(on_square('seal_bell', PAPER, False, 0.80), os.path.join(BRAND, 'avatar-1080-paper.png'), 1080, 1080)
i32 = Image.open(os.path.join(BRAND, 'favicon-32.png')).convert('RGBA')
i16 = Image.open(os.path.join(BRAND, 'favicon-16.png')).convert('RGBA')
i32.save(os.path.join(BRAND, 'favicon.ico'), format='ICO', sizes=[(32, 32), (16, 16)], append_images=[i16])

inner, lw, lh = lockup(False)
s = 820 / lw
og = svg_doc(1200, 630, f'<g transform="translate({(1200 - lw * s) / 2:.2f} {(630 - lh * s) / 2:.2f}) scale({s:.5f})">{inner}</g>', bg=PAPER)
png(og, os.path.join(BRAND, 'og-image-1200x630.png'), 1200, 630)


# ---------------------------------------------------------------- banners (ink ground, dark lockup with the city line and the address)
def banner(W, H, scale, left=None, cy=None):
    inner, lw, lh = lockup(True, city=True)
    w, h = lw * scale, lh * scale
    x = (W - w) / 2 if left is None else left
    y = (H - h) / 2 if cy is None else cy - h / 2
    body = f'<g transform="translate({x:.2f} {y:.2f}) scale({scale:.5f})">{inner}</g>'
    return svg_doc(W, H, body, bg=INK), (x, y, w, h)


BOXES = {}
for name, W, H, sc, left, cy in (
    ('linkedin-1584x396', 1584, 396, 1.24, 592, None),     # photo covers lower left: everything right of x=590
    ('x-1500x500', 1500, 500, 1.16, 540, 244),             # avatar lower left; top and bottom edges can crop
    ('facebook-1640x624', 1640, 624, 1.42, None, 286),     # centred; mobile keeps the middle 1280
    ('youtube-2560x1440', 2560, 1440, 1.85, None, None),    # inside the centre 1546 x 423
):
    doc, box = banner(W, H, sc, left, cy)
    png(doc, os.path.join(BANNERS, name + '.png'), W, H)
    BOXES[name] = (W, H) + tuple(round(v) for v in box)
print('banner content boxes (W, H, x, y, w, h):')
for k, v in BOXES.items():
    print(' ', k, v)

# ---------------------------------------------------------------- review pages
css = re.search(r'<style>(.*?)</style>', open(os.path.join(DOCS, 'logos4.html')).read(), re.S).group(1)


def symbol(key):
    m = M[key]
    return f'<symbol id="m-{key}" viewBox="0 0 {m["w"]} 200">' + ''.join(f'<path d="{d}" fill="var(--{r})"/>' for r, d in m['layers']) + '</symbol>'


def live_lockup(key, dark):
    m = M[key]
    mw = m['w'] * 164 / 200
    x0 = (640 - (mw + 26 + 378.4)) / 2
    tx = x0 + mw + 26
    cls = ('dark ' if dark else 'light ') + 'gold'
    return (f'<svg class="{cls}" viewBox="0 0 640 200" role="img" aria-label="ISDev logo, {"dark" if dark else "light"} background">'
            f'<use href="#m-{key}" x="{x0:.1f}" y="18" width="{mw:.1f}" height="164"/>'
            f'<text x="{tx:.1f}" y="104" class="wm">ISDev</text><text x="{tx + 2:.1f}" y="146" class="sub">{LINE}</text></svg>')


def use(key, box):
    return f'<svg viewBox="0 0 {box} {box}" width="{box}" height="{box}" aria-hidden="true"><use href="#m-{key}" width="{box}" height="{box}"/></svg>'


rows = [
    ('A', 'seal_bell', 'seal_bell_small', 'Option 1 as picked',
     'The seal as you chose it: the bell fills the middle and the round clapper hangs under it. It is the cleaner and bolder of the two, and it is what the finished files are made from.'),
    ('B', 'seal_bell_key', 'seal_bell_key_small', 'Option 1 with the key as the clapper',
     'The same seal with Franklin\'s key hanging where the clapper was. The bell had to shrink by about a seventh to make room, and the key is in ink because in marigold it vanished into the rays; it adds the Franklin story, but at small sizes the key reads as a long clapper more than a key.'),
]
body = []
for num, key, small, title, copy in rows:
    body.append(f'''<div class="opt">
 <div>{live_lockup(key, False)}</div>
 <div class="dark">{live_lockup(key, True)}</div>
</div>
<div class="label"><div class="sizes"><span class="tiny light gold" title="32 pixels">{use(small, 32)}</span><span class="pfp light gold" title="64 pixel profile picture">{use(small, 46)}</span><span class="pfp dark gold" title="64 pixel profile picture">{use(small, 46)}</span></div><p><b>{num}</b><strong>{html.escape(title)}.</strong> {html.escape(copy)}</p></div>''')
compare = f'''<!DOCTYPE html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>ISDev logo: final comparison</title>
<style>{css}</style>
</head>
<body>
<main>
<h1>ISDev logo: with or without the key</h1>
<p class="note">You picked the seal with the ringing bell, in marigold. One last choice before it goes everywhere: keep it as it is (A), or hang Franklin's key where the clapper is (B). Same size in both rows. Under each: the mark at 32 pixels and as a 64 pixel profile picture, light and dark, without the rim words. The finished files on the brand sheet are made from A; B can replace them in a few minutes if you prefer it.</p>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
{chr(10).join(symbol(k) for k in ('seal_bell', 'seal_bell_small', 'seal_bell_key', 'seal_bell_key_small'))}
</defs></svg>
{chr(10).join(body)}
</main>
</body>
</html>
'''
write(os.path.join(DOCS, 'logo_final_compare.html'), compare)

B = '../../brand/'


def fig(src, cap, cls='', style=''):
    return f'<figure class="{cls}"><img src="{B}{src}" alt="" style="{style}"><figcaption><code>{src}</code>{" " + cap if cap else ""}</figcaption></figure>'


sheet = f'''<!DOCTYPE html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>ISDev brand sheet</title>
<style>
@font-face {{ font-family: 'Bricolage Grotesque'; src: url('../../fonts/bricolage.woff2') format('woff2'); font-weight: 200 800; font-stretch: 75% 100%; }}
@font-face {{ font-family: 'Newsreader'; src: url('../../fonts/newsreader.woff2') format('woff2'); font-weight: 400 600; }}
body {{ margin: 0; background: #F6F7F4; color: #16181D; font: 18px/1.5 'Newsreader', serif; }}
main {{ max-width: 1180px; margin: 0 auto; padding: 48px 24px 96px; }}
h1 {{ font: 700 44px/1.05 'Bricolage Grotesque', sans-serif; font-stretch: 85%; margin: 0 0 8px; }}
h2 {{ font: 700 26px/1.1 'Bricolage Grotesque', sans-serif; font-stretch: 85%; margin: 56px 0 6px; padding-top: 24px; border-top: 1px solid #CDD2CB; }}
p.note {{ color: #545A61; margin: 0 0 24px; max-width: 760px; }}
figure {{ margin: 0 0 28px; }}
figure img {{ display: block; max-width: 100%; height: auto; }}
figcaption {{ font-size: 14px; line-height: 1.4; color: #545A61; margin-top: 8px; }}
code {{ font: 13px ui-monospace, Menlo, Consolas, monospace; color: #16181D; }}
.two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }}
.row {{ display: flex; flex-wrap: wrap; gap: 28px; align-items: flex-end; }}
.pad {{ padding: 36px; box-sizing: border-box; }}
.onpaper img {{ background: #F6F7F4; box-shadow: inset 0 0 0 1px #CDD2CB; outline: 1px solid #CDD2CB; }}
.onink img {{ background: #16181D; }}
.sw {{ display: flex; flex-wrap: wrap; gap: 16px; margin: 0 0 8px; padding: 0; list-style: none; font-size: 14px; color: #545A61; }}
.sw li span {{ display: block; width: 120px; height: 64px; margin-bottom: 6px; box-shadow: inset 0 0 0 1px #CDD2CB; }}
@media (max-width: 800px) {{ .two {{ grid-template-columns: 1fr; }} h1 {{ font-size: 34px; }} .pad {{ padding: 20px; }} }}
</style>
</head>
<body>
<main>
<h1>ISDev brand sheet</h1>
<p class="note">Every finished file, made from the seal with the ringing bell in marigold. All of it is in the <code>brand/</code> folder. The words on the seal rim can still change; if they do, every file here can be rebuilt from one script.</p>

<h2>Colors</h2>
<ul class="sw">
<li><span style="background:#16181D"></span>Ink #16181D</li>
<li><span style="background:#F6F7F4"></span>Paper #F6F7F4</li>
<li><span style="background:#E8A33D"></span>Marigold #E8A33D</li>
<li><span style="background:#545A61"></span>Graphite #545A61</li>
</ul>

<h2>Logo with the name</h2>
<div class="two">
{fig('lockup-light.svg', 'for light backgrounds', 'onpaper', 'padding:36px;box-sizing:border-box;width:100%')}
{fig('lockup-dark.svg', 'for dark backgrounds', 'onink', 'padding:36px;box-sizing:border-box;width:100%')}
</div>

<h2>Seal</h2>
<div class="row">
{fig('seal.svg', 'full seal', '', 'width:220px')}
{fig('seal-dark.svg', 'full seal, dark', 'onink', 'width:220px;padding:16px;box-sizing:content-box')}
{fig('seal-small.svg', 'without words, for small sizes', '', 'width:120px')}
{fig('seal-small-dark.svg', 'without words, dark', 'onink', 'width:120px;padding:16px;box-sizing:content-box')}
</div>

<h2>Icons</h2>
<p class="note">Shown at their real size, except the two large ones.</p>
<div class="row">
{fig('favicon-16.png', '16', '', 'width:16px')}
{fig('favicon-32.png', '32', '', 'width:32px')}
{fig('favicon.ico', '16 + 32', '', 'width:32px')}
{fig('apple-touch-icon-180.png', '180', '', 'width:180px')}
{fig('icon-512.png', '512, shown at 180', '', 'width:180px')}
</div>
<div class="row">
<figure><span style="display:inline-flex;gap:10px;align-items:center;background:#DEE1E6;padding:8px 14px;border-radius:8px 8px 0 0;font:13px sans-serif;color:#16181D"><img src="{B}favicon-16.png" alt="" style="width:16px">ISDev</span><span style="display:inline-flex;gap:10px;align-items:center;background:#202124;padding:8px 14px;border-radius:8px 8px 0 0;font:13px sans-serif;color:#E8EAED;margin-left:8px"><img src="{B}favicon-16.png" alt="" style="width:16px">ISDev</span><figcaption>The 16 pixel icon on a light and a dark browser tab</figcaption></figure>
</div>

<h2>Profile picture</h2>
<div class="row">
{fig('avatar-1080.png', 'on ink (use this one), shown at 240', '', 'width:240px')}
<figure><img src="{B}avatar-1080.png" alt="" style="width:96px;border-radius:50%"><figcaption>cropped to a circle at 96</figcaption></figure>
<figure><img src="{B}avatar-1080.png" alt="" style="width:48px;border-radius:50%"><figcaption>at 48</figcaption></figure>
{fig('avatar-1080-paper.png', 'on paper (spare), shown at 240', '', 'width:240px;outline:1px solid #CDD2CB')}
<figure><img src="{B}avatar-1080-paper.png" alt="" style="width:48px;border-radius:50%;outline:1px solid #CDD2CB"><figcaption>at 48</figcaption></figure>
</div>

<h2>Link preview image</h2>
{fig('og-image-1200x630.png', 'shown when a page is shared', '', 'width:600px;outline:1px solid #CDD2CB')}

<h2>Banners</h2>
<p class="note">Threads and Instagram use the profile picture only. The words sit where each site leaves them uncovered: clear of the profile photo on LinkedIn and X, in the middle on Facebook, and inside YouTube's center strip.</p>
{fig('banners/linkedin-1584x396.png', 'LinkedIn')}
{fig('banners/x-1500x500.png', 'X')}
{fig('banners/facebook-1640x624.png', 'Facebook')}
{fig('banners/youtube-2560x1440.png', 'YouTube (phones and desktop show only the middle strip)')}
</main>
</body>
</html>
'''
write(os.path.join(DOCS, 'brand_sheet.html'), sheet)
print('done')
