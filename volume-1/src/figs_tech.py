from figs import *
import periodictable as _pt

METALLOID = {5, 14, 32, 33, 51, 52}
NONMETAL = {1, 6, 7, 8, 9, 15, 16, 17, 34, 35, 53}
NOBLE = {2, 10, 18, 36, 54, 86, 118}

def _pos(z):
    if z == 1: return 1, 1
    if z == 2: return 1, 18
    for per, (a, b) in enumerate([(3, 10), (11, 18)], start=2):
        if a <= z <= b:
            k = z - a
            return per, (k + 1 if k < 2 else k + 11)
    if 19 <= z <= 36: return 4, z - 18
    if 37 <= z <= 54: return 5, z - 36
    if z in (55, 56): return 6, z - 54
    if 57 <= z <= 71: return 9, z - 57 + 3
    if 72 <= z <= 86: return 6, z - 68
    if z in (87, 88): return 7, z - 86
    if 89 <= z <= 103: return 10, z - 89 + 3
    if 104 <= z <= 118: return 7, z - 100

@register('periodic')
def periodic():
    W, H = 123.0, 75.0          # landscape canvas, rotated onto the portrait page
    cw, ch = W / 18, 6.9
    top = 4.5
    s = ''
    for g in range(1, 19):
        s += T((g - 0.5) * cw, top - 1.2, str(g), 2.12, G1, 'middle', 700, MONO)
    for z in range(1, 119):
        e = _pt.elements[z]
        per, grp = _pos(z)
        row = per if per <= 7 else per - 0.6
        x, y = (grp - 1) * cw, top + (row - 1) * ch
        fill = '#fff'
        if z in METALLOID: fill = G3
        if z in NONMETAL: fill = '#cfcfcf'
        if z in NOBLE: fill = '#a8a8a8'
        s += Rect(x + 0.15, y + 0.15, cw - 0.3, ch - 0.3, 0.18, K, fill)
        radio = z in (43, 61) or z >= 84
        s += T(x + 0.5, y + 1.85, str(z), 1.95, R if radio else K, 'start', 700, FONT)
        s += T(x + cw / 2, y + 4.35, e.symbol, 2.75, K, 'middle', 700)
        nostd = z in (43, 61) or 84 <= z <= 89 or z >= 93
        m = f'[{round(e.mass)}]' if nostd else (f'{e.mass:.3f}' if e.mass < 100 else f'{e.mass:.2f}')
        s += T(x + cw / 2, y + 6.2, m, 1.95, G1, 'middle', 400, FONT)
    for p in range(1, 8):
        s += T(-0.4, top + (p - 0.5) * ch + 0.7, str(p), 2.12, G1, 'end', 700, MONO)
    # placeholders for f-block in main table
    for per, lab in ((6, '57–71'), (7, '89–103')):
        x, y = 2 * cw, top + (per - 1) * ch
        s += Rect(x + 0.15, y + 0.15, cw - 0.3, ch - 0.3, 0.18, K, 'none') + T(x + cw / 2, y + 4.1, lab, 1.95, K, 'middle', 700, FONT)
    s += T(2 * cw - 0.6, top + 7.9 * ch + 0.5, 'La–Lu', 2.12, K, 'end', 700) + T(2 * cw - 0.6, top + 8.9 * ch + 0.5, 'Ac–Lr', 2.12, K, 'end', 700)
    # legend
    lx, ly = 2.2 * cw, top + 0.2
    leg = [('#fff', 'metal'), (G3, 'metalloid'), ('#cfcfcf', 'nonmetal'), ('#a8a8a8', 'noble gas')]
    for i, (f, t) in enumerate(leg):
        s += Rect(lx + i * 17, ly + 0.6, 2.6, 2.2, 0.18, K, f) + T(lx + i * 17 + 3.4, ly + 2.4, t, 2.12)
    s += T(lx, ly + 6.2, 'red number = no stable isotope · [n] = mass number of the longest-lived isotope', 2.12, R)
    s += T(lx, ly + 8.8, 'weights: IUPAC standard atomic weights, abridged', 2.12, G1)
    inner = f'<g transform="translate(0,{W + 1.5}) rotate(-90)"><g transform="translate(1.5,0)">{s}</g></g>'
    return svg(75, W + 3, inner)
