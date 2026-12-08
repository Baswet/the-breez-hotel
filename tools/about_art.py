"""Margin artwork for the About page, below the hero (see docs/ABOUT_MARGINS.md).

Each section gets its own arrangement, so no motif repeats:
  story    a fern frond rising in the left margin; a hairline with three diamonds and "01 Our story" on the right
  welcome  a champagne S-curve with two olive leaves in the left margin; "02 The welcome"
  stay     a palm frond silhouette behind the gallery's right edge; the pavilion arch, "03 Your stay" and a soft
           sage shape in the left margin
  events   fine architectural corner lines; "04 Gatherings"; four layered waves into the footer
All of it is decorative (aria-hidden), drawn in SVG, in the site palette. Line art draws itself once when the
section scrolls in (the .rv reveal in site.js); nothing moves after that.
"""
import math

IVORY, SAGE, OLIVE, FOREST, CHAMP = '#F6F3EB', '#A9B79B', '#78805A', '#244638', '#C9A97C'


def _leaf(x, y, ang, ln, wd):
    """An almond leaf from (x, y) pointing at angle ang (radians), length ln, half-width wd."""
    ca, sa = math.cos(ang), math.sin(ang)
    tip = (x + ca * ln, y + sa * ln)
    n = (-sa * wd, ca * wd)
    m1 = (x + ca * ln * .45 + n[0], y + sa * ln * .45 + n[1])
    m2 = (x + ca * ln * .45 - n[0], y + sa * ln * .45 - n[1])
    f = lambda p: f'{p[0]:.1f} {p[1]:.1f}'
    return f'M{f((x, y))}Q{f(m1)} {f(tip)}Q{f(m2)} {f((x, y))}Z'


def _qbez(p0, p1, p2, t):
    return tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t * t * c for a, b, c in zip(p0, p1, p2))


def fern():
    """Upright fern frond, 64 x 400: a curved stem with paired leaflets shrinking to the tip."""
    p0, p1, p2 = (34, 400), (40, 190), (24, 8)
    stem = f'M{p0[0]} {p0[1]}Q{p1[0]} {p1[1]} {p2[0]} {p2[1]}'
    leaves = []
    n = 15
    for i in range(1, n):
        t = i / n
        x, y = _qbez(p0, p1, p2, t)
        ln = 26 * (1 - t) ** .7 + 5
        for side in (-1, 1):
            ang = math.radians(-90 + side * (58 - 18 * t))
            leaves.append(_leaf(x, y, ang, ln, ln * .26))
    return (f'<svg class="mg-fern" viewBox="0 0 64 400" aria-hidden="true" focusable="false">'
            f'<path class="dr" pathLength="1" d="{stem}" fill="none" stroke="{SAGE}" stroke-width="1.1"/>'
            f'<path class="mg-fill" d="{"".join(leaves)}" fill="{SAGE}"/></svg>')


def palm():
    """A palm frond hanging down the right margin, 170 x 470: a gently curved rachis with long leaflets sweeping
    down and outwards on both sides, shortening towards the tip."""
    p0, p1, p2 = (92, 0), (70, 230), (104, 468)
    parts = []
    n = 26
    for i in range(1, n):
        t = i / n
        x, y = _qbez(p0, p1, p2, t)
        ln = 78 * math.sin(math.pi * (0.18 + 0.82 * t)) ** .8 * (1.05 - .45 * t) + 8
        sway = 4 if i % 2 else -3
        for side, base in ((-1, 120), (1, 60)):
            ang = math.radians(base + side * (18 * t) + sway)
            parts.append(_leaf(x, y, ang, ln, 4.6))
    rach = f'M{p0[0]} {p0[1]}Q{p1[0]} {p1[1]} {p2[0]} {p2[1]}'
    return (f'<svg class="mg-palm" viewBox="0 0 170 470" aria-hidden="true" focusable="false">'
            f'<path d="{"".join(parts)}" fill="{OLIVE}"/><path d="{rach}" fill="none" stroke="{OLIVE}" stroke-width="2.4"/></svg>')


