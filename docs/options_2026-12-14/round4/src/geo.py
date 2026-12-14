"""Tiny geometry kit over skia-pathops: build shapes, boolean them, emit SVG path data."""

import math, re
import pathops
from pathops import Path, PathOp, LineCap, LineJoin, ArcSize, Direction

CAP = {
    "butt": LineCap.BUTT_CAP,
    "round": LineCap.ROUND_CAP,
    "square": LineCap.SQUARE_CAP,
}
JOIN = {
    "miter": LineJoin.MITER_JOIN,
    "round": LineJoin.ROUND_JOIN,
    "bevel": LineJoin.BEVEL_JOIN,
}

_tok = re.compile(r"([MmLlHhVvCcSsQqTtAaZz])|(-?\d*\.?\d+(?:e-?\d+)?)")


def P(d):
    """Parse SVG path data (M L H V C S Q A Z, abs + rel) into a Path."""
    p = Path()
    toks = [(m.group(1), m.group(2)) for m in _tok.finditer(d)]
    i = 0
    cmd = None
    x = y = sx = sy = 0.0
    lcx = lcy = None

    def num():
        nonlocal i
        v = float(toks[i][1])
        i += 1
        return v

    while i < len(toks):
        if toks[i][0]:
            cmd = toks[i][0]
            i += 1
            if cmd in "Zz":
                p.close()
                x, y = sx, sy
                lcx = None
                continue
        rel = cmd.islower()
        c = cmd.upper()
        ox, oy = (x, y) if rel else (0, 0)
        if c == "M":
            x, y = num() + ox, num() + oy
            p.moveTo(x, y)
            sx, sy = x, y
            cmd = "l" if rel else "L"
            lcx = None
        elif c == "L":
            x, y = num() + ox, num() + oy
            p.lineTo(x, y)
            lcx = None
        elif c == "H":
            x = num() + ox
            p.lineTo(x, y)
            lcx = None
        elif c == "V":
            y = num() + oy
            p.lineTo(x, y)
            lcx = None
        elif c == "C":
            x1, y1, x2, y2 = num() + ox, num() + oy, num() + ox, num() + oy
            x, y = num() + ox, num() + oy
            p.cubicTo(x1, y1, x2, y2, x, y)
            lcx, lcy = x2, y2
        elif c == "S":
            x2, y2 = num() + ox, num() + oy
            x1, y1 = (2 * x - lcx, 2 * y - lcy) if lcx is not None else (x, y)
            x, y = num() + ox, num() + oy
            p.cubicTo(x1, y1, x2, y2, x, y)
            lcx, lcy = x2, y2
        elif c == "Q":
            x1, y1 = num() + ox, num() + oy
            nx, ny = num() + ox, num() + oy
            # raise to cubic
            p.cubicTo(
                x + 2 / 3 * (x1 - x),
                y + 2 / 3 * (y1 - y),
                nx + 2 / 3 * (x1 - nx),
                ny + 2 / 3 * (y1 - ny),
                nx,
                ny,
            )
            x, y = nx, ny
            lcx = None
        elif c == "A":
            rx, ry, rot, la, sw = num(), num(), num(), num(), num()
            x, y = num() + ox, num() + oy
            p.arcTo(
                rx,
                ry,
                rot,
                ArcSize.LARGE if la else ArcSize.SMALL,
                Direction.CW if sw else Direction.CCW,
                x,
                y,
            )
            lcx = None
        else:
            raise ValueError(cmd)
    p.convertConicsToQuads()
    return p


def poly(pts, close=True):
    p = Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    return p


def circle(cx, cy, r):
    return ellipse(cx, cy, r, r)


