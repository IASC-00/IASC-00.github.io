"""ISDev round 4 marks. Each function returns [(role, Path)], role 'k' ink or 'a' accent.
Run from this folder:
  uv run --with skia-pathops --with fonttools --with brotli python marks.py   -> marks.json
  python3 page.py                                                              -> ../../logos4.html + ../*.svg
The functions without a number are first drafts; the numbered ones (bell3, kite3, swan3...) are what shipped."""

import json, math, sys
from geo import *

G = 6  # negative-space line width, shared by every mark


def arc_ctrl(cx, cy, r, a0, a1):
    t0, t1 = math.radians(a0), math.radians(a1)
    k = 4 / 3 * math.tan((t1 - t0) / 4)
    p0 = (cx + r * math.cos(t0), cy + r * math.sin(t0))
    p3 = (cx + r * math.cos(t1), cy + r * math.sin(t1))
    p1 = (p0[0] - k * r * math.sin(t0), p0[1] + k * r * math.cos(t0))
    p2 = (p3[0] + k * r * math.sin(t1), p3[1] - k * r * math.cos(t1))
    return [p0, p1, p2, p3]


def lens_arc(cx, cy, r, a0, a1, w):
    return taper(arc_ctrl(cx, cy, r, a0, a1), [0, w, w, 0], n=20)


def ray(cx, cy, r0, r1, deg, w0, w1):
    """Straight-sided ray, wide at the source end, blunt at the far end."""
    t = math.radians(deg)
    ux, uy = math.cos(t), math.sin(t)
    nx, ny = -uy, ux
    a = (cx + ux * r0, cy + uy * r0); b = (cx + ux * r1, cy + uy * r1)
    return poly([(a[0] + nx * w0 / 2, a[1] + ny * w0 / 2), (b[0] + nx * w1 / 2, b[1] + ny * w1 / 2),
                 (b[0] - nx * w1 / 2, b[1] - ny * w1 / 2), (a[0] - nx * w0 / 2, a[1] - ny * w0 / 2)])


def lens(ctrl, w, power=0.8, n=24):
    """Leaf-shaped slit along a cubic: pointed ends, full width in the middle."""
    return ribbon(lambda t: bez(*ctrl, t), lambda t: w * (math.sin(math.pi * t) ** power), n)


# ---------------------------------------------------------------- 1 bell
def bell():
    yoke = P(
        "M36 60 V46 C36 39 40 36 47 35 C72 32 80 12 100 12 C120 12 128 32 153 35 C160 36 164 39 164 46 V60 Z"
    )
    body = P(
        "M100 66 L87 66 C76 66 71 72 70 82 C68 106 63 130 41 151 C35 157 37 168 47 168 L153 168 "
        "C163 168 165 157 159 151 C137 130 132 106 130 82 C129 72 124 66 113 66 Z"
    )
    band_lo = stroke(P("M20 143 Q100 157 180 143"), G, "butt")
    band_hi = stroke(P("M50 88 Q100 95 150 88"), G - 1, "butt")
    crack = poly(
        [
            (99, 101),
            (108, 126),
            (101.5, 129),
            (109.5, 170),
            (96.5, 170),
            (93, 131),
            (100, 127.5),
        ]
    )
    body = diff(body, band_lo, band_hi, crack)
    clap = circle(100, 182, 8)
    # yoke straps: two slim slots so the beam reads as built, not a blob
    yoke = diff(yoke, rect(78, 8, G - 1, 56), rect(122 - (G - 1), 8, G - 1, 56))
    arcs = []
    for r, half, w in ((76, 25, 9), (93, 19, 8)):
        arcs.append(lens_arc(100, 114, r, 180 - half, 180 + half, w))
        arcs.append(lens_arc(100, 114, r, -half, half, w))
    return [("a", yoke), ("k", union(body, clap)), ("a", union(*arcs))]


# ---------------------------------------------------------------- 2 kite and key
def kite():
    w, top, bot = 48, 46, 80
    T, R, B, L, O = (0, -top), (w, 0), (0, bot), (-w, 0), (0, 0)
    spars = union(
        line(0, -top - 4, 0, bot + 4, G, "butt"), line(-w - 4, 0, w + 4, 0, G, "butt")
    )
    f_tr = diff(poly([T, R, O]), spars)
    f_rest = diff(union(poly([T, O, L]), poly([L, O, B]), poly([O, R, B])), spars)
    ang, cx, cy = 24, 124, 60

    def place(p):
        return move(rot(p, ang), cx, cy)

    f_tr, f_rest = place(f_tr), place(f_rest)
    t = math.radians(ang)
    tip = (cx - bot * math.sin(t), cy + bot * math.cos(t))
    kx, ky = 46, 142
    c1 = (tip[0] - 30 * math.sin(t), tip[1] + 30 * math.cos(t))
    string = stroke(
        P(f"M{tip[0]} {tip[1]} C{c1[0]} {c1[1]} {kx + 6} {ky - 52} {kx} {ky - 12}"),
        5,
        "round",
    )
    # two bows on the line
    bows = []
    for tt in (0.30, 0.62):
        ctrl = [tip, c1, (kx + 6, ky - 52), (kx, ky - 12)]
        x, y = bez(*ctrl, tt)
        xa, ya = bez(*ctrl, tt - 0.01)
        xb, yb = bez(*ctrl, tt + 0.01)
        a = math.degrees(math.atan2(yb - ya, xb - xa))
        bow = union(
            poly([(0, 0), (-11, -7), (-11, 7)]), poly([(0, 0), (11, -7), (11, 7)])
        )
        bows.append(move(rot(bow, a + 90), x, y))
    # key, hanging
    bowr = diff(circle(0, 0, 14), circle(0, 0, 6.5))
    shaft = rect(-3.5, 12, 7, 46)
    collar = rect(-7, 17, 14, 5, 1.5)
    bit = diff(rect(3, 41, 13, 17), rect(9.5, 47.5, 8, 4.5))
    key = union(bowr, shaft, collar, bit)
    key = move(rot(key, 6), kx, ky)
    string = diff(string, move(rot(circle(0, 0, 6.5), 6), kx, ky))
    return [("k", union(f_rest, string, *bows)), ("a", union(f_tr, key))]


