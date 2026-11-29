#!/usr/bin/env python3
"""Original artwork for the Rooms page margins, drawn procedurally as SVG (no third-party material, no licence
obligations). Techniques after the references in design-references/rooms/README.md; nothing is copied from them.

  palm-frond.svg     a tall fine-line palm frond (rachis, leaflets with midribs), for the margins
  sprig.svg          a branching sprig with paired leaves, for corners
  arcade.svg         a line elevation of three arches on columns, with construction lines running out and fading
  leaf-shadow.svg    a soft shadow of palm leaflets, laid over sections at very low opacity
  wash-sage.svg      watercolour wash (turbulence-displaced blob with a darker settled edge)
  wash-sand.svg

Run:  python3 tools/make_rooms_art.py
"""
import math, random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets/images/rooms-art'
OUT.mkdir(parents=True, exist_ok=True)


def f(v):
    return f'{v:.1f}'


def bez(p0, p1, p2, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])


def tangent(p0, p1, p2, t):
    x = 2 * (1 - t) * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
    y = 2 * (1 - t) * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
    n = math.hypot(x, y) or 1
    return x / n, y / n


def leaf(base, ang, length, width, droop):
    """A slender leaflet as an outline (two curved edges) plus its midrib, returned as path data."""
    ca, sa = math.cos(ang), math.sin(ang)
    def P(u, v):                                   # u along the leaflet, v across; droop bends the tip down
        dy = droop * (u / length) ** 2           # droop: how far (px) the tip falls
        return (base[0] + ca * u - sa * v, base[1] + sa * u + ca * v + dy)
    tip = P(length, 0)
    a1, a2 = P(length * .35, width), P(length * .75, width * .55)
    b1, b2 = P(length * .35, -width * .8), P(length * .75, -width * .45)
    outline = (f'M{f(base[0])} {f(base[1])} C{f(a1[0])} {f(a1[1])} {f(a2[0])} {f(a2[1])} {f(tip[0])} {f(tip[1])} '
               f'C{f(b2[0])} {f(b2[1])} {f(b1[0])} {f(b1[1])} {f(base[0])} {f(base[1])}Z')
    m = P(length * .5, width * .1)
    rib = f'M{f(base[0])} {f(base[1])} Q{f(m[0])} {f(m[1])} {f(tip[0])} {f(tip[1])}'
    return outline, rib


def palm_frond(seed=7, w=520, h=1400, fill=False):
    random.seed(seed)
    p0, p1, p2 = (w * .5, h * .995), (w * .38, h * .45), (w * .66, h * .04)
    outl, ribs = [], []
    n = 46
    for k in range(n):
        t = .12 + .86 * k / (n - 1)
        b = bez(p0, p1, p2, t)
        tx, ty = tangent(p0, p1, p2, t)
        base_ang = math.atan2(ty, tx)
        L = (h * .26) * math.sin(math.pi * (0.18 + 0.8 * t)) * (0.82 + random.random() * .3)
        for side in (-1, 1):
            ang = base_ang + side * (math.radians(58 - 26 * t) + random.uniform(-.06, .06))
            o, r = leaf(b, ang, L, L * .055, L * (.18 + .22 * t))
            outl.append(o); ribs.append(r)
    rach = f'M{f(p0[0])} {f(p0[1])} Q{f(p1[0])} {f(p1[1])} {f(p2[0])} {f(p2[1])}'
    if fill:
        return w, h, rach, outl, ribs
    body = (f'<path d="{rach}" stroke-width="2.4"/>'
            + ''.join(f'<path d="{o}" stroke-width="1"/>' for o in outl)
            + ''.join(f'<path d="{r}" stroke-width=".55" opacity=".7"/>' for r in ribs))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" fill="none" stroke="#3F5444" stroke-linecap="round" stroke-linejoin="round">'
            f'{body}</svg>')


def sprig(seed=3, w=760, h=760):
    random.seed(seed)
    parts = []
    def branch(p0, p1, p2, leaves, scale):
        parts.append(f'<path d="M{f(p0[0])} {f(p0[1])} Q{f(p1[0])} {f(p1[1])} {f(p2[0])} {f(p2[1])}" stroke-width="1.8"/>')
        for k in range(leaves):
            t = .15 + .82 * k / max(1, leaves - 1)
            b = bez(p0, p1, p2, t); tx, ty = tangent(p0, p1, p2, t); a = math.atan2(ty, tx)
            L = scale * (1.1 - .55 * t) * (0.85 + random.random() * .3)
            for side in ((-1, 1) if k % 2 == 0 else (1,)) if k < leaves - 1 else (0,):
                ang = a + side * math.radians(42 + random.uniform(-8, 8))
                o, r = leaf(b, ang, L, L * .24, L * .08)
                parts.append(f'<path d="{o}" stroke-width="1"/><path d="{r}" stroke-width=".55" opacity=".7"/>')
    branch((w * .04, h * .96), (w * .42, h * .62), (w * .92, h * .1), 13, 96)
    branch((w * .36, h * .62), (w * .3, h * .38), (w * .44, h * .16), 7, 70)
    branch((w * .58, h * .4), (w * .74, h * .44), (w * .9, h * .58), 6, 60)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" fill="none" stroke="#3F5444" stroke-linecap="round" stroke-linejoin="round">'
            + ''.join(parts) + '</svg>')