def ellipse(cx, cy, rx, ry):
    k = 0.5522847498
    p = Path()
    p.moveTo(cx + rx, cy)
    p.cubicTo(cx + rx, cy + k * ry, cx + k * rx, cy + ry, cx, cy + ry)
    p.cubicTo(cx - k * rx, cy + ry, cx - rx, cy + k * ry, cx - rx, cy)
    p.cubicTo(cx - rx, cy - k * ry, cx - k * rx, cy - ry, cx, cy - ry)
    p.cubicTo(cx + k * rx, cy - ry, cx + rx, cy - k * ry, cx + rx, cy)
    p.close()
    return p


def rect(x, y, w, h, r=0):
    if r <= 0:
        return poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
    r = min(r, w / 2, h / 2)
    return P(
        f"M{x + r} {y} H{x + w - r} A{r} {r} 0 0 1 {x + w} {y + r} V{y + h - r} A{r} {r} 0 0 1 {x + w - r} {y + h} "
        f"H{x + r} A{r} {r} 0 0 1 {x} {y + h - r} V{y + r} A{r} {r} 0 0 1 {x + r} {y} Z"
    )


def ring(cx, cy, r_out, r_in):
    return diff(circle(cx, cy, r_out), circle(cx, cy, r_in))


def arc_band(cx, cy, r, w, a0, a1, cap="round"):
    """Stroked circular arc from angle a0 to a1 (degrees, 0 = +x, clockwise on screen)."""
    n = max(2, int(abs(a1 - a0) / 6))
    pts = [
        (
            cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
            cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)),
        )
        for i in range(n + 1)
    ]
    la = 1 if abs(a1 - a0) > 180 else 0
    sw = 1 if a1 > a0 else 0
    d = f"M{pts[0][0]} {pts[0][1]} A{r} {r} 0 {la} {sw} {pts[-1][0]} {pts[-1][1]}"
    return stroke(P(d), w, cap)


def stroke(p, w, cap="round", join="round", miter=4):
    q = Path()
    q.addPath(p)
    q.stroke(w, CAP[cap], JOIN[join], miter)
    q.convertConicsToQuads()
    q.simplify(fix_winding=True)
    return q


def line(x1, y1, x2, y2, w, cap="round"):
    return stroke(P(f"M{x1} {y1} L{x2} {y2}"), w, cap)


def _norm(p):
    q = Path(); q.addPath(p)
    q.simplify(fix_winding=True)
    return q


def union(*ps):
    ps = [_norm(p) for p in ps if p is not None]
    out = Path()
    pathops.union(ps, out.getPen())
    return out


def diff(a, *bs):
    out = Path()
    pathops.difference([_norm(a)], [_norm(b) for b in bs], out.getPen())
    return out


def inter(a, b):
    out = Path()
    pathops.intersection([_norm(a)], [_norm(b)], out.getPen())
    return out


def drop_small(p, min_area):
    """Remove fragments (contours smaller than min_area) left over by cuts."""
    out = Path()
    for c in _norm(p).contours:
        if abs(c.area) >= min_area:
            out.addPath(c)
    return out


def xf(p, a=1, b=0, c=0, d=1, e=0, f=0):
    return p.transform(a, b, c, d, e, f)


def move(p, dx, dy):
    return xf(p, 1, 0, 0, 1, dx, dy)


def rot(p, deg, cx=0, cy=0):
    t = math.radians(deg)
    co, si = math.cos(t), math.sin(t)
    return xf(p, co, si, -si, co, cx - co * cx + si * cy, cy - si * cx - co * cy)


def scale(p, sx, sy=None, cx=0, cy=0):
    sy = sx if sy is None else sy
    return xf(p, sx, 0, 0, sy, cx - sx * cx, cy - sy * cy)


def mirror_x(p, cx=100):
    return xf(p, -1, 0, 0, 1, 2 * cx, 0)


def pol(cx, cy, r, deg):
    t = math.radians(deg)
    return (cx + r * math.cos(t), cy + r * math.sin(t))


def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return (
        u * u * u * p0[0]
        + 3 * u * u * t * p1[0]
        + 3 * u * t * t * p2[0]
        + t * t * t * p3[0],
        u * u * u * p0[1]
        + 3 * u * u * t * p1[1]
        + 3 * u * t * t * p2[1]
        + t * t * t * p3[1],
    )