# ---------------------------------------------------------------- 3 firefly
def firefly():
    ant = union(
        stroke(P("M93 34 C90 20 82 12 70 10"), 5),
        stroke(P("M107 34 C110 20 118 12 130 10"), 5),
    )
    head = P("M70 64 C70 42 83 30 100 30 C117 30 130 42 130 64 Z")
    el = P(
        "M97 70 L97 148 C97 156 90 158 83 152 C66 138 58 104 64 84 C67 74 75 70 84 70 Z"
    )
    el_l = rot(el, 9, 97, 70)
    el_r = mirror_x(el_l)
    lamp = ellipse(100, 152, 25, 30)
    wings = union(el_l, el_r)
    lamp = diff(lamp, stroke(wings, 2 * G, "round"), wings)
    lamp = diff(lamp, stroke(P("M60 160 Q100 168 140 160"), G - 1, "butt"))
    rays = [ray(100, 152, 42, 60, 90 + d, 7, 2) for d in (-56, -28, 0, 28, 56)]
    # wing vein slits
    slit_l = taper([(84, 86), (80, 104), (80, 120), (86, 138)], [0, 5, 0])
    slit_l = rot(slit_l, 9, 97, 70)
    wings = diff(wings, slit_l, mirror_x(slit_l))
    return [("k", union(ant, head, wings)), ("a", union(lamp, *rays))]


# ---------------------------------------------------------------- 4 swan weathervane
def swan_body():
    body = P(
        "M60 118 C56 136 76 146 104 146 C130 146 148 134 160 104 C150 114 141 114 132 106 "
        "C120 95 104 93 90 100 C80 105 70 110 60 118 Z"
    )
    neck = taper([(76, 116), (52, 96), (98, 72), (80, 44)], [26, 17, 14], n=18)
    head = union(
        circle(76, 40, 10.5),
        taper([(80, 46), (79, 38), (72, 32), (64, 36)], [14, 16], n=8),
    )
    slits = [
        taper([(98, 112), (112, 108), (128, 112), (144, 122)], [0, 5, 0]),
        taper([(92, 124), (108, 120), (122, 124), (134, 134)], [0, 5, 0]),
    ]
    swan = diff(union(body, neck, head), *slits)
    beak = taper([(68, 36), (60, 38), (52, 44), (44, 54)], [11, 0], n=8)
    swan = diff(swan, stroke(beak, 3, "round"))
    return swan, beak


def swan_vane():
    swan, beak = swan_body()
    y = 158
    shaft = rect(26, y - 3.5, 150, 7)
    headp = poly([(6, y), (34, y - 14), (34, y + 14)])
    fl = union(
        *[
            poly(
                [
                    (170 + i * 9, y - 3),
                    (180 + i * 9, y - 16),
                    (187 + i * 9, y - 16),
                    (177 + i * 9, y - 3),
                ]
            )
            for i in range(2)
        ],
        *[
            poly(
                [
                    (170 + i * 9, y + 3),
                    (180 + i * 9, y + 16),
                    (187 + i * 9, y + 16),
                    (177 + i * 9, y + 3),
                ]
            )
            for i in range(2)
        ],
    )
    arrow = union(shaft, headp, fl)
    post = union(rect(96.5, y + 3.5 + G, 7, 36), circle(100, y + 22, 8))
    feet = union(
        rect(88, 146, 6, y - 3.5 - 146 - 0), rect(112, 146, 6, y - 3.5 - 146 - 0)
    )
    return [("k", union(swan, post)), ("a", union(arrow, beak))]


# ---------------------------------------------------------------- 5 heraldic swan with ray wings
def swan_rays():
    body = P(
        "M100 118 C124 118 138 138 138 158 C138 180 122 192 100 192 C78 192 62 180 62 158 C62 138 76 118 100 118 Z"
    )
    neck = taper([(100, 132), (98, 100), (126, 92), (116, 62)], [30, 17, 15], n=18)
    neck2 = taper([(116, 62), (111, 44), (92, 40), (84, 54)], [15, 17, 17], n=12)
    headc = circle(86, 52, 9.5)
    beak = taper([(82, 56), (78, 62), (74, 68), (68, 78)], [11, 0], n=8)
    swan = union(body, neck, neck2, headc)
    swan = diff(swan, stroke(beak, 3, "round"))
    feathers = []
    spec = [(-62, 96), (-40, 100), (-18, 96), (4, 84), (26, 66)]
    for deg, ln in spec:
        px, py = 124, 150
        a = pol(px, py, 26, deg)
        b = pol(px, py, ln, deg - 6)
        m1 = pol(px, py, 26 + (ln - 26) * 0.35, deg + 3)
        m2 = pol(px, py, 26 + (ln - 26) * 0.7, deg - 1)
        feathers.append(taper([a, m1, m2, b], [9, 19, 15, 0], n=16))
    wing_r = union(*feathers)
    wing_l = mirror_x(wing_r)
    wings = diff(union(wing_r, wing_l), stroke(swan, 2 * G, "round"), swan)
    return [("a", union(wings, beak)), ("k", swan)]


