from figs import *
# Solid pictogram style (ISO 7010-like): rescuer black, casualty gray, action red.
# Overlaps are separated by a white halo.
CAS = '#9a9a9a'   # casualty tint (K 40%)
RES = K

def limb(pts, w, c, halo=0.0):
    d = 'M' + ' L'.join(f'{x:.2f},{y:.2f}' for x, y in pts)
    s = P(d, w + 2 * halo, '#fff') if halo else ''
    return s + P(d, w, c)

def head(x, y, r, c, halo=0.0):
    return (C(x, y, r + halo, 0, fill='#fff') if halo else '') + C(x, y, r, 0, fill=c)

def person(parts, c, halo=0.7):
    """parts: list of ('l', pts, w) or ('h', x, y, r). Halo pass for all parts first, then fill."""
    a = b = ''
    for p in parts:
        if p[0] == 'l':
            d = 'M' + ' L'.join(f'{x:.2f},{y:.2f}' for x, y in p[1])
            if halo: a += P(d, p[2] + 2 * halo, '#fff')
            b += P(d, p[2], c)
        else:
            if halo: a += C(p[1], p[2], p[3] + halo, 0, fill='#fff')
            b += C(p[1], p[2], p[3], 0, fill=c)
    return a + b

def ground(x1, x2, y):
    s = L(x1, y, x2, y, 0.35)
    for x in range(int(x1) + 1, int(x2), 2): s += L(x + 1.2, y + 0.2, x, y + 1.4, 0.15, G1)
    return s

def label(x, y, txt, anchor='start', c=K, w=400, size=1.95):
    out = ''
    for i, t in enumerate(txt.split('\n')):
        out += T(x, y + i * 2.4, t, size, c, anchor, w)
    return out

@register('cpr')
def cpr():
    s = ground(0, 45, 42.2)
    # casualty supine (behind)
    s += person([('l', [(10.6, 38.4), (26.5, 38.6)], 6.0),
                 ('l', [(26.5, 39.2), (35.5, 39.6), (42.5, 40.0)], 3.6),
                 ('l', [(42.6, 40.4), (43.4, 37.2)], 1.8),
                 ('h', 6.2, 38.4, 2.7)], CAS, 0)
    # rescuer kneeling in front, knees on the ground beside the chest
    s += person([('l', [(33.5, 41.6), (24.5, 41.4)], 3.0),            # shin on ground
                 ('l', [(24.5, 41.0), (25.5, 29.0)], 4.2),            # thigh, upright
                 ('l', [(25.5, 29.0), (17.6, 18.0)], 6.2),            # torso leaning over
                 ('l', [(17.6, 18.0), (16.9, 34.4)], 2.4),            # arm locked
                 ('h', 14.6, 13.6, 2.8)], RES, 0.7)
    s += Rect(14.3, 34.2, 5.2, 1.5, 0, K, R, 0.5)
    s += arrow(11.5, 24.0, 11.5, 33.4, 0.45, R, 1.2)
    s += L(17.3, 7.0, 17.3, 12.0, 0.25, R, '0.7 0.6')
    s += label(18.6, 7.2, 'shoulders over hands', c=R, w=700)
    s += label(0.5, 22.0, 'push\nstraight\ndown', c=R, w=700)
    s += label(0, 46.2, 'kneel close · arms locked · use body weight', c=G1)
    ox = 48
    s += P(f'M{ox+2.5},6 Q{ox+13.5},2.5 {ox+24.5},6 L{ox+26},31 Q{ox+13.5},37 {ox+1},31 Z', 0, K, G3)
    s += L(ox + 13.5, 6.5, ox + 13.5, 26.5, 0.8, G1)
    s += L(ox + 4, 16.5, ox + 23, 16.5, 0.2, G1, '0.6 0.5')
    s += T(ox + 23.5, 15.6, 'nipple', 1.6, G1, 'end'); s += T(ox + 23.5, 17.8, 'line', 1.6, G1, 'end')
    s += T(ox + 14.6, 9.2, 'breastbone', 1.7, G1)
    s += f'<ellipse cx="{ox+13.5}" cy="21.4" rx="3.5" ry="2.5" fill="{R}"/>'
    s += T(ox + 13.5, 35.2, 'heel of hand on the', 1.95, K, 'middle', 700)
    s += T(ox + 13.5, 37.6, 'lower half of breastbone', 1.95, K, 'middle', 700)
    s += T(ox + 13.5, 41.6, '5–6 cm', 3.0, R, 'middle', 700, MONO)
    s += T(ox + 13.5, 45.4, '100–120 / min', 2.6, R, 'middle', 700, MONO)
    s += callout('A', 1.6, 1.8); s += callout('B', ox, 1.8)
    return svg(75, 47, s)

