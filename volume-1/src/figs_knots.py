"""Knot cards: vectorised engravings from A. Hyatt Verrill, *Knots, Splices and Rope Work* (1912, public domain),
laid out as dense reference cards (name, family, use, how, warning)."""
import os, re
from figs import *
ART = os.path.join(os.path.dirname(__file__), 'art', 'knots')
_c = {}

def art(name):
    if name not in _c:
        s = open(os.path.join(ART, name + '.svg')).read()
        vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', s).group(1).split()]
        d = re.search(r' d="([^"]+)"', s).group(1)
        _c[name] = (vb, d)
    return _c[name]

def place(name, x, y, w, h, align='c'):
    (x0, y0, W, H), d = art(name)
    k = min(w / W, h / H)
    ww, hh = W * k, H * k
    ox = x + (w - ww) / 2 if align == 'c' else x
    oy = y + (h - hh) / 2
    return (f'<svg x="{ox:.2f}" y="{oy:.2f}" width="{ww:.2f}" height="{hh:.2f}" viewBox="0 0 {W} {H}">'
            f'<path fill-rule="evenodd" fill="#000" d="{d}"/></svg>'), (ox, oy, ww, hh)

CW = 0.47   # average advance of Plex Sans Condensed, in em

def wrap(text, width, size):
    n = max(8, int(width / (CW * size)))
    out, line = [], ''
    for w in text.split(' '):
        if len(line) + len(w) + (1 if line else 0) > n:
            out.append(line); line = w
        else:
            line = (line + ' ' + w) if line else w
    if line: out.append(line)
    return out

def card(x, y, w, h, num, name, fam, imgs, rows, img_h=None, fs=1.95, lh=2.25):
    s = Rect(x, y, w, h, .3, K, '#fff')
    s += Rect(x, y, w, 3.3, 0, K, K)
    s += T(x + 1.0, y + 2.45, name.upper(), 2.12, '#fff', 'start', 700, MONO, ls=.05)
    s += T(x + w - 1.0, y + 2.45, num, 2.12, R, 'end', 700, MONO)
    s += T(x + w - 6.4, y + 2.35, fam, 1.95, '#bdbdbd', 'end', 700, FONT)
    # text block measured first so the picture gets the rest
    lines = []
    for tag, txt in rows:
        tw = w - 2.0 - 7.0
        for i, l in enumerate(wrap(txt, tw, fs)):
            lines.append((tag if i == 0 else '', l, tag))
    th = len(lines) * lh + .9
    ih = img_h or (h - 3.3 - th - 1.6)
    iy = y + 3.3 + .8
    if len(imgs) == 1:
        s += place(imgs[0], x + 1.2, iy, w - 2.4, ih)[0]
    else:
        n = len(imgs); gw = (w - 2.4 - (n - 1) * 1.5) / n
        for i, nm in enumerate(imgs):
            s += place(nm, x + 1.2 + i * (gw + 1.5), iy, gw, ih)[0]
            if i: s += L(x + 1.2 + i * (gw + 1.5) - .75, iy + 1, x + 1.2 + i * (gw + 1.5) - .75, iy + ih - 1, .15, G2)
    ty = y + h - th + lh * .72
    s += L(x + 1.0, y + h - th - .2, x + w - 1.0, y + h - th - .2, .12, G2)
    for i, (tag, l, kind) in enumerate(lines):
        yy = ty + i * lh
        if tag: s += T(x + 1.0, yy, tag, 1.95, R if tag in ('NOTE', '!') else K, 'start', 700, FONT)
        s += T(x + 7.8, yy, l, fs, R if kind == '!' else K, 'start', 700 if kind == '!' else 400)
    return s

def grid_page(cards, W=75.0, H=125.0, cols=2, rows=4, gap=1.2):
    cw = (W - gap * (cols - 1)) / cols
    ch = (H - gap * (rows - 1)) / rows
    s = ''; slot = 0
    for c in cards:
        span = c.pop('span', 1)
        r, col = divmod(slot, cols)
        if col + span > cols: slot += cols - col; r, col = divmod(slot, cols)
        x = col * (cw + gap); y = r * (ch + gap)
        s += card(x, y, cw * span + gap * (span - 1), ch, **c)
        slot += span
    return svg(W, H, s)

