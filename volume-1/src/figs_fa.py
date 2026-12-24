"""Firearms reference figures: cartridge anatomy, case-head types, shotshell. Original line art (sectioned half views)."""
import math, random
from figs import *

def _stipple(poly_fn, x0, x1, y0, y1, n, seed=3, r=0.16):
    rnd = random.Random(seed); s = ''
    for _ in range(n * 4):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if poly_fn(x, y): s += C(x, y, r, 0, fill=G1)
    return s

def lab(x, y, tx, ty, text, anchor='start', c=K, size=1.9):
    return L(x, y, tx, ty, .18, c) + C(x, y, .32, 0, fill=c) + T(tx + (0.6 if anchor == 'start' else -0.6 if anchor == 'end' else 0), ty + (0.65 if anchor != 'middle' else (-0.6 if ty < y else 2.0)), text, size, c, anchor)

def dim(x1, x2, y, text, c=G1):
    s = L(x1, y, x2, y, .18, c) + L(x1, y - 1, x1, y + 1, .18, c) + L(x2, y - 1, x2, y + 1, .18, c)
    s += P(f'M{x1+1.2},{y-.5} L{x1},{y} L{x1+1.2},{y+.5}', .18, c) + P(f'M{x2-1.2},{y-.5} L{x2},{y} L{x2-1.2},{y+.5}', .18, c)
    w = len(text) * 1.1 + 1.6
    s += Rect((x1 + x2) / 2 - w / 2, y - 1.2, w, 2.4, 0, fill='#fff') + T((x1 + x2) / 2, y + .7, text, 1.8, c, 'middle', fam=MONO)
    return s

def rifle(ox, oy):
    """bottlenecked rimless rifle cartridge, axis at oy, head at ox; upper half outside, lower half sectioned"""
    X = lambda v: ox + v
    # outer case profile (upper), from head to mouth
    up = [(0, 5.0), (1.2, 5.0), (1.2, 4.05), (2.1, 4.05), (2.9, 4.95), (32, 4.65), (35.2, 3.05), (40.5, 3.05)]
    # bullet profile (exposed part)
    def bullet_path(sgn):
        y = lambda v: oy - sgn * v
        return (f'M{X(40.5):.2f},{y(2.85):.2f} L{X(43.5):.2f},{y(2.85):.2f} '
                f'Q{X(52):.2f},{y(2.85):.2f} {X(56.6):.2f},{y(0.45):.2f} Q{X(57):.2f},{oy:.2f} {X(56.6):.2f},{oy + sgn * 0:.2f}')
    s = ''
    # full outline, white
    pts = [(X(a), oy - b) for a, b in up] + [(X(a), oy + b) for a, b in reversed(up)]
    case_d = 'M' + ' L'.join(f'{x:.2f},{y:.2f}' for x, y in pts) + ' Z'
    bul_d = (f'M{X(40.5):.2f},{oy-2.85:.2f} L{X(43.5):.2f},{oy-2.85:.2f} Q{X(52.5):.2f},{oy-2.85:.2f} {X(56.8):.2f},{oy-0.35:.2f} '
             f'L{X(56.8):.2f},{oy+0.35:.2f} Q{X(52.5):.2f},{oy+2.85:.2f} {X(43.5):.2f},{oy+2.85:.2f} L{X(40.5):.2f},{oy+2.85:.2f} Z')
    s += P(bul_d, .3, K, '#fff') + P(case_d, .3, K, '#fff')
    # ---- lower half: section ----
    # metal of case (black), cavity cut out (white), powder stipple
    low_case = [(X(a), oy + b) for a, b in up] + [(X(40.5), oy), (X(0), oy)]
    s += P('M' + ' L'.join(f'{x:.2f},{y:.2f}' for x, y in low_case) + ' Z', 0, K, K)
    cav = [(X(6.0), oy + 4.1), (X(32), oy + 4.05), (X(35.0), oy + 2.62), (X(40.5), oy + 2.7), (X(40.5), oy), (X(6.0), oy)]
    s += P('M' + ' L'.join(f'{x:.2f},{y:.2f}' for x, y in cav) + ' Z', 0, K, '#fff')
    # primer pocket + primer + flash hole
    s += Rect(X(0), oy, 1.5, 1.75, 0, fill='#fff') + Rect(X(0.05), oy, 1.35, 1.6, .2, K, G2)
    s += C(X(1.0), oy + 0.5, .35, 0, fill=R) + Rect(X(1.5), oy, 4.5, .38, 0, fill='#fff')
    # bullet section (lower): jacket black, core grey; seated part inside neck
    jb = (f'M{X(36.8):.2f},{oy:.2f} L{X(36.8):.2f},{oy+2.7:.2f} L{X(43.5):.2f},{oy+2.7:.2f} '
          f'Q{X(52.5):.2f},{oy+2.85:.2f} {X(56.8):.2f},{oy+0.35:.2f} L{X(56.8):.2f},{oy:.2f} Z')
    s += P(jb, 0, K, K)
    core = (f'M{X(37.3):.2f},{oy:.2f} L{X(37.3):.2f},{oy+2.2:.2f} L{X(43.5):.2f},{oy+2.2:.2f} '
            f'Q{X(50.5):.2f},{oy+2.3:.2f} {X(54.4):.2f},{oy:.2f} Z')
    s += P(core, 0, K, G2)
    # neck wall over the seated bullet: redraw thin black wall
    s += Rect(X(35.2), oy + 2.7, 5.3, .35, 0, fill=K)
    # powder
    def inside(x, y):
        return X(6.4) < x < X(36.3) and oy + .5 < y < oy + (3.7 if x < X(31.5) else 2.3)
    s += _stipple(inside, X(6.4), X(36.3), oy + .5, oy + 3.7, 90, r=.2)
    s += L(X(-1.5), oy, X(59), oy, .15, G1, '2 .8 .4 .8')
    # labels above (outside view)
    s += lab(X(0.6), oy - 5.0, X(-1), oy - 12.0, 'rim · head', 'start')
    s += lab(X(1.65), oy - 4.05, X(4.6), oy - 8.6, 'extractor groove')
    s += lab(X(21), oy - 4.75, X(20), oy - 12.0, 'case body')
    s += lab(X(33.6), oy - 3.9, X(30), oy - 8.6, 'shoulder')
    s += lab(X(38.5), oy - 3.05, X(39.5), oy - 12.0, 'neck')
    s += lab(X(49.5), oy - 2.4, X(47.5), oy - 7.6, 'bullet (projectile)')
    # labels below (section)
    s += lab(X(0.7), oy + 1.0, X(-1), oy + 8.6, 'primer', 'start', R)
    s += lab(X(3.5), oy + .2, X(3.5), oy + 11.0, 'flash hole')
    s += lab(X(16), oy + 2.2, X(13), oy + 8.6, 'powder (propellant)')
    s += lab(X(25), oy + 4.4, X(27), oy + 11.0, 'case wall')
    s += lab(X(46), oy + 1.6, X(40), oy + 8.6, 'lead core')
    s += lab(X(54.6), oy + 1.0, X(48.6), oy + 11.0, 'jacket')
    return s

