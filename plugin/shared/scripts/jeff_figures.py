#!/usr/bin/env python3
"""jeff_figures.py - Jeff Patton's house "pen style" for user types and profiles.

Shared infrastructure (stdlib only):
  * constants for the pen style (line weights, grey, jitter, proportions)
  * Pen: records every mark as a *part* (line / fill / knock); renders SVG
  * to_strokes(parts): converts parts to Claude Whiteboard pen strokes;
    solid fills become tight zig-zag scribbles like Jeff's own torsos
  * face template: geometry + body + hair + features, driven by a params dict
  * contact-sheet CLI (Playwright, optional)

Public API:
  profile_face(name, hair=, expression=, glasses=, facial_hair=, props=[], seed=, collar=, prop_tag=) -> svg
  likeness(features: dict, seed=, approach='auto'|'A'|'B') -> svg
  stick(name, pose=, props=[], seed=, context=None) -> svg
  *_pen variants return the Pen; to_strokes(pen) -> whiteboard pen strokes (fills -> zig-zag scribble)
  x2_face(...), x2_stick(...)  optional alternative style (mid-century flat)
CLI:  python jeff_figures.py --sheet out.png [--svgdir dir] [--strokes out.json]
"""
import math, random, zlib, json, os, sys, argparse, html

# ------------------------------------------------------------------ constants
INK = "#1a1a1a"
SHADE = "#cfcfcf"          # the one grey: loose scribble shading, never a fill
PAPER = "#ffffff"
FACE_VIEW = (120, 132)     # profile faces
STICK_H = 192              # stick figures
W_OUTLINE = 3.4            # head, hair silhouette, shoulders
W_FEATURE = 2.6            # brows, nose, mouth, ears
W_FINE = 2.2               # glasses, small marks
W_SHADE = 5.0              # grey scribble
W_LIMB = 4.0               # stick-figure limbs
WOB_OUTLINE = 0.55         # slow wobble amplitude (viewBox units)
WOB_FEATURE = 0.22
WOB_LIMB = 1.0
JITTER = 0.25              # fine hand tremor, as a fraction of wobble
STEP = 1.5                 # resample spacing
SHADE_GAP = 4.3            # spacing of grey scribble lines
SHADE_ANGLE = 58           # degrees, rising to the right
CX = 60


def seed_of(name, salt=0):
    return zlib.crc32(f"{name}:{salt}".encode()) & 0xFFFFFFFF


