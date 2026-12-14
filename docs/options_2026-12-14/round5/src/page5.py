"""Build ../../logos5.html and ../*.svg from marks.json. Layout and CSS are taken from logos4.html."""
import html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..'))
M = json.load(open(os.path.join(HERE, 'marks.json')))
COL = {'green': ('#2C6646', '#A3CF9B'), 'gold': ('#E8A33D', '#E8A33D')}
INK = '#16181D'
LINE = 'Websites, marketing and promotion'
SUB_W = 378.4
MH = 164  # mark height in every lockup, same as round 4

# number, key, file slug, accent, title, copy, small-size key
KEPT = [
    ('1', 'seal_bell', 'seal-bell', 'gold', 'Seal with the ringing bell',
     'The round 4 seal with the Liberty Bell in the middle in place of the rowhouses: black bell, marigold yoke, the crack drawn as a lightning bolt, and rays going out all around it like sound. Your two favorites in one mark, and the easiest seal to read. With the rowhouses gone, Philadelphia is carried by the bell and the rim alone.',
     'seal_bell_small'),
    ('2', 'seal_kite', 'seal-kite-key', 'gold', 'Seal with the kite and key',
     'The same seal with Franklin\'s kite flying over a sunrise and the key hanging from its line. The most unusual of the six: nobody else\'s seal has this in it. The key is small inside the full seal, about the size of a letter on the rim, and the sky is busier than in option 1.',
     'seal_kite_small'),
    ('3', 'bell5', 'liberty-bell', 'gold', 'The ringing bell, refined',
     'The round 4 bell, redrawn. The top of the bell now hooks up into a notch in the yoke, so the two parts hold together as one object, and the sound arcs are cleaner. It is still the picture most Philadelphia businesses reach for, so it wins on being recognized, not on surprise.',
     None),
    ('4', 'kite5', 'kite-and-key', 'gold', 'Kite and key, refined',
     'The kite turned upright with the key hanging straight under it, and the line and the key drawn heavier. That fixes the two problems from round 4: there are no empty corners now, and the key still shows at browser-tab size. It is tall and narrow, so beside the name it takes up less room than the others.',
     None),
    ('5', 'bell_key', 'bell-with-key', 'gold', 'Bell with the key',
     'The blend. The bell\'s clapper is Franklin\'s key and the crack is still the lightning bolt, so the bell and the kite experiment sit in one picture without needing the kite. Compact, and it reads at every size. The idea is quiet: some people will see a bell with a key under it and not think of Franklin.',
     None),
    ('6', 'kite_bell', 'bell-on-kite', 'gold', 'Wildcard: the bell on the kite',
     'The bell painted on the face of the kite, with the key on the line: all three ideas as one badge. Bold and simple at small sizes. A diamond with a bell in it can look like a road sign or a phone alert before it looks like a kite.',
     None),
    ('1b', 'seal_bell', 'seal-bell-green', 'green', 'Option 1 in the site green',
     'The same mark as option 1, in the green the website uses, so you can compare. The green is calmer and matches the site. The marigold reads more like light and sound, which is why it is the default here.',
     'seal_bell_small'),
]
DROPPED = [
    ('seal_all', 'seal-all-three', 'gold', 'Bell, kite and key all in one seal: too much for a small circle, and the kite ended up as a corner detail.'),
]


def symbol(key):
    m = M[key]
    paths = ''.join(f'<path d="{d}" fill="var(--{r})"/>' for r, d in m['layers'])
    return f'<symbol id="m-{key}" viewBox="0 0 {m["w"]} 200">{paths}</symbol>'


def standalone(key, accent, title):
    m = M[key]
    a = COL[accent][0]
    paths = ''.join(f'<path d="{d}" fill="{a if r == "a" else INK}"/>' for r, d in m['layers'])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {m["w"]} 200" role="img" aria-label="{html.escape(title)}">'
            f'<title>{html.escape(title)}</title>{paths}</svg>\n')


