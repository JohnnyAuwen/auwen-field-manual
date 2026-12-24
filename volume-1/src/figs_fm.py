"""Field figures traced from US Army FM 21-76 *Survival* (1992, public domain), vectorised; captions and callouts set here."""
import os, re
from figs import *
ART = os.path.join(os.path.dirname(__file__), 'art', 'fm')
_c = {}

def art(name):
    if name not in _c:
        s = open(os.path.join(ART, name + '.svg')).read()
        vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', s).group(1).split()]
        _c[name] = (vb, re.search(r' d="([^"]+)"', s).group(1))
    return _c[name]

def pic(name, x, y, w=None, h=None, align='c', box=None):
    (x0, y0, W, H), d = art(name)
    if box:
        bw, bh = box; k = min(bw / W, bh / H); w, h = W * k, H * k
        x += (bw - w) / 2 if align == 'c' else 0; y += (bh - h)
    elif w is not None: h = w * H / W
    else: w = h * W / H
    return (f'<svg x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" viewBox="0 0 {W} {H}">'
            f'<path fill-rule="evenodd" d="{d}"/></svg>'), w, h

def cap(x, y, n, t, w=None, size=1.95, lh=2.25, anchor='start'):
    size = max(float(size), 1.95); lh = max(float(lh), round(size * 1.15, 2))
    s = ''
    if n: s += callout(n, x + 1.2, y - .65, 1.15)
    xo = x + (3.0 if n else 0)
    for i, l in enumerate(t.split('\n')):
        s += T(xo, y + i * lh, l, size, K, anchor, 700 if i == 0 else 400)
    return s

@register('shelters')
def shelters():
    s = ''
    a, w1, h1 = pic('debris1', 0, 0, box=(36.5, 19))
    b, w2, h2 = pic('debris2', 38.5, 0, box=(36.5, 19))
    s += a + b
    s += cap(0, 21.6, '1', 'ridgepole on a stump\nribs close, both sides')
    s += cap(38.5, 21.6, '2', 'an arm’s depth of leaves\nbrush on top; plug the door')
    c, w3, h3 = pic('poncho', 0, 27.5, box=(44, 20))
    s += c
    s += cap(46.0, 33.0, '3', 'poncho lean-to\nlow end into the wind;\nbed of boughs under you;\nfire 1 m in front, reflector\nwall behind the fire', lh=2.05)
    return svg(75, 48.5, s)

@register('desertshelter')
def desertshelter():
    s, w, h = pic('desertsec', 0, 0, w=75)
    s = s
    return svg(75, h + .5, s)

@register('firelays')
def firelays():
    s = ''
    names = [('lay_tepee', 'teepee', 'fast, hot; cooking'), ('lay_leanto', 'lean-to', 'wind and wet'),
             ('lay_pyramid', 'pyramid', 'long, even coals'), ('lay_cross', 'cross-ditch', 'draft from below')]
    cw = 18.0
    for i, (n, t, u) in enumerate(names):
        x = i * (cw + 1.0)
        p, w, h = pic(n, x, 0, box=(cw, 12.5))
        s += p
        s += T(x + cw / 2, 15.2, t, 1.8, K, 'middle', 700) + T(x + cw / 2, 17.4, u, 1.6, G1, 'middle')
    return svg(75, 18.2, s)

@register('bowdrill')
def bowdrill():
    s, w, h = pic('bowdrill', 0, 0, w=62)
    s += T(64.0, 6.0, 'BOW DRILL', 1.9, K, 'start', 700)
    for i, l in enumerate(['spindle and', 'board: same', 'dry softwood', '(cedar, willow,', 'basswood,', 'cottonwood,', 'yucca)']):
        s += T(64.0, 9.0 + i * 2.05, l, 1.6, K)
    return svg(75, h + .5, s)

@register('dakota')
def dakota():
    s, w, h = pic('dakota', 0, 0, w=50)
    s += T(52.0, 4.0, 'DAKOTA HOLE', 1.9, K, 'start', 700)
    for i, l in enumerate(['hidden flame,', 'little smoke,', 'burns in wind;', 'air tunnel on', 'the upwind side.', 'Not on peat or', 'among roots.']):
        s += T(52.0, 7.0 + i * 2.05, l, 1.6, K)
    return svg(75, h + .5, s)