# ------------------------------------------------------------------ geometry
def catmull(ctrl, closed=False):
    P = [tuple(p) for p in ctrl]
    if len(P) < 3:
        return P + ([P[0]] if closed else [])
    P = ([P[-1]] + P + [P[0], P[1]]) if closed else ([P[0]] + P + [P[-1]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        n = max(2, int(math.dist(p1, p2)))
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            out.append(tuple(.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                   + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(P[-2])
    return out


def resample(pts, step=STEP):
    if len(pts) < 2:
        return list(pts)
    out = [pts[0]]; carry = 0.0
    for a, b in zip(pts, pts[1:]):
        d = math.dist(a, b)
        if d == 0:
            continue
        t = step - carry
        while t <= d:
            out.append((a[0] + (b[0] - a[0]) * t / d, a[1] + (b[1] - a[1]) * t / d)); t += step
        carry = d - (t - step)
    if math.dist(out[-1], pts[-1]) > .2:
        out.append(pts[-1])
    return out


def length(pts):
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def inside(p, poly):
    x, y = p; c = False; n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def ellipse(cx, cy, rx, ry, a0=0, a1=360, n=None):
    n = n or max(8, int(abs(a1 - a0) / 12))
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def mirror(pts, cx=CX):
    return [(2 * cx - x, y) for x, y in pts]


def runs(pts, keep):
    """Split a polyline into runs of points where keep(p) is true."""
    out, cur = [], []
    for p in pts:
        if keep(p):
            cur.append(p)
        else:
            if len(cur) > 1: out.append(cur)
            cur = []
    if len(cur) > 1: out.append(cur)
    return out


# ------------------------------------------------------------------ the pen
class Pen:
    """Collects parts. Every part is a dict:
       {'t':'line','pts':[...],'w':..,'c':..}  stroke
       {'t':'fill','pts':[...],'c':..}         solid area (ink)
       {'t':'knock','poly':[...]|None,'path':[...]|None,'r':..}
            occludes everything drawn before it (lines are clipped geometrically,
            so SVG and whiteboard strokes agree)."""

    def __init__(s, w, h, seed=0, wob=WOB_OUTLINE):
        s.w, s.h, s.wob = w, h, wob
        s.r = random.Random(seed); s.parts = []

    # -- wobble: slow sine noise along the length + a little tremor, tapered at the ends
    def _wobble(s, pts, amp):
        if amp <= 0 or len(pts) < 3:
            return pts
        ph = [s.r.uniform(0, 6.283) for _ in range(3)]; f = s.r.uniform(.8, 1.25)
        tot = length(pts); out = []; L = 0
        for i, p in enumerate(pts):
            if i: L += math.dist(pts[i - 1], p)
            a = pts[max(0, i - 1)]; b = pts[min(len(pts) - 1, i + 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1
            taper = min(1, L / 5, (tot - L) / 5 + .25)
            j = amp * taper * (.6 * math.sin(L * .085 * f + ph[0]) + .3 * math.sin(L * .21 * f + ph[1])
                               + .1 * math.sin(L * .6 + ph[2]) + s.r.uniform(-JITTER, JITTER))
            out.append((p[0] - dy / d * j, p[1] + dx / d * j))
        return out

    def line(s, ctrl, w=W_OUTLINE, wob=None, closed=False, smooth=True, color=INK, overlap=.06):
        pts = catmull(ctrl, closed) if smooth else list(ctrl) + ([ctrl[0]] if closed else [])
        if closed and overlap:   # Jeff's loops overshoot their start a little
            extra = resample(pts, 1.0); k = max(2, int(len(extra) * overlap))
            pts = pts + extra[1:k]
        pts = s._wobble(resample(pts), s.wob if wob is None else wob)
        s.parts.append({'t': 'line', 'pts': pts, 'w': w, 'c': color})
        return pts

    def fill(s, ctrl, smooth=True, color=INK, wob=None, outline=0):
        pts = catmull(ctrl, True) if smooth else list(ctrl) + [ctrl[0]]
        pts = s._wobble(resample(pts, 1.0), (s.wob if wob is None else wob) * .5)
        s.parts.append({'t': 'fill', 'pts': pts, 'c': color})
        if outline:
            s.parts.append({'t': 'line', 'pts': pts + pts[:3], 'w': outline, 'c': color})
        return pts

    def dot(s, cx, cy, rx, ry, rot=0):
        c, si = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        pts = [(cx + x * c - y * si, cy + x * si + y * c) for x, y in
               [(rx * math.cos(a / 8 * math.pi), ry * math.sin(a / 8 * math.pi)) for a in range(16)]]
        s.parts.append({'t': 'fill', 'pts': pts + [pts[0]], 'c': INK})

    def knock(s, poly=None, path=None, r=0):
        if poly is None and path is None:
            return
        def hidden(p):
            if poly is not None and inside(p, poly): return True
            if path is not None and any(seg_dist(p, a, b) < r for a, b in zip(path, path[1:])): return True
            return False
        new = []
        for part in s.parts:
            if part['t'] == 'line':
                for rr in runs(resample(part['pts'], .8), lambda p: not hidden(p)):
                    new.append(dict(part, pts=rr))
            else:
                new.append(part)
        s.parts = new
        if any(p['t'] == 'fill' for p in new):
            s.parts.append({'t': 'knock', 'poly': poly, 'path': path, 'r': r})

    def shade(s, region, zone=None, gap=SHADE_GAP, angle=SHADE_ANGLE, w=W_SHADE, skip=.15, amount=1.0):
        """Loose diagonal grey scribble inside region (and zone, if given). amount<1 thins it out."""
        test = (lambda p: inside(p, region) and inside(p, zone)) if zone else (lambda p: inside(p, region))
        box = zone or region
        xs = [p[0] for p in box]; ys = [p[1] for p in box]
        a = math.radians(angle); d = (math.cos(a), -math.sin(a)); n = (math.sin(a), math.cos(a))
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        R = math.hypot(max(xs) - min(xs), max(ys) - min(ys)) / 2 + 2
        t = -R + s.r.uniform(0, gap)
        while t < R:
            if s.r.random() > skip and s.r.random() < amount:
                pts = [(cx + n[0] * t + d[0] * u, cy + n[1] * t + d[1] * u) for u in [k * .8 - R for k in range(int(2 * R / .8) + 1)]]
                for rr in runs(pts, test):
                    k0 = int(len(rr) * s.r.uniform(0, .18)); k1 = len(rr) - int(len(rr) * s.r.uniform(0, .18))
                    rr = rr[k0:k1]
                    if length(rr) > 3:
                        s.parts.append({'t': 'line', 'pts': s._wobble(rr, .5), 'w': w * s.r.uniform(.85, 1.1), 'c': SHADE})
            t += gap * s.r.uniform(.8, 1.25)

    # -- output
    def svg(s, px=None):
        W, H = s.w, s.h; px = px or 3
        def d(pts, close=False):
            return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + (" Z" if close else "")
        out = []
        order = [p for p in s.parts if p.get('c') == SHADE and p['t'] == 'line'] + \
                [p for p in s.parts if not (p.get('c') == SHADE and p['t'] == 'line')]
        for p in order:
            if p['t'] == 'line':
                out.append(f'<path d="{d(p["pts"])}" stroke="{p["c"]}" stroke-width="{p["w"]:.2f}"/>')
            elif p['t'] == 'fill':
                out.append(f'<path d="{d(p["pts"], True)}" fill="{p["c"]}" stroke="none"/>')
            elif p['t'] == 'knock':
                if p['poly']: out.append(f'<path d="{d(p["poly"], True)}" fill="{PAPER}" stroke="none"/>')
                if p['path']: out.append(f'<path d="{d(p["path"])}" stroke="{PAPER}" stroke-width="{2 * p["r"]:.1f}"/>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W * px}" height="{H * px}">'
                f'<g fill="none" stroke-linecap="round" stroke-linejoin="round">{"".join(out)}</g></svg>')


# ------------------------------------------------------------------ whiteboard strokes
def _spans(poly, c, vertical):
    """Intersections of polygon with the line x=c (vertical) or y=c, paired into spans."""
    hits = []
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if vertical:
            if (x1 > c) != (x2 > c): hits.append(y1 + (y2 - y1) * (c - x1) / (x2 - x1))
        else:
            if (y1 > c) != (y2 > c): hits.append(x1 + (x2 - x1) * (c - y1) / (y2 - y1))
    hits.sort()
    return list(zip(hits[0::2], hits[1::2]))


def fill_to_scribble(poly, w=3.4):
    """A filled shape as pen strokes: tight zig-zag running along the long axis
    (as Jeff scribbles his stick-figure torsos), plus the edge. Small or thin shapes
    become one fat stroke along their midline."""
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    bw, bh = max(xs) - min(xs), max(ys) - min(ys)
    vertical = bh >= bw              # zig lines run along the long axis
    lo, hi = (min(xs), max(xs)) if vertical else (min(ys), max(ys))
    short = hi - lo
    if short <= w * 1.8:             # thin: midline stroke
        mid = []; widths = []
        a0, a1 = (min(ys), max(ys)) if vertical else (min(xs), max(xs))
        k = a0 + .5
        while k < a1:
            sp = _spans(poly, k, not vertical)
            if sp:
                u0, u1 = sp[0][0], sp[-1][1]
                mid.append(((u0 + u1) / 2, k) if vertical else (k, (u0 + u1) / 2)); widths.append(u1 - u0)
            k += 1.0
        if len(mid) < 2:
            return [([((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)] * 2, max(short, 1.5))]
        ww = sorted(widths)[len(widths) * 2 // 3]
        inset = min(len(mid) // 3, int(ww / 2))
        return [(mid[inset:len(mid) - inset] or mid, max(ww, 1.5))]
    gap = w * .75; chains = []; cur = []; flip = False
    c = lo + w / 2
    while c <= hi - w / 2 + .01:
        sp = _spans(poly, c, vertical)
        if len(sp) == 1:
            u0, u1 = sp[0][0] + w / 2, sp[0][1] - w / 2
            if u1 < u0: u0 = u1 = (sp[0][0] + sp[0][1]) / 2
            seg = [(c, u0), (c, u1)] if vertical else [(u0, c), (u1, c)]
            if flip: seg.reverse()
            cur += seg; flip = not flip
        else:
            if len(cur) > 1: chains.append(cur)
            cur = []
            for u0, u1 in sp:
                chains.append([(c, u0), (c, u1)] if vertical else [(u0, c), (u1, c)])
        c += gap
    if len(cur) > 1: chains.append(cur)
    return [(ch, w) for ch in chains] + [(poly + [poly[0]], w * .6)]


def to_strokes(parts, scale=1.0, origin=(0, 0), fill_width=None):
    """Convert Pen parts (or a Pen) to Claude Whiteboard pen strokes.
    Returns {'strokes': [...], 'fills': [...]} where each item is
    {x, y, points:[rel x, rel y, ...], width, color}. x,y is the stroke's top-left;
    points are relative to it (same shape as Jeff's strokes.json). 'fills' holds the
    solid shapes already turned into zig-zag scribble strokes (whiteboard pens can't fill).
    Knock-outs clip everything drawn before them, as in the SVG."""
    if isinstance(parts, Pen):
        parts = parts.parts
    ox, oy = origin
    acc = []    # (kind, pts, width, color)
    for p in parts:
        if p['t'] == 'line':
            acc.append(('stroke', p['pts'], p['w'], p['c']))
        elif p['t'] == 'fill':
            fw = fill_width or (W_OUTLINE if scale >= 1 else W_OUTLINE)
            for pts, w in fill_to_scribble(p['pts'], fw):
                acc.append(('fill', pts, w, p['c']))
        elif p['t'] == 'knock':
            poly, path, r = p['poly'], p['path'], p['r']
            def hidden(q):
                return (poly is not None and inside(q, poly)) or \
                       (path is not None and any(seg_dist(q, a, b) < r for a, b in zip(path, path[1:])))
            new = []
            for kind, pts, w, c in acc:
                for rr in runs(resample(pts, .8), lambda q: not hidden(q)):
                    new.append((kind, rr, w, c))
            acc = new
    out = {'strokes': [], 'fills': []}
    for kind, pts, w, c in acc:
        P = [(ox + x * scale, oy + y * scale) for x, y in pts]
        x0 = min(q[0] for q in P); y0 = min(q[1] for q in P)
        rel = [round(v, 1) for q in P for v in (q[0] - x0, q[1] - y0)]
        out['strokes' if kind == 'stroke' else 'fills'].append(
            {'x': round(x0, 2), 'y': round(y0, 2), 'points': rel, 'width': round(w * scale, 2), 'color': c})
    return out


# ------------------------------------------------------------------ face template
DEFAULTS = dict(
    fw=20.0,          # half-width at the cheekbones
    jaw_w=1.0,        # jaw width relative to fw (square/heart faces)
    jaw='oval',       # oval | round | square | heart
    crown=22.0,       # top of skull (under hair)
    ey=60.0,          # eye line
    chin=94.0,
    ed=9.0,           # eye half-spacing
    eye='oval', eye_s=1.0,
    brow='curved', brow_w=W_FEATURE, brow_dy=-7.0,
    nose='long', nose_l=1.0, nose_w=1.0,
    mouth='smile', mouth_w=1.0, mouth_y=0.62,  # mouth_y: fraction from eye line to chin
    ears=1.0,
    hair='bob', hair_vol=0.0, hair_tone=1.0, part=0.0, hl=None,
    facial_hair=None, beard_l=1.0,
    glasses=None, glasses_s=1.0, glasses_w=W_FINE,
    collar='v', age='adult', tilt=0.0, nw=7.5,
)


class G:
    """Geometry helpers for one face."""
    def __init__(s, P):
        s.P = P; s.cx = CX; s.ey = P['ey']; s.fw = P['fw']; s.chin = P['chin']; s.crown = P['crown']
        s.crown = max(s.crown, s.ey + 1 - 1.95 * (s.fw + .5))
        s.L = s.cx - s.fw; s.R = s.cx + s.fw
        s.hl = P['hl'] if P['hl'] is not None else s.ey - 15
        s.my = s.ey + (s.chin - s.ey) * P['mouth_y']
        s.nb = s.ey + (s.chin - s.ey) * .40 * P['nose_l']
        s.my = max(s.my, s.nb + (9.5 if P['facial_hair'] in ('moustache', 'goatee') or P.get('beard_fn') else 6.5))
        s.by = s.ey + P['brow_dy']

    def skull(s, a0=180, a1=360, pad=0.0, cy=None, n=None, sq=2.5):
        """Upper head outline: a superellipse, so crowns are round, not bullet-shaped."""
        cy = s.ey + 1 if cy is None else cy
        rx, ry = s.fw + .5 + pad, (cy - s.crown) + pad
        n = n or max(8, int(abs(a1 - a0) / 12)); e = 2 / sq; out = []
        for k in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * k / n); c, si = math.cos(a), math.sin(a)
            out.append((s.cx + rx * math.copysign(abs(c) ** e, c), cy + ry * math.copysign(abs(si) ** e, si)))
        return out

    def jaw_half(s):
        """Left half of the jaw, ear-top to chin."""
        fw, top, h = s.fw, s.ey + 2, s.chin - (s.ey + 2); jw = s.P['jaw_w']
        k = {'oval':   [(1, 0), (.98, .42), (.74 * jw, .78), (.38 * jw, .96), (0, 1)],
             'round':  [(1, 0), (1.02, .40), (.86 * jw, .78), (.46 * jw, .97), (0, 1)],
             'square': [(1, 0), (1.0 * jw, .55), (.92 * jw, .86), (.55 * jw, .995), (0, 1)],
             'heart':  [(1, 0), (.9, .45), (.56 * jw, .82), (.22 * jw, .985), (0, 1)]}[s.P['jaw']]
        return [(s.cx - fw * a, top + h * b) for a, b in k]

    def jaw(s):
        lh = s.jaw_half()
        return lh + mirror(lh[::-1], s.cx)[1:]

    def face_poly(s):
        return s.jaw() + s.skull(0, -180)[1:]


# -- body
def draw_body(pen, g, collar):
    P = g.P; cx = g.cx; nw = P['nw']; ny = g.chin + 10
    sh = [(cx - nw, ny - 1), (cx - 24, ny + 4), (cx - 40, ny + 12), (cx - 48, 133)]
    pen.line(sh); pen.line(mirror(sh))
    return ny


def draw_neck(pen, g, collar):
    P = g.P; cx = g.cx; nw = P['nw']; ny = g.chin + 10
    pen.line([(cx - nw, g.chin - 5), (cx - nw - .3, ny)], w=3.0)
    pen.line([(cx + nw, g.chin - 5), (cx + nw + .3, ny)], w=3.0)
    if collar == 'v':
        pen.line([(cx - nw - 1, ny), (cx, ny + 9), (cx + nw + 1, ny)], w=W_FEATURE, smooth=False)
    elif collar == 'crew':
        pen.line([(cx - nw - 3, ny - 1), (cx, ny + 4), (cx + nw + 3, ny - 1)], w=W_FEATURE)
    elif collar == 'shirt':
        pen.line([(cx - nw - 1, ny - 3), (cx - nw + 1, ny + 7), (cx - 1, ny + 3)], w=W_FEATURE, smooth=False)
        pen.line([(cx + nw + 1, ny - 3), (cx + nw - 1, ny + 7), (cx + 1, ny + 3)], w=W_FEATURE, smooth=False)
        pen.line([(cx, ny + 4), (cx + .5, 133)], w=W_FINE)
    elif collar == 'hoodie':
        pen.knock(poly=[(cx - 17, ny - 3), (cx + 17, ny - 3), (cx + 15, ny + 12), (cx - 15, ny + 12)])
        pen.line([(cx - 17, ny - 3), (cx - 13, ny + 7), (cx, ny + 11), (cx + 13, ny + 7), (cx + 17, ny - 3)])
        pen.line([(cx - 4, ny + 9), (cx - 5, ny + 21)], w=W_FINE); pen.line([(cx + 4, ny + 9), (cx + 5, ny + 20)], w=W_FINE)
    elif collar == 'tie':
        pen.line([(cx - nw - 1, ny - 3), (cx - nw + 1, ny + 7), (cx - 1, ny + 3)], w=W_FEATURE, smooth=False)
        pen.line([(cx + nw + 1, ny - 3), (cx + nw - 1, ny + 7), (cx + 1, ny + 3)], w=W_FEATURE, smooth=False)
        pen.fill([(cx - 2.5, ny + 2), (cx + 2.5, ny + 2), (cx + 1.8, ny + 6), (cx - 1.8, ny + 6)], smooth=False)
        pen.line([(cx - 1.8, ny + 6), (cx - 4, ny + 24), (cx, 133)], w=W_FEATURE, smooth=False)
        pen.line([(cx + 1.8, ny + 6), (cx + 4, ny + 24), (cx, 133)], w=W_FEATURE, smooth=False)


# -- features
def draw_ears(pen, g):
    s = g.P['ears']
    for side in (-1, 1):
        x = g.cx + side * g.fw
        e = [(x, g.ey + 2), (x + side * 4.5 * s, g.ey + 3 + 1 * s), (x + side * 4.8 * s, g.ey + 9 + 2 * s), (x + side * .5, g.ey + 13 + 2 * s)]
        pen.knock(poly=[(x, g.ey + 1), (x + side * 6 * s, g.ey + 2), (x + side * 6 * s, g.ey + 15 + 2 * s), (x, g.ey + 15 + 2 * s)])
        pen.line(e, w=W_FEATURE, wob=WOB_FEATURE)


def draw_brows(pen, g, mood=None):
    P = g.P; kind = P['brow']; by = g.by; ed = P['ed']; w = P['brow_w']
    shapes = {'curved':   [(-4.5, 1.2), (-.5, -1.0), (3.5, .2)],
              'straight': [(-4.8, .2), (0, -.3), (4.2, 0)],
              'arched':   [(-4.8, 1.8), (-1.2, -2.2), (4.0, .6)],
              'thick':    [(-5, .6), (-.5, -1.1), (4.5, 0)],
              'bushy':    [(-5.5, .8), (-.5, -1.4), (5, .2)]}
    base = shapes.get(kind, shapes['curved'])
    for side in (-1, 1):
        x = g.cx + side * ed
        pts = [(x + side * -dx, by + dy) for dx, dy in base]          # inner end towards centre
        if mood == 'worried':
            pts = [(px, py + (1.5 if i == 0 else -1.5 if i == 2 else 0)) for i, (px, py) in enumerate(pts)]
        if mood == 'raised':
            pts = [(px, py - 2) for px, py in pts]
        if kind == 'bushy':
            th = [1.2, 2.2, 1.0]
            top = [(px, py - t) for (px, py), t in zip(pts, th)]; bot = [(px, py + t * .7) for (px, py), t in zip(pts, th)]
            pen.fill(top + bot[::-1], wob=.2)
        else:
            pen.line(pts, w=w, wob=WOB_FEATURE)


def draw_eyes(pen, g):
    P = g.P; kind = P['eye']; s = P['eye_s']; ey = g.ey
    for side in (-1, 1):
        x = g.cx + side * P['ed'] + pen.r.uniform(-.3, .3)
        if kind == 'narrow':
            pen.line([(x - 3.2 * s, ey + .5), (x, ey - 1.2), (x + 3.2 * s, ey + .4)], w=W_FINE, wob=0)
            pen.dot(x, ey + 1, 1.4 * s, 1.4 * s)
        elif kind == 'smiling':
            pen.line([(x - 3 * s, ey + 1.2), (x, ey - 1.8), (x + 3 * s, ey + 1.2)], w=2.4, wob=0)
        elif kind == 'hooded':
            pen.line([(x - 3.8 * s, ey - 2.2), (x, ey - 3.6), (x + 3.8 * s, ey - 1.8)], w=W_FINE, wob=0)
            pen.dot(x, ey + .4, 1.6 * s, 2.0 * s)
        elif kind == 'round':
            pen.dot(x, ey, 2.2 * s, 2.6 * s)
        else:
            pen.dot(x, ey, 1.75 * s, 2.7 * s)


def draw_nose(pen, g):
    P = g.P; cx = g.cx; by = g.by; ey = g.ey; nb = g.nb; nw = P['nose_w']; k = P['nose']
    top = by + 2 if k not in ('short', 'button') else ey + 4
    if k == 'button':
        pen.line([(cx - 3 * nw, nb - 1.5), (cx - 1.5, nb + 1), (cx + 1.5 * nw, nb + 1), (cx + 3 * nw, nb - 1.5)], w=W_FEATURE, wob=0)
        return
    if k == 'pointed':
        pen.line([(cx + .5, top), (cx + 2.4, ey + 6), (cx + 5 * nw, nb), (cx + 1, nb + 1.2), (cx - 2 * nw, nb)], w=W_FEATURE, wob=0, smooth=False)
        return
    if k == 'hooked':
        pts = [(cx + .5, top), (cx + 2.8, ey + 2), (cx + 2.5, ey + 6), (cx + 4 * nw, nb - 1.5), (cx + 1.5, nb + 1.5), (cx - 3 * nw, nb)]
    else:   # long (Jeff's) / short / broad: one stroke that hooks at the bottom
        pts = [(cx + .5, top), (cx + 1.4, (top + nb) / 2), (cx + 2.6 * nw, nb - 2), (cx + 1.2, nb + .9), (cx - 1.8 * nw, nb + .6), (cx - 3.2 * nw, nb - .7)]
    pen.line(pts, w=W_FEATURE, wob=WOB_FEATURE)
    if k == 'broad' or nw > 1.25:
        pen.line([(cx + 4.5 * nw, nb - 2.5), (cx + 4.8 * nw, nb + .2), (cx + 3 * nw, nb + 1.4)], w=W_FINE, wob=0)


def draw_mouth(pen, g, kind=None):
    P = g.P; cx = g.cx; my = g.my; kind = kind or P['mouth']
    mw = 8.5 * P['mouth_w'] * (1.2 if kind == 'braces' else 1)
    if kind == 'smile':        # Jeff's: lopsided line + dark lower lip
        pen.line([(cx - mw, my - 1.5), (cx - mw * .4, my + 1.2), (cx + mw * .4, my + 1.0), (cx + mw + 1, my - 3.2)], w=W_FEATURE, wob=WOB_FEATURE)
        pen.fill([(cx - mw * .55, my + 1.2), (cx - mw * .1, my + 4.2), (cx + mw * .5, my + 3.4), (cx + mw * .78, my + .4), (cx + mw * .2, my + 1.5)])
    elif kind in ('grin', 'braces', 'laugh'):
        up = [(cx - mw, my - 1.8), (cx - mw * .3, my + .4), (cx + mw * .4, my + .2), (cx + mw + .5, my - 2.6)]
        dep = 8 if kind == 'braces' else 6
        lo = [(cx + mw + .5, my - 2.6), (cx + mw * .5, my + dep * .75), (cx - mw * .1, my + dep), (cx - mw * .6, my + dep * .6), (cx - mw, my - 1.8)]
        mouth = catmull(up) + catmull(lo)[1:]
        pen.fill(mouth, smooth=False)
        if kind in ('grin', 'braces'):
            tb = 4.2 if kind == 'braces' else 2.4
            band = [(cx - mw * .8, my - .9), (cx + mw * .85, my - 1.6), (cx + mw * .72, my + tb - .3), (cx - mw * .66, my + tb)]
            pen.knock(poly=band)
            if kind == 'braces':
                yy = lambda t: my + 1.6 - t * .5
                pen.line([(cx - mw * .7, yy(-.7)), (cx + mw * .72, yy(.72))], w=1.3, wob=0, smooth=False)
                for t in (-.52, -.18, .16, .5):
                    pen.fill([(cx + mw * t - 1.1, yy(t) - 1.1), (cx + mw * t + 1.1, yy(t) - 1.1), (cx + mw * t + 1.1, yy(t) + 1.1), (cx + mw * t - 1.1, yy(t) + 1.1)], smooth=False, wob=0)
        pen.line(up, w=W_FEATURE, wob=WOB_FEATURE)
    elif kind == 'flat':
        pen.line([(cx - mw * .8, my), (cx, my + .5), (cx + mw * .8, my - 1)], w=W_FEATURE, wob=WOB_FEATURE)
    elif kind == 'smirk':
        pen.line([(cx - mw * .7, my + .4), (cx + mw * .3, my + .6), (cx + mw * .9, my - 2.4)], w=W_FEATURE, wob=WOB_FEATURE)
        pen.line([(cx + mw * .95, my - 3.4), (cx + mw * 1.15, my - 1.2)], w=W_FINE, wob=0)
    elif kind == 'worried':
        pen.line([(cx - mw * .7, my + 2), (cx - mw * .2, my - .5), (cx + mw * .3, my - .4), (cx + mw * .7, my + 2)], w=W_FEATURE, wob=WOB_FEATURE)
    elif kind == 'surprised':
        pen.dot(cx, my + 1, 3.0, 4.0)


def draw_facial_hair(pen, g, kind, region_cb=None):
    """Returns True when the beard supplies its own jaw line."""
    if not kind:
        return False
    P = g.P; cx = g.cx; my = g.my; L, R = g.L, g.R
    if kind == 'stubble':
        z = g.jaw()[1:-1]
        poly = z + [(R - 2, g.ey + 10), (cx + 8, my - 4), (cx, my - 5.5), (cx - 8, my - 4), (L + 2, g.ey + 10)]
        pen.shade(poly, gap=3.2, w=2.2, amount=.8, angle=70)
        return False
    if kind == 'moustache':
        pen.fill([(cx - 11, my + .5), (cx - 8, my - 5), (cx - 2, my - 6.8), (cx, my - 5.8), (cx + 2, my - 6.8), (cx + 8, my - 5),
                  (cx + 11.5, my), (cx + 6, my - 2.4), (cx, my - 1.8), (cx - 6, my - 2.2)], wob=.3)
        return False
    if kind == 'goatee':
        pen.fill([(cx - 9.5, my - .5), (cx - 6, my - 6.2), (cx, my - 5.6), (cx + 6, my - 6.2), (cx + 10, my - 1.2), (cx + 4, my - 2.6), (cx - 4, my - 2.4)], wob=.3)
        pen.fill([(cx - 6.5, my + 5.5), (cx, my + 4.5), (cx + 6.5, my + 5.5), (cx + 5.5, g.chin + 4), (cx, g.chin + 8), (cx - 5.5, g.chin + 4)], wob=.3)
        return False
    # full / big: one closed shape, outlined, grey scribble inside; draws its own jaw
    drop = (6 if kind == 'full' else 24) * P['beard_l']
    jh = g.jaw_half()
    outer_l = [(x - 1.2, y + (drop * ((y - jh[0][1]) / (g.chin - jh[0][1])) ** 2)) for x, y in jh]
    outer = outer_l + mirror(outer_l[::-1])[1:]
    inner = [(R - .5, g.ey + 5), (cx + 10, my - 3), (cx + 6, my - 6), (cx, my - 6.5), (cx - 6, my - 6), (cx - 10, my - 3), (L + .5, g.ey + 5)]
    poly = outer + inner
    pen.knock(poly=catmull(poly, True))
    pen.shade(catmull(poly, True), gap=3.6, amount=.95 * P['hair_tone'] + (.1 if P['hair_tone'] else 0))
    pen.line(outer)
    pen.line(inner[1:-1], w=W_FEATURE)
    pen.knock(poly=[(cx - 7, my - 1.5), (cx + 7.5, my - 2.2), (cx + 6, my + 4.5), (cx - 5.5, my + 4.8)])
    pen.line([(cx - 9, my - 1.6), (cx - 4, my - 3.5), (cx, my - 2.8), (cx + 4, my - 3.5), (cx + 9.5, my - 2)], w=W_FEATURE)
    return True


def draw_glasses(pen, g):
    k = g.P['glasses']
    if not k:
        return
    s = g.P['glasses_s']; w = g.P['glasses_w']; ey = g.ey + .5; ed = g.P['ed']
    gw, gh = 6.4 * s, 5.0 * s
    for side in (-1, 1):
        x = g.cx + side * ed
        if k == 'round':
            pen.line(ellipse(x, ey, gw, gh, 0, 360, 20), w=w, wob=.15, closed=True)
        else:
            pen.line([(x - gw, ey - gh), (x + gw, ey - gh), (x + gw, ey + gh * .8), (x, ey + gh), (x - gw, ey + gh * .8)], w=w, wob=.15, closed=True)
        ox = x + side * gw
        pen.line([(ox, ey - 1), (g.cx + side * (g.fw + .5), ey - .5)], w=w, wob=0)
    pen.line([(g.cx - ed + gw, ey - 1), (g.cx, ey - 2.2), (g.cx + ed - gw, ey - 1)], w=w, wob=0)


def draw_age(pen, g):
    if g.P['age'] != 'older':
        return
    cx, ey, ed = g.cx, g.ey, g.P['ed']
    for side in (-1, 1):
        x = cx + side * ed
        pen.line([(x - 2.5, ey + 4.2), (x, ey + 5.2), (x + 2.5, ey + 4.2)], w=1.4, wob=0)
    pen.line([(cx + 5.5, g.nb + 1), (cx + 8.5, g.my - 1), (cx + 9.5, g.my + 3)], w=1.8, wob=0)
    pen.line([(cx - 5.5, g.nb + 1.5), (cx - 8.5, g.my)], w=1.6, wob=0)


# -- hair (only the styles area 1 needs so far)
def _closed(outer, inner):
    return outer + inner


def hair_long(pen, g, bottom=None, wout=None, bangs=False, sides_only=True):
    P = g.P; cx = g.cx; fw = g.fw; v = P['hair_vol']; nw = P['nw']
    bottom = bottom or g.chin + 4
    wout = wout or fw + 12 + 6 * v
    top = g.crown - 6 - 3 * v
    bot_in = (cx - nw - 2, min(g.chin + 3, bottom - 3))
    outer_l = [bot_in, (cx - wout + 5, bottom + 1), (cx - wout, g.ey + 8), (cx - wout + 2, g.hl - 6),
               (cx - fw * .75, top + 5.5), (cx - fw * .35, top + 1.2), (cx, top)]
    outer = outer_l + mirror(outer_l[::-1])[1:]
    px = cx + P['part'] * 8
    if bangs:
        fy = g.by - 3.5
        inner_l = [(g.L, g.ey + 2), (g.L + 1, fy + 2)]
        fringe = [(g.L + 1, fy + 2), (cx - 10, fy - .5), (cx - 3, fy + .8), (cx + 5, fy - .6), (g.R - 1, fy + 2)]
        region = outer + [(g.R, g.ey + 2)] + fringe[::-1] + [(g.L, g.ey + 2)]
    else:
        inner_l = [(px, top + 3), (px - 6 - 4 * P['part'], g.hl - 4), (g.L + 3, g.hl + 6), (g.L, g.ey - 2), (g.L, g.ey + 2)]
        inner_r = [(px, top + 3), (px + 6 - 4 * P['part'], g.hl - 4), (g.R - 3, g.hl + 6), (g.R, g.ey - 2), (g.R, g.ey + 2)]
        region = outer + inner_r[::-1] + inner_l
    reg = catmull(region, True)
    pen.knock(poly=reg)
    a = P['hair_tone']
    pen.shade(reg, zone=[(0, g.ey - 4), (g.L - 1, g.ey - 4), (g.L - 1, 132), (0, 132)], amount=a)
    pen.shade(reg, zone=[(120, g.ey - 4), (g.R + 1, g.ey - 4), (g.R + 1, 132), (120, 132)], amount=a)
    pen.line(outer)
    if bangs:
        pen.line([(g.L, g.ey + 2), (g.L + .5, g.ey - 4), (g.L + 1, fy + 2)], w=W_OUTLINE)
        pen.line(fringe, w=W_OUTLINE)
        pen.line([(g.R - 1, fy + 2), (g.R - .5, g.ey - 4), (g.R, g.ey + 2)], w=W_OUTLINE)
        for x0 in (cx - 7, cx + 6):
            pen.line([(x0, fy - 1), (x0 - 1, fy - 6), (x0 - 3, fy - 11)], w=W_FINE, wob=.2)
    else:
        pen.line(inner_l, w=3.0); pen.line(inner_r, w=3.0)


def hair_short(pen, g, spiky=False):
    P = g.P; cx = g.cx; v = P['hair_vol']; L, R = g.L, g.R
    if spiky:
        n = 14; outer = [(L - .5, g.ey - 1)]
        for k in range(n + 1):
            a = 186 + 168 * k / n
            pad = (3 if k % 2 == 0 else 8 + 5 * v + pen.r.uniform(-2, 2.5))
            lean = 2.5 * math.cos(math.radians(a)) + pen.r.uniform(-1.2, 1.2)
            p = ellipse(cx, g.ey + 1, g.fw + .5 + pad, g.ey + 1 - g.crown + pad, a, a, 1)[0]
            outer.append((p[0] + (lean if k % 2 else 0), p[1]))
        outer.append((R + .5, g.ey - 1))
        smooth = False
    else:
        outer = [(L - .5, g.ey - 1)] + g.skull(188, 352, pad=3 + 3 * v, n=10) + [(R + .5, g.ey - 1)]
        smooth = True
    hl = g.hl
    inner = [(R + .5, g.ey - 1), (R - .5, g.ey - 7), (R - 2, hl + 4), (cx + 10, hl), (cx - 4, hl + 1.5),
             (L + 3, hl + 5), (L + .5, g.ey - 7), (L - .5, g.ey - 1)]
    if spiky:
        inner = [(R + .5, g.ey - 1), (R - .5, g.ey - 7), (R - 3, hl + 3), (cx + 9, hl + 6), (cx + 5, hl + 1), (cx - 1, hl + 7),
                 (cx - 4, hl + 1), (cx - 10, hl + 5), (L + 3, hl + 3), (L + .5, g.ey - 7), (L - .5, g.ey - 1)]
    region = (outer if not smooth else catmull(outer)) + catmull(inner)[1:]
    pen.knock(poly=region)
    pen.shade(region, zone=[(0, 0), (120, 0), (120, hl + 2), (0, hl + 2)], amount=.8 * P['hair_tone'])
    pen.line(outer, smooth=smooth)
    pen.line(inner, w=3.0, smooth=not spiky)


def hair_curly_v3(pen, g):
    """Cloud of irregular scallops (sizes vary, so it never reads as curlers)."""
    P = g.P; cx = g.cx; v = P['hair_vol']; L, R = g.L, g.R
    rx = g.fw + 11 + 12 * v; cy = g.ey - 6 - 3 * v; ry = cy - g.crown + 9 + 9 * v
    a0, a1 = 152, 388
    pts = []; a = a0
    while a < a1:
        da = pen.r.uniform(13, 26) * (1.15 if 230 < a < 310 else 1)
        da = min(da, a1 - a)
        bump = pen.r.uniform(.16, .3)
        for k in range(8):
            t = k / 8; aa = a + da * t
            r = 1 + bump * math.sin(math.pi * t) * (da / 30)
            pts.append((cx + rx * r * math.cos(math.radians(aa)), cy + ry * r * math.sin(math.radians(aa))))
        a += da
    pts.append((cx + rx * math.cos(math.radians(a1)), cy + ry * math.sin(math.radians(a1))))
    jl = (L + 1.5, g.ey + 14); jr = (R - 1.5, g.ey + 14)
    outer = [jl] + pts + [jr]
    # curly fringe: small irregular bumps along the hairline
    hl = g.hl + 2
    fr = [(R, g.ey + 2), (R - .5, hl + 6)]
    xs = [R - 2]
    while xs[-1] > L + 4: xs.append(xs[-1] - pen.r.uniform(5, 8))
    for i, x in enumerate(xs):
        fr.append((x, hl + (2.5 if i % 2 else -.5) + pen.r.uniform(-1, 1)))
    fr += [(L + .5, hl + 6), (L, g.ey + 2)]
    region = outer + fr
    pen.knock(poly=region)
    a_ = P['hair_tone']
    pen.shade(region, zone=[(0, cy), (L - 1, cy), (L - 1, 132), (0, 132)], amount=a_)
    pen.shade(region, zone=[(120, cy), (R + 1, cy), (R + 1, 132), (120, 132)], amount=a_)
    pen.line(outer, smooth=False, wob=.35)
    pen.line(fr, w=3.0)
    # a few open curl arcs just inside the edge, facing outward, different sizes
    n = int(3 + 3 * v)
    for i in range(n):
        ang = a0 + 20 + (a1 - a0 - 40) * (i + pen.r.uniform(.2, .8)) / n
        if 250 < ang < 290 and v < .5: continue
        rr = pen.r.uniform(.72, .82); A = math.radians(ang)
        p = (cx + rx * rr * math.cos(A), cy + ry * rr * math.sin(A))
        if L - 3 < p[0] < R + 3 and p[1] > hl - 6: continue
        sz = pen.r.uniform(2.6, 4.4); st = ang + 120
        c = [(p[0] + sz * math.cos(math.radians(st + 210 * t)), p[1] + sz * math.sin(math.radians(st + 210 * t))) for t in [k / 8 for k in range(9)]]
        pen.line(c, w=2.2, wob=0)


def hair_bald(pen, g, shaved=False, receding=False):
    P = g.P; cx = g.cx; L, R = g.L, g.R
    top = [(L, g.ey + 2)] + g.skull(182, 358, n=12) + [(R, g.ey + 2)]
    pen.line(top)
    if shaved:
        cap = [(L + .5, g.ey - 2)] + g.skull(186, 354, pad=-1, n=12) + [(R - .5, g.ey - 2), (R - 2, g.hl + 3), (cx, g.hl - 1), (L + 2, g.hl + 3)]
        pen.shade(cap, gap=3.4, w=2.6, amount=.75, angle=75)
    if receding:
        tone = P['hair_tone']
        for side in (-1, 1):
            x = g.cx + side * g.fw
            vol = 4 + 3 * P['hair_vol']
            patch = [(x - side * .5, g.ey + 2), (x + side * (vol - 1), g.ey + 1), (x + side * (vol + 1), g.ey - 4),
                     (x + side * vol, g.hl - 2), (x + side * (vol - 2), g.hl - 7), (x - side * 1, g.hl - 9),
                     (x - side * 3, g.hl - 5), (x - side * 1.5, g.hl + 1), (x - side * .5, g.ey - 4)]
            reg = catmull(patch, True)
            pen.knock(poly=reg)
            pen.shade(reg, amount=tone, gap=4.0, w=4)
            pen.line(patch[:7], w=2.8)
            pen.line([(x + side * (vol - 1.5), g.hl + 4), (x + side * (vol + 2.5), g.hl + 1)], w=1.6, wob=0)
        # a couple of wispy strands on top
        pen.line([(cx - 9, g.crown + 4), (cx - 2, g.crown + 1), (cx + 7, g.crown + 3)], w=1.6, wob=.2)
        pen.line([(cx - 6, g.crown + 7), (cx + 2, g.crown + 4.5), (cx + 9, g.crown + 6)], w=1.6, wob=.2)
    if not shaved and not receding:
        pen.line([(cx + 8, g.crown + 6), (cx + 12, g.crown + 9)], w=W_FINE, wob=0)


# ------------------------------------------------------------------ chosen v4 hair (Jeff, area 2)
def zig(pts, amp, period):
    """Polyline -> zig-zag along it (for plaits / tufts)."""
    P = resample(catmull(pts), 1.0); out = []; L = 0; k = 0; nxt = 0
    for i, p in enumerate(P):
        if i: L += math.dist(P[i - 1], p)
        if L >= nxt:
            a = P[max(0, i - 1)]; b = P[min(len(P) - 1, i + 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1
            s = amp if k % 2 else -amp
            out.append((p[0] - dy / d * s, p[1] + dx / d * s)); k += 1; nxt += period / 2
    return out


def offset(pts, d):
    P = resample(catmull(pts), 1.0); out = []
    for i, p in enumerate(P):
        a = P[max(0, i - 1)]; b = P[min(len(P) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy) or 1
        out.append((p[0] - dy / n * d, p[1] + dx / n * d))
    return out


def side_zones(g):
    return ([(0, g.ey - 4), (g.L - 1, g.ey - 4), (g.L - 1, 132), (0, 132)],
            [(120, g.ey - 4), (g.R + 1, g.ey - 4), (g.R + 1, 132), (120, 132)])


def _cloud(pen, g, rx, ry, cy, a0=152, a1=388, arcs=False):
    cx = g.cx; pts = []; segs = []; a = a0
    while a < a1:
        da = min(pen.r.uniform(13, 27), a1 - a); bump = pen.r.uniform(.15, .3)
        seg = []
        for k in range(9):
            t = k / 8; aa = a + da * t; r = 1 + bump * math.sin(math.pi * t) * (da / 30)
            seg.append((cx + rx * r * math.cos(math.radians(aa)), cy + ry * r * math.sin(math.radians(aa))))
        if arcs:   # extend each arc a little past its neighbour, like overlapping pen arcs
            x0 = seg[0]; ext = [(x0[0] + (x0[0] - seg[1][0]) * 1.4 - (cx - x0[0]) * .05, x0[1] + (x0[1] - seg[1][1]) * 1.4)]
            segs.append(ext + seg)
        pts += seg; a += da
    return pts, segs


def _scarf_geo(g):
    cx = g.cx
    face = [(cx, g.hl - 2), (g.R + 1, g.hl + 4), (g.R + 1.5, g.ey + 6), (g.R - 3, g.ey + 22), (cx + 7, g.chin + .5), (cx, g.chin + 2),
            (cx - 7, g.chin + .5), (g.L + 3, g.ey + 22), (g.L - 1.5, g.ey + 6), (g.L - 1, g.hl + 4)]
    return face


def hair_box_braids(pen, g):
    """Each braid a rope of its own (two lines + diagonal ticks); cap with cornrow-ish rows."""
    cx = g.cx
    cap = [(g.L - .5, g.ey - 1)] + g.skull(188, 352, pad=3, n=10) + [(g.R + .5, g.ey - 1)]
    inner = [(g.R + .5, g.ey - 1), (g.R - 1, g.hl + 4), (cx + 8, g.hl), (cx - 8, g.hl), (g.L + 1, g.hl + 4), (g.L - .5, g.ey - 1)]
    ropes = []
    for side in (-1, 1):
        for i in range(4):
            x0 = cx + side * (g.fw - 1 + 3.8 * i); y0 = g.hl - 2 + i * 3
            yb = g.chin + 18 + 3 * ((i + (side > 0)) % 3)
            ropes.append([(x0, y0), (x0 + side * (2 + i * 1.2), (y0 + yb) / 2), (x0 + side * (3 + i * 1.6), yb)])
    pen.knock(poly=catmull(cap) + catmull(inner)[1:])
    for rp in ropes[::-1]:
        a = offset(rp, -1.6); b = offset(rp, 1.6)
        pen.knock(poly=a + b[::-1])
        pen.line(a, w=1.8, wob=0, smooth=False); pen.line(b, w=1.8, wob=0, smooth=False)
        c = resample(catmull(rp), 3.4)
        for p, q in zip(c, c[1:]):
            pen.line([(p[0] - 1.5, p[1] - .3), (q[0] + 1.5, q[1] - 1.2)], w=1.3, wob=0, smooth=False)
    pen.line(cap); pen.line(inner, w=3.0)
    for dx in (-10, -3, 4, 11):
        pen.line([(cx + dx * .6, g.hl - 1), (cx + dx, g.crown + 2)], w=1.5, wob=.2)


def hair_headscarf(pen, g):
    """One shape, clean hem across the chest, one sweeping fold."""
    cx = g.cx; face = _scarf_geo(g)
    outer_l = [(cx - 36, 122), (cx - 34, 110), (g.L - 11, g.ey + 18), (g.L - 10, g.ey - 6), (g.L - 7, g.hl - 8), (g.L + 1, g.crown + 1), (cx - 9, g.crown - 4), (cx, g.crown - 5)]
    outer = outer_l + mirror(outer_l[::-1])[1:]
    hem = [(cx + 36, 122), (cx + 18, 127), (cx, 128), (cx - 18, 127), (cx - 36, 122)]
    region = catmull(outer) + catmull(hem)[1:]
    pen.knock(poly=region)
    fr = catmull(face, True)
    z1, z2 = side_zones(g)
    pen.shade(region, zone=[(0, g.ey), (g.L - 3, g.ey), (g.L - 3, 132), (0, 132)], amount=g.P['hair_tone'])
    pen.shade(region, zone=[(120, g.ey), (g.R + 3, g.ey), (g.R + 3, 132), (120, 132)], amount=g.P['hair_tone'])
    pen.knock(poly=fr)
    pen.line(outer); pen.line(hem)
    pen.line(face, closed=True)
    pen.line([(cx + 5, g.chin + 4), (cx + 14, g.chin + 12), (cx + 22, 120)], w=W_FEATURE)


def hair_curly(pen, g):
    """Overlapping arcs at the edge, nothing inside except grey at the lower sides."""
    cx = g.cx; v = g.P['hair_vol']
    rx = g.fw + 11 + 12 * v; cy = g.ey - 6 - 3 * v; ry = cy - g.crown + 9 + 9 * v
    pts, segs = _cloud(pen, g, rx, ry, cy, arcs=True)
    jl = (g.L + 1.5, g.ey + 14); jr = (g.R - 1.5, g.ey + 14)
    hl = g.hl + 2
    fr = [(g.R, g.ey + 2), (g.R - .5, hl + 6)]
    x = g.R - 2; i = 0
    while x > g.L + 4:
        fr.append((x, hl + (2.5 if i % 2 else -.5))); x -= pen.r.uniform(5, 8); i += 1
    fr += [(g.L + .5, hl + 6), (g.L, g.ey + 2)]
    region = [jl] + pts + [jr] + fr
    pen.knock(poly=region)
    for z in side_zones(g):
        pen.shade(region, zone=z, amount=g.P['hair_tone'])
    pen.line([jl, pts[0]], smooth=False)
    for sg in segs:
        pen.line(sg, w=3.0, wob=.2)
    pen.line([pts[-1], jr], smooth=False)
    # a second, inner row of a few arcs gives depth (fringe side)
    for k in range(5):
        a = math.radians(200 + 35 * k + pen.r.uniform(-6, 6)); rr = .78
        p = (cx + rx * rr * math.cos(a), cy + ry * rr * math.sin(a))
        if inside(p, region):
            pen.line(ellipse(p[0], p[1], 3.5, 3, math.degrees(a) - 70, math.degrees(a) + 70, 6), w=2.0, wob=0)
    pen.line(fr, w=3.0)


HAIR = {
    'bob':        lambda pen, g: hair_long(pen, g),
    'long':       lambda pen, g: hair_long(pen, g, bottom=g.chin + 22, wout=g.fw + 11 + 5 * g.P['hair_vol']),
    'long-bangs': lambda pen, g: hair_long(pen, g, bottom=g.chin + 22, wout=g.fw + 9 + 5 * g.P['hair_vol'], bangs=True),
    'short':      lambda pen, g: hair_short(pen, g),
    'spiky':      lambda pen, g: hair_short(pen, g, spiky=True),
    'curly':      lambda pen, g: hair_curly(pen, g),
    'box-braids': lambda pen, g: hair_box_braids(pen, g),
    'headscarf':  lambda pen, g: hair_headscarf(pen, g),
    'bald':       lambda pen, g: hair_bald(pen, g),
    'shaved':     lambda pen, g: hair_bald(pen, g, shaved=True),
    'receding':   lambda pen, g: hair_bald(pen, g, receding=True),
}
BACK_HAIR = {'bob', 'long', 'long-bangs', 'curly'}   # drawn before the face; they frame it


# ------------------------------------------------------------------ props (Jeff, area 3)
HL = 1.8   # white highlight width


def rrect(x0, y0, x1, y1, r, n=3):
    pts = []
    for (cx, cy, a0) in ((x1 - r, y0 + r, 270), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        pts += ellipse(cx, cy, r, r, a0, a0 + 90, n)
    return pts


def shape(pen, poly, solid, w=2.8, hl=None):
    """A prop body: outlined (A) or solid black with one white highlight (B)."""
    pen.knock(poly=poly)
    if solid:
        pen.fill(poly, smooth=False, wob=.1)
        if hl: pen.line(hl, w=HL, color=PAPER, wob=0)
    else:
        pen.line(poly, w=w, smooth=False, closed=True, overlap=0, wob=.2)


def hand_loop(pen, x, y, w, h, flip=False):
    """Jeff's square-loop hand: wrist up, across the knuckles, down, thumb tucked in."""
    s = -1 if flip else 1
    pts = [(x, y + h), (x, y), (x + s * w, y), (x + s * w, y + h * .6), (x + s * w * .4, y + h * .7)]
    poly = [(x, y + h), (x, y), (x + s * w, y), (x + s * w, y + h * .75), (x, y + h)]
    pen.knock(poly=poly)
    pen.line(pts, w=W_OUTLINE, smooth=False, wob=.3)


def forearm(pen, outer, inner):
    pen.knock(poly=catmull(outer) + catmull(inner)[::-1])
    pen.line(outer); pen.line(inner)


def headset(pen, g, solid=True):
    cx, L, R = g.cx, g.L, g.R
    band = [(L - 2, g.ey - 1)] + g.skull(195, 345, pad=2.5, n=10) + [(R + 2, g.ey - 1)]
    pen.knock(path=catmull(band), r=5.0 if not solid else 4.0)
    if False:
        pen.line(band, w=5.4, wob=.2)
    else:
        pen.line([(x, y - 1.8) for x, y in band], w=2.6, wob=.2); pen.line([(x, y + 2.4) for x, y in band[1:-1]], w=2.4, wob=.2)
    for side in (-1, 1):
        x = cx + side * (g.fw + 2.5)
        cup = rrect(x - 4.5, g.ey - 3, x + 4.5, g.ey + 13, 3.5)
        shape(pen, cup, True, w=3.0, hl=[(x - side * 2, g.ey), (x - side * 2, g.ey + 6)])     # small: always solid
    boom = [(L - 1, g.ey + 12), (L + 2, g.my + 3), (cx - 9, g.my + 2)]
    pen.knock(path=catmull(boom), r=2.2)
    pen.line(boom, w=2.4, wob=0)
    tip = rrect(cx - 12, g.my, cx - 6, g.my + 4.5, 2)
    shape(pen, tip, True, w=2.2)


def phone(pen, g, solid=True):
    R, ey = g.R, g.ey
    forearm(pen, [(108, 133), (106, 108), (99, ey + 18)], [(88, 133), (88, 110), (82, ey + 24)])
    ph = rrect(83, ey - 14, 94, ey + 12, 2.2)
    shape(pen, ph, True, w=2.8, hl=[(91.5, ey - 11), (91.5, ey - 3)])        # small: always solid
    hand_loop(pen, 80, ey, 19, 19)
    pen.line([(82, ey + 6), (97, ey + 5.5)], w=1.8, wob=0); pen.line([(82, ey + 11), (97, ey + 10.5)], w=1.8, wob=0)  # finger creases


def coffee(pen, g, solid=False):
    forearm(pen, [(60, 133), (62, 127), (63, 124)], [(78, 133), (78, 129), (78, 126)])
    mug = [(68, 100), (88, 100), (87, 124), (69, 124)]
    hnd = [(88, 104), (95, 105), (95, 115), (87, 117)]
    pen.knock(poly=hnd + [(87, 104)])
    pen.line(hnd, w=3.0, wob=0)
    shape(pen, mug, solid, w=3.0, hl=[(72, 104), (72, 116)])
    for x in (73, 81):
        pen.line([(x, 96), (x - 2, 91), (x + 1, 87), (x - 1, 82)], w=2.0, wob=0)
    hand_loop(pen, 62, 108, 15, 16)
    pen.line([(63, 114), (76, 113.5)], w=1.8, wob=0)


def laptop(pen, g, solid=False):
    lid = [(28, 104), (92, 104), (98, 134), (22, 134)]
    shape(pen, lid, solid, w=W_OUTLINE, hl=[(34, 108), (52, 108)])
    if solid:
        pen.dot(60, 119, 3, 3); pen.knock(poly=ellipse(60, 119, 2.6, 2.6, 0, 360, 10))
    else:
        pen.line(ellipse(60, 119, 3, 3, 0, 360, 10), w=2.0, wob=0, closed=True, overlap=0)
    for x in (30, 82):     # fingertips curling over the top edge
        pen.knock(poly=[(x, 100), (x + 8, 100), (x + 8, 106), (x, 106)])
        pen.line([(x, 106), (x, 101), (x + 8, 101), (x + 8, 106)], w=2.6, wob=0, smooth=False)


def badge(pen, g, solid=False):
    cx = g.cx; ny = g.chin + 10
    for side, end in ((-1, (cx + 3, 116)), (1, (cx + 9, 116))):
        pts = [(cx + side * 9, ny - 2), (cx + side * 8 + (3 if side < 0 else 0), ny + 6), end]
        pen.knock(path=catmull(pts), r=2.4)
        pen.line(pts, w=3.2 if solid else 2.2, wob=0)
        if not solid: pen.line([(x + 2, y) for x, y in pts], w=1.6, wob=0)
    card = rrect(cx - 3, 116, cx + 15, 134, 1.5)
    pen.knock(poly=card)
    pen.line(card, w=2.6, smooth=False, closed=True, overlap=0, wob=0)
    ph = [(cx, 120), (cx + 6, 120), (cx + 6, 127), (cx, 127)]
    if solid: pen.fill(ph, smooth=False, wob=0)
    else: pen.line(ph, w=1.8, smooth=False, closed=True, overlap=0, wob=0)
    pen.line([(cx + 8, 121), (cx + 12.5, 121)], w=1.6, wob=0); pen.line([(cx + 8, 125), (cx + 12, 125)], w=1.6, wob=0)


def wave(pen, g, solid=False):
    """Jeff's 'says hi': arm up the right side, square-loop hand."""
    forearm(pen, [(110, 133), (108, 104), (104, 70)], [(94, 133), (95, 108), (92, 74)])
    hand_loop(pen, 90, 48, 16, 22)
    pen.line([(92, 56), (104, 56)], w=1.8, wob=0)


def point(pen, g, solid=False):
    """Arm raised, one finger pointing up and out."""
    forearm(pen, [(110, 133), (108, 104), (104, 72)], [(94, 133), (95, 108), (92, 76)])
    hand_loop(pen, 90, 58, 15, 18)
    pen.knock(poly=[(100, 40), (106, 40), (106, 59), (100, 59)])
    pen.line([(100, 59), (100, 42), (105, 41), (105, 58)], w=W_OUTLINE, smooth=False, wob=.2)


def fist(pen, g, solid=False):
    """Jeff's 'fist': raised arm, closed square fist."""
    forearm(pen, [(110, 133), (108, 104), (104, 66)], [(94, 133), (95, 108), (92, 70)])
    hand_loop(pen, 88, 46, 18, 20)
    pen.line([(90, 52), (106, 52)], w=1.8, wob=0); pen.line([(90, 58), (106, 58)], w=1.8, wob=0)


# ---------------------------------------------------------------- icon tag (fallback for crowded cards)
def tag(pen, kind):
    x, y, r = 101, 19, 15
    circ = ellipse(x, y, r, r, 0, 360, 24)
    pen.knock(poly=circ)
    pen.line(circ, w=2.6, wob=.2, closed=True)
    s = .9
    if kind == 'headset':
        pen.line(ellipse(x, y + 2, 8 * s, 8 * s, 190, 350, 8), w=2.4, wob=0)
        for d in (-1, 1): pen.fill(rrect(x + d * 8 - 2.2, y + 1, x + d * 8 + 2.2, y + 8, 1.5), smooth=False, wob=0)
        pen.line([(x - 8, y + 8), (x - 6, y + 11), (x - 1, y + 11)], w=1.8, wob=0)
    if kind == 'phone':
        pen.line(rrect(x - 5, y - 9, x + 5, y + 9, 2), w=2.4, smooth=False, closed=True, overlap=0, wob=0)
        pen.dot(x, y + 6, 1.1, 1.1); pen.line([(x - 2, y - 6.5), (x + 2, y - 6.5)], w=1.4, wob=0)
    if kind == 'coffee':
        pen.line([(x - 6, y - 3), (x + 4, y - 3), (x + 3.5, y + 9), (x - 5.5, y + 9), (x - 6, y - 3)], w=2.4, smooth=False, wob=0)
        pen.line([(x + 4, y), (x + 8, y + 1), (x + 8, y + 5), (x + 4, y + 6)], w=2.0, wob=0)
        for d in (-3, 1): pen.line([(x + d, y - 6), (x + d - 1, y - 9), (x + d + .5, y - 12)], w=1.6, wob=0)
    if kind == 'laptop':
        pen.line([(x - 7, y + 3), (x - 7, y - 7), (x + 7, y - 7), (x + 7, y + 3)], w=2.4, smooth=False, wob=0)
        pen.line([(x - 10, y + 7), (x + 10, y + 7), (x + 7, y + 3), (x - 7, y + 3), (x - 10, y + 7)], w=2.4, smooth=False, wob=0)
    if kind == 'badge':
        pen.line(rrect(x - 6, y - 6, x + 6, y + 10, 1.5), w=2.4, smooth=False, closed=True, overlap=0, wob=0)
        pen.fill([(x - 3, y - 2), (x + 3, y - 2), (x + 3, y + 3), (x - 3, y + 3)], smooth=False, wob=0)
        pen.line([(x - 3, y + 6.5), (x + 3, y + 6.5)], w=1.4, wob=0)
        pen.line([(x - 3, y - 6), (x, y - 11), (x + 3, y - 6)], w=1.8, wob=0)


PROPS = {'headset': headset, 'phone': phone, 'coffee': coffee, 'laptop': laptop, 'badge': badge,
         'wave': wave, 'point': point, 'fist': fist}


HAIR_FLAGS = {'headscarf': {'back', 'no_jaw', 'no_ears', 'no_neck'}, 'box-braids': {'back'}}   # name -> set of {'back', 'no_jaw', 'no_ears', 'no_neck'}


def build_face(P, seed=0):
    """Draw a profile face from a full params dict (see DEFAULTS). Returns the Pen.
    P['hair'] may be a style name or a callable(pen, g); P['hair_flags'] adds flags for a callable.
    P['beard_fn'] may be a callable(pen, g) -> bool (True when it draws its own jaw)."""
    P = dict(DEFAULTS, **P)
    g = G(P); pen = Pen(*FACE_VIEW, seed=seed)
    hair = P['hair']
    hfn = hair if callable(hair) else HAIR[hair]
    flags = set(P.get('hair_flags') or ()) | HAIR_FLAGS.get(hair if isinstance(hair, str) else '', set())
    if isinstance(hair, str) and hair in BACK_HAIR:
        flags.add('back')
    draw_body(pen, g, P['collar'])
    if 'back' in flags:
        hfn(pen, g)
    if 'no_neck' not in flags:
        draw_neck(pen, g, P['collar'])
    bfn = P.get('beard_fn')
    own_jaw = 'no_jaw' in flags
    if bfn and P.get('beard_owns_jaw'):
        own_jaw = bfn(pen, g) or own_jaw
    elif bfn:
        pass
    elif P['facial_hair'] in ('full', 'big'):
        own_jaw = draw_facial_hair(pen, g, P['facial_hair'])
    if not own_jaw:
        pen.knock(poly=catmull(g.jaw()[1:-1] + [(g.R - 1, g.ey), (g.L + 1, g.ey)], True))
        pen.line(g.jaw())
    if 'no_ears' not in flags:
        draw_ears(pen, g)
    if 'back' not in flags:
        hfn(pen, g)
    if bfn and not P.get('beard_owns_jaw'):
        bfn(pen, g)
    if not bfn and P['facial_hair'] in ('stubble', 'moustache', 'goatee'):
        draw_facial_hair(pen, g, P['facial_hair'])
    draw_age(pen, g)
    mood = {'worried': 'worried', 'surprised': 'raised'}.get(P['mouth'])
    draw_brows(pen, g, mood)
    draw_eyes(pen, g)
    draw_nose(pen, g)
    draw_mouth(pen, g)
    draw_glasses(pen, g)
    props = P.get('props') or []
    if P.get('prop_tag'):                 # fallback for crowded cards: clean portrait + icon
        for k in props[:1]: tag(pen, k)
    else:
        for k in props: PROPS[k](pen, g)
    return pen



# ------------------------------------------------------------------ stick figures (Jeff's user types)
def limb(pen, pts, w=W_LIMB):
    pen.line(pts, w=w, wob=WOB_LIMB)


def stick_body(pen, x, y, sc=1.0, arms=None, legs=None, lean=0.0, head=(0, 0), double_legs=True):
    """Jeff's stick person: solid oval head, solid tapered torso, thin wobbly limbs, doubled legs.
    (x, y) is the neck. arms/legs are lists of control-point lists. Returns hands and hip."""
    hx, hy = x + lean * .3 + head[0], y - 11 * sc + head[1]
    pen.fill(ellipse(hx, hy, 6.5 * sc, 8 * sc, 0, 360, 16), wob=.8)
    torso = [(x - 4 * sc, y), (x + 4 * sc, y), (x + 5 * sc + lean, y + 46 * sc), (x - 5 * sc + lean, y + 47 * sc)]
    pen.fill(torso, smooth=False, wob=.8)
    hip = (x + lean, y + 46 * sc)
    arms = arms or [[(x - 3 * sc, y + 4 * sc), (x - 11 * sc, y + 26 * sc), (x - 14 * sc, y + 44 * sc)],
                    [(x + 3 * sc, y + 4 * sc), (x + 11 * sc, y + 26 * sc), (x + 14 * sc, y + 44 * sc)]]
    legs = legs or [[(hip[0] - 3 * sc, hip[1]), (hip[0] - 5 * sc, hip[1] + 38 * sc), (hip[0] - 6 * sc, hip[1] + 74 * sc)],
                    [(hip[0] + 3 * sc, hip[1]), (hip[0] + 5 * sc, hip[1] + 38 * sc), (hip[0] + 6 * sc, hip[1] + 74 * sc)]]
    w = W_LIMB * max(.7, sc ** .5)
    for a in arms: limb(pen, a, w)
    for l in legs:
        limb(pen, l, w)
        if double_legs: limb(pen, [(p[0] + 1.8 * sc, p[1]) for p in l], w * .85)
    return {'hands': [a[-1] for a in arms], 'hip': hip, 'head': (hx, hy)}


# ------------------------------------------------------------------ stick poses (Jeff, area 4)
PW = 3.0   # prop outline width


def rr(x0, y0, x1, y1, r=2):
    pts = []
    for (cx, cy, a0) in ((x1 - r, y0 + r, 270), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        pts += ellipse(cx, cy, r, r, a0, a0 + 90, 3)
    return pts


def prop(pen, poly, style, white=(), smooth=False):
    """Outlined (A/C) or solid (B). 'white' = detail lines drawn white on solid, ink on outline."""
    pen.knock(poly=catmull(poly, True) if smooth else poly)
    if style == 'B':
        pen.fill(poly, smooth=smooth, wob=.2)
        for wl in white: pen.line(wl, w=1.8, color=PAPER, wob=0)
    else:
        pen.line(poly, w=PW, smooth=smooth, closed=True, overlap=.03, wob=.3)
        for wl in white: pen.line(wl, w=1.8, wob=0)


def ground(pen, x0, x1, y=172):
    pen.line([(x0, y), (x1, y + .5)], w=2.2, wob=.4)


# ---------------------------------------------------------------- poses
def pose_driver(style='A'):
    W = 150 if style == 'C' else 112
    p = Pen(W, 192, seed_of('driver' + style), wob=WOB_LIMB)
    x, y = 40, 72
    if style != 'C':   # seat
        p.line([(24, 64), (30, 120), (60, 121)], w=PW, wob=.4)
    stick_body(p, x, y, arms=[[(43, 76), (60, 90), (76, 90)], [(41, 76), (56, 94), (74, 96)]],
               legs=[[(39, 118), (66, 118), (70, 150)], [(43, 118), (70, 121), (75, 150)]])
    wheel = [(78 + 4.5 * math.cos(a) - 13 * math.sin(a) * .26, 92 + 13 * math.sin(a)) for a in [k / 12 * 2 * math.pi for k in range(12)]]
    if style == 'B':
        p.knock(path=catmull(wheel, True), r=3.6)
        p.line(wheel, w=5.0, closed=True, wob=.2)
    else:
        p.knock(path=catmull(wheel, True), r=2.6)
        p.line(wheel, w=PW, closed=True, wob=.3)
    p.line([(80, 100), (94, 116)], w=PW, wob=.3)
    if style == 'C':   # car body: door hides the lower body, figure seen through the window
        door = [(6, 98), (116, 98), (148, 106), (150, 146), (6, 148)]
        p.knock(poly=door)
        body = [(6, 148), (6, 98), (18, 92), (30, 46), (92, 44), (116, 98), (146, 104), (150, 140), (146, 148)]
        p.line(body, w=PW, wob=.3, smooth=False)
        p.line([(6, 98), (116, 98)], w=2.2, wob=.3)
        p.line([(56, 104), (56, 146)], w=2.0, wob=.3); p.line([(62, 108), (70, 108)], w=2.4, wob=0)
        for cx in (34, 120):
            wl = ellipse(cx, 150, 12, 12, 0, 360, 18); p.knock(poly=wl); p.line(wl, w=PW, closed=True, wob=.2)
            p.dot(cx, 150, 3, 3)
        ground(p, 0, 150, 162)
    return p


def pose_nurse(style='A'):
    W = 120 if style == 'C' else 92
    p = Pen(W, 192, seed_of('nurse' + style), wob=WOB_LIMB)
    x, y = 40, 48
    stick_body(p, x, y, arms=[[(37, 52), (29, 74), (26, 94)], [(43, 52), (58, 66), (50, 76)]])
    # stethoscope: a white line across the solid torso, ending in a small disc
    p.knock(path=catmull([(37, 49), (36, 60), (40, 66), (44, 60), (43, 49)]), r=1.1)
    p.knock(path=[(40, 66), (40, 72)], r=1.0)
    clip = [(44, 58), (64, 58), (64, 88), (44, 88)]
    prop(p, clip, style, white=[[(48, 70), (60, 70)], [(48, 76), (58, 76)], [(48, 82), (60, 82)]])
    cl = [(50, 55), (58, 55), (58, 61), (50, 61)]
    p.knock(poly=cl)
    p.fill(cl, smooth=False, wob=0) if style != 'B' else p.line(cl, w=1.8, color=INK, closed=True, smooth=False, wob=0)
    limb(p, [(56, 66), (52, 70), (48, 74)], W_LIMB)    # hand over the board
    if style == 'C':   # IV stand
        p.line([(96, 34), (96, 168)], w=PW, wob=.3)
        p.line([(84, 168), (108, 168)], w=PW, wob=.3)
        p.line([(90, 34), (102, 34)], w=PW, wob=.3)
        bag = [(86, 38), (94, 38), (94, 58), (90, 62), (86, 58)]
        p.line(bag, w=2.4, closed=True, smooth=False, wob=.2)
        p.line([(90, 62), (90, 74), (94, 90), (100, 112)], w=1.8, wob=.4)
    return p


def pose_shopper(style='A'):
    W = 120
    p = Pen(W, 192, seed_of('shopper' + style), wob=WOB_LIMB)
    x, y = 58, 48
    h = stick_body(p, x, y, lean=2, arms=[[(55, 52), (46, 72), (40, 92)], [(61, 52), (72, 72), (78, 90)]],
                   legs=[[(57, 94), (48, 130), (40, 166)], [(62, 94), (68, 130), (76, 164)]])
    for hx, hy, wd in ((40, 92, 15), (78, 90, 18)):
        bag = [(hx - wd / 2, hy + 8), (hx + wd / 2, hy + 8), (hx + wd / 2 + 2, hy + 32), (hx - wd / 2 - 2, hy + 32)]
        prop(p, bag, style, white=[[(hx - 3, hy + 20), (hx + 3, hy + 20)]] if wd > 16 else [])
        p.line(ellipse(hx, hy + 8, 4.5, 6, 180, 360, 8), w=2.2, wob=0)
    if style == 'C':   # shop awning behind
        aw = [(4, 26), (116, 26)]
        p.line([(4, 10), (116, 10)], w=PW, wob=.3)
        sc = [(4, 10)]
        for i in range(8):
            x0 = 4 + 14 * i; sc += [(x0 + 7, 20), (x0 + 14, 10)]
        p.line(sc, w=PW, wob=.2)
        p.line([(4, 10), (4, 2)], w=2.2, wob=.2); p.line([(116, 10), (116, 2)], w=2.2, wob=.2)
        p.line([(96, 60), (96, 170)], w=2.2, wob=.3); p.line([(96, 60), (118, 60)], w=2.2, wob=.3)   # shop door
        ground(p, 0, 120)
    return p


def pose_kiosk(style='A'):
    W = 120
    p = Pen(W, 192, seed_of('kiosk' + style), wob=WOB_LIMB)
    x, y = 40, 48
    stick_body(p, x, y, arms=[[(37, 52), (30, 74), (27, 94)], [(43, 52), (60, 62), (78, 66)]])
    box = [(76, 40), (106, 40), (106, 168), (76, 168)]
    scr = [(80, 48), (102, 48), (102, 80), (80, 80)]
    if style == 'B':
        p.knock(poly=box); p.fill(box, smooth=False, wob=.2)
        p.knock(poly=scr)
        p.line(scr, w=1.8, closed=True, smooth=False, wob=0)
        p.line([(84, 96), (98, 96)], w=2.2, color=PAPER, wob=0)
    else:
        prop(p, box, style); p.line(scr, w=2.4, closed=True, smooth=False, wob=.2)
        p.line([(84, 96), (98, 96)], w=2.4, wob=0)
    limb(p, [(70, 65), (79, 64), (82, 62)], W_LIMB)       # finger on the screen
    if style == 'C':
        tk = [(86, 97), (96, 97), (95, 112), (87, 112)]
        p.knock(poly=tk); p.line(tk, w=2.0, closed=True, smooth=False, wob=0)
        for yy in (102, 106): p.line([(88, yy), (94, yy)], w=1.2, wob=0)
        ground(p, 0, 120)
        p.line([(110, 30), (114, 24)], w=2, wob=0); p.line([(112, 36), (118, 34)], w=2, wob=0)   # beep
    return p


def pose_cane(style='A'):
    W = 120 if style == 'C' else 96
    p = Pen(W, 192, seed_of('cane' + style), wob=WOB_LIMB)
    x, y = 44, 58
    x, y = 50, 64
    stick_body(p, x, y, lean=-14, head=(9, 5),
               arms=[[(52, 68), (60, 84), (62, 96)], [(48, 68), (40, 84), (34, 92)]],
               legs=[[(34, 110), (40, 138), (34, 168)], [(38, 110), (48, 140), (48, 168)]])
    p.fill([(46, 64), (52, 64), (48, 76), (40, 82)], smooth=False, wob=.4)      # rounded upper back
    # torso leans forward: draw an extra wedge to round the back
    c = [(62, 96), (66, 170)]
    if style == 'B':
        p.knock(path=c, r=2.6); p.line(c, w=4.8, wob=.2)
    else:
        p.line(c, w=PW, wob=.2)
    p.line([(58, 98), (58, 92), (63, 89), (66, 93), (65, 98)], w=4.4 if style == 'B' else PW, wob=0)   # crook
    if style == 'C':   # bench
        p.line([(70, 140), (116, 140)], w=PW, wob=.3); p.line([(72, 126), (116, 126)], w=PW, wob=.3)
        p.line([(76, 140), (76, 168)], w=PW, wob=.3); p.line([(112, 140), (112, 168)], w=PW, wob=.3)
        ground(p, 0, 120)
    return p


def pose_teen(style='A'):
    W = 110
    p = Pen(W, 192, seed_of('teen' + style), wob=WOB_LIMB)
    x, y = 46, 52
    h = stick_body(p, x, y, sc=.92, lean=3, head=(2, 3),
                   arms=[[(43, 56), (40, 74), (48, 76)], [(49, 56), (58, 72), (52, 78)]],
                   legs=[[(47, 94), (40, 128), (40, 162)], [(52, 94), (58, 128), (54, 162)]])
    hx, hy = h['head']
    band = ellipse(hx, hy - 1, 10, 11, 200, 340, 10)
    p.knock(path=catmull(band), r=2.2); p.line(band, w=2.6, wob=0)
    for s in (-1, 1):
        if True:   # small props: solid, separated from the head by a white gap
            big = ellipse(hx + s * 9, hy + 2, 4.4, 6, 0, 360, 12)
            p.knock(poly=ellipse(hx + s * 9, hy + 2, 5.6, 7.2, 0, 360, 12)); p.fill(big, wob=0)
        else:
            p.knock(poly=cup); p.line(cup, w=2.2, closed=True, wob=0)
    ph = [(44, 70), (52, 70), (52, 80), (44, 80)]
    prop(p, ph, 'B')
    if style == 'C':   # music notes
        for nx, ny, s in ((76, 26, 1), (90, 44, .8), (70, 10, .7)):
            p.dot(nx, ny + 10 * s, 2.6 * s, 2.0 * s, rot=-20)
            p.line([(nx + 2.2 * s, ny + 10 * s), (nx + 2.2 * s, ny), (nx + 7 * s, ny + 2 * s)], w=2.0, wob=0, smooth=False)
        ground(p, 10, 100)
    return p


def pose_group(style='A'):
    W = 130
    p = Pen(W, 192, seed_of('group' + style), wob=WOB_LIMB)
    if False:      # (one clump, like Jeff's crowd - not chosen)
        xs = [(46, 52, .95), (64, 46, 1.05), (84, 54, .9)]
        for x, y, sc in xs:
            stick_body(p, x, y, sc=sc, arms=[[(x - 3, y + 4), (x - 8, y + 24), (x - 9, y + 40)], [(x + 3, y + 4), (x + 8, y + 24), (x + 9, y + 40)]])
        limb(p, [(43, 56), (30, 70), (24, 62)]); limb(p, [(87, 58), (100, 74), (106, 66)])
    else:
        xs = [(30, 54, .92), (64, 46, 1.05), (98, 52, .95)]
        for i, (x, y, sc) in enumerate(xs):
            arms = [[(x - 3, y + 4), (x - 11 * sc, y + 26), (x - 14 * sc, y + 44)], [(x + 3, y + 4), (x + 11 * sc, y + 26), (x + 14 * sc, y + 44)]]
            if i == 1: arms[0] = [(x - 3, y + 4), (x - 14, y + 16), (x - 26, y + 14)]; arms[1] = [(x + 3, y + 4), (x + 14, y + 16), (x + 26, y + 16)]
            if i == 0: arms[1] = [(x + 3, y + 4), (x + 12, y + 14), (x + 20, y + 4)]
            stick_body(p, x, y, sc=sc, arms=arms)
        if style == 'C':
            bub = ellipse(64, 14, 15, 9, 0, 360, 18)
            p.line(bub, w=2.4, closed=True, wob=.2); p.line([(60, 22), (58, 30)], w=2.2, wob=0)
            for dx in (-6, 0, 6): p.dot(64 + dx, 14, 1.5, 1.5)
            ground(p, 4, 126)
    return p


def pose_stroller(style='A'):
    W = 130
    p = Pen(W, 192, seed_of('stroller' + style), wob=WOB_LIMB)
    x, y = 40, 52
    stick_body(p, x, y, lean=5, arms=[[(43, 56), (60, 70), (74, 74)], [(41, 56), (58, 74), (72, 78)]],
               legs=[[(43, 98), (36, 132), (28, 168)], [(47, 98), (56, 132), (60, 166)]])
    p.line([(74, 74), (86, 112)], w=PW, wob=.2)                        # handle
    bask = [(84, 108), (122, 108), (118, 130), (90, 132)]
    hood = [(100, 108), (102, 90), (118, 88), (124, 100), (122, 108)]
    prop(p, bask + [(84, 108)], style, smooth=False)
    prop(p, hood, style, smooth=True)
    for wx in (92, 116):
        wl = ellipse(wx, 150, 8, 8, 0, 360, 14)
        p.knock(poly=wl)
        if style == 'B': p.fill(wl, wob=0); p.knock(poly=ellipse(wx, 150, 2.2, 2.2, 0, 360, 8))
        else: p.line(wl, w=2.6, closed=True, wob=0)
    p.line([(96, 132), (92, 142)], w=2.4, wob=0); p.line([(112, 132), (116, 142)], w=2.4, wob=0)
    if style == 'C':
        ground(p, 0, 130, 158)
        p.line([(104, 30), (100, 80), (110, 90)], w=1.6, wob=.5)       # balloon on a string
        bl = ellipse(104, 22, 7, 9, 0, 360, 14); p.line(bl, w=2.6, closed=True, wob=.2)
    return p




def pose_wheelchair(style='A'):
    p = Pen(120, 192, seed_of('wheelchair' + style), wob=WOB_LIMB)
    stick_body(p, 46, 84, arms=[[(49, 88), (60, 104), (64, 118)], [(44, 88), (54, 106), (58, 120)]],
               legs=[[(44, 130), (70, 132), (74, 162)], [(48, 131), (74, 134), (80, 162)]])
    wl = ellipse(48, 152, 22, 22, 0, 360, 30)
    p.knock(path=catmull(wl, True), r=2.4)
    p.line(wl, w=PW, closed=True, wob=.15); p.dot(48, 152, 3, 3)
    p.line([(30, 132), (68, 132), (86, 164)], w=PW, wob=.3)                  # seat and footrest
    p.line([(30, 132), (26, 92), (18, 88)], w=PW, wob=.3)                    # back + push handle
    c = ellipse(90, 168, 5, 5, 0, 360, 10); p.knock(poly=c); p.fill(c, wob=0)   # caster (small: solid)
    return p


def pose_courier(style='A'):
    p = Pen(110, 192, seed_of('courier' + style), wob=WOB_LIMB)
    stick_body(p, 40, 48, lean=2, arms=[[(37, 52), (44, 70), (58, 72)], [(43, 52), (54, 64), (64, 64)]],
               legs=[[(39, 94), (30, 130), (22, 166)], [(44, 94), (50, 130), (58, 164)]])
    p.knock(path=[(36, 50), (50, 92)], r=1.2)                                 # bag strap: white line across the torso
    bag = [(24, 86), (40, 86), (40, 100), (24, 100)]
    prop(p, bag, 'A')
    box = [(52, 52), (86, 52), (86, 80), (52, 80)]
    prop(p, box, 'A', white=[[(69, 52), (69, 80)], [(52, 66), (86, 66)]])
    lab = [(73, 70), (83, 70), (83, 77), (73, 77)]
    p.fill(lab, smooth=False, wob=0)                                          # shipping label (small: solid)
    limb(p, [(54, 66), (60, 70), (62, 74)])
    return p


def pose_desk(style='A'):
    p = Pen(130, 192, seed_of('desk' + style), wob=WOB_LIMB)
    stick_body(p, 40, 62, arms=[[(43, 68), (58, 86), (76, 92)], [(38, 68), (52, 88), (72, 96)]],
               legs=[[(38, 108), (62, 110), (64, 150)], [(42, 109), (66, 112), (70, 150)]])
    p.line([(28, 112), (48, 112)], w=PW, wob=.3); p.line([(36, 112), (34, 152)], w=PW, wob=.3)    # chair
    p.line([(24, 56), (28, 112)], w=PW, wob=.3)
    p.line([(64, 98), (128, 98)], w=PW, wob=.3); p.line([(122, 98), (122, 152)], w=PW, wob=.3)     # desk
    mon = [(86, 60), (120, 60), (120, 86), (86, 86)]
    prop(p, mon, 'A'); p.line([(103, 86), (103, 98)], w=PW, wob=0); p.line([(96, 98), (110, 98)], w=PW, wob=0)
    kb = [(72, 94), (90, 94), (90, 97), (72, 97)]
    p.knock(poly=kb); p.fill(kb, smooth=False, wob=0)                         # keyboard (small: solid)
    return p


def _arms(x, y, l, r):
    return [[(x - 3, y + 4)] + l, [(x + 3, y + 4)] + r]


def _simple(name, arms, legs=None, lean=0, W=90, x=45, extras=None):
    def f(style='A'):
        p = Pen(W, 192, seed_of(name + style), wob=WOB_LIMB)
        h = stick_body(p, x, 48, arms=arms, legs=legs, lean=lean)
        if extras: extras(p, h)
        return p
    return f


def _phone_at_ear(p, h):
    ph = [(53, 24), (60, 24), (60, 38), (53, 38)]; p.knock(poly=ph); p.fill(ph, smooth=False, wob=0)


def _speed(p, h):
    for yy in (70, 90, 110): p.line([(4, yy), (18, yy)], w=2.2, wob=.3)


STICK_POSES = {
    'standing':     _simple('standing', None),
    'walking':      _simple('walking', [[(42, 52), (35, 72), (29, 90)], [(48, 52), (56, 72), (64, 86)]],
                            [[(44, 94), (35, 130), (27, 166)], [(49, 94), (55, 130), (63, 164)]], lean=2),
    'running':      _simple('running', [[(50, 54), (36, 64), (30, 82)], [(56, 54), (70, 66), (80, 56)]],
                            [[(54, 96), (34, 120), (22, 150)], [(58, 96), (78, 124), (70, 160)]], lean=6, W=110, x=52, extras=_speed),
    'waving':       _simple('waving', [[(42, 52), (34, 74), (30, 94)], [(48, 52), (62, 46), (66, 22)]]),
    'cheering':     _simple('cheering', [[(42, 52), (30, 34), (24, 10)], [(48, 52), (60, 34), (66, 10)]]),
    'pointing':     _simple('pointing', [[(42, 52), (35, 74), (31, 94)], [(48, 52), (70, 50), (94, 44)]], W=100),
    'shrugging':    _simple('shrugging', [[(41, 52), (26, 62), (16, 44)], [(49, 52), (64, 62), (74, 44)]]),
    'thinking':     _simple('thinking', [[(42, 52), (34, 74), (30, 94)], [(48, 52), (56, 70), (50, 42)]]),
    'on-phone':     _simple('on-phone', [[(42, 52), (35, 74), (31, 94)], [(48, 52), (60, 62), (56, 40)]], extras=_phone_at_ear),
    'carrying-box': pose_courier,
    'driver':       pose_driver, 'nurse': pose_nurse, 'shopper': pose_shopper, 'kiosk': pose_kiosk,
    'cane':         pose_cane, 'teen-headphones': pose_teen, 'group': pose_group, 'stroller': pose_stroller,
    'wheelchair':   pose_wheelchair, 'courier': pose_courier, 'desk': pose_desk,
}
STICK_CONTEXT = {'driver', 'nurse'}     # roles that need one bit of context to read


def _stick_prop(p, kind, hand):
    x, y = hand
    if kind == 'phone':
        ph = [(x - 3.5, y - 6), (x + 3.5, y - 6), (x + 3.5, y + 6), (x - 3.5, y + 6)]; p.knock(poly=ph); p.fill(ph, smooth=False, wob=0)
    if kind == 'coffee':
        cup = [(x - 5, y - 10), (x + 5, y - 10), (x + 4, y + 4), (x - 4, y + 4)]
        prop(p, cup, 'A'); p.line([(x - 1, y - 13), (x - 2, y - 17), (x, y - 20)], w=1.6, wob=0)
    if kind == 'bag':
        bag = [(x - 8, y + 8), (x + 8, y + 8), (x + 10, y + 32), (x - 10, y + 32)]
        prop(p, bag, 'A'); p.line(ellipse(x, y + 8, 4.5, 6, 180, 360, 8), w=2.2, wob=0)




# ------------------------------------------------------------------ optional alternative style: X2 mid-century flat
X2 = dict(bg="#efe6d2", disc="#ecc77a", teal="#2f7d78", mustard="#e2a33a", coral="#d8613f", ink="#22282c",
          grey="#bdb6a6", skins=["#f0caa6", "#dba67c", "#b07a52", "#7d5237"])
X2_OFF = (1.8, -1.1)     # the ink line prints slightly off-register


def _x2_line(p, pts, w=1.8, smooth=True):
    ox, oy = X2_OFF
    p.line([(x + ox, y + oy) for x, y in pts], w=w, wob=0, smooth=smooth, color=X2['ink'])


def _x2_fill(p, pts, c, smooth=True):
    p.fill(pts, smooth=smooth, color=c, wob=0)


def x2_face_pen(hair='bob', facial_hair=None, glasses=False, age='adult', expression='smile', skin=0, shirt='teal', props=(), seed=0):
    """Mid-century flat portrait: flat shapes, small palette, no outlines round shapes, thin off-register ink."""
    p = Pen(120, 132, seed, wob=0); r = random.Random(seed)
    S = X2['skins'][skin % 4]; H = X2['grey'] if age == 'older' else X2['ink']
    _x2_fill(p, [(0, 0), (120, 0), (120, 132), (0, 132)], X2['bg'], smooth=False)
    _x2_fill(p, ellipse(60, 58, 44, 44, 0, 360, 40), X2['disc'])
    if hair == 'headscarf':
        _x2_fill(p, [(14, 132), (24, 104), (30, 60), (40, 24), (60, 14), (80, 24), (90, 60), (96, 104), (106, 132)], X2['coral'])
    else:
        _x2_fill(p, [(14, 132), (22, 108), (46, 100), (74, 100), (98, 108), (106, 132)], X2[shirt], smooth=False)
        _x2_fill(p, [(52, 84), (68, 84), (68, 103), (60, 109), (52, 103)], S, smooth=False)
    cy, rx, ry = 62, 22, 27
    if hair == 'bob':
        _x2_fill(p, [(30, 92), (28, 54), (36, 34), (60, 26), (84, 34), (92, 54), (90, 92), (78, 94), (42, 94)], H)
    if hair == 'curly':
        _x2_fill(p, ellipse(60, 50, 37, 31, 0, 360, 40), H)
    face = ellipse(60, cy, rx, ry, 0, 360, 36) if hair != 'headscarf' else ellipse(60, 60, 18, 23, 0, 360, 30)
    _x2_fill(p, face, S)
    if hair == 'bob':
        _x2_fill(p, [(37, 52), (40, 38), (52, 32), (66, 32), (80, 38), (83, 52), (70, 48), (60, 44), (50, 48)], H)
    if hair in ('short', 'older'):
        _x2_fill(p, [(37, 54), (38, 40), (48, 32), (60, 30), (74, 32), (83, 42), (83, 54), (78, 46), (64, 42), (48, 43), (42, 48)], H)
    if hair == 'spiky':
        sp = [(36, 56), (36, 44)]
        for i in range(7):
            x = 38 + 44 * (i + .5) / 7; sp += [(x, 22 + r.uniform(-3, 3)), (x + 3, 40)]
        sp += [(84, 44), (84, 56), (78, 46), (42, 46)]
        _x2_fill(p, sp, H, smooth=False)
    if hair == 'curly':
        _x2_fill(p, [(38, 50), (44, 36), (60, 32), (76, 36), (82, 50), (72, 44), (60, 46), (48, 44)], H)
    if hair == 'headscarf':
        _x2_line(p, [(64, 84), (72, 96), (78, 114)], 1.6)
    if age == 'older':
        _x2_line(p, [(46, 52), (52, 51)], 1.2); _x2_line(p, [(68, 51), (74, 52)], 1.2)
    ey = cy - 2 if hair != 'headscarf' else 57
    ed = 9 if hair != 'headscarf' else 7.5
    if facial_hair == 'full':
        _x2_fill(p, [(38, 64), (40, 80), (50, 92), (60, 96), (70, 92), (80, 80), (82, 64), (72, 74), (60, 72), (48, 74)], H)
    for s in (-1, 1):
        _x2_fill(p, ellipse(60 + s * ed + X2_OFF[0], ey + X2_OFF[1], 1.9, 2.6, 0, 360, 10), X2['ink'], smooth=False)
        _x2_line(p, [(60 + s * (ed - 4), ey - 7), (60 + s * (ed + 3.5), ey - 7.5)], 2.2)
        if glasses:
            _x2_line(p, ellipse(60 + s * ed, ey, 6.5, 5.5, 0, 360, 16), 1.6)
    if glasses:
        _x2_line(p, [(60 - ed + 6.5, ey - 1), (60 + ed - 6.5, ey - 1)], 1.6)
    nb = ey + 12
    _x2_line(p, [(61, ey - 3), (63, nb - 1), (59, nb)], 1.8)
    my = ey + 19 if hair != 'headscarf' else ey + 16
    if expression == 'braces':
        _x2_fill(p, [(50, my - 2), (70, my - 2), (66, my + 6), (54, my + 6)], X2['ink'], smooth=False)
        _x2_fill(p, [(52, my - 1), (68, my - 1), (67, my + 2), (53, my + 2)], "#ffffff", smooth=False)
        _x2_line(p, [(52, my + .5), (68, my + .5)], 1.0, smooth=False)
    else:
        _x2_fill(p, [(52, my), (68, my - 1), (60, my + 5)], X2['coral'], smooth=False)
        if facial_hair == 'full':
            _x2_line(p, [(52, my - 2), (60, my - 3), (68, my - 2)], 2.4)
    for s in (-1, 1):
        _x2_fill(p, ellipse(60 + s * 13, ey + 11, 3.2, 2.2, 0, 360, 10), X2['coral'] if skin < 2 else X2['mustard'])
    if 'coffee' in props:
        _x2_fill(p, [(68, 104), (88, 104), (87, 128), (69, 128)], X2['coral'], smooth=False)
        _x2_line(p, [(88, 108), (95, 110), (95, 118), (87, 120)], 2.0)
        _x2_fill(p, [(62, 112), (72, 112), (72, 126), (62, 126)], S, smooth=False)
        for x in (74, 81): _x2_line(p, [(x, 100), (x - 2, 95), (x + 1, 90)], 1.4)
    return p


def x2_stick_pen(pose='nurse', skin=0, seed=0):
    p = Pen(110, 192, seed, wob=0); S = X2['skins'][skin % 4]
    _x2_fill(p, [(0, 0), (110, 0), (110, 192), (0, 192)], X2['bg'], smooth=False)
    _x2_fill(p, ellipse(55, 96, 44, 44, 0, 360, 40), X2['disc'])
    _x2_fill(p, ellipse(50, 38, 9, 11, 0, 360, 20), S)
    _x2_fill(p, ellipse(50, 33, 9.5, 7, 180, 360, 12) + [(59, 36), (41, 36)], X2['ink'])
    _x2_fill(p, [(42, 52), (58, 52), (62, 110), (38, 110)], X2['teal'] if pose == 'nurse' else X2['coral'], smooth=False)
    for leg in ([(44, 110), (40, 170)], [(56, 110), (60, 170)]):
        _x2_line(p, leg, 3.4, smooth=False)
    if pose == 'nurse':
        _x2_line(p, [(42, 56), (32, 98)], 3.4, smooth=False); _x2_line(p, [(58, 56), (70, 72), (64, 80)], 3.4, smooth=False)
        _x2_fill(p, [(58, 62), (78, 60), (80, 90), (60, 92)], X2['mustard'], smooth=False)
        for yy in (70, 76, 82): _x2_line(p, [(64, yy), (75, yy - 1)], 1.2, smooth=False)
    if pose == 'shopper':
        for hx, s in ((30, -1), (72, 1)):
            _x2_line(p, [(50 + s * 8, 56), (hx, 96)], 3.4, smooth=False)
            _x2_fill(p, [(hx - 9, 100), (hx + 9, 100), (hx + 10, 126), (hx - 10, 126)], X2['mustard'] if s < 0 else X2['teal'], smooth=False)
            _x2_line(p, ellipse(hx, 100, 4.5, 6, 180, 360, 8), 1.6)
    return p


def x2_face(**kw):
    return x2_face_pen(**kw).svg()


# ------------------------------------------------------------------ likeness from a description (Jeff, area 1)
TESTS = [
    ("round-curly-glasses", "Round, wide face; big curly hair; round glasses; wide open grin.",
     dict(face_width='wide', face_length='short', face_shape='round', hair='curly', hair_volume='big', hair_color='dark',
          glasses='round', mouth='wide', expression='grin', collar='crew')),
    ("long-shaved-beard", "Long face; shaved head; full dark beard; heavy straight brows; long nose; serious.",
     dict(face_width='narrow', face_length='long', face_shape='square', hair='shaved', facial_hair='full', hair_color='dark',
          brows='thick-straight', nose='long', expression='flat', collar='crew')),
    ("narrow-bangs", "Narrow face, pointed chin; long straight dark hair with heavy bangs; close-set eyes; small mouth, slight smile.",
     dict(face_width='narrow', face_shape='heart', hair='long-bangs', hair_color='dark', eyes='close-set',
          mouth='small', expression='smile', collar='v')),
    ("older-receding-moustache", "Older man; receding grey hair; bushy brows; big ears; hooded eyes; long nose; moustache; shirt and tie.",
     dict(age='older', hair='receding', hair_color='grey', brows='bushy', ears='big', eyes='hooded', nose='long',
          facial_hair='moustache', expression='smile', collar='tie', face_length='long')),
    ("teen-spiky-braces", "Teen; spiky hair; big eyes; button nose; braces grin; hoodie.",
     dict(age='teen', hair='spiky', hair_color='dark', eyes='large', nose='button', expression='braces', face_shape='round',
          collar='hoodie')),
]

# numeric deviations a feature word implies (-1..+1, 0 = average)
WORDS = {
    'face_width': {'narrow': -1, 'wide': 1},
    'face_length': {'short': -1, 'long': 1},
    'eyes_size': {'small': -1, 'large': 1},
    'eyes_spacing': {'close-set': -1, 'wide-set': 1},
    'nose_length': {'short': -1, 'long': 1, 'button': -1},
    'nose_width': {'broad': 1, 'narrow': -1},
    'mouth_width': {'small': -1, 'wide': 1},
    'brow_weight': {'thin': -1, 'thick': 1, 'thick-straight': 1, 'bushy': 1.3},
    'ears': {'small': -.5, 'big': 1},
    'hair_volume': {'flat': -1, 'big': 1},
}


def deviations(f):
    d = {}
    d['face_width'] = WORDS['face_width'].get(f.get('face_width'), 0)
    d['face_length'] = WORDS['face_length'].get(f.get('face_length'), 0)
    d['eyes_size'] = WORDS['eyes_size'].get(f.get('eyes'), 0)
    d['eyes_spacing'] = WORDS['eyes_spacing'].get(f.get('eyes'), 0)
    d['nose_length'] = WORDS['nose_length'].get(f.get('nose'), 0)
    d['nose_width'] = WORDS['nose_width'].get(f.get('nose'), 0)
    d['mouth_width'] = WORDS['mouth_width'].get(f.get('mouth'), 0)
    d['brow_weight'] = WORDS['brow_weight'].get(f.get('brows'), 0)
    d['ears'] = WORDS['ears'].get(f.get('ears'), 0)
    d['hair_volume'] = WORDS['hair_volume'].get(f.get('hair_volume'), 0)
    return d


# how much a categorical choice stands out (for ranking)
CATEGORICAL = {
    'hair': {'curly': 1.2, 'shaved': .9, 'long-bangs': 1.0, 'receding': 1.0, 'spiky': 1.1, 'bald': 1.1},
    'facial_hair': {'full': 1.3, 'big': 1.5, 'moustache': 1.1, 'goatee': 1.0, 'stubble': .5},
    'glasses': {'round': 1.0, 'square': .9, 'thick': 1.2},
    'expression': {'braces': 1.25, 'grin': .6, 'laugh': .7, 'flat': .3, 'smirk': .5},
}


def base_params(f, dv):
    """Shared translation of categorical words into template params."""
    P = {}
    P['hair'] = f.get('hair', 'short')
    P['hair_tone'] = {'dark': 1.0, 'medium': .7, 'light': 0, 'blond': 0, 'grey': 0, 'white': 0, 'red': .5}.get(f.get('hair_color', 'medium'), .7)
    P['jaw'] = {'round': 'round', 'square': 'square', 'heart': 'heart'}.get(f.get('face_shape'), 'oval')
    P['facial_hair'] = f.get('facial_hair')
    P['glasses'] = f.get('glasses') or None
    P['collar'] = f.get('collar', 'v')
    P['age'] = f.get('age', 'adult')
    P['mouth'] = f.get('expression', 'smile')
    e = f.get('eyes')
    P['eye'] = {'hooded': 'hooded', 'narrow': 'narrow', 'smiling': 'smiling', 'large': 'round'}.get(e, 'oval')
    b = f.get('brows')
    P['brow'] = {'thick-straight': 'straight', 'straight': 'straight', 'arched': 'arched', 'bushy': 'bushy', 'thick': 'thick'}.get(b, 'curved')
    n = f.get('nose')
    P['nose'] = {'button': 'button', 'pointed': 'pointed', 'hooked': 'hooked', 'broad': 'broad', 'short': 'short'}.get(n, 'long')
    if P['age'] == 'teen':
        P['nw'] = 6.8
    return P


def sizes(dv, k=1.0):
    """Approach A/B knobs: deviations scale feature *sizes*."""
    g = lambda key: max(-1.9, min(1.9, dv.get(key, 0) * k.get(key, 1) if isinstance(k, dict) else dv.get(key, 0) * k))
    return dict(fw=20 + 3.0 * g('face_width'), chin=94 + 5 * g('face_length'), eye_s=1 + .22 * g('eyes_size'),
                ed=9 + 1.6 * g('eyes_spacing'), nose_l=1 + .18 * g('nose_length'), nose_w=1 + .3 * g('nose_width'),
                mouth_w=1 + .2 * g('mouth_width'), brow_w=W_FEATURE + .9 * g('brow_weight'),
                ears=1 + .35 * g('ears'), hair_vol=.6 * g('hair_volume'))


def rank(f, dv):
    sc = {k: abs(v) for k, v in dv.items() if v}
    for key, table in CATEGORICAL.items():
        val = f.get(key)
        if val in table:
            sc['cat:' + key] = table[val]
    return sorted(sc, key=lambda k: -sc[k])


def young(P):
    """Teens and kids: bigger eyes, shorter face, higher forehead."""
    k = {'teen': 1.0, 'kid': 1.8}.get(P.get('age'))
    if not k:
        return
    P['chin'] = P.get('chin', 94) - 4 * k
    P['eye_s'] = P.get('eye_s', 1) * (1 + .14 * k)
    P['ey'] = 60 + 1.5 * k
    P['hl'] = P['ey'] - 17 - 2 * k
    P['nw'] = 7.2 - .5 * k


def scores(f, dv):
    sc = {k: abs(v) for k, v in dv.items() if v}
    for key, table in CATEGORICAL.items():
        if f.get(key) in table:
            sc['cat:' + key] = table[f.get(key)]
    return sc


def pick(f):
    """Which approach suits this face: 'B' when one categorical trait clearly dominates,
    'A' when the face is about several modest differences, 'both' when it's a toss-up."""
    sc = scores(f, deviations(f))
    cat = max([v for k, v in sc.items() if k.startswith('cat:')] or [0])
    num = max([v for k, v in sc.items() if not k.startswith('cat:')] or [0])
    if cat >= 1.15 and cat - num >= .2:
        return 'B'
    if cat < .9:
        return 'A'
    return 'both'


def likeness_pens(features, approach='auto', seed=1):
    """Returns a list of (label, Pen): one face, or A and B side by side when unsure."""
    ch = pick(features) if approach == 'auto' else approach
    out = []
    if ch in ('A', 'both'): out.append(('A', _approach_A(features, seed)[0]))
    if ch in ('B', 'both'): out.append(('B', _approach_B(features, seed)[0]))
    return out


# ---------------------------------------------------------------- A
def _approach_A(f, seed=1):
    dv = deviations(f); P = base_params(f, dv)
    top = [k for k in rank(f, dv) if not k.startswith('cat:')][:3]
    P.update(sizes(dv, {k: 1.3 for k in top}))
    young(P)
    return build_face(P, seed=seed), top


# ---------------------------------------------------------------- B
def _approach_B(f, seed=1):
    dv = deviations(f); P = base_params(f, dv)
    top = rank(f, dv)[:2]
    keep = {k: 2.0 for k in top if not k.startswith('cat:')}
    dv2 = {k: (v if k in keep else 0) for k, v in dv.items()}       # simplify the rest
    P.update(sizes(dv2, keep))
    for k in top:                                                    # boost the big categorical idea
        if k == 'cat:hair':
            P['hair_vol'] = P.get('hair_vol', 0) + .8
        if k == 'cat:facial_hair':
            P['beard_l'] = 1.7
        if k == 'cat:glasses':
            P.update(glasses_s=1.3, glasses_w=3.2)
        if k == 'cat:expression':
            P['mouth_w'] = 1.35
    if 'brow_weight' not in top and P['brow'] in ('bushy', 'thick'):
        P['brow'] = 'straight' if f.get('brows') == 'thick-straight' else 'curved'
    if not any(k == 'eyes_size' or k == 'eyes_spacing' for k in top):
        P['eye'] = 'oval' if P['eye'] in ('round',) else P['eye']
    if 'ears' not in top:
        P['ears'] = 1.0
    young(P)
    return build_face(P, seed=seed), top




# ------------------------------------------------------------------ public API
HAIR_AUTO = ['bob', 'long', 'short', 'curly', 'long-bangs', 'spiky', 'box-braids', 'headscarf', 'receding', 'bald']


def _seed(name, seed):
    return seed_of(name) if seed is None else seed


def profile_face_pen(name, hair='auto', expression='smile', glasses=False, facial_hair=None, props=(), seed=None,
                     collar='v', prop_tag=False, **features):
    """A profile picture (head and shoulders) in the house pen style. Returns the Pen.
    hair: a name in HAIR, or 'auto' (stable pick from the name). expression: smile | grin | braces | laugh |
    flat | smirk | worried | surprised. glasses: False | 'round' | 'square' (True = 'square').
    facial_hair: None | stubble | moustache | goatee | full | big. props: any of PROPS (headset, phone, coffee,
    laptop, badge, wave, point, fist). prop_tag=True draws the first prop as a corner icon instead
    (for small, crowded cards). Extra keyword features (fw, chin, jaw, ed, eye, brow, nose, hair_tone,
    age, ...) override DEFAULTS directly."""
    s = _seed(name, seed)
    if hair == 'auto':
        hair = HAIR_AUTO[s % len(HAIR_AUTO)]
    P = dict(hair=hair, mouth=expression, glasses=('square' if glasses is True else glasses) or None,
             facial_hair=facial_hair, props=list(props), collar=collar, prop_tag=prop_tag)
    P.update(features)
    return build_face(P, seed=s)


def profile_face(name, **kw):
    """SVG string of profile_face_pen(...)."""
    return profile_face_pen(name, **kw).svg()


def likeness(features, seed=None, approach='auto'):
    """A recognisable sketch from a feature description (dict; see TESTS for examples).
    approach: 'A' (house face, mild push on the 3 most distinctive measurements), 'B' (one bold trait,
    the rest simplified), or 'auto' (picks per face; when it's a toss-up the SVG shows A and B side by side,
    labelled, so a person can choose). Returns an SVG string."""
    s = _seed(json.dumps(features, sort_keys=True), seed)
    pens = likeness_pens(features, approach, s)
    if len(pens) == 1:
        return pens[0][1].svg()
    inner = "".join(f'<g transform="translate({i * 124},0)">{p.svg(px=1)[p.svg(px=1).index(">") + 1:-6]}'
                    f'<text x="4" y="12" font-family="Helvetica,Arial" font-weight="bold" font-size="11">{lab}</text></g>'
                    for i, (lab, p) in enumerate(pens))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {124 * len(pens) - 4} 132" width="{372 * len(pens) - 12}" height="396">{inner}</svg>'


def stick_pen(name, pose='standing', props=(), seed=None, context=None):
    """A user-type stick figure in Jeff's style. pose: any key of STICK_POSES. props (for simple poses):
    phone | coffee | bag, held in the right hand. context: None = automatic (one piece of context only for
    roles that need it: driver, nurse), True/False to force. Returns the Pen."""
    style = 'C' if (context if context is not None else pose in STICK_CONTEXT) else 'A'
    p = STICK_POSES[pose](style)
    if props:
        hand = {'standing': (59, 92), 'walking': (64, 86), 'thinking': (50, 42)}.get(pose, (59, 92))
        for k in props: _stick_prop(p, k, hand)
    return p


def stick(name, **kw):
    """SVG string of stick_pen(...)."""
    return stick_pen(name, **kw).svg()


def x2_stick(pose='nurse', **kw):
    """Optional alternative style (mid-century flat) stick figure. pose: nurse | shopper."""
    return x2_stick_pen(pose, **kw).svg()


def everything():
    """(section, [(label, Pen or svg)]) for the contact sheet."""
    faces = [(h, profile_face_pen(h, hair=h, seed=seed_of(h))) for h in HAIR]
    faces += [(f"beard: {b}", profile_face_pen(b, hair='short', facial_hair=b, expression='flat' if b in ('full', 'big') else 'smile'))
              for b in ('stubble', 'moustache', 'goatee', 'full', 'big')]
    faces += [(f"prop: {k}", profile_face_pen(k, hair=['bob', 'long', 'short', 'curly', 'box-braids', 'bob', 'spiky', 'short'][i], props=[k],
                                              glasses='square' if k == 'coffee' else False))
              for i, k in enumerate(PROPS)]
    faces += [("prop tag fallback", profile_face_pen('tag', hair='long', props=['phone'], prop_tag=True))]
    sticks = [(n, stick_pen(n, pose=n)) for n in STICK_POSES]
    sticks += [("standing + coffee", stick_pen('c', pose='standing', props=['coffee'])), ("walking + bag", stick_pen('b', pose='walking', props=['bag']))]
    tests = [(k, likeness(f, seed=seed_of(k))) for k, d, f in TESTS]
    x2 = [(n, x2_face_pen(seed=i, **kw)) for i, (n, kw) in enumerate([
        ("X2 bob", dict(hair='bob')), ("X2 beard", dict(hair='short', facial_hair='full', skin=2, shirt='coral')),
        ("X2 headscarf", dict(hair='headscarf', skin=1)), ("X2 older", dict(hair='older', age='older', glasses=True, shirt='mustard')),
        ("X2 teen", dict(hair='spiky', expression='braces', skin=3)), ("X2 coffee", dict(hair='curly', skin=1, props=('coffee',)))])]
    x2 += [("X2 nurse", x2_stick_pen('nurse', skin=2)), ("X2 shopper", x2_stick_pen('shopper'))]
    return [("Profile faces (house pen style)", faces), ("User types: stick figures", sticks),
            ("Likeness from descriptions (A/B side by side when unsure)", tests), ("Optional alternative: X2 mid-century flat", x2)]


# ---------------------------------------------------------------- organizations: a building that reflects their size
BUILDING_SIZES = ("small", "medium", "large", "mixed")
BUILDING_STYLES = ("outline", "windows", "shaded")
BASE = 104             # where the ground is


def _block(p, x, w, h, cols, rows, style, door=True, roof=None):
    """One building standing on the ground: x = left edge, w x h, a grid of windows, maybe a door and a roof."""
    top = BASE - h
    box = [(x, BASE), (x, top), (x + w, top), (x + w, BASE)]
    p.knock(poly=box + [box[0]])
    if style == "shaded":                       # a side wall in loose grey scribble
        d = min(12, w * .3)
        side = [(x + w, BASE), (x + w, top), (x + w + d, top - d * .55), (x + w + d, BASE - 2)]
        p.knock(poly=side + [side[0]])
        p.shade(side + [side[0]], gap=3.4)
        p.line(side[1:], w=2.2, smooth=False, wob=.5)
        p.line([(x, top), (x + d, top - d * .55), (x + w + d, top - d * .55)], w=2.2, smooth=False, wob=.5)
    p.line(box, w=2.9, smooth=False, wob=.7)
    if roof == "awning":
        y = top + 8
        p.line([(x - 4, y + 9), (x + 1, y), (x + w - 1, y), (x + w + 4, y + 9)], w=2.4, smooth=False, wob=.4)
        n = max(3, int(w // 11)); step = (w + 8) / n
        for i in range(n):
            a = x - 4 + i * step
            p.line([(a, y + 9), (a + step / 2, y + 14), (a + step, y + 9)], w=2.2, wob=.2)
    elif roof == "antenna":
        p.line([(x + w * .35, top), (x + w * .35, top - 13)], w=2.4, wob=.4)
        p.dot(x + w * .35, top - 14, 1.9, 1.9)
    elif roof == "step":
        p.line([(x + w * .22, top), (x + w * .22, top - 8), (x + w * .78, top - 8), (x + w * .78, top)], w=2.5, smooth=False, wob=.5)
    dh = min(20, h * .3) if door else 0
    y0, y1 = top + (32 if roof == "awning" else 8), BASE - dh - 6
    if cols and rows:
        cw, rh = (w - 10) / cols, (y1 - y0) / rows
        ww, wh = min(8.5, cw * .62), min(9.5, rh * .62)
        for r in range(rows):
            for c in range(cols):
                cx, cy = x + 5 + cw * (c + .5) + p.r.uniform(-.5, .5), y0 + rh * (r + .5) + p.r.uniform(-.5, .5)
                q = [(cx - ww / 2, cy - wh / 2), (cx + ww / 2, cy - wh / 2), (cx + ww / 2, cy + wh / 2), (cx - ww / 2, cy + wh / 2)]
                if style == "windows" and p.r.random() > .16:          # a light left on here and there
                    p.fill(q, smooth=False, wob=.5)
                else:
                    p.line(q, w=1.7, smooth=False, closed=True, overlap=.04, wob=.3)
    if door:
        dw = min(12, w * .3); cx = x + w / 2
        dp = [(cx - dw / 2, BASE), (cx - dw / 2, BASE - dh), (cx + dw / 2, BASE - dh), (cx + dw / 2, BASE)]
        if style == "windows":
            p.fill(dp, smooth=False, wob=.3)
        else:
            p.line(dp, w=2.1, smooth=False, wob=.4)
            p.knobs.append((cx + dw / 2 - 2.8, BASE - dh * .45))      # drawn last: solid dots would hide later shading


def building_pen(name, size="medium", style="outline", seed=None):
    """An organization, drawn as a building. size: small (a shopfront) | medium (an office) | large (a tower) |
    mixed (all three: organizations of any size). style: outline for an organization type, shaded for an
    organization profile (Jeff, 2026-12-29: the more sophisticated picture shows you've made the transition);
    windows is an alternative. Returns the Pen."""
    size = size if size in BUILDING_SIZES else "medium"
    style = style if style in BUILDING_STYLES else "outline"
    p = Pen((146 if style == "shaded" else 134) if size == "mixed" else 110, 112, seed=seed_of(name) if seed is None else seed, wob=WOB_OUTLINE)
    p.knobs = []
    if size == "small":
        _block(p, 30, 46, 48, 0, 0, style, roof="awning")
    elif size == "medium":
        _block(p, 25, 54, 70, 4, 3, style, roof="step")
    elif size == "large":
        _block(p, 60, 32, 52, 3, 3, style, door=False)
        _block(p, 22, 44, 86, 4, 6, style, roof="antenna")
    else:
        _block(p, 9, 29, 42, 0, 0, style, roof="awning")
        _block(p, 45, 32, 58, 3, 3, style)
        _block(p, 84, 32, 86, 3, 6, style, roof="antenna")
    for x, y in p.knobs:
        p.dot(x, y, 1, 1)
    p.line([(2, BASE), (p.w * .5, BASE + .8), (p.w - 2, BASE)], w=2.2, wob=.5)
    return p


SCENE_WALLS = (("#F4D9B8", "#D9B48C"), ("#E9CFC6", "#C9A498"), ("#D5DEE6", "#AEBBC7"), ("#E6E0C4", "#C5BC92"))
SCENE_SIGNS = ("#BFDCCB", "#F2D59B", "#C9D3EA", "#EBC4BE")


def building_scene(name, size="medium", seed=None):
    """An example organization: one made-up place, in color, with its name on a sign, a tree and people outside
    (Jeff, 2026-12-29: the third level, after the outline and the shaded building). Returns an SVG string."""
    size = size if size in ("small", "medium", "large") else "medium"        # an example is one place, so never "mixed"
    seed = seed_of(name) if seed is None else seed
    p = building_pen(name, size=size, style="shaded", seed=seed)
    B, W = BASE, WOB_OUTLINE
    # a tree, and someone waving with a child
    p.line([(-22, B), (-22, B - 22)], w=2.4, wob=.4)
    crown = [(-22, B - 20), (-34, B - 30), (-30, B - 44), (-20, B - 50), (-10, B - 42), (-9, B - 30)]
    p.line(crown + crown[:1], w=2.4, wob=.8)
    stick_body(p, 114, B - 40, .44, arms=[[(113, B - 38), (107, B - 29), (104, B - 20)], [(115, B - 38), (125, B - 42), (128, B - 53)]],
               legs=[[(113, B - 20), (111, B - 10), (109, B - 1)], [(115, B - 20), (118, B - 10), (120, B - 1)]])
    stick_body(p, 132, B - 22, .27, arms=[[(131.5, B - 21), (126, B - 17), (122, B - 20)], [(132.5, B - 21), (137, B - 15), (139, B - 11)]],
               legs=[[(131, B - 10), (130, B - 5), (129, B - 1)], [(133, B - 10), (134, B - 5), (135, B - 1)]])
    p.line([(-41, B), (50, B + .6), (147, B)], w=2.2, wob=.5)
    wall, side = SCENE_WALLS[seed % len(SCENE_WALLS)]
    faces = {"small": [([(30, 56), (76, 56), (76, B), (30, B)], wall), ([(76, 56), (88, 49.4), (88, B - 2), (76, B)], side)],
             "medium": [([(25, 34), (79, 34), (79, B), (25, B)], wall), ([(37, 26), (67, 26), (67, 34), (37, 34)], wall),
                        ([(79, 34), (91, 27.4), (91, B - 2), (79, B)], side)],
             "large": [([(22, 18), (66, 18), (66, B), (22, B)], wall), ([(66, 18), (78, 11.4), (78, B - 2), (66, B)], side),
                       ([(78, 52), (92, 52), (92, B), (78, B)], wall), ([(92, 52), (101.6, 46.7), (101.6, B - 2), (92, B)], side)]}[size]
    dx, dh = {"small": (53, 14.4), "medium": (52, 20), "large": (44, 20)}[size]
    faces.append(([(dx - 6, B - dh), (dx + 6, B - dh), (dx + 6, B), (dx - 6, B)], "#D9A07E"))
    top = -4 if size == "large" else 8
    scene = [([(-44, top), (150, top), (150, B), (-44, B)], "#EAF3F6"), ([(-44, B), (150, B), (150, B + 8), (-44, B + 8)], "#D7DFC8"),
             (crown, "#A9CDA0")] + faces
    # the sign: one or two lines, always shrunk to fit
    words, lines = name.split(), [name]
    if len(name) > 20 and len(words) > 1:
        k = min(range(1, len(words)), key=lambda i: max(len(" ".join(words[:i])), len(" ".join(words[i:]))))
        lines = [" ".join(words[:k]), " ".join(words[k:])]
    x0, x1 = {"small": (15, 91), "medium": (14, 90), "large": (6, 82)}[size]
    y0 = {"small": 40, "medium": 40, "large": 28}[size] - (6 if len(lines) == 2 else 0)
    y1 = y0 + (26 if len(lines) == 2 else 17)
    sign, q = Pen(110, 112, seed=seed + 1, wob=W), [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    sign.knock(poly=q + [q[0]])
    sign.line(q, w=2.4, smooth=False, closed=True, wob=.4)
    room = x1 - x0 - 9
    fs = min(9.0, room / (.56 * max(len(l) for l in lines)))
    text = "".join(
        f'<text x="{(x0 + x1) / 2}" y="{(y0 + y1) / 2 + fs * .34 + (i - (len(lines) - 1) / 2) * 10.5:.1f}" text-anchor="middle" fill="{INK}" '
        f'textLength="{min(room, .56 * fs * len(l)):.1f}" lengthAdjust="spacingAndGlyphs" '
        f'style="font:700 {fs:.1f}px \'Comic Neue\',\'Chalkboard SE\',\'Comic Sans MS\',\'Marker Felt\',\'Trebuchet MS\',sans-serif">{html.escape(l)}</text>' for i, l in enumerate(lines))

    def tint(pts, c):
        return f'<path d="M{" L".join(f"{x},{y}" for x, y in pts)} Z" fill="{c}" style="mix-blend-mode:multiply"/>'

    def inner(pen):
        t = pen.svg()
        return t[t.index(">") + 1:t.rindex("</svg>")]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-44 {top} 194 {B + 8 - top}" width="388" height="{2 * (B + 8 - top)}" style="isolation:isolate">'
            f'{inner(p)}{"".join(tint(*x) for x in scene)}{tint(q, PAPER).replace('multiply', 'normal')}{inner(sign)}{tint(q, SCENE_SIGNS[seed // 7 % len(SCENE_SIGNS)])}{text}</svg>')


# ------------------------------------------------------------------ contact sheets
def sheet_html(items, title="", cols=6, cell=200, notes=None):
    """items: list of (label, svg). Returns an HTML page."""
    cells = "".join(
        f'<div class="c"><div class="s">{svg}</div><div class="l">{html.escape(lbl)}</div></div>' for lbl, svg in items)
    return (f'<html><head><style>body{{font-family:Helvetica,Arial,sans-serif;margin:16px;background:#fff}}'
            f'h1{{font-size:20px;margin:0 0 8px}} .g{{display:grid;grid-template-columns:repeat({cols},{cell}px);gap:10px}}'
            f'.c{{text-align:center}} .s svg{{width:{cell}px;height:auto}} .l{{font-size:13px;color:#333}}'
            f'.n{{font-size:13px;color:#555;margin:4px 0 12px;max-width:{cols * (cell + 10)}px}}</style></head>'
            f'<body><h1>{html.escape(title)}</h1>{notes or ""}<div class="g">{cells}</div></body></html>')


def render_png(html_str, out_png, width=1400):
    from playwright.sync_api import sync_playwright
    tmp = out_png[:-4] + ".html"
    open(tmp, "w").write(html_str)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': width, 'height': 400})
        pg.goto("file://" + os.path.abspath(tmp)); pg.screenshot(path=out_png, full_page=True); b.close()
    return out_png


def _svg(x):
    return x if isinstance(x, str) else x.svg()


def write_sheet(out_png, sections=None):
    sections = sections or everything()
    body = ""
    for title, items in sections:
        cells = "".join(f'<div class="c"><div class="s">{_svg(v)}</div><div class="l">{html.escape(k)}</div></div>' for k, v in items)
        body += f'<h2>{html.escape(title)}</h2><div class="g">{cells}</div>'
    page = (f'<html><head><style>body{{font-family:Helvetica,Arial,sans-serif;margin:16px}} h2{{font-size:18px;margin:18px 0 6px}}'
            f'.g{{display:flex;flex-wrap:wrap;gap:10px;align-items:flex-end}} .c{{text-align:center}} .s svg{{height:170px;width:auto}}'
            f'.l{{font-size:12px;color:#444}}</style></head><body><h1 style="font-size:22px">jeff_figures - contact sheet</h1>{body}</body></html>')
    return render_png(page, out_png, width=1500)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Jeff Patton house pen style figures")
    ap.add_argument("--sheet", help="render a contact sheet PNG of everything (needs Playwright)")
    ap.add_argument("--svgdir", help="write every figure as an SVG file into this folder")
    ap.add_argument("--strokes", help="write every figure as whiteboard pen strokes (JSON)")
    ap.add_argument("--face", help="one profile face for NAME (SVG to stdout)")
    ap.add_argument("--stick", help="one stick figure for POSE (SVG to stdout)")
    a = ap.parse_args(argv)
    if a.face: print(profile_face(a.face))
    if a.stick: print(stick(a.stick, pose=a.stick))
    if a.sheet or a.svgdir or a.strokes:
        secs = everything()
        if a.sheet: write_sheet(a.sheet, secs)
        if a.svgdir:
            os.makedirs(a.svgdir, exist_ok=True)
            for _, items in secs:
                for k, v in items:
                    fn = "".join(ch if ch.isalnum() or ch in "-_" else "-" for ch in k).strip("-")
                    open(os.path.join(a.svgdir, fn + ".svg"), "w").write(_svg(v))
        if a.strokes:
            json.dump({k: to_strokes(v) for _, items in secs for k, v in items if not isinstance(v, str)}, open(a.strokes, "w"))


if __name__ == "__main__":
    main()