def smooth(pts, close=True):
    """Catmull-Rom through points -> cubic path (for sampled outlines)."""
    n = len(pts)
    p = Path()
    p.moveTo(*pts[0])
    rng = range(n) if close else range(n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if (close or i > 0) else pts[i]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (close or i + 2 < n) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        p.cubicTo(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1])
    if close:
        p.close()
    return p


def taper(ctrl, widths, n=14):
    """Variable-width band along a cubic bezier. ctrl = 4 points; widths = list of widths
    interpolated evenly along t (e.g. [0, 8, 0] is a lens, [10, 0] a blade). Pointed ends
    where width is 0."""
    L, R = [], []
    for i in range(n + 1):
        t = i / n
        x, y = bez(*ctrl, t)
        e = 1e-3
        xa, ya = bez(*ctrl, max(0, t - e))
        xb, yb = bez(*ctrl, min(1, t + e))
        dx, dy = xb - xa, yb - ya
        m = math.hypot(dx, dy) or 1
        nx, ny = -dy / m, dx / m
        f = t * (len(widths) - 1)
        j = min(int(f), len(widths) - 2)
        u = f - j
        u = u * u * (3 - 2 * u)
        w = (widths[j] * (1 - u) + widths[j + 1] * u) / 2
        L.append((x + nx * w, y + ny * w))
        R.append((x - nx * w, y - ny * w))
    pts = L + R[::-1]
    # drop duplicate tips
    out = []
    for q in pts:
        if not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > 0.05:
            out.append(q)
    if math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < 0.05:
        out.pop()
    # sharp tips: build with smooth sides but corner at tips
    p = Path()
    sides = [L, R[::-1]]
    p.moveTo(*L[0])
    _cr(p, L)
    if math.hypot(L[-1][0] - R[-1][0], L[-1][1] - R[-1][1]) > 0.05:
        p.lineTo(*R[-1])
    _cr(p, R[::-1])
    p.close()
    q = Path()
    q.addPath(p)
    q.simplify(fix_winding=True)
    return q


def _cr(p, pts):
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[i + 2] if i + 2 < n else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        p.cubicTo(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1])