def heads(ox, oy):
    """six case-head types, upper half profile, axis at oy+8"""
    types = [
        ('RIMMED', '.30-30 · .38 Spl', [(0, 6.0), (1.1, 6.0), (1.1, 4.7), (8, 4.6)]),
        ('RIMLESS', '.308 · 9 mm', [(0, 4.8), (1.1, 4.8), (1.1, 3.9), (1.9, 3.9), (2.6, 4.8), (8, 4.7)]),
        ('SEMI-RIMMED', '.38 Super', [(0, 5.2), (1.1, 5.2), (1.1, 4.0), (1.9, 4.0), (2.6, 4.8), (8, 4.7)]),
        ('REBATED', '.50 AE', [(0, 4.1), (1.1, 4.1), (1.1, 3.6), (1.9, 3.6), (2.6, 4.8), (8, 4.7)]),
        ('BELTED', '.300 Win Mag', [(0, 4.8), (1.1, 4.8), (1.1, 3.9), (1.9, 3.9), (2.4, 4.8), (4.4, 4.8), (4.6, 4.5), (8, 4.4)]),
        ('RIMFIRE', '.22 LR · .22 WMR', [(0, 5.4), (1.0, 5.4), (1.0, 4.6), (8, 4.6)]),
    ]
    s = ''
    w = 12.3
    for i, (name, ex, prof) in enumerate(types):
        x0 = ox + i * w; ax = oy + 8.5
        pts = [(x0 + a, ax - b) for a, b in prof] + [(x0 + 8, ax), (x0, ax)]
        s += P('M' + ' L'.join(f'{x:.2f},{y:.2f}' for x, y in pts) + ' Z', .3, K, G3)
        s += L(x0 - .8, ax, x0 + 9.2, ax, .15, G1, '1.2 .6')
        if name == 'RIMFIRE':
            for k in range(4): s += C(x0 + .5, ax - 5.0 + k * .0, .32, 0, fill=R)
            s += P(f'M{x0+.15},{ax-5.25} L{x0+.85},{ax-5.25} L{x0+.85},{ax-4.75} L{x0+.15},{ax-4.75} Z', 0, R, R)
        else:
            s += Rect(x0, ax - 1.3, .6, 1.3, 0, fill=R)
        s += T(x0 + 4.4, ax + 2.6, name, 1.75, K, 'middle', 700)
        s += T(x0 + 4.4, ax + 4.7, ex, 1.6, G1, 'middle')
    return s