@register('knotsA')
def knotsA():
    return grid_page([
        dict(num='01', name='Overhand', fam='STOPPER', imgs=['overhand'], rows=[
            ('USE', 'simplest stopper; the first move of many knots'),
            ('HOW', 'make a loop, pass the end through it'),
            ('NOTE', 'jams hard when loaded or wet')]),
        dict(num='02', name='Figure-eight', fam='STOPPER', imgs=['fig8'], rows=[
            ('USE', 'stopper that still unties after a load'),
            ('HOW', 'loop, end round the standing part, down through the loop'),
            ('NOTE', 'leave a tail of 10× the rope diameter')]),
        dict(num='03', name='Reef (square)', fam='BINDING', imgs=['square'], rows=[
            ('USE', 'bandages, bundles, parcels: lies flat'),
            ('HOW', 'right over left, then left over right'),
            ('!', 'not a bend: never join load-bearing ropes')]),
        dict(num='04', name='Granny', fam='WRONG', imgs=['granny'], rows=[
            ('USE', 'none: this is a reef tied wrong'),
            ('HOW', 'right over left, right over left'),
            ('NOTE', 'ends leave on opposite sides: retie')]),
        dict(num='05', name='Sheet bend', fam='BEND', imgs=['sheetbend_t', 'sheetbend'], span=2, rows=[
            ('USE', 'join two ropes, even of different thickness; tie a line to a loop or eye'),
            ('HOW', 'bight in the thicker rope; thin end up through it from behind, round the back of both legs, '
                    'then tuck it under itself. Both tails on the same side'),
            ('NOTE', 'slippery or very unequal rope: take the extra turn (double sheet bend)')]),
        dict(num='06', name='Fisherman’s', fam='BEND', imgs=['fisherman'], rows=[
            ('USE', 'join fishing line, cord, thin rope'),
            ('HOW', 'lay ends side by side; each ties an overhand round the other; pull together'),
            ('NOTE', 'two turns each = double fisherman’s')]),
        dict(num='07', name='Figure-8 bend', fam='BEND', imgs=['fig8bend'], rows=[
            ('USE', 'strongest easy join; checkable'),
            ('HOW', 'figure-eight in one end; the other end follows it back, line for line'),
            ('NOTE', 'the same follow-through on a ring = figure-8 loop')]),
    ])

@register('knotsB')
def knotsB():
    return grid_page([
        dict(num='08', name='Bowline', fam='LOOP', imgs=['bowline_t', 'bowline'], span=2, rows=[
            ('USE', 'fixed loop that will not slip or jam: round a chest, a post, a ring; unties after a load'),
            ('HOW', 'small loop in the standing part, end side on top (A). End up through the loop (B), '
                    'round behind the standing part (C), back down the loop (D). Set it hard'),
            ('NOTE', 'shakes loose when slack: add a stopper on the tail. For climbing use a figure-8 loop')]),
        dict(num='09', name='Bowline bight', fam='LOOP', imgs=['bowlinebight'], rows=[
            ('USE', 'two fixed loops mid-rope; a seat or rescue sling'),
            ('HOW', 'bowline tied with a doubled rope; open the bight over the whole knot'),
            ('NOTE', 'no free end needed')]),
        dict(num='10', name='Running bowline', fam='NOOSE', imgs=['runbowline'], rows=[
            ('USE', 'noose that runs free and never jams; retrieve things, hang a load'),
            ('HOW', 'bowline tied round its own standing part'),
            ('NOTE', 'never round a neck')]),
        dict(num='11', name='Clove hitch', fam='HITCH', imgs=['clove_t', 'clove'], span=2, rows=[
            ('USE', 'quick tie to a post, rail or spar; starts and ends lashings; adjustable'),
            ('HOW', 'turn round the post, cross over the standing part, second turn, tuck the end under the cross'),
            ('NOTE', 'slips on a turning post or with a pull from the side: add two half hitches')]),
        dict(num='12', name='Round turn', fam='HITCH', imgs=['roundturn'], rows=[
            ('USE', 'moor to a ring, post or tree; any angle'),
            ('HOW', 'two full wraps take the load, then two half hitches round the standing part'),
            ('NOTE', 'can be tied under load')]),
        dict(num='13', name='Two half hitches', fam='HITCH', imgs=['halfhitch'], rows=[
            ('USE', 'secure a free end to a post or to its own standing part'),
            ('HOW', 'round the post, end round the standing part twice, same direction'),
            ('NOTE', 'turn the same way both times')]),
    ])

