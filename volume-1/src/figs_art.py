"""v10 medical figures built on public-domain US Army line art (MD0532, AMEDD C&S) and CC0 Wikimedia drawings.
Overlays (arrows, callouts, labels) are drawn here in black + Notebook Red."""
import base64, os, re
from PIL import Image
from figs import *
from figs_med2 import lab, leader, dim_v, hand_top, cat_band, arm_side, CASF, LW
from lineart import blob, layers
ART = os.path.join(os.path.dirname(__file__), 'art')
_cache = {}

def img(name, x, y, w=None, h=None):
    """place a 1-bit PD drawing; returns (svg, w, h, map) where map(fx, fy) -> page coords."""
    p = os.path.join(ART, name + '.png')
    if p not in _cache:
        im = Image.open(p); _cache[p] = (im.size, base64.b64encode(open(p, 'rb').read()).decode())
    (iw, ih), b64 = _cache[p]
    if w is None: w = h * iw / ih
    if h is None: h = w * ih / iw
    s = f'<image x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" preserveAspectRatio="none" href="data:image/png;base64,{b64}"/>'
    return s, w, h, (lambda fx, fy: (x + fx * w, y + fy * h))

def vec(name, x, y, w, vb, recolor=None, sw_scale=1.0, text=None):
    """embed a CC0 SVG (inner content) in a nested svg with viewBox vb=(x0,y0,w0,h0)."""
    s = open(os.path.join(ART, name)).read()
    s = re.sub(r'<\?xml.*?\?>|<!--.*?-->|<sodipodi:namedview.*?/>|<title.*?</title>|<metadata.*?</metadata>', '', s, flags=re.S)
    inner = re.sub(r'^.*?<svg[^>]*>', '', s, flags=re.S).rsplit('</svg>', 1)[0]
    for a, b in (recolor or {}).items(): inner = inner.replace(a, b)
    if sw_scale != 1.0:
        inner = re.sub(r'stroke-width="([\d.]+)"', lambda m: f'stroke-width="{float(m.group(1)) * sw_scale:.3f}"', inner)
    if text: inner = text(inner)
    x0, y0, w0, h0 = vb
    h = w * h0 / w0
    return f'<svg x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" viewBox="{x0} {y0} {w0} {h0}">{inner}</svg>', h

def panel_label(n, x, y, txt, w=None, size=1.95, lh=2.25, bold_first=True):
    size = max(float(size), 1.95)
    lh = max(float(lh), round(size * 1.15, 2))
    lines = txt.split('\n')
    s = callout(n, x + 1.2, y + .2, 1.2)
    for i, t in enumerate(lines):
        s += T(x + 3.0, y + .85 + i * lh, t, size, K, 'start', 700 if (i == 0 and bold_first) else 400)
    return s

def red_arrow_curve(d, end, ang_deg, c=R):
    import math
    a = math.radians(ang_deg); x, y = end
    hx1, hy1 = x - 1.1 * math.cos(a - .45), y - 1.1 * math.sin(a - .45)
    hx2, hy2 = x - 1.1 * math.cos(a + .45), y - 1.1 * math.sin(a + .45)
    return P(d, .45, c) + f'<path d="M{x:.2f},{y:.2f} L{hx1:.2f},{hy1:.2f} L{hx2:.2f},{hy2:.2f} Z" fill="{c}"/>'