@register('infantcpr')
def infantcpr():
    s = ''
    cx = 17
    s += C(cx, 8.5, 5.2, 0, fill=CAS)
    s += P(f'M{cx-7},15.5 Q{cx},13 {cx+7},15.5 L{cx+7.8},31 Q{cx},35 {cx-7.8},31 Z', 0, K, CAS)
    s += L(cx - 6.5, 20, cx + 6.5, 20, 0.25, '#fff', '0.6 0.5')
    s += T(cx + 9, 20.6, 'nipple line', 1.7, G1)
    # hands encircling (black) with thumbs (red)
    for sg in (-1, 1):
        s += P(f'M{cx+sg*2.4},23.6 Q{cx+sg*11},23 {cx+sg*10},32 Q{cx+sg*7},36.5 {cx+sg*1.5},35.4', 2.0, '#fff')
        s += P(f'M{cx+sg*2.4},23.6 Q{cx+sg*11},23 {cx+sg*10},32 Q{cx+sg*7},36.5 {cx+sg*1.5},35.4', 1.3, K)
        s += f'<ellipse cx="{cx+sg*1.25}" cy="22.4" rx="1.05" ry="1.8" fill="{R}" stroke="#fff" stroke-width="0.35"/>'
    s += T(cx, 40, 'two thumbs, hands encircle', 1.95, K, 'middle', 700)
    s += T(cx, 42.4, 'just below the nipple line', 1.85, G1, 'middle')
    ox = 41
    s += C(ox + 5, 28.6, 3.4, 0, fill=CAS)
    s += Rect(ox + 8, 26.5, 22, 7, 0, K, CAS, 3)
    s += person([('l', [(ox + 19, 9), (ox + 19, 24.6)], 2.4)], RES, 0.5)
    s += Rect(ox + 16.6, 24.6, 4.8, 1.6, 0, K, R, 0.5)
    s += arrow(ox + 23.5, 14, ox + 23.5, 23.5, 0.4, R, 1.1)
    s += L(ox + 31, 26.5, ox + 33.5, 26.5, 0.2, G1); s += L(ox + 31, 33.5, ox + 33.5, 33.5, 0.2, G1)
    s += T(ox + 19, 6.5, 'or: heel of one hand', 1.95, K, 'middle', 700)
    s += T(ox + 17, 38.4, 'push ⅓ of chest depth', 1.95, K, 'middle')
    s += T(ox + 17, 42.4, '≈ 4 cm infant', 2.4, R, 'middle', 700, MONO)
    s += T(ox + 17, 45.2, '≈ 5 cm child', 2.4, R, 'middle', 700, MONO)
    return svg(75, 46, s)