def lockup(key, accent, dark):
    m = M[key]
    mw = m['w'] * MH / 200
    total = mw + 26 + SUB_W
    x0 = (640 - total) / 2
    tx = x0 + mw + 26
    cls = ('dark ' if dark else 'light ') + accent
    lab = 'dark' if dark else 'light'
    return (f'<svg class="{cls}" viewBox="0 0 640 200" role="img" aria-label="ISDev logo option, {lab} background">'
            f'<use href="#m-{key}" x="{x0:.1f}" y="18" width="{mw:.1f}" height="{MH}"/>'
            f'<text x="{tx:.1f}" y="104" class="wm">ISDev</text>'
            f'<text x="{tx + 2:.1f}" y="146" class="sub">{LINE}</text></svg>')


def fitbox(key, box):
    m = M[key]
    s = min(box / m['w'], box / 200)
    return m['w'] * s, 200 * s


def use(key, box):
    w, h = fitbox(key, box)
    return (f'<svg viewBox="0 0 {w:.2f} {h:.2f}" width="{w:.2f}" height="{h:.2f}" aria-hidden="true">'
            f'<use href="#m-{key}" width="{w:.2f}" height="{h:.2f}"/></svg>')


def tiny(key, accent):
    return f'<span class="tiny light {accent}" title="32 pixels">{use(key, 32)}</span>'


def pfp(key, accent, dark):
    cls = ('dark ' if dark else 'light ') + accent
    return f'<span class="pfp {cls}" title="64 pixel profile picture">{use(key, 46)}</span>'


keys = []
for k in [x[1] for x in KEPT] + [x[6] for x in KEPT if x[6]] + [d[0] for d in DROPPED]:
    if k not in keys:
        keys.append(k)
symbols = '\n'.join(symbol(k) for k in keys)

body = []
for num, key, slug, accent, title, copy, small in KEPT:
    sk = small or key
    body.append(f'''<!-- {num}: {slug} -->
<div class="opt">
 <div>{lockup(key, accent, False)}</div>
 <div class="dark">{lockup(key, accent, True)}</div>
</div>
<div class="label"><div class="sizes">{tiny(sk, accent)}{pfp(sk, accent, False)}{pfp(sk, accent, True)}</div><p><b>{num}</b><strong>{html.escape(title)}.</strong> {html.escape(copy)}</p></div>''')

drops = [f'<figure><span class="light {accent}">{use(key, 84)}</span><figcaption>{html.escape(why)}</figcaption></figure>' for key, slug, accent, why in DROPPED]

css = re.search(r'<style>(.*?)</style>', open(os.path.join(OUT, 'logos4.html')).read(), re.S).group(1)

page = f'''<!DOCTYPE html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>ISDev logo options, round 5</title>
<style>{css}</style>
</head>
<body>
<main>
<h1>ISDev logos, round 5</h1>
<p class="note">Your picks from round 4 were 1, 3 and 5: the maker's seal, the ringing Liberty Bell, and Franklin's kite and key. This round stays with those three. There are two seals, each of the two objects redrawn on its own, one blend, and one wildcard. The mark height and the name size are the same in every row. Everything is in marigold, and option 1 is repeated in the site green at the end so you can compare. The words on the seal rim (ISDEV and PHILADELPHIA on top, WEB, SOCIAL, PROMOTION below) are placeholders and can change to anything that fits. Under each lockup, left to right: the mark at 32 pixels (a browser tab) and as a 64 pixel profile picture on light and on dark. The seals use a version without words at those sizes. Pick one, or two to blend.</p>

<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
{symbols}
</defs></svg>

{chr(10).join(body)}

<h2>Cut from this round</h2>
<p class="note">One draft that did not make it.</p>
<div class="cut">
{chr(10).join(drops)}
</div>
</main>
</body>
</html>
'''
open(os.path.join(OUT, 'logos5.html'), 'w').write(page)

R5 = os.path.join(OUT, 'round5')
os.makedirs(os.path.join(R5, 'dropped'), exist_ok=True)
for i, (num, key, slug, accent, title, copy, small) in enumerate(KEPT, 1):
    open(os.path.join(R5, f'{i:02d}-{slug}.svg'), 'w').write(standalone(key, accent, 'ISDev mark: ' + title))
    if small:
        open(os.path.join(R5, f'{i:02d}-{slug}-small.svg'), 'w').write(standalone(small, accent, 'ISDev mark: ' + title + ', small size'))
for key, slug, accent, why in DROPPED:
    open(os.path.join(R5, 'dropped', f'{slug}.svg'), 'w').write(standalone(key, accent, 'ISDev draft: ' + slug))
print('wrote', len(page), 'bytes')