# ---------------------------------------------------------------- CPR (adult)
@register('cpr')
def cpr():
    s = ''
    im, w, h, m = img('cpr_kneel', 0, 1.0, w=41)
    s += im
    sx, sy = m(.705, .2); hx, hy = m(.705, .69)
    s += L(sx, sy - 1.5, hx, hy, .3, R, '0.9 0.6')
    s += arrow(m(.86, .33)[0], m(.86, .33)[1], m(.86, .52)[0], m(.86, .52)[1], .5, R, 1.2)
    s += T(m(.88, .44)[0] + .6, m(.88, .44)[1], 'push', 1.9, R, 'start', 700)
    s += lab(0.3, 6.0, 'shoulders\nstraight over\nthe hands', w=700, size=1.8, lh=2.15)
    s += leader(11.2, 6.7, sx - .8, sy + .6)
    s += lab(0.3, 15.6, 'arms locked,\nbend at the hips', size=1.8, lh=2.15)
    s += leader(13.2, 16.0, m(.66, .45)[0], m(.66, .45)[1])
    s += callout('A', 1.4, 1.6)
    # B: hand position from above
    ox = 44.0
    torso = blob([(ox + 6, 9.5, 3.4), (ox + 20, 9.5, 3.4), (ox + 7.5, 28.5, 3.2), (ox + 18.5, 28.5, 3.2)])
    neckp = blob([(ox + 13, 4.8, 2.2), (ox + 13, 7.6, 2.2)])
    s += layers([([neckp, torso], CASF)], LW)
    s += L(ox + 13, 8.5, ox + 13, 24.0, .35, G1)
    s += P(f'M{ox+11.4},8.5 l3.2,0', .3, G1)
    for y in (12.5, 16, 19.5, 23):
        s += P(f'M{ox+12.2},{y} Q{ox+7.5},{y+.8} {ox+4.6},{y+3}', .15, G2) + P(f'M{ox+13.8},{y} Q{ox+18.5},{y+.8} {ox+21.4},{y+3}', .15, G2)
    s += L(ox + 4.5, 17.2, ox + 21.5, 17.2, .2, G1, '0.6 0.5')
    s += T(ox + 24.2, 17.0, 'nipple', 1.5, G1, 'start') + T(ox + 24.2, 18.8, 'line', 1.5, G1, 'start')
    s += layers([(hand_top(ox + 13, 21.0, -90, .95, '#fff', 1), '#fff')], .22)
    s += layers([(hand_top(ox + 13.2, 20.4, -78, .9, '#fff', -1), '#fff')], .22)
    s += C(ox + 13, 21.6, 1.2, .35, R, 'none')
    s += callout('B', ox + 1.4, 1.6)
    s += T(ox + 13, 34.0, 'heel of the hand on the', 1.8, K, 'middle', 700)
    s += T(ox + 13, 36.2, 'lower half of the breastbone', 1.8, K, 'middle', 700)
    # strip of numbers
    y = 39.2
    s += Rect(0, y, 75, 7.2, .3, K, '#fff')
    cells = [('DEPTH', '5–6 cm'), ('RATE', '100–120/min'), ('RATIO', '30 : 2'), ('RECOIL', 'full')]
    cw = 75 / 4
    for i, (a, b) in enumerate(cells):
        x = i * cw
        if i: s += L(x, y, x, y + 7.2, .2)
        s += T(x + cw / 2, y + 2.4, a, 1.5, G1, 'middle', 700)
        s += T(x + cw / 2, y + 5.9, b, 2.3, R if i < 2 else K, 'middle', 700, MONO)
    return svg(75, 46.6, s)

# ---------------------------------------------------------------- infant CPR + infant choking
@register('infantcpr')
def infantcpr():
    s = ''
    im, w, h, m = img('infant_comp', 0, 6.4, w=38)
    s += im
    fx, fy = m(.33, .42)
    s += C(fx, fy, 1.6, .35, R)
    s += callout('A', 1.4, 1.6)
    s += lab(4.0, 2.2, 'two fingers (or two thumbs, hands round', size=1.7, w=700)
    s += lab(4.0, 4.3, 'the chest) just below the nipple line', size=1.7)
    im2, w2, h2, m2 = img('infant_backblow', 46, 6.4, h=h)
    s += im2
    bx, by = m2(.50, .30)
    s += arrow(bx + 1.6, by - 2.2, bx + .2, by + 1.6, .45, R, 1.0)
    s += callout('B', 47.4, 1.6)
    s += lab(50.0, 2.2, 'choking: 5 back blows,', size=1.7, w=700)
    s += lab(50.0, 4.3, 'head low, then 5 chest thrusts', size=1.7)
    y = h + 8.0
    s += Rect(0, y, 75, 7.2, .3, K, '#fff')
    cells = [('DEPTH', '≈ 4 cm (⅓)'), ('RATE', '100–120/min'), ('RATIO', '30:2 · 15:2 ×2'), ('BREATHS', 'mouth+nose')]
    cw = 75 / 4
    for i, (a, b) in enumerate(cells):
        x = i * cw
        if i: s += L(x, y, x, y + 7.2, .2)
        s += T(x + cw / 2, y + 2.4, a, 1.5, G1, 'middle', 700)
        s += T(x + cw / 2, y + 5.9, b, 1.9, R if i < 2 else K, 'middle', 700, MONO)
    return svg(75, y + 7.6, s)

