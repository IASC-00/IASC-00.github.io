"""ISDev round 5: the seal, the ringing bell and the kite and key, combined and refined.
Reuses the geometry kit and the round 4 shapes in ../../round4/src.
Run from this folder:
  uv run --with skia-pathops --with fonttools --with brotli python marks5.py   -> marks.json
  python3 page5.py                                                              -> ../../logos5.html + ../*.svg"""
import json, math, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'round4', 'src'))
from geo import *
import marks as r4
from marks import G, ray, lens, bell_body, fit

TOP, BOTTOM = 'ISDEV · PHILADELPHIA', 'WEB · SOCIAL · PROMOTION'


# ---------------------------------------------------------------- shared pieces
def seal_frame(top=TOP, bottom=BOTTOM):
    """Rim of the seal: two rings, lettering, two small stars. Centre disc radius is 61."""
    r4.ensure_font()
    cx = cy = 100
    outer = diff(circle(cx, cy, 98), circle(cx, cy, 93.5))
    inner = diff(circle(cx, cy, 69), circle(cx, cy, 65))
    size = 13.5
    cap = size * 0.66
    r0 = 76.8
    t = text_circle(r4.FONT, top, cx, cy, r0, size, -90, track=1.3)
    b = text_circle(r4.FONT, bottom, cx, cy, r0 + cap, size, 90, track=1.3, bottom=True)
    stars = []
    for a in (180, 0):
        px, py = pol(cx, cy, r0 + cap / 2, a)
        stars.append(poly([pol(px, py, (6 if i % 2 == 0 else 2.6), -90 + i * 45) for i in range(8)]))
    return union(outer, inner, t, b, *stars)


def small_frame():
    return diff(circle(100, 100, 98), circle(100, 100, 88))


def burst(c, n, r0, r1, frac=0.42, a0=0.0, sweep=360.0):
    """Wedge rays around point c. frac = share of each pitch that is ray."""
    out = []
    full = abs(sweep - 360.0) < 1e-6
    cnt = n if full else n
    for i in range(cnt):
        a = a0 + sweep * (i + (0 if full else 0.5)) / n
        hw = sweep / n * frac / 2
        out.append(poly([pol(*c, r0, a - hw * 0.55), pol(*c, r1, a - hw), pol(*c, r1, a + hw), pol(*c, r0, a + hw * 0.55)]))
    return union(*out)


def halo(shape, gap):
    """The shape grown by gap, for cutting clear space around it."""
    return union(stroke(shape, 2 * gap, 'butt', 'miter'), shape)


YOKE = 'M34 60 V43 Q34 36 41 36 H60 C73 36 73 15 87 15 H113 C127 15 127 36 140 36 H159 Q166 36 166 43 V60 Z'


def bell_parts(notch=True):
    """Refined bell: stepped yoke with the bell's crown loop let into it, crack as a bolt, clapper."""
    yoke = diff(P(YOKE), circle(48, 48, 3.2), circle(152, 48, 3.2))
    body = union(bell_body(), circle(100, 182, 8))
    if notch:
        crown = rect(93.5, 50, 13, 18, 3)
        yoke = diff(yoke, rect(93.5 - (G - 1), 50 - (G - 1), 13 + 2 * (G - 1), 30))
        body = union(body, crown)
    return yoke, body


# ---------------------------------------------------------------- 1 seal + ringing bell
def _seal_bell(frame, R, s):
    c = (100, 100)
    yoke, body = bell_parts()
    place = lambda p: move(scale(p, s, s, 100, 102.5), 0, -2.5)
    yoke, body = place(yoke), place(body)
    disc = circle(*c, R)
    rays = inter(burst(c, 20, 14, 140, frac=0.44, a0=9), disc)
    gap = (G - 1) if s < 0.7 else G
    rays = drop_small(diff(rays, halo(union(yoke, body), gap)), 30)
    return [('k', union(frame, body)), ('a', union(rays, yoke))]