@register('recovery')
def recovery():
    s = ''
    G4 = '#b5b5b5'
    # ground-side arm (out at right angle, elbow bent, palm up)
    s += person([('l', [(16.5, 21.5), (17.5, 31.5), (8.5, 32.5)], 2.6)], G4, 0)
    s += C(8.0, 32.6, 1.4, 0, fill=G4)
    # bottom leg straight
    s += person([('l', [(36.5, 20.6), (50, 20.4), (62.5, 20.6)], 4.0), ('l', [(62.5, 20.6), (64, 18.0)], 2.0)], G4, 0.6)
    # torso + head
    s += person([('l', [(14.5, 20.8), (36.5, 21.2)], 7.4), ('h', 9.6, 19.8, 3.5)], CAS, 0.6)
    s += C(7.6, 21.6, 0.45, 0, fill='#fff')
    # top leg: hip→knee forward 90°, shin parallel to body
    s += person([('l', [(35.5, 23.0), (36.5, 33.6), (49.5, 33.8)], 4.4), ('l', [(49.5, 33.8), (50.6, 31.0)], 2.0)], CAS, 0.6)
    # top arm: hand under cheek
    s += person([('l', [(17.0, 19.5), (20.5, 27.4), (11.4, 25.8)], 2.4)], CAS, 0.6)
    s += arrow(6.0, 22.6, 3.6, 26.4, 0.35, R, 1.0)
    s += callout('1', 12.0, 39.4); s += label(14.2, 40.1, 'near arm out at 90°, palm up')
    s += callout('2', 2.0, 12.6); s += label(4.2, 13.3, 'back of hand under cheek')
    s += callout('4', 36.5, 43.0); s += label(38.7, 43.7, 'top hip & knee at 90°')
    s += callout('5', 1.6, 30.5); s += label(0.2, 35.6, 'head tilted\nback, mouth\ndown')
    s += label(64.6, 24.6, 'bottom leg\nstraight', 'end', G1)
    s += label(40, 5.8, 'seen from above · casualty on their side', 'middle', G1)
    # step 3 inset: knee pull
    s += Rect(57.5, 29.6, 17, 13, 0.25, K, '#fff')
    s += callout('3', 59.3, 31.4, 1.3)
    s += person([('l', [(61, 39.5), (71, 39.5)], 3.0), ('l', [(68, 39.2), (69.5, 33.5), (73, 39.2)], 2.0)], CAS, 0.4)
    s += arrow(69.0, 32.0, 64.5, 32.0, 0.35, R, 0.9)
    s += T(66, 42, 'pull knee: roll', 1.6, K, 'middle')
    return svg(75, 45, s)

@register('choking')
def choking():
    s = ground(0, 75, 44)
    # A back blows
    s += person([('l', [(5.5, 21.5), (12, 24), (18, 21)], 1.9)], RES, 0)          # supporting arm, behind casualty
    s += person([('l', [(10.5, 43.4), (11.5, 26.0)], 3.2), ('l', [(11.5, 26.0), (3.0, 16.8)], 5.8),
                 ('l', [(5.2, 18.6), (3.8, 26.5)], 2.0), ('h', 1.6, 13.0, 2.6)], CAS, 0)
    s += person([('l', [(21.5, 43.4), (20.8, 26.5)], 3.2), ('l', [(17.5, 43.4), (19.5, 27.5)], 3.0),
                 ('l', [(20.8, 26.5), (23.0, 9.5)], 5.6), ('h', 23.8, 5.4, 2.5),
                 ('l', [(22.5, 13.0), (18.0, 20.5)], 1.9),
                 ('l', [(23.2, 11.0), (16.5, 9.6), (9.9, 15.2)], 1.9)], RES, 0.6)
    s += C(9.6, 15.6, 1.2, 0, fill=R)
    s += arrow(13.5, 5.0, 10.3, 13.4, 0.45, R, 1.1)
    s += label(12.6, 3.0, '5 × heel of hand', c=R, w=700)
    s += label(1, 48.2, 'A  5 back blows · between the shoulder blades', w=700)
    # B abdominal thrusts: rescuer behind (right), casualty in front (left)
    ox = 44
    s += person([('l', [(ox + 19, 43.4), (ox + 18.5, 26.5)], 3.4), ('l', [(ox + 14.5, 43.4), (ox + 17.5, 27.5)], 3.2),
                 ('l', [(ox + 18.5, 26.5), (ox + 18.5, 11.5)], 6.2), ('h', ox + 19.2, 6.6, 2.7)], RES, 0)
    s += person([('l', [(ox + 10, 43.4), (ox + 10, 26.0)], 3.4), ('l', [(ox + 10, 26.0), (ox + 9.6, 11.5)], 5.8),
                 ('l', [(ox + 9.6, 12.6), (ox + 6.4, 16.6), (ox + 7.4, 12.2)], 1.8), ('h', ox + 8.8, 6.8, 2.6)], CAS, 0.7)
    s += person([('l', [(ox + 17.5, 13.0), (ox + 13.0, 20.0), (ox + 6.6, 22.0)], 1.9)], RES, 0.55)
    s += C(ox + 6.4, 22.0, 1.4, 0, fill=R)
    s += arrow(ox + 1.0, 27.5, ox + 4.8, 23.2, 0.45, R, 1.1)
    s += label(ox - 1.5, 31.0, 'in &\nup', c=R, w=700)
    s += label(ox + 22.5, 20.0, 'fist above\nnavel,\nbelow ribs')
    s += label(ox + 1, 48.2, 'B  5 abdominal thrusts', w=700)
    s += T(36.5, 30, '⇄', 6, R, 'middle', 700)
    return svg(75, 49, s)