@register('still')
def still():
    s, w, h = pic('still', 0, 0, w=46)
    s += T(48.0, 4.0, 'TRANSPIRATION', 1.85, K, 'start', 700)
    s += T(48.0, 6.2, 'BAG', 1.85, K, 'start', 700)
    for i, l in enumerate(['clear bag over a leafy', 'green branch in sun; tie', 'off; drain by the corner.', 'Yield ≈ 0.2–0.5 L/day†.', 'Not on poisonous plants;', 'still treat the water.']):
        s += T(48.0, 9.2 + i * 2.05, l, 1.6, K)
    return svg(75, h + .5, s)

@register('traps')
def traps():
    s = ''
    a, w1, h1 = pic('snare', 0, 0, box=(10, 22))
    s += a
    b, w2, h2 = pic('twitchup', 12, 0, box=(24, 22))
    s += b
    c, w3, h3 = pic('figure4', 37, 0, box=(38, 22))
    s += c
    s += cap(0, 25.0, '1', 'snare\nwire loop,\nfist-size,\non a trail', lh=2.0)
    s += cap(13.0, 25.0, '2', 'twitch-up\nbent sapling lifts\nthe catch clear\nof scavengers', lh=2.0)
    s += cap(38.0, 25.0, '3', 'figure-4 deadfall\nthree notched sticks; weight\n≥ 3× the animal; bait the\nlong stick', lh=2.0)
    return svg(75, 32.4, s)

@register('fishing')
def fishing():
    s = ''
    a, w1, h1 = pic('hooks', 0, 0, box=(42, 20))
    s += a
    b, w2, h2 = pic('gillnet', 44, 0, box=(31, 25))
    s += b
    s += cap(0, 23.0, '', 'improvised hooks\ngorge (a sliver that turns\nsideways), wire, thorn, wood', lh=2.0)
    s += cap(44.0, 28.0, '', 'gill net\nacross a slow eddy, floats up,\nweights down; check often', lh=2.0)
    return svg(75, 33.4, s)

@register('butchery')
def butchery():
    s = ''
    a, w1, h1 = pic('skin_large', 0, 0, box=(40, 22))
    s += a
    b, w2, h2 = pic('skin_small', 42, 0, box=(33, 28))
    s += b
    s += cap(0, 25.0, '1', 'large game, on its back\ncut along the dotted lines;\ncut skin, not gut', lh=2.0)
    s += cap(42.0, 31.0, '2', 'small game\ncut round the middle; two\nfingers in, pull both ways', lh=2.0)
    return svg(75, 36.4, s)

@register('smoker')
def smoker():
    s, w, h = pic('smoker', 0, 0, w=40)
    s += T(42.0, 4.0, 'TEEPEE SMOKER', 1.9, K, 'start', 700)
    for i, l in enumerate(['strips 6 mm thick on a', 'rack 60–75 cm above a', 'smouldering hardwood', 'fire (no conifers: soot', 'and resin). Smoke 12–24 h', 'until brittle-dry.', '', 'Cold smoke alone does not', 'make meat safe: dry it', 'or salt it as well.']):
        s += T(42.0, 7.0 + i * 2.05, l, 1.6, R if i >= 7 else K, 'start', 700 if i >= 7 else 400)
    return svg(75, h + .5, s)

@register('groundsignals_fm')
def bodysig():
    s, w, h = pic('bodysig', 0, 0, w=75)
    k = h / 1.0
    rows = [(0.262, [('can proceed shortly;', 'wait if practicable'), ('land here (point in', 'direction of landing)'), ('need mechanical help', 'or parts; long delay')]),
            (0.598, [('all OK;', 'do not wait'), ('do not attempt', 'to land here'), ('pick us up;', 'aircraft abandoned'), ('use drop', 'message')]),
            (0.93, [('YES', '(affirmative)'), ('NO', '(negative)'), ('our receiver', 'is operating'), ('need medical', 'help URGENTLY')])]
    for fy, cells in rows:
        n = len(cells); cw = 75 / n
        for i, (a, b) in enumerate(cells):
            cx = cw * i + cw / 2
            s += T(cx, fy * h - .6, a, 1.6, K, 'middle', 700) + T(cx, fy * h + 1.4, b, 1.55, K, 'middle')
    return svg(75, h + .3, s)