def arcade(w=1200, h=760):
    """Three arches on columns, drawn as an elevation, with guide lines that run on past the drawing and fade."""
    L = []
    x0, x1, base, spring = 220, 980, 640, 330
    span = (x1 - x0) / 3
    col = 34
    # plinth, cornice
    L.append(f'<path d="M{x0 - 40} {base}H{x1 + 40}M{x0 - 40} {base + 14}H{x1 + 40}" stroke-width="1.4"/>')
    L.append(f'<path d="M{x0 - 50} 150H{x1 + 50}M{x0 - 40} 166H{x1 + 40}M{x0 - 30} 178H{x1 + 30}" stroke-width="1.2"/>')
    for i in range(4):
        cx = x0 + i * span
        L.append(f'<path d="M{cx - col / 2} {base}V{spring}M{cx + col / 2} {base}V{spring}" stroke-width="1.3"/>')
        L.append(f'<path d="M{cx - col / 2 - 10} {spring}H{cx + col / 2 + 10}M{cx - col / 2 - 6} {spring + 10}H{cx + col / 2 + 6}" stroke-width="1.1"/>')
        L.append(f'<path d="M{cx - col / 2 - 8} {base}V{base - 18}H{cx + col / 2 + 8}V{base}" stroke-width="1.1"/>')
        for k in range(6):                         # light hatching on the shafts
            yy = spring + 40 + k * 44
            L.append(f'<path d="M{cx - col / 2 + 4} {yy}l{col - 8} -10" stroke-width=".5" opacity=".5"/>')
    for i in range(3):
        a, b = x0 + i * span + col / 2, x0 + (i + 1) * span - col / 2
        r = (b - a) / 2; c = (a + b) / 2
        for d, sw in ((0, 1.4), (14, .8)):
            L.append(f'<path d="M{a - d} {spring}A{r + d} {r + d} 0 0 1 {b + d} {spring}" stroke-width="{sw}"/>')
        L.append(f'<path d="M{c} {spring - r - 14}V{spring - r - 34}" stroke-width=".8"/>')   # keystone
    # construction: guide lines running out and fading, dashed centre lines, small crosses
    guides = [f'<path d="M0 {spring}H{w}" stroke-width=".6" stroke-dasharray="2 7"/>',
              f'<path d="M0 {base}H{w}" stroke-width=".6"/>',
              f'<path d="M{x0 - 140} {h}L{x0 + span * 1.5} 60" stroke-width=".5"/>',
              f'<path d="M{x1 + 160} {h}L{x0 + span * 1.5} 60" stroke-width=".5"/>']
    for i in range(3):
        c = x0 + (i + .5) * span
        guides.append(f'<path d="M{c} 120V{base + 60}" stroke-width=".5" stroke-dasharray="8 6 1 6"/>')
    for (cx, cy) in ((x0 - 90, 150), (x1 + 120, base + 40), (x0 + span * 1.5, 92)):
        guides.append(f'<path d="M{cx - 9} {cy - 9}l18 18M{cx + 9} {cy - 9}l-18 18" stroke-width=".9"/>')
    fade = ('<defs><linearGradient id="fd" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset=".18" stop-color="#fff"/><stop offset=".82" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<mask id="m"><rect width="{w}" height="{h}" fill="url(#fd)"/></mask></defs>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" fill="none" stroke="#4A3A30" stroke-linecap="round">'
            + fade + '<g>' + ''.join(L) + '</g><g mask="url(#m)" opacity=".75">' + ''.join(guides) + '</g></svg>')


def leaf_shadow(w=1400, h=900):
    W, H, rach, outl, _ = palm_frond(seed=11, w=900, h=1300, fill=True)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">'
            '<defs><filter id="b" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9"/></filter></defs>'
            f'<g filter="url(#b)" fill="#1F2A22" transform="translate(1180 -260) rotate(62) scale(.95)">'
            f'<path d="{rach}" stroke="#1F2A22" stroke-width="10" fill="none"/>' + ''.join(f'<path d="{o}"/>' for o in outl) + '</g></svg>')


def wash(color, edge, seed, w=900, h=640):
    random.seed(seed)
    pts = []
    n = 14
    for k in range(n):
        a = 2 * math.pi * k / n
        r = 1 + random.uniform(-.16, .14)
        pts.append((w / 2 + math.cos(a) * w * .4 * r, h / 2 + math.sin(a) * h * .38 * r))
    d = f'M{f((pts[0][0] + pts[-1][0]) / 2)} {f((pts[0][1] + pts[-1][1]) / 2)}'
    for k in range(n):
        p, q = pts[k], pts[(k + 1) % n]
        d += f' Q{f(p[0])} {f(p[1])} {f((p[0] + q[0]) / 2)} {f((p[1] + q[1]) / 2)}'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">'
            f'<defs><filter id="wc" x="-10%" y="-10%" width="120%" height="120%">'
            f'<feTurbulence type="fractalNoise" baseFrequency=".012" numOctaves="3" seed="{seed}"/>'
            f'<feDisplacementMap in="SourceGraphic" scale="46"/><feGaussianBlur stdDeviation="1.6"/></filter>'
            f'<filter id="gr"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="{seed + 1}"/>'
            f'<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .07 0"/><feComposite in2="SourceGraphic" operator="in"/></filter></defs>'
            f'<g filter="url(#wc)"><path d="{d}" fill="{color}" fill-opacity=".34"/>'
            f'<path d="{d}" fill="none" stroke="{edge}" stroke-opacity=".22" stroke-width="5"/></g>'
            f'<path d="{d}" filter="url(#gr)" fill="#000"/></svg>')


files = {'palm-frond.svg': palm_frond(), 'sprig.svg': sprig(), 'arcade.svg': arcade(), 'leaf-shadow.svg': leaf_shadow(),
         'wash-sage.svg': wash('#A7B39C', '#7E8C74', 5), 'wash-sand.svg': wash('#D9C6A5', '#B89C74', 9)}
for name, svg in files.items():
    (OUT / name).write_text(svg, encoding='utf-8')
    print(name, len(svg) // 1024, 'KB')