@register('tourniquet')
def tourniquet():
    s = ''
    # thigh + lower leg in side view (casualty gray)
    s += P('M1,6 Q2,4.5 4,5 L38,9.5 Q42,10 44,11 L67,13.5 L68.5,6.5 Q70,5 72.5,6.5 L73.5,17 Q73,20 70,20 L44,20.5 Q41,21.5 38,21.5 L4,25 Q1.5,25 1,23 Z', 0, K, CAS)
    s += L(41, 8.5, 41, 22.5, 0.3, '#fff', '0.8 0.6')
    s += T(41, 26.2, '✕ knee: never on a joint', 1.95, K, 'middle', 700)
    # wound
    wx, wy = 30, 15.5
    s += P(f'M{wx-1.6},{wy-1.2} L{wx+1.6},{wy+1.2} M{wx-1.6},{wy+1.2} L{wx+1.6},{wy-1.2}', 0.9, R)
    s += T(wx, 7.0, 'wound', 1.95, R, 'middle', 700)
    # tourniquet band + windlass
    tx = 19
    s += Rect(tx - 1.8, 6.6, 3.6, 18.6, 0, K, K, 0.5)
    s += P(f'M{tx-4.5},5.6 L{tx+5.5},3.4', 1.4, '#fff'); s += L(tx - 4.5, 5.6, tx + 5.5, 3.4, 1.0, K)
    s += Rect(0.5, 0.3, 12.6, 3.4, 0.3, R, '#fff', 0.4)
    s += T(6.8, 2.7, 'TQ 14:32', 2.0, R, 'middle', 700, MONO)
    # dimension 5-7 cm
    y = 29.5
    s += L(tx, 26, tx, y + 1, 0.2); s += L(wx, 19, wx, y + 1, 0.2)
    s += arrow((tx + wx) / 2 - 2.5, y, tx + 0.2, y, 0.25, K, 0.8) + arrow((tx + wx) / 2 + 2.5, y, wx - 0.2, y, 0.25, K, 0.8)
    s += T((tx + wx) / 2, y + 0.7, '5–7 cm', 1.95, K, 'middle', 700, MONO)
    s += arrow(13, 32.6, 2, 32.6, 0.35, K, 1.0); s += label(14, 33.2, 'toward the heart: the TQ goes on this side')
    # improvised sequence
    y0 = 37.5
    labs = ['wide band, knot', 'stick on knot, knot', 'twist till it stops', 'lock stick, write time']
    for i, lb in enumerate(labs):
        x = 1 + i * 18.6
        s += Rect(x, y0, 16.4, 6.4, 0, K, CAS, 3)
        s += Rect(x + 7.0, y0 - 0.5, 2.4, 7.4, 0, K, K, 0.3)
        if i >= 1: s += P(f'M{x+2.8},{y0+1.6} L{x+13.6},{y0-1.4}', 1.4, '#fff') + L(x + 2.8, y0 + 1.6, x + 13.6, y0 - 1.4, 0.9, K)
        if i == 2: s += P(f'M{x+13.4},{y0-3.3} A3.2,1.7 0 0 1 {x+14.6},{y0+1.0}', 0.35, R) + f'<path d="M{x+14.6},{y0+1.2} l-1.1,-.6 l.9,-.6 Z" fill="{R}"/>'
        if i == 3: s += Rect(x + 11.2, y0 + 1.6, 3.6, 2.6, 0.3, R, '#fff') + T(x + 13, y0 + 3.5, 'T', 1.6, R, 'middle', 700, MONO)
        s += callout(str(i + 1), x + 1.3, y0 - 1.4, 1.25)
        s += T(x + 8.2, y0 + 9.3, lb, 1.75, K, 'middle')
    return svg(75, 48, s)