# ---------------------------------------------------------------- 6 keystone arch
def arch():
    cx, cy, ro, ri = 100, 104, 92, 54
    n = 7
    full = diff(circle(cx, cy, ro), circle(cx, cy, ri))
    full = inter(full, rect(0, 0, 200, cy))
    cuts = []
    for i in range(1, n):
        a = 180 + 180 * i / n
        cuts.append(line(*pol(cx, cy, ri - 8, a), *pol(cx, cy, ro + 20, a), G, "butt"))
    # keystone: taller wedge, flared top
    h = 180 / n / 2
    a0, a1 = 270 - h, 270 + h
    kpts = [
        pol(cx, cy, ri - 9, a0),
        pol(cx, cy, ro + 6, a0),
        pol(cx, cy, ro + 6, a0 - 3.2),
        pol(cx, cy, ro + 17, a0 - 3.2),
        pol(cx, cy, ro + 17, a1 + 3.2),
        pol(cx, cy, ro + 6, a1 + 3.2),
        pol(cx, cy, ro + 6, a1),
        pol(cx, cy, ri - 9, a1),
    ]
    keyst = poly(kpts)
    keyzone = stroke(keyst, 2 * G, "butt", "miter")
    stones = diff(full, *cuts, keyzone, keyst)
    keyst = drop_small(diff(keyst, cuts[n // 2 - 1], cuts[n // 2]), 40)
    # trim keystone sides to the radial cut edges already handled by cuts; piers
    pw = ro - ri
    imp_l = rect(cx - ro - 4, cy + G, pw + 8, 12)
    pier_l = rect(cx - ro, cy + G + 12 + G - 2, pw, 54)
    base_l = rect(cx - ro - 6, cy + G + 12 + G - 2 + 54 + G - 2, pw + 12, 14)
    left = union(imp_l, pier_l, base_l)
    return [("k", union(stones, left, mirror_x(left))), ("a", keyst)]


# ---------------------------------------------------------------- 7 Penn's plan
def plan():
    x0, y0, w, h = 38, 40, 124, 120
    block = rect(x0, y0, w, h, 8)
    cuts = []
    cols, rows = 8, 8
    for i in range(1, cols):
        x = x0 + w * i / cols
        cuts.append(
            rect(
                x - (G / 2 if i == cols // 2 else 1.5),
                y0 - 2,
                G if i == cols // 2 else 3,
                h + 4,
            )
        )
    for j in range(1, rows):
        y = y0 + h * j / rows
        cuts.append(
            rect(
                x0 - 2,
                y - (G / 2 if j == rows // 2 else 1.5),
                w + 4,
                G if j == rows // 2 else 3,
            )
        )
    cxm, cym = x0 + w / 2, y0 + h / 2
    sq = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            sq.append(rect(cxm + sx * w / 4 - 11, cym + sy * h / 4 - 11, 22, 22))
    centre_hole = rect(cxm - 17, cym - 17, 34, 34)
    block = diff(block, *cuts, *sq, centre_hole)
    centre = rect(cxm - 12, cym - 12, 24, 24, 3)
    quad = union(
        *[
            rect(cxm + sx * w / 4 - 6, cym + sy * h / 4 - 6, 12, 12, 2)
            for sx in (-1, 1)
            for sy in (-1, 1)
        ]
    )
    riv_l = stroke(P("M20 34 C8 58 30 78 18 100 C6 122 30 142 18 166"), 9, "round")
    riv_r = stroke(
        P("M182 34 C194 58 170 78 182 100 C194 122 170 142 182 166"), 9, "round"
    )
    return [("k", block), ("a", union(centre, riv_l, riv_r))]


# ---------------------------------------------------------------- 8 lantern
def lantern():
    ringh = diff(circle(100, 14, 10), circle(100, 14, 5))
    roof = P(
        "M100 26 C108 34 126 44 146 52 L146 60 L54 60 L54 52 C74 44 92 34 100 26 Z"
    )
    outer = poly([(60, 66), (140, 66), (126, 152), (74, 152)])
    inner = poly([(71, 75), (129, 75), (118, 143), (82, 143)])
    frame = diff(outer, inner)
    base = union(
        rect(68, 158, 64, 9, 2), rect(93, 167 + G - 2, 14, 26), rect(84, 190, 32, 8, 2)
    )
    flame = P(
        "M100 84 C104 96 116 106 116 120 C116 131 109 138 100 138 C91 138 84 131 84 120 C84 112 89 108 93 102 C96 97 99 92 100 84 Z"
    )
    core = P(
        "M100 112 C103 118 107 121 107 126 C107 131 104 134 100 134 C96 134 93 131 93 126 C93 121 97 118 100 112 Z"
    )
    flame = diff(flame, core)
    rays = []
    for d in (-30, 0, 30):
        rays.append(ray(100, 110, 58, 84, d, 8, 2))
        rays.append(ray(100, 110, 58, 84, 180 + d, 8, 2))
    return [("k", union(ringh, roof, frame, base)), ("a", union(flame, *rays))]


# ---------------------------------------------------------------- 9 hex star
def star():
    cx = cy = 100
    ringp = diff(circle(cx, cy, 96), circle(cx, cy, 88))
    ro, ri = 76, 31
    ka, aa = [], []
    for i in range(8):
        t = -90 + i * 45
        T = pol(cx, cy, ro, t)
        V1 = pol(cx, cy, ri, t + 22.5)
        V0 = pol(cx, cy, ri, t - 22.5)
        aa.append(poly([(cx, cy), T, V1]))
        ka.append(poly([(cx, cy), V0, T]))
    dots = [circle(*pol(cx, cy, 70, -90 + 22.5 + i * 45), 5) for i in range(8)]
    hub = circle(cx, cy, 7)
    k = diff(union(*ka), hub)
    a = diff(union(*aa), hub)
    return [("k", union(ringp, k)), ("a", union(a, *dots))]


# ---------------------------------------------------------------- 10 rowhouses
def rowhouses():
    base = 190
    k = []
    lit = None
    houses = [(8, 66, 74, "flat"), (72, 128, 44, "gable"), (134, 192, 62, "flat")]
    for x0, x1, top, kind in houses:
        w = x1 - x0
        if kind == "flat":
            cornice = rect(x0, top, w, 8)
            body = rect(x0 + 3, top + 8 + 4, w - 6, base - top - 12)
        else:
            cornice = poly([(x0, top + 26), (x0 + w / 2, top), (x1, top + 26)])
            body = rect(x0 + 3, top + 26 + 4, w - 6, base - top - 30)
        holes = []
        wy = top + (44 if kind == "gable" else 24)
        rowsn = 0
        while wy + 24 < base - 44:
            for wx in (x0 + 12, x1 - 12 - 13):
                holes.append(
                    P(
                        f"M{wx} {wy + 22} V{wy + 6.5} A6.5 6.5 0 0 1 {wx + 13} {wy + 6.5} V{wy + 22} Z"
                    )
                )
            wy += 34
            rowsn += 1
        # ground floor: door one side, window other
        dx = x0 + 12 if kind != "gable" else x1 - 12 - 15
        holes.append(
            P(
                f"M{dx} {base} V{base - 28} A7.5 7.5 0 0 1 {dx + 15} {base - 28} V{base} Z"
            )
        )
        gx = x1 - 12 - 13 if kind != "gable" else x0 + 12
        holes.append(
            P(
                f"M{gx} {base - 12} V{base - 28.5} A6.5 6.5 0 0 1 {gx + 13} {base - 28.5} V{base - 12} Z"
            )
        )
        if kind == "gable":
            lit = holes[1]
        k.append(diff(union(cornice, body), *holes))
    ground = rect(2, base + G - 2, 196, 6, 3)
    return [("k", union(*k, ground)), ("a", lit)]


# ---------------------------------------------------------------- 11 quill and spark
def quill():
    # feather outline, tip up-right, nib bottom-left
    feather = P(
        "M150 14 C176 50 164 104 118 140 C108 148 96 152 88 152 C84 134 86 112 96 92 C108 62 128 30 150 14 Z"
    )
    spine = taper([(148, 20), (128, 60), (104, 110), (56, 186)], [3, 7, 8, 5], n=20)
    barbs = [
        taper([(126, 74), (140, 70), (152, 62), (160, 50)], [0, 6, 5]),
        taper([(113, 100), (130, 98), (146, 90), (156, 76)], [0, 6, 5]),
        taper([(104, 122), (120, 124), (134, 118), (144, 106)], [0, 6, 5]),
        taper([(118, 62), (112, 52), (112, 44), (116, 34)], [0, 5, 4]),
        taper([(104, 88), (96, 80), (94, 70), (96, 60)], [0, 5, 4]),
    ]
    gap = taper([(148, 20), (128, 60), (104, 110), (86, 148)], [G, G, G, G], n=20)
    feather = diff(feather, *barbs)
    nib = poly([(60, 180), (52, 192), (64, 186)])
    spark = union(*[ray(40, 150, 6, 22, d, 6, 1) for d in (-90, -18, 54, 126, 198)])
    return [("k", union(feather, spine)), ("a", spark)]


# ---------------------------------------------------------------- 12 bell in an arch (tower)
def belfry():
    cx, cy, ro, ri = 100, 96, 90, 66
    archp = inter(diff(circle(cx, cy, ro), circle(cx, cy, ri)), rect(0, 0, 200, cy))
    legs = union(rect(cx - ro, cy, ro - ri, 96), rect(cx + ri, cy, ro - ri, 96))
    frame = union(archp, legs)
    body = P(
        "M100 66 L87 66 C76 66 71 72 70 82 C68 106 63 130 41 151 C35 157 37 168 47 168 L153 168 "
        "C163 168 165 157 159 151 C137 130 132 106 130 82 C129 72 124 66 113 66 Z"
    )
    crack = poly(
        [
            (99, 101),
            (108, 126),
            (101.5, 129),
            (109.5, 170),
            (96.5, 170),
            (93, 131),
            (100, 127.5),
        ]
    )
    band_lo = stroke(P("M20 143 Q100 157 180 143"), G, "butt")
    b = union(diff(body, crack, band_lo), circle(100, 182, 8), rect(96, 40, 8, 28))
    b = scale(b, 0.78, 0.78, 100, 40)
    b = move(b, 0, 2)
    return [("k", frame), ("a", b)]



FONT = "bric700.ttf"


def ensure_font():
    """Seal lettering is outlined from the site font (Bricolage Grotesque, OFL). Make a static
    700-weight instance next to this file the first time it is needed (not committed)."""
    import os
    if os.path.exists(FONT):
        return
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    f = TTFont(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../fonts/bricolage.woff2"))
    inst = instancer.instantiateVariableFont(f, {"wght": 700, "wdth": 100, "opsz": 14})
    inst.flavor = None
    inst.save(FONT)


# ================= refined set (v2) =================
def bell_body():
    body = P('M100 66 L87 66 C76 66 71 72 70 82 C68 106 63 130 41 151 C35 157 37 168 47 168 L153 168 '
             'C163 168 165 157 159 151 C137 130 132 106 130 82 C129 72 124 66 113 66 Z')
    band_lo = stroke(P('M20 143 Q100 157 180 143'), G, 'butt')
    band_hi = stroke(P('M50 87 Q100 94 150 87'), G - 1, 'butt')
    crack = poly([(99, 100), (108, 126), (101.5, 129), (109.5, 170), (96.5, 170), (93, 131), (100, 127.5)])
    return diff(body, band_lo, band_hi, crack)


def bell2():
    # yoke: one calm beam, high in the middle, with two bolt holes
    yoke = P('M34 60 V47 C34 40 38 37 45 36 C68 33 76 14 100 14 C124 14 132 33 155 36 C162 37 166 40 166 47 V60 Z')
    yoke = diff(yoke, circle(50, 48, 3.2), circle(150, 48, 3.2))
    body = bell_body()
    clap = circle(100, 182, 8)
    arcs = []
    for r, half, w in ((78, 30, 8.5), (95, 21, 7.5)):
        arcs.append(leaf_arc(100, 113, r, r, 180 - half, 180 + half, w))
        arcs.append(leaf_arc(100, 113, r, r, -half, half, w))
    return [('a', yoke), ('k', union(body, clap)), ('a', union(*arcs))]


def kite2():
    w, top, bot = 47, 45, 80
    T, R, B, L, O = (0, -top), (w, 0), (0, bot), (-w, 0), (0, 0)
    spars = union(line(0, -top - 4, 0, bot + 4, G, 'butt'), line(-w - 4, 0, w + 4, 0, G, 'butt'))
    f_tr = diff(poly([T, R, O]), spars)
    f_rest = diff(union(poly([T, O, L]), poly([L, O, B]), poly([O, R, B])), spars)
    ang, cx, cy = 28, 138, 52
    place = lambda p: move(rot(p, ang), cx, cy)
    f_tr, f_rest = place(f_tr), place(f_rest)
    t = math.radians(ang)
    tip = (cx - bot * math.sin(t), cy + bot * math.cos(t))
    kx, ky = 40, 142
    ka = 8
    # top of the key ring, where the line ties on
    tie = (kx + 14.5 * math.sin(math.radians(ka)) * 0 + 6, ky - 12)
    ctrl = [tip, (tip[0] - 34 * math.sin(t), tip[1] + 34 * math.cos(t)), (kx + 44, ky - 44), tie]
    string = stroke(P('M{} {} C{} {} {} {} {} {}'.format(*[c for p in ctrl for c in p])), 5, 'round')
    x, y = bez(*ctrl, 0.5)
    xa, ya = bez(*ctrl, 0.49); xb, yb = bez(*ctrl, 0.51)
    a = math.degrees(math.atan2(yb - ya, xb - xa))
    bow = union(poly([(0, 0), (-12, -6.5), (-12, 6.5)]), poly([(0, 0), (12, -6.5), (12, 6.5)]))
    bow = move(rot(bow, a + 90), x, y)
    bowr = diff(circle(0, 0, 14.5), circle(0, 0, 6.5))
    shaft = rect(-3.5, 12, 7, 47)
    collar = rect(-7.5, 18, 15, 5.5, 1.5)
    bit = diff(rect(3, 41, 14, 18), rect(10, 48, 8, 4.5))
    key = move(rot(union(bowr, shaft, collar, bit), ka), kx, ky)
    string = diff(string, stroke(key, 2 * (G - 2), 'round'), key)
    return [('k', union(f_rest, string, bow)), ('a', union(f_tr, key))]


def firefly2():
    ant = union(stroke(P('M93 32 C91 20 84 11 72 8'), 5), stroke(P('M107 32 C109 20 116 11 128 8'), 5))
    head = P('M71 62 C71 41 84 28 100 28 C116 28 129 41 129 62 Z')
    el = P('M97 68 L97 158 C97 166 90 168 83 162 C66 147 57 106 63 84 C66 73 74 68 84 68 Z')
    el_l = rot(el, 8, 97, 68)
    el_r = mirror_x(el_l)
    wings = union(el_l, el_r)
    lamp = P('M100 120 C118 120 128 140 128 160 C128 180 116 192 100 192 C84 192 72 180 72 160 C72 140 82 120 100 120 Z')
    lamp = diff(lamp, stroke(wings, 2 * G, 'round'), wings)
    lamp = diff(lamp, stroke(P('M60 172 Q100 180 140 172'), G - 1, 'butt'))
    rays = [ray(100, 164, 40, 58, 90 + d, 7.5, 3) for d in (-58, -29, 0, 29, 58)]
    slit = rot(lens([(83, 86), (77, 108), (77, 128), (85, 150)], 5.5), 8, 97, 68)
    wings = diff(wings, slit, mirror_x(slit))
    return [('k', union(ant, head, wings)), ('a', union(lamp, *rays))]


def swan2():
    body = P('M62 122 C56 138 76 148 104 148 C130 148 150 136 164 100 C152 113 142 114 132 106 '
             'C120 96 104 94 90 101 C80 106 70 112 62 122 Z')
    neck = taper([(80, 124), (50, 100), (100, 74), (80, 46)], [32, 18, 14], n=20)
    head = rot(ellipse(74, 40, 12.5, 10), -22, 74, 40)
    slits = [taper([(98, 114), (112, 109), (128, 112), (146, 122)], [0, 5, 0]),
             taper([(90, 127), (106, 122), (122, 125), (136, 135)], [0, 5, 0])]
    beak = poly([(64.5, 34.5), (45, 47.5), (66, 45.5)])
    swan = diff(union(body, neck, head), *slits, stroke(beak, G - 1, 'round'), beak)
    beak = diff(beak, P('M0 0Z'))
    return swan, beak


def swan_vane2():
    swan, beak = swan2()
    y = 162
    shaft = rect(26, y - 3.5, 150, 7)
    headp = poly([(4, y), (34, y - 14), (34, y + 14)])
    fl = []
    for i in range(2):
        for sgn in (-1, 1):
            fl.append(poly([(168 + i * 10, y + sgn * 3), (179 + i * 10, y + sgn * 17), (187 + i * 10, y + sgn * 17), (176 + i * 10, y + sgn * 3)]))
    arrow = union(shaft, headp, *fl)
    post = union(circle(100, y + 3.5 + G + 8, 8), rect(96.5, y + 3.5 + G + 8, 7, 30))
    return [('k', union(swan, post)), ('a', union(arrow, beak))]


def lantern2():
    ringh = diff(circle(100, 13, 10.5), circle(100, 13, 5))
    roof = P('M100 25 C108 34 127 44 148 52 L148 60 L52 60 L52 52 C73 44 92 34 100 25 Z')
    outer = poly([(59, 66), (141, 66), (126, 154), (74, 154)])
    inner = poly([(70.5, 75.5), (129.5, 75.5), (117.5, 144.5), (82.5, 144.5)])
    frame = diff(outer, inner)
    base = union(rect(66, 160, 68, 9, 2), rect(93, 169 + G - 2, 14, 16), rect(82, 189, 36, 9, 2))
    flame = P('M101 82 C104 96 118 106 118 121 C118 132 110 140 100 140 C90 140 82 132 82 121 C82 113 87 108 91 102 C95 96 100 91 101 82 Z')
    core = P('M100 113 C103 119 107 122 107 127 C107 132 104 135 100 135 C96 135 93 132 93 127 C93 122 97 119 100 113 Z')
    flame = diff(flame, core)
    rays = []
    for d in (-30, 0, 30):
        rays.append(ray(100, 110, 58, 86, d, 8.5, 3))
        rays.append(ray(100, 110, 58, 86, 180 + d, 8.5, 3))
    return [('k', union(ringh, roof, frame, base)), ('a', union(flame, *rays))]


def star2():
    cx = cy = 100
    ringp = diff(circle(cx, cy, 97), circle(cx, cy, 89))
    ro, ri = 74, 30
    ka, aa = [], []
    for i in range(8):
        t = -90 + i * 45
        T = pol(cx, cy, ro, t); V1 = pol(cx, cy, ri, t + 22.5); V0 = pol(cx, cy, ri, t - 22.5)
        aa.append(poly([(cx, cy), T, V1]))
        ka.append(poly([(cx, cy), V0, T]))
    drops = []
    for i in range(8):
        d = P('M0 -12 C5 -4 8 1 8 6 C8 11 4.5 14 0 14 C-4.5 14 -8 11 -8 6 C-8 1 -5 -4 0 -12 Z')
        ang = -90 + 22.5 + i * 45
        drops.append(move(rot(d, ang - 90, 0, 0), *pol(cx, cy, 66, ang)))
    hub = circle(cx, cy, 7)
    k = diff(union(*ka), hub)
    a = diff(union(*aa), hub)
    return [('k', union(ringp, k)), ('a', union(a, *drops))]


def belfry2():
    cx, cy, ro, ri = 100, 100, 94, 66
    n = 9
    archp = inter(diff(circle(cx, cy, ro), circle(cx, cy, ri)), rect(0, 0, 200, cy))
    cuts = []
    for i in range(1, n):
        a = 180 + 180 * i / n
        cuts.append(line(*pol(cx, cy, ri - 12, a), *pol(cx, cy, ro + 24, a), G - 1, 'butt'))
    h = 180 / n / 2
    wedge = poly([(cx, cy), pol(cx, cy, 140, 270 - h), pol(cx, cy, 140, 270 + h)])
    keyst = inter(wedge, diff(circle(cx, cy, ro + 9), circle(cx, cy, ri - 7)))
    keyst = diff(keyst, cuts[n // 2 - 1], cuts[n // 2])
    stones = diff(archp, *cuts, wedge)
    pw = ro - ri
    imp = rect(cx - ro - 3, cy + G - 1, pw + 6, 11)
    pier = rect(cx - ro, cy + G - 1 + 11 + G - 1, pw, 56)
    foot = rect(cx - ro - 5, cy + G - 1 + 11 + G - 1 + 56 + G - 1, pw + 10, 13)
    left = union(imp, pier, foot)
    b = union(bell_body(), circle(100, 182, 8))
    b = scale(b, 0.72, 0.72, 100, 66)
    b = move(b, 0, 6)
    hang = rect(96.5, cy - ri + 7 + G - 1, 7, 72 - (cy - ri + 7 + G - 1))
    return [('k', union(stones, left, mirror_x(left))), ('a', union(keyst, b, hang))]


def seal():
    ensure_font()
    cx = cy = 100
    outer = diff(circle(cx, cy, 98), circle(cx, cy, 93.5))
    inner = diff(circle(cx, cy, 69), circle(cx, cy, 65))
    size, cap = 13.5, 13.5 * 0.66
    r0 = 76.8
    top = text_circle(FONT, 'MADE IN PHILADELPHIA', cx, cy, r0, size, -90, track=1.3)
    bot = text_circle(FONT, 'WEB · SOCIAL · PROMOTION', cx, cy, r0 + cap, size, 90, track=1.3, bottom=True)
    stars = []
    for a in (180, 0):
        px, py = pol(cx, cy, r0 + cap / 2, a)
        stars.append(poly([pol(px, py, (6 if i % 2 == 0 else 2.6), -90 + i * 45) for i in range(8)]))
    disc = circle(cx, cy, 61)
    base = 128
    houses = []
    holes = []
    lit = None
    specs = [(56, 84, 96, 'flat'), (87, 113, 78, 'gable'), (116, 144, 102, 'flat')]
    for x0, x1, top_y, kind in specs:
        w = x1 - x0
        if kind == 'flat':
            houses.append(union(rect(x0 - 1.5, top_y, w + 3, 5), rect(x0, top_y + 5, w, base - top_y)))
            wy0 = top_y + 11
        else:
            houses.append(union(poly([(x0 - 1.5, top_y + 13), (x0 + w / 2, top_y), (x1 + 1.5, top_y + 13)]), rect(x0, top_y + 13, w, base - top_y)))
            wy0 = top_y + 19
        wy = wy0
        while wy + 9 < base - 2:
            for wx in (x0 + 5, x1 - 5 - 6.5):
                holes.append(rect(wx, wy, 6.5, 9, 1))
            wy += 14.5
        if kind == 'gable':
            lit = rect(x0 + 5, wy0, 6.5, 9, 1)
    town = union(*houses)
    ground = inter(disc, rect(0, base + G - 2, 200, 100))
    town_k = diff(town, *holes)
    sunc = (100, base)
    rays = []
    nr = 11
    for i in range(nr):
        a = 180 + 180 * (i + 0.5) / nr
        hw = 180 / nr * 0.27
        rays.append(poly([pol(*sunc, 30, a - hw * 0.5), pol(*sunc, 120, a - hw), pol(*sunc, 120, a + hw), pol(*sunc, 30, a + hw * 0.5)]))
    rays = inter(union(*rays), inter(disc, rect(0, 0, 200, base)))
    rays = drop_small(diff(rays, stroke(town, 2 * (G - 2), 'butt', 'miter'), town), 40)
    return [('k', union(outer, inner, top, bot, *stars, town_k, ground)), ('a', union(rays, lit))]



def kite3():
    w, top, bot = 46, 44, 78
    T, R, B, L, O = (0, -top), (w, 0), (0, bot), (-w, 0), (0, 0)
    spars = union(line(0, -top - 4, 0, bot + 4, G, 'butt'), line(-w - 4, 0, w + 4, 0, G, 'butt'))
    f_tr = diff(poly([T, R, O]), spars)
    f_rest = diff(union(poly([T, O, L]), poly([L, O, B]), poly([O, R, B])), spars)
    ang, cx, cy = 30, 142, 48
    place = lambda p: move(rot(p, ang), cx, cy)
    f_tr, f_rest = place(f_tr), place(f_rest)
    t = math.radians(ang)
    tip = (cx - bot * math.sin(t), cy + bot * math.cos(t))
    kx, ky, ka, ks = 36, 148, 7, 1.0
    tie = (kx + 2, ky - 12 * ks)
    ctrl = [tip, (tip[0] - 46 * math.sin(t), tip[1] + 46 * math.cos(t)), (kx + 10, ky - 62), tie]
    string = stroke(P('M{} {} C{} {} {} {} {} {}'.format(*[c for p in ctrl for c in p])), 6.5, 'round')
    bowr = diff(circle(0, 0, 14.5), circle(0, 0, 6.5))
    shaft = rect(-3.5, 12, 7, 47)
    collar = rect(-7.5, 18, 15, 5.5, 1.5)
    bit = diff(rect(3, 41, 14, 18), rect(10, 48, 8, 4.5))
    key = move(rot(scale(union(bowr, shaft, collar, bit), ks), ka), kx, ky)
    string = diff(string, stroke(key, 2 * (G - 2), 'round'), key)
    string = drop_small(string, 30)
    return [('k', union(f_rest, string)), ('a', union(f_tr, key))]


def swan3():
    body = P('M62 122 C55 139 76 149 104 149 C131 149 153 138 167 103 C157 111 150 105 142 96 '
             'C130 84 108 85 95 96 C85 104 72 112 62 122 Z')
    neck = taper([(86, 124), (44, 102), (104, 80), (80, 44)], [32, 18, 13.5, 13.5], n=24)
    head = rot(ellipse(76, 41.5, 12.8, 10.6), -30, 76, 41.5)
    slits = [lens([(99, 113), (114, 103), (134, 103), (152, 116)], 5.5),
             lens([(92, 128), (108, 119), (126, 121), (140, 133)], 5.5)]
    beak = poly([(67, 34.5), (50.5, 47.2), (52.2, 50.2), (69.5, 44.5)])
    swan = diff(union(body, neck, head), *slits, stroke(beak, G - 1.5, 'round'), beak)
    return swan, beak


def swan_vane3():
    swan, beak = swan3()
    y = 163
    shaft = rect(26, y - 3.5, 150, 7)
    headp = poly([(4, y), (34, y - 14), (34, y + 14)])
    fl = []
    for i in range(2):
        for sgn in (-1, 1):
            fl.append(poly([(168 + i * 10, y + sgn * 3), (179 + i * 10, y + sgn * 17), (187 + i * 10, y + sgn * 17), (176 + i * 10, y + sgn * 3)]))
    arrow = union(shaft, headp, *fl)
    post = union(circle(104, y + 3.5 + G + 8, 8), rect(100.5, y + 3.5 + G + 8, 7, 30))
    return [('k', union(swan, post)), ('a', union(arrow, beak))]


def swan_waves():
    swan, beak = swan3()
    cx, cy = 108, 140
    rip = []
    for rx, ry, w, a0, a1 in ((66, 23, 7, 16, 164), (90, 35, 7.5, 16, 164), (114, 47, 8, 17, 163)):
        rip.append(leaf_arc(cx, cy, rx, ry, a0, a1, w, power=0.55, n=40))
    rip = diff(union(*rip), stroke(swan, 2 * G, 'round'), swan)
    return [('k', swan), ('a', union(drop_small(rip, 20), beak))]


def kite4():
    w, top, bot = 46, 44, 78
    T, R, B, L, O = (0, -top), (w, 0), (0, bot), (-w, 0), (0, 0)
    spars = union(line(0, -top - 4, 0, bot + 4, G, 'butt'), line(-w - 4, 0, w + 4, 0, G, 'butt'))
    f_tr = diff(poly([T, R, O]), spars)
    f_rest = diff(union(poly([T, O, L]), poly([L, O, B]), poly([O, R, B])), spars)
    ang, cx, cy = 30, 134, 48
    place = lambda p: move(rot(p, ang), cx, cy)
    f_tr, f_rest = place(f_tr), place(f_rest)
    t = math.radians(ang)
    tip = (cx - bot * math.sin(t), cy + bot * math.cos(t))
    kx, ky, ka, ks = 44, 146, 9, 1.0
    tie = (kx + 2, ky - 13 * ks)
    ctrl = [tip, (tip[0] - 40 * math.sin(t), tip[1] + 40 * math.cos(t)), (kx + 12, ky - 58), tie]
    string = stroke(P('M{} {} C{} {} {} {} {} {}'.format(*[c for p in ctrl for c in p])), 5.5, 'round')
    bows = []
    for tt in (0.2, 0.52):
        x, y = bez(*ctrl, tt)
        xa, ya = bez(*ctrl, tt - 0.01); xb, yb = bez(*ctrl, tt + 0.01)
        a = math.degrees(math.atan2(yb - ya, xb - xa))
        bow = union(poly([(0, 0), (-5, -11), (5, -11)]), poly([(0, 0), (-5, 11), (5, 11)]))
        bows.append(move(rot(bow, a), x, y))
    bowr = diff(circle(0, 0, 14.5), circle(0, 0, 6.5))
    shaft = rect(-3.5, 12, 7, 47)
    collar = rect(-7.5, 18, 15, 5.5, 1.5)
    bit = diff(rect(3, 41, 14, 18), rect(10, 48, 8, 4.5))
    key = move(rot(scale(union(bowr, shaft, collar, bit), ks), ka), kx, ky)
    string = diff(union(string, *bows), stroke(key, 2 * (G - 2), 'round'), key)
    string = drop_small(string, 30)
    # a small bolt, top left, the reason for the key
    bolt = poly([(52, 8), (30, 50), (46, 50), (36, 84), (70, 36), (52, 36), (64, 8)])
    return [('k', union(f_rest, string)), ('a', union(f_tr, key, bolt))]


def seal_icon():
    """The seal without its lettering, for browser-tab size: ring, houses, sunrise."""
    cx = cy = 100
    ringp = diff(circle(cx, cy, 98), circle(cx, cy, 88))
    disc = circle(cx, cy, 82)
    base = 138
    houses, holes = [], []
    lit = None
    specs = [(42, 82, 92, 'flat'), (86, 122, 66, 'gable'), (126, 164, 102, 'flat')]
    for x0, x1, top_y, kind in specs:
        w = x1 - x0
        if kind == 'flat':
            houses.append(union(rect(x0 - 2, top_y, w + 4, 7), rect(x0, top_y + 7, w, base - top_y)))
            wy0 = top_y + 15
        else:
            houses.append(union(poly([(x0 - 2, top_y + 18), (x0 + w / 2, top_y), (x1 + 2, top_y + 18)]), rect(x0, top_y + 18, w, base - top_y)))
            wy0 = top_y + 26
        wy = wy0
        while wy + 13 < base - 4:
            for wx in (x0 + 7, x1 - 7 - 9):
                holes.append(rect(wx, wy, 9, 13, 1.5))
            wy += 21
        if kind == 'gable':
            lit = rect(x0 + 7, wy0, 9, 13, 1.5)
    town = inter(union(*houses), disc)
    ground = inter(disc, rect(0, base + G - 1, 200, 100))
    town_k = diff(town, *holes)
    sunc = (100, base)
    rays = []
    nr = 9
    for i in range(nr):
        a = 180 + 180 * (i + 0.5) / nr
        hw = 180 / nr * 0.27
        rays.append(poly([pol(*sunc, 30, a - hw * 0.5), pol(*sunc, 160, a - hw), pol(*sunc, 160, a + hw), pol(*sunc, 30, a + hw * 0.5)]))
    rays = inter(union(*rays), inter(disc, rect(0, 0, 200, base)))
    rays = drop_small(diff(rays, stroke(town, 2 * (G - 1), 'butt', 'miter'), town), 60)
    return [('k', union(ringp, town_k, ground)), ('a', union(rays, lit))]


def bell3():
    layers = bell2()
    yoke = P('M34 60 V43 Q34 36 41 36 H60 C73 36 73 15 87 15 H113 C127 15 127 36 140 36 H159 Q166 36 166 43 V60 Z')
    yoke = diff(yoke, circle(48, 48, 3.2), circle(152, 48, 3.2))
    return [('a', yoke)] + layers[1:]


MARKS = {
    "bell": bell,
    "kite": kite,
    "firefly": firefly,
    "swan_vane": swan_vane,
    "swan_rays": swan_rays,
    "arch": arch,
    "plan": plan,
    "lantern": lantern,
    "star": star,
    "rowhouses": rowhouses,
    "quill": quill,
    "belfry": belfry,
    "bell2": bell2, "kite2": kite2, "firefly2": firefly2, "swan_vane2": swan_vane2, "lantern2": lantern2, "star2": star2, "belfry2": belfry2, "seal": seal, "bell3": bell3, "seal_icon": seal_icon, "kite3": kite3, "kite4": kite4, "swan_vane3": swan_vane3, "swan_waves": swan_waves,
}


def fit(layers, H=200, maxw=230):
    layers = [(r, p) for r, p in layers if p is not None]
    x0, y0, x1, y1 = bounds(*[p for _, p in layers])
    s = min(H / (y1 - y0), maxw / (x1 - x0))
    w = (x1 - x0) * s
    h = (y1 - y0) * s
    out = []
    for r, p in layers:
        q = xf(p, s, 0, 0, s, -x0 * s, -y0 * s + (H - h) / 2)
        out.append((r, to_d(q)))
    return {"w": round(w, 2), "h": H, "layers": out}


if __name__ == "__main__":
    import traceback

    only = sys.argv[1:]
    try:
        res = json.load(open("marks.json"))
    except Exception:
        res = {}
    for name, fn in MARKS.items():
        if only and name not in only:
            continue
        try:
            res[name] = fit(fn())
        except Exception:
            print("FAIL", name)
            traceback.print_exc()
    json.dump(res, open("marks.json", "w"))
    print("built", [n for n in MARKS if not only or n in only])