# ---------------------------------------------------------------- choking (adult)
@register('choking')
def choking():
    s = ''
    H = 27.0
    a, wa, _, ma = img('choke_sign', 0, 0, h=H)
    s += a
    b, wb, _, mb = img('abd_thrust', wa + 2.0, 0, h=H)
    s += b
    c, wc, _, mc = img('chest_thrust', wa + wb + 4.0, 0, h=H)
    s += c
    fx, fy = mb(.73, .80)
    s += arrow(fx + 4.2, fy + 2.6, fx + 1.6, fy - 1.0, .45, R, 1.0)
    s += T(fx + 4.4, fy + 4.6, 'in & up', 1.7, R, 'middle', 700)
    gx, gy = mc(.79, .55)
    s += arrow(gx + 5.0, gy, gx + 1.2, gy, .45, R, 1.0)
    y = H + 2.2
    s += panel_label('1', 0, y, 'the sign\nhands to throat;\ncan’t speak,\ncan’t cough', size=1.65, lh=1.95)
    s += panel_label('2', wa + 2.0, y, '5 back blows ⇄\n5 abdominal thrusts\nfist above the navel,\nin and up, hard', size=1.65, lh=1.95)
    s += panel_label('3', wa + wb + 4.0, y, 'chest thrusts\npregnant, large,\nor you alone:\nchair-back thrusts', size=1.65, lh=1.95)
    return svg(75, y + 7.4, s)

# ---------------------------------------------------------------- airway: head tilt–chin lift
@register('headtilt')
def headtilt():
    s = ''
    im, w, h, m = img('headtilt', 0, 0, w=38)
    s += im
    s += lab(40.0, 3.0, 'jaw thrust', w=700, size=2.0)
    s += lab(40.0, 6.0, 'kneel above the head;\nfingers behind the angles\nof the jaw, lift it forward;\nthumbs open the mouth.\nFirst choice if the neck\nmay be injured.', size=1.75, lh=2.1)
    s += lab(40.0, 20.0, 'otherwise: head tilt–\nchin lift', c=R, w=700, size=1.75, lh=2.1)
    return svg(75, max(h, 23.5), s)

# ---------------------------------------------------------------- recovery position (CC0, Wikimedia "Recovery position 02")
@register('recovery')
def recovery():
    rc = {'#b7b7de': '#d6d6d6', '#f6c7c7': '#a9a9a9', '#fdf2eb': '#ffffff', '#f7f7b8': '#e9e9e9', '#debca6': '#6e6e6e', '#e6e6e6': '#f2f2f2'}
    W, ox = 58.0, 17.0
    v, h = vec('Recovery_position_02.svg', ox, 0, W, (0, 0, 500, 340), rc, 1.0)
    s = v
    k = W / 75
    M = lambda x, y: (ox + x * k, y * k)
    mx, my = M(63.7, 12.5)
    s += lab(0, 2.6, 'head tilted back,\nmouth downward:\nfluids drain out', w=700, size=1.8, lh=2.15)
    s += P(f'M15.6,3.0 L{mx-6:.2f},3.0 L{mx-.2:.2f},{my-.3:.2f}', .15) + C(mx - .2, my - .3, .35, 0, fill=K)
    hx, hy = M(58.6, 20.2)
    s += lab(57.5, 23.6, 'hand under\nthe cheek', size=1.8, lh=2.15)
    s += leader(60.0, 21.9, hx + .3, hy + .3)
    kx, ky = M(44.0, 34.3)
    s += lab(54.0, 31.0, 'top knee at a\nright angle:\nstops the roll', w=700, size=1.8, lh=2.15)
    s += leader(53.6, 31.4, kx + .6, ky - .2)
    s += lab(0, 14.0, 'check\nbreathing\nevery minute;\nafter 30 min\nturn them to\nthe other side', c=R, w=700, size=1.75, lh=2.1)
    return svg(75, h - 1.0, s)