def shotshell(ox, oy):
    """shotshell in section: axis oy, head at ox"""
    X = lambda v: ox + v
    r = 5.6; Lh = 44
    s = Rect(X(0), oy - r, Lh, 2 * r, .3, K, '#fff')
    # brass head
    s += P(f'M{X(-.2)},{oy-r-.5} L{X(1)},{oy-r-.5} L{X(1)},{oy-r} L{X(9)},{oy-r} L{X(9)},{oy+r} L{X(1)},{oy+r} L{X(1)},{oy+r+.5} L{X(-.2)},{oy+r+.5} Z', .3, K, G2)
    # base wad
    s += Rect(X(1), oy - r + .5, 5.2, 2 * r - 1, .2, K, G3)
    # primer (battery cup)
    s += Rect(X(-.2), oy - 1.3, 2.6, 2.6, .2, K, '#fff') + Rect(X(1.6), oy - .5, .8, 1, 0, fill=R)
    # powder
    rnd = random.Random(7)
    s += Rect(X(6.2), oy - r + .5, 4.3, 2 * r - 1, .2, K, '#fff')
    for _ in range(70):
        s += C(rnd.uniform(X(6.5), X(10.2)), rnd.uniform(oy - r + .9, oy + r - .9), .2, 0, fill=G1)
    # wad: over-powder cup + cushion
    s += Rect(X(10.5), oy - r + .5, 1.2, 2 * r - 1, .2, K, G2)
    s += P(f'M{X(11.7)},{oy-2.5} L{X(15.5)},{oy-3.8} L{X(15.5)},{oy+3.8} L{X(11.7)},{oy+2.5}', .25, K, G3)
    s += P(f'M{X(15.5)},{oy-r+.5} L{X(15.5)},{oy+r-.5} M{X(15.5)},{oy-r+.5} L{X(37)},{oy-r+.5} M{X(15.5)},{oy+r-.5} L{X(37)},{oy+r-.5}', .3, G1)
    # shot
    for col in range(9):
        for row in range(5):
            cx = X(17.2 + col * 2.2 + (1.1 if row % 2 else 0)); cy = oy - 3.7 + row * 1.85
            if cx < X(36.5): s += C(cx, cy, .95, .2, K, '#fff')
    # fold crimp
    s += P(f'M{X(37)},{oy-r+.3} L{X(44)},{oy-.5} M{X(37)},{oy+r-.3} L{X(44)},{oy+.5} M{X(37)},{oy-2} L{X(44)},{oy} M{X(37)},{oy+2} L{X(44)},{oy}', .25, K)
    s += L(X(-2), oy, X(46), oy, .15, G1, '2 .8 .4 .8')
    s += lab(X(5), oy - r - .5, X(5), oy - r - 4, 'brass head')
    s += lab(X(1.9), oy, X(-1.6), oy + r + 4.6, 'primer', 'start', R)
    s += lab(X(4), oy + 3, X(6.2), oy + r + 4.6, 'base wad')
    s += lab(X(8.5), oy - 2, X(15.5), oy - r - 4, 'powder')
    s += lab(X(13.5), oy + 2, X(17), oy + r + 4.6, 'wad (cup)')
    s += lab(X(25), oy - r + .6, X(23), oy - r - 4, 'hull')
    s += lab(X(28), oy + 1, X(28.4), oy + r + 4.6, 'shot')
    s += lab(X(41), oy - 1.5, X(36), oy - r - 4, 'crimp')
    return s

@register('cartridge')
def cartridge(**kw):
    W, H = 75, 96
    s = T(0, 3, 'A · CENTREFIRE RIFLE CARTRIDGE', 2.0, K, weight=700) + T(75, 3, 'top: outside · bottom: cut', 1.7, G1, 'end')
    s += dim(4, 60.8, 7.5, 'overall length (OAL)')
    s += rifle(4, 27)
    s += dim(4, 44.5, 42.8, 'case length')
    s += T(0, 49.5, 'B · CASE HEADS (half profile; red = primer)', 2.0, K, weight=700)
    s += heads(1.5, 50)
    s += T(0, 70.5, 'C · SHOTSHELL (section)', 2.0, K, weight=700)
    s += shotshell(9, 83.5)
    s += T(75, 70.5, 'not to scale', 1.7, G1, 'end')
    return svg(W, H, s)