def nine_fig(ox, oy, labels, child=False, back=False):
    s = ''
    hr = 4.6 if child else 3.6
    hx, hy = ox + 11, oy + hr + 0.5
    ty0 = hy + hr + 0.8
    tw, th = 10.5, (12 if child else 15)
    lw = 4.6 if child else 4.8
    ll = 11 if child else 15
    fillT = G3 if back else R15
    s += C(hx, hy, hr, 0.3, K, fillT)
    s += Rect(hx - tw / 2, ty0, tw, th, 0.3, K, fillT, 1.2)
    for sg in (-1, 1):
        ax = hx + sg * (tw / 2 + 1.7)
        s += Rect(ax - 1.4, ty0 + 0.3, 2.8, th + 1.2, 0.3, K, '#fff', 1.2)
        lx = hx + sg * (lw / 2 + 0.25)
        s += Rect(lx - lw / 2, ty0 + th + 0.4, lw, ll, 0.3, K, '#fff', 1.2)
        s += T(ax, ty0 + th / 2 + 0.8, labels['arm'], 1.9, K, 'middle', 700, MONO, rot=-90)
        s += T(lx, ty0 + th + ll / 2 + 1.3, labels['leg'], 2.4, K, 'middle', 700, MONO)
    if not back and not child:
        s += Rect(hx - 1.1, ty0 + th - 0.3, 2.2, 1.6, 0, K, K, 0.3)
    s += T(hx, hy + 0.9, labels['head'], 2.5, K, 'middle', 700, MONO)
    s += T(hx, ty0 + th / 2 + 0.9, labels['trunk'], 2.8, R if not back else K, 'middle', 700, MONO)
    return s

@register('nines')
def nines():
    s = ''
    s += nine_fig(0, 3, dict(head='4½', trunk='18', arm='4½', leg='9'))
    s += nine_fig(24, 3, dict(head='4½', trunk='18', arm='4½', leg='9'), back=True)
    s += nine_fig(50, 3, dict(head='18', trunk='36', arm='9', leg='14'), child=True)
    s += T(11, 1.8, 'ADULT · FRONT %', 1.8, K, 'middle', 700, MONO)
    s += T(35, 1.8, 'ADULT · BACK %', 1.8, K, 'middle', 700, MONO)
    s += T(61, 1.8, 'CHILD · WHOLE %', 1.8, K, 'middle', 700, MONO)
    s += T(11, 46.4, 'genitals 1', 1.8, K, 'middle', 400, MONO)
    s += T(61, 46.4, 'trunk = front 18 + back 18', 1.7, K, 'middle', 400, MONO)
    s += T(37.5, 50.2, 'ADULT TOTAL: head 9 · arms 9+9 · trunk 36 · legs 18+18 · genitals 1 = 100', 1.75, R, 'middle', 700)
    return svg(75, 51.5, s)