# ---------------------------------------------------------------- rule of nines (CC0, Wikimedia "Wallace Rule of Nines")
@register('nines')
def nines():
    def txt(inner):
        inner = inner.replace('font-family="Sans"', f'font-family="{FONT}" font-weight="700"')
        inner = re.sub(r'(<text[^>]*?)fill="#000000"', r'\1fill="' + R + '"', inner)
        inner = re.sub(r'(<tspan[^>]*?)fill="#000000"', r'\1fill="' + R + '"', inner)
        inner = inner.replace('font-size="8px"', 'font-size="12px"').replace('font-size="7.9999px"', 'font-size="12px"')
        return inner
    v, h = vec('Wallace_Rule_of_Nines.svg', 0, 0, 52, (0, 0, 310, 360), None, 1.7, txt)
    s = v
    s += T(13.0, h + .6, 'FRONT', 1.7, G1, 'middle', 700) + T(39.0, h + .6, 'BACK', 1.7, G1, 'middle', 700)
    x = 54.0
    s += lab(x, 3.0, 'ADULT', w=700, size=1.9)
    rows = [('head + neck', '9'), ('each arm', '9'), ('chest + belly', '18'), ('back', '18'), ('each leg', '18'), ('groin', '1')]
    for i, (a, b) in enumerate(rows):
        yy = 6.2 + i * 2.5
        s += T(x, yy, a, 1.7, K) + T(75, yy, b + '%', 1.7, R, 'end', 700, MONO)
        s += L(x, yy + .8, 75, yy + .8, .1, G2)
    s += lab(x, 23.0, 'CHILD < 1 yr', w=700, size=1.9)
    s += T(x, 26.0, 'head', 1.7) + T(75, 26.0, '18%', 1.7, R, 'end', 700, MONO)
    s += T(x, 28.5, 'each leg', 1.7) + T(75, 28.5, '14%', 1.7, R, 'end', 700, MONO)
    s += lab(x, 32.6, 'their palm +\nfingers ≈ 1%', size=1.7, lh=2.05, w=700)
    s += lab(x, 37.4, 'count partial\nand full\nthickness only', size=1.6, lh=1.95, c=G1)
    return svg(75, h + 1.6, s)

# ---------------------------------------------------------------- carries (CC0 Wikimedia "Two person carry") + blanket litter (drawn)
@register('carry')
def carry():
    v, h = vec('Two_person_carry.svg', 0, 4.0, 36, (0, 0, 321, 287))
    s = T(0, 2.4, 'TWO-PERSON CARRIES', 2.0, K, weight=700)
    s += callout('A', 1.4, h + 6.6, 1.2) + T(3.2, h + 7.4, 'two-hand seat', 1.75, K, weight=700)
    s += callout('B', 20.0, h + 6.6, 1.2) + T(21.8, h + 7.4, 'walking assist', 1.75, K, weight=700)
    s += T(0, h + 10.6, 'carriers grip wrists under the thighs', 1.6, G1) + T(0, h + 12.8, 'and behind the back; walk in step', 1.6, G1)
    s += v
    x0, x1, lw = 40.0, 75.0, .45
    s += T(x0, 2.4, 'BLANKET LITTER (end view)', 2.0, K, weight=700)
    p1 = x0 + (x1 - x0) / 3; r = 1.25
    # step 1
    y = 11.0
    s += callout('1', x0 + 1.2, 5.6, 1.2) + T(x0 + 3.0, 6.4, 'lay a pole at one-third', 1.75)
    s += L(x0, y, x1, y, lw) + C(p1, y - r - lw / 2, r, .3, K, G2)
    # step 2: short third folded back over pole 1, pole 2 on the double layer
    y = 24.0; f = p1 + (p1 - x0)
    s += callout('2', x0 + 1.2, 15.0, 1.2) + T(x0 + 3.0, 15.8, 'fold it over; pole 2 on the', 1.75) + T(x0 + 3.0, 18.0, 'double layer', 1.75)
    c1 = y - r - lw / 2
    s += P(f'M{x1},{y} L{p1},{y} A{r+lw/2},{r+lw/2} 0 0 1 {p1},{c1-r-lw/2} L{f},{c1-r-lw/2}', lw) + C(p1, c1, r, .3, K, G2)
    p2 = f - 2.5
    s += C(p2, c1 - r - lw - r, r, .3, K, G2)
    # step 3: the long end folded back over pole 2
    y = 38.0
    s += callout('3', x0 + 1.2, 27.8, 1.2) + T(x0 + 3.0, 28.6, 'fold the long end back', 1.75) + T(x0 + 3.0, 30.8, 'over pole 2', 1.75)
    c1 = y - r - lw / 2; top1 = c1 - r - lw / 2
    s += P(f'M{p2},{y} L{p1},{y} A{r+lw/2},{r+lw/2} 0 0 1 {p1},{top1} L{f},{top1}', lw) + C(p1, c1, r, .3, K, G2)
    c2 = top1 - lw / 2 - r
    top2 = c2 - r - lw / 2
    s += P(f'M{p2},{y} L{p2+3.4},{y} C{p2+r+4.6},{y} {p2+r+4.0},{top2} {p2},{top2} L{p1-3.5},{top2}', lw)
    s += C(p2, c2, r, .3, K, G2)
    s += T(x0, 42.4, "the patient's weight locks the folds", 1.6, R, weight=700)
    s += T(x0, 44.6, 'poles 2–2.5 m · blanket ≈ 2 × 1.5 m', 1.6, G1)
    return svg(75, 45.6, s)