def _f(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def to_d(p):
    out = []
    for verb, pts in p.segments:
        if verb == "moveTo":
            out.append("M" + " ".join(_f(c) for pt in pts for c in pt))
        elif verb == "lineTo":
            out.append("L" + " ".join(_f(c) for pt in pts for c in pt))
        elif verb == "curveTo":
            out.append("C" + " ".join(_f(c) for pt in pts for c in pt))
        elif verb == "qCurveTo":
            # pathops may give multi-point quads; split into single quads
            if len(pts) == 2:
                out.append("Q" + " ".join(_f(c) for pt in pts for c in pt))
            else:
                offs = list(pts[:-1])
                end = pts[-1]
                for k in range(len(offs)):
                    c = offs[k]
                    e = (
                        end
                        if k == len(offs) - 1
                        else (
                            (offs[k][0] + offs[k + 1][0]) / 2,
                            (offs[k][1] + offs[k + 1][1]) / 2,
                        )
                    )
                    out.append("Q" + " ".join(_f(v) for v in (*c, *e)))
        elif verb in ("closePath",):
            out.append("Z")
        elif verb == "endPath":
            pass
    return "".join(out)


def bounds(*ps):
    bs = [p.bounds for p in ps]
    return (
        min(b[0] for b in bs),
        min(b[1] for b in bs),
        max(b[2] for b in bs),
        max(b[3] for b in bs),
    )


# ---- text outlines along a circle (fontTools) ----
_font_cache = {}


def _font(path):
    if path not in _font_cache:
        from fontTools.ttLib import TTFont
        f = TTFont(path)
        _font_cache[path] = (f, f.getGlyphSet(), f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm)
    return _font_cache[path]


def glyph_path(font_path, ch):
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    f, gs, cmap, hmtx, upm = _font(font_path)
    name = cmap[ord(ch)]
    pen = DecomposingRecordingPen(gs)
    gs[name].draw(pen)
    p = Path()
    for verb, pts in pen.value:
        if verb == "moveTo":
            p.moveTo(*pts[0])
        elif verb == "lineTo":
            p.lineTo(*pts[0])
        elif verb == "curveTo":
            p.cubicTo(*pts[0], *pts[1], *pts[2])
        elif verb == "qCurveTo":
            # TrueType implied on-curve points
            offs = list(pts[:-1]); end = pts[-1]
            for k in range(len(offs)):
                c = offs[k]
                e = end if k == len(offs) - 1 else ((offs[k][0] + offs[k + 1][0]) / 2, (offs[k][1] + offs[k + 1][1]) / 2)
                p.quadTo(c[0], c[1], e[0], e[1])
        elif verb == "closePath":
            p.close()
    return p, hmtx[name][0], upm


def text_circle(font_path, text, cx, cy, r, size, mid_deg, track=0.0, bottom=False):
    """Outlined text centred at angle mid_deg on a circle of radius r (baseline radius).
    bottom=False: letters stand outward (reads clockwise over the top).
    bottom=True: letters point inward (reads left-to-right along the bottom)."""
    glyphs = []
    total = 0
    for ch in text:
        if ch == " ":
            _, adv, upm = glyph_path(font_path, "n")
            glyphs.append((None, adv * size / upm * 0.6)); total += adv * size / upm * 0.6 + track
            continue
        g, adv, upm = glyph_path(font_path, ch)
        glyphs.append((g, adv * size / upm)); total += adv * size / upm + track
    total -= track
    out = []
    pos = -total / 2
    s = size / 1000
    for g, adv in glyphs:
        mid = pos + adv / 2
        if g is not None:
            if not bottom:
                ang = mid_deg + math.degrees(mid / r)
                # glyph: flip y, centre on its advance, sit on baseline at radius r pointing outward
                q = xf(g, s, 0, 0, -s, -adv / 2, 0)
                q = move(q, 0, -r)
                q = rot(q, ang + 90, 0, 0)
            else:
                ang = mid_deg - math.degrees(mid / r)
                q = xf(g, s, 0, 0, -s, -adv / 2, 0)
                q = move(q, 0, r)
                q = rot(q, ang - 90, 0, 0)
            out.append(move(q, cx, cy))
        pos += adv + track
    return union(*out)


def ribbon(fn, wfn, n=28):
    """Band along a parametric centreline fn(t) with width wfn(t); pointed where width is 0."""
    L, R = [], []
    for i in range(n + 1):
        t = i / n
        x, y = fn(t)
        e = 1e-3
        xa, ya = fn(max(0, t - e)); xb, yb = fn(min(1, t + e))
        dx, dy = xb - xa, yb - ya
        m = math.hypot(dx, dy) or 1
        nx, ny = -dy / m, dx / m
        w = wfn(t) / 2
        L.append((x + nx * w, y + ny * w)); R.append((x - nx * w, y - ny * w))
    p = Path()
    p.moveTo(*L[0])
    _cr(p, L)
    if math.hypot(L[-1][0] - R[-1][0], L[-1][1] - R[-1][1]) > 0.05:
        p.lineTo(*R[-1])
    _cr(p, R[::-1])
    p.close()
    return _norm(p)


def leaf_arc(cx, cy, rx, ry, a0, a1, w, power=0.7, n=28):
    """Arc of an ellipse drawn as a leaf: full width in the middle, pointed ends."""
    fn = lambda t: (cx + rx * math.cos(math.radians(a0 + (a1 - a0) * t)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * t)))
    wfn = lambda t: w * (math.sin(math.pi * t) ** power)
    return ribbon(fn, wfn, n)