def sprig():
    """A small two-leaf sprig, 60 x 60, for narrow screens."""
    return (f'<svg class="mg-sprig" viewBox="0 0 60 60" aria-hidden="true" focusable="false">'
            f'<path d="M8 56Q22 34 52 8" fill="none" stroke="{SAGE}" stroke-width="1.2"/>'
            f'<path d="{_leaf(22, 38, math.radians(-150), 18, 5)}{_leaf(34, 26, math.radians(-20), 18, 5)}{_leaf(46, 14, math.radians(-120), 13, 4)}" fill="{SAGE}"/></svg>')


def curve():
    """Champagne S-curve with two olive leaves, 70 x 420, for the dark welcome band."""
    d = 'M52 0C52 70 14 96 16 170S60 270 46 330S20 400 30 420'
    leaves = _leaf(16, 168, math.radians(-30), 30, 7) + _leaf(46, 330, math.radians(-160), 26, 6)
    return (f'<svg class="mg-curve" viewBox="0 0 70 420" aria-hidden="true" focusable="false">'
            f'<path class="dr" pathLength="1" d="{d}" fill="none" stroke="{CHAMP}" stroke-width="1"/>'
            f'<path class="mg-fill" d="{leaves}" fill="{OLIVE}"/>'
            f'<circle cx="52" cy="2" r="2.2" fill="{CHAMP}"/></svg>')


def arch():
    """The pavilion arch from the brand mark, as a single hairline, 44 x 72."""
    return (f'<svg class="mg-arch" viewBox="0 0 44 72" aria-hidden="true" focusable="false">'
            f'<path class="dr" pathLength="1" d="M4 72V24A18 18 0 0 1 40 24V72M10 72V26A12 12 0 0 1 34 26V72" fill="none" stroke="{CHAMP}" stroke-width="1"/></svg>')


def blob():
    """Soft organic shape for a corner, 260 x 150."""
    return (f'<svg class="mg-blob" viewBox="0 0 260 150" aria-hidden="true" focusable="false">'
            f'<path d="M0 150V58C30 22 78 6 120 22S190 74 224 70S256 104 260 150Z" fill="{SAGE}"/>'
            f'<path class="dr" pathLength="1" d="M0 40C34 8 86 -4 128 14S196 60 236 58" fill="none" stroke="{OLIVE}" stroke-width="1"/></svg>')


def rail(label):
    """Right-margin hairline with three diamonds and a vertical section label."""
    return (f'<div class="mg-rail" aria-hidden="true"><span class="mg-note">{label}</span><i class="mg-line"></i>'
            f'<b class="mg-dia"></b><b class="mg-dia is-on"></b><b class="mg-dia"></b><i class="mg-line mg-line--s"></i></div>')


def note(label, cls=''):
    return f'<span class="mg-note mg-note--solo {cls}" aria-hidden="true">{label}</span>'


def corners():
    return '<i class="mg-corner mg-corner--tr" aria-hidden="true"></i><i class="mg-corner mg-corner--bl" aria-hidden="true"></i>'


def waves():
    """Four layered waves (ivory, sage, olive, forest) that carry the last photograph into the footer."""
    return f'''<svg class="mg-waves" viewBox="0 0 1440 170" preserveAspectRatio="none" aria-hidden="true" focusable="false">
  <path d="M0 64C170 30 330 22 520 44S860 104 1060 84S1330 20 1440 34V170H0Z" fill="{IVORY}"/>
  <path d="M0 96C210 62 420 66 640 86S1000 122 1200 98S1380 66 1440 72V170H0Z" fill="{SAGE}"/>
  <path d="M0 120C260 102 470 92 700 110S1080 140 1270 118S1400 104 1440 108V170H0Z" fill="{OLIVE}"/>
  <path d="M0 146C300 128 560 132 820 142S1220 150 1440 132V170H0Z" fill="{FOREST}"/>
</svg>'''


def layer(section, html):
    return f'<div class="mg mg--{section} rv" aria-hidden="true">{html}</div>'


ART = {
    'story': layer('story', f'<div class="mg-l">{fern()}</div>{rail("01 — Our story")}<div class="mg-m">{sprig()}</div>'),
    'welcome': layer('welcome', f'<div class="mg-l">{curve()}{note("02 — The welcome")}</div>'),
    'stay': layer('stay', f'<div class="mg-r">{palm()}</div><div class="mg-l">{arch()}{note("03 — Your stay")}</div><div class="mg-c">{blob()}</div>'),
    'events': layer('events', f'{corners()}{note("04 — Gatherings", "mg-note--ev")}') ,
    'waves': waves(),
}