def seal_bell():
    return _seal_bell(seal_frame(), 61, 0.58)


def seal_bell_small():
    return _seal_bell(small_frame(), 82, 0.76)


def seal_bell_tiny(rays_n=12):
    """For 16 px: heavier ring, bigger bell, fewer and fatter rays (rays_n=0 leaves them out)."""
    c = (100, 100)
    frame = diff(circle(100, 100, 98), circle(100, 100, 84))
    yoke, body = bell_parts()
    place = lambda p: move(scale(p, 0.8, 0.8, 100, 102.5), 0, -2.5)
    yoke, body = place(yoke), place(body)
    if not rays_n:
        return [('k', union(frame, body)), ('a', yoke)]
    rays = inter(burst(c, rays_n, 14, 140, frac=0.5, a0=15), circle(*c, 76))
    rays = drop_small(diff(rays, halo(union(yoke, body), G + 3)), 60)
    return [('k', union(frame, body)), ('a', union(rays, yoke))]


# ---------------------------------------------------------------- 4 the bell, refined
def bell5():
    yoke, body = bell_parts()
    arcs = []
    for r, half, w in ((78, 30, 8.5), (95, 21, 7.5)):
        arcs.append(leaf_arc(100, 113, r, r, 180 - half, 180 + half, w))
        arcs.append(leaf_arc(100, 113, r, r, -half, half, w))
    return [('a', yoke), ('k', body), ('a', union(*arcs))]


# ---------------------------------------------------------------- 1 + key: Franklin's key as the clapper
def _seal_bell_key(frame, R, s, ks, key_role='a'):
    c = (100, 100)
    yoke, _ = bell_parts()
    body = union(bell_body(), rect(93.5, 50, 13, 18, 3))
    block = 153 * s + (G - 2) + 62 * ks          # yoke top to key bottom
    top = 100 - block / 2 - 1
    place = lambda p: move(scale(p, s, s, 100, 15), 0, top - 15)
    yoke, body = place(yoke), place(body)
    lip = top + 153 * s
    key = move(key_shape(ks), 100, lip + (G - 2) + 16 * ks)
    disc = circle(*c, R)
    bc = (100, top + (113 - 15) * s)
    rays = inter(burst(bc, 20, 14, 160, frac=0.44, a0=9), disc)
    gap = (G - 1) if R < 70 else G
    rays = drop_small(diff(rays, halo(union(yoke, body, key), gap)), 30)
    if key_role == 'a':
        return [('k', union(frame, body)), ('a', union(rays, yoke, key))]
    return [('k', union(frame, body, key)), ('a', union(rays, yoke))]


# The key is drawn in ink: in marigold it disappears into the rays (tried, see key_role='a').
def seal_bell_key():
    return _seal_bell_key(seal_frame(), 61, 0.5, 0.48, 'k')


def seal_bell_key_small():
    return _seal_bell_key(small_frame(), 82, 0.66, 0.64, 'k')


# ---------------------------------------------------------------- kite and key pieces
def kite_face(w, top, bot, gap, ang, cx, cy):
    """Diamond kite, four panels split by the spars. Returns (three panels, top-right panel, tip)."""
    T, R, B, L, O = (0, -top), (w, 0), (0, bot), (-w, 0), (0, 0)
    spars = union(line(0, -top - 4, 0, bot + 4, gap, 'butt'), line(-w - 4, 0, w + 4, 0, gap, 'butt'))
    f_tr = diff(poly([T, R, O]), spars)
    f_rest = diff(union(poly([T, O, L]), poly([L, O, B]), poly([O, R, B])), spars)
    place = lambda p: move(rot(p, ang), cx, cy)
    t = math.radians(ang)
    tip = (cx - bot * math.sin(t), cy + bot * math.cos(t))
    return place(f_rest), place(f_tr), tip