@register('knotsC')
def knotsC():
    return grid_page([
        dict(num='14', name='Timber hitch', fam='HITCH', imgs=['timberhalf'], rows=[
            ('USE', 'drag a log; start a diagonal lashing'),
            ('HOW', 'round the log, end round its standing part, then 3+ twists round itself'),
            ('NOTE', 'add a half hitch ahead to steer (killick)')]),
        dict(num='15', name='Rolling hitch', fam='HITCH', imgs=['rolling'], rows=[
            ('USE', 'pull lengthwise on a pole or a taut rope'),
            ('HOW', 'two turns crossing the first, toward the pull; finish with a hitch on the far side'),
            ('NOTE', 'tied on its own standing part = taut-line hitch')]),
        dict(num='16', name='Slipped hitch', fam='QUICK', imgs=['slippery'], rows=[
            ('USE', 'quick release: animals, boats, loads you must drop'),
            ('HOW', 'finish any hitch with a bight instead of the end'),
            ('NOTE', 'one pull on the tail releases it')]),
        dict(num='17', name='Lark’s head', fam='HITCH', imgs=['larks'], rows=[
            ('USE', 'fix a loop or strap to a ring or bar; tags'),
            ('HOW', 'pass the bight through, pull the ends through the bight'),
            ('NOTE', '3 wraps of a cord loop round a rope = prusik')]),
        dict(num='18', name='Cat’s paw', fam='HOOK', imgs=['catspaw'], rows=[
            ('USE', 'sling on a crane or tow hook; even pull'),
            ('HOW', 'two bights, twist each 2–3 times away from you, both over the hook'),
            ('NOTE', 'falls off when the load comes off')]),
        dict(num='19', name='Sheepshank', fam='SHORTEN', imgs=['sheepshank'], rows=[
            ('USE', 'shorten a rope without cutting; bridge a worn spot'),
            ('HOW', 'Z-fold, half hitch over each end bight'),
            ('!', 'holds only under steady tension: pin the bights')]),
        dict(num='20', name='Whipping', fam='END', imgs=['whipping'], rows=[
            ('USE', 'stop a cut rope end from fraying'),
            ('HOW', 'lay a bight of twine along the rope; wrap tight toward the end over it; tuck the end through the bight, pull it under'),
            ('NOTE', 'synthetics: also melt the end')]),
        dict(num='21', name='Eye splice', fam='SPLICE', imgs=['eyesplice'], rows=[
            ('USE', 'permanent eye in 3-strand rope; keeps most of its strength'),
            ('HOW', 'unlay 3 strands; tuck each over one, under one, against the lay'),
            ('NOTE', '3 full tucks in natural fibre, 5 in synthetic')]),
    ])

@register('lashing')
def lashing():
    s = ''
    W = 75
    g = Rect(0, 0, 37, 34, 0.3, K, '#fff') + Rect(0, 0, 37, 3.3, 0, K, K)
    g += T(1.0, 2.45, 'SQUARE LASHING', 2.0, '#fff', 'start', 700, MONO, ls=.05) + T(36.0, 2.45, '22', 2.0, R, 'end', 700, MONO)
    cx, cy = 18.5, 18.0
    g += Rect(cx - 2.6, 4.8, 5.2, 27.6, 0.3, K, '#ececec', 0.5)
    for d in (-1.2, 0, 1.2):
        g += L(cx - 2.6, cy - 5.2 + d * 0.8, cx + 2.6, cy - 5.2 + d * 0.8, 0.45, K, '0.6 0.5') + L(cx - 2.6, cy + 5.2 + d * 0.8, cx + 2.6, cy + 5.2 + d * 0.8, 0.45, K, '0.6 0.5')
    g += Rect(3, cy - 2.6, 31, 5.2, 0.3, K, '#f6f6f6', 0.5)
    for d in (-1.3, 0, 1.3):
        g += L(cx - 4.4 + d, cy - 5.8, cx - 4.4 + d, cy + 5.8, 0.8, K) + L(cx + 4.4 + d, cy - 5.8, cx + 4.4 + d, cy + 5.8, 0.8, K)
    for sx in (-1, 1):
        for sy in (-1, 1):
            g += L(cx + sx * 2.2, cy + sy * 3.1, cx + sx * 6.4, cy + sy * 3.1, 0.7, R)
    g += T(1.0, 31.0, 'dashed = behind · red = frapping', 1.5, G1)
    s += g
    s += card(38.0, 0, 37, 34, '23', 'Seizing', 'BINDING', ['closeband'], [
        ('USE', 'bind two ropes or poles side by side'),
        ('HOW', 'tight turns round both, then 2 frapping turns between them; tie off'),
        ('NOTE', 'a constrictor at each end holds it')])
    return svg(W, 34.4, s)