def key_shape(s=1.0):
    """Old door key, hanging from its ring at (0, 0). Heavier than round 4 so it holds at small sizes."""
    bow = diff(circle(0, 0, 16), circle(0, 0, 7))
    shaft = rect(-4.5, 13, 9, 49)
    collar = rect(-8.5, 19, 17, 6, 2)
    bit = diff(rect(3.5, 42, 16, 20), rect(11.5, 49.5, 9, 5))
    return scale(union(bow, shaft, collar, bit), s)


# ---------------------------------------------------------------- 2 seal + kite and key
def _seal_kite(frame, R, k):
    c = (100, 100)
    disc = circle(*c, R)
    rest, tr, tip = kite_face(27, 25, 45, 4, 26, 116, 70)
    kite = union(rest, tr)
    kc = (69, 108)
    ctrl = [tip, (tip[0] - 9, tip[1] + 16), (kc[0] + 8, kc[1] - 20), (kc[0] + 0.5, kc[1] - 6)]
    string = stroke(P('M{} {} C{} {} {} {} {} {}'.format(*[v for p in ctrl for v in p])), 4.2, 'round')
    key = move(rot(key_shape(0.52), 4), *kc)
    string = drop_small(diff(string, halo(key, 3)), 8)
    ground_y = 145
    ground = rect(0, ground_y, 200, 100)
    sc = lambda p: scale(p, k, k, 100, 100)
    kite, string, key, ground = sc(kite), sc(string), sc(key), sc(ground)
    gy = 100 + (ground_y - 100) * k
    gap = (G - 2) if k < 1.2 else (G - 1)
    sun = (100, gy + 6 * k)
    rays = inter(burst(sun, 13, 20 * k, 220, frac=0.46, a0=180, sweep=180), inter(disc, rect(0, 0, 200, gy - gap)))
    rays = drop_small(diff(rays, halo(union(kite, string, key), gap)), 26)
    return [('k', union(frame, kite, string, key, inter(disc, ground))), ('a', rays)]


def seal_kite():
    return _seal_kite(seal_frame(), 61, 1.0)


def seal_kite_small():
    return _seal_kite(small_frame(), 82, 1.34)


# ---------------------------------------------------------------- 4 kite and key, refined: upright, heavier, no empty corners
def kite5():
    rest, tr, tip = kite_face(52, 47, 78, G, 13, 100, 60)
    kc = (103, 186)
    end = (kc[0] + 0.5, kc[1] - 16 - (G - 2))
    ctrl = [tip, (tip[0] - 6, tip[1] + 26), (end[0], end[1] - 26), end]
    string = stroke(P('M{} {} C{} {} {} {} {} {}'.format(*[v for p in ctrl for v in p])), 7.5, 'round')
    key = move(rot(key_shape(1.0), 3), *kc)
    return [('k', union(rest, string)), ('a', union(tr, key))]


# ---------------------------------------------------------------- 5 blend: the key hangs where the clapper would be
def bell_key():
    yoke, _ = bell_parts()
    body = union(bell_body(), rect(93.5, 50, 13, 18, 3))
    key = move(key_shape(0.84), 100, 168 + G + 16 * 0.84)
    arcs = []
    for r, half, w in ((78, 30, 8.5), (95, 21, 7.5)):
        arcs.append(leaf_arc(100, 113, r, r, 180 - half, 180 + half, w))
        arcs.append(leaf_arc(100, 113, r, r, -half, half, w))
    return [('a', yoke), ('k', body), ('a', union(key, *arcs))]


# ---------------------------------------------------------------- 6 wildcard: the bell painted on the kite, key on the line
def kite_bell():
    T, R, B, L = (100, 2), (172, 80), (100, 176), (28, 80)
    inset = 5
    core = poly([(T[0], T[1] + inset * 1.5), (R[0] - inset * 1.4, R[1]), (B[0], B[1] - inset * 1.6), (L[0] + inset * 1.4, L[1])])
    face = union(stroke(core, 2 * inset, 'round', 'round'), core)
    s = 0.6
    bellp = union(bell_body(), circle(100, 182, 8), rect(93.5, 54, 13, 14, 3))
    bellp = move(scale(bellp, s, s, 100, 54), 0, 42 - 54)
    solid = union(P('M100 66 L87 66 C76 66 71 72 70 82 C68 106 63 130 41 151 C35 157 37 168 47 168 L153 168 '
                    'C163 168 165 157 159 151 C137 130 132 106 130 82 C129 72 124 66 113 66 Z'), circle(100, 182, 8), rect(93.5, 54, 13, 14, 3))
    solid = move(scale(solid, s, s, 100, 54), 0, 42 - 54)
    spars = union(line(100, -6, 100, 190, G - 1, 'butt'), line(18, 80, 182, 80, G - 1, 'butt'))
    face = diff(face, diff(spars, halo(solid, G + 2)))
    kc = (102, 212)
    end = (kc[0] + 0.5, kc[1] - 16 * 0.92 - (G - 2))
    ctrl = [(100, 174), (95, 188), (end[0], end[1] - 14), end]
    string = stroke(P('M{} {} C{} {} {} {} {} {}'.format(*[v for p in ctrl for v in p])), 7, 'round')
    key = move(rot(key_shape(0.92), 3), *kc)
    return [('k', union(face, string)), ('a', union(bellp, key))]


# ---------------------------------------------------------------- 6b wildcard candidate: all three in the seal
def _seal_all(frame, R, k):
    c = (100, 100)
    disc = circle(*c, R)
    yoke, _ = bell_parts()
    body = union(bell_body(), rect(93.5, 50, 13, 18, 3))
    s = 0.47
    place = lambda p: move(scale(p, s, s, 100, 15), -14, 62 - 15)
    yoke, body = place(yoke), place(body)
    key = move(key_shape(0.36), 86, 62 + (168 - 15) * s + 3.5 + 16 * 0.36)
    rest, tr, tip = kite_face(15, 14, 25, 3, 28, 140, 74)
    kite = union(rest, tr)
    ctrl = [tip, (tip[0] - 3, tip[1] + 12), (126, 104), (120, 116)]
    string = stroke(P('M{} {} C{} {} {} {} {} {}'.format(*[v for p in ctrl for v in p])), 3, 'round')
    sc = lambda p: scale(p, k, k, 100, 100)
    yoke, body, key, kite, string = sc(yoke), sc(body), sc(key), sc(kite), sc(string)
    gap = (G - 2) if k < 1.2 else (G - 1)
    bc = (100 + (86 - 100) * k, 100 + (100 - 100) * k)
    rays = inter(burst(bc, 20, 10, 200, frac=0.44, a0=9), disc)
    rays = drop_small(diff(rays, halo(union(yoke, body, key, kite, string), gap)), 26)
    return [('k', union(frame, body, kite, string)), ('a', union(rays, yoke, key))]


def seal_all():
    return _seal_all(seal_frame(), 61, 1.0)


def seal_all_small():
    return _seal_all(small_frame(), 82, 1.34)


MARKS = {
    'seal_bell': seal_bell, 'seal_bell_small': seal_bell_small,
    'seal_kite': seal_kite, 'seal_kite_small': seal_kite_small,
    'bell5': bell5, 'kite5': kite5, 'bell_key': bell_key, 'kite_bell': kite_bell,
    'seal_all': seal_all, 'seal_all_small': seal_all_small,
    'seal_bell_key': seal_bell_key, 'seal_bell_key_small': seal_bell_key_small,
    'seal_bell_tiny': seal_bell_tiny,
}

if __name__ == '__main__':
    import traceback
    only = sys.argv[1:]
    try:
        res = json.load(open('marks.json'))
    except Exception:
        res = {}
    for name, fn in MARKS.items():
        if only and name not in only:
            continue
        try:
            res[name] = fit(fn())
        except Exception:
            print('FAIL', name); traceback.print_exc()
    json.dump(res, open('marks.json', 'w'))
    print('built', [n for n in MARKS if not only or n in only])
