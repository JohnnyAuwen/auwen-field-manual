"""v09.1 medical illustrations: line art (lineart.Body), 1970s handbook style."""
import math
from figs import *
from lineart import Body, blob, layers, pt, ik, poly
W = '#fff'
SKIN = '#fff'          # rescuer
CASF = '#e4e4e4'       # casualty tint
LW = 0.28

def ground(x1, x2, y, hatch=True):
    s = L(x1, y, x2, y, 0.35)
    if hatch:
        for x in range(int(x1) + 1, int(x2), 2): s += L(x + 1.0, y + 0.15, x, y + 1.2, 0.13, G1)
    return s

def lab(x, y, txt, anchor='start', c=K, w=400, size=1.95, lh=2.35):
    size = max(float(size), 1.95)
    lh = max(float(lh), round(size * 1.15, 2))
    return ''.join(T(x, y + i * lh, t, size, c, anchor, w) for i, t in enumerate(txt.split('\n')))

def leader(x1, y1, x2, y2, c=K):
    return L(x1, y1, x2, y2, 0.15, c) + C(x2, y2, 0.35, 0, fill=c)

def dim_v(x, y1, y2, text, c=R, side=1):
    s = L(x, y1, x, y2, 0.2, c)
    for y, d in ((y1, 1), (y2, -1)):
        s += f'<path d="M{x},{y} l-.6,{1.2*d} l1.2,0 Z" fill="{c}"/>'
    s += T(x + side * 1.0, (y1 + y2) / 2 + .7, text, 2.0, c, 'start' if side > 0 else 'end', 700, MONO)
    return s

def hand_top(cx, cy, ang, sc=1.0, fill=W, thumb=1):
    """open hand seen from the back: palm + 4 fingers + thumb; ang = finger direction."""
    a = ang
    palm = blob([(*pt((cx, cy), a + 180, 1.2 * sc), 1.3 * sc), (*pt(pt((cx, cy), a, .9 * sc), a + 90, 1.0 * sc), .75 * sc),
                 (*pt(pt((cx, cy), a, .9 * sc), a - 90, 1.0 * sc), .75 * sc)])
    sh = [palm]
    for i, off in enumerate((-1.5, -.5, .5, 1.5)):
        base = pt(pt((cx, cy), a, 1.4 * sc), a + 90, off * .62 * sc)
        ln = (2.4, 2.8, 2.7, 2.1)[i] * sc
        sh.append(blob([(*base, .34 * sc), (*pt(base, a + off * 3, ln), .28 * sc)]))
    tb = pt(pt((cx, cy), a + 180, .6 * sc), a + 90 * thumb, 1.3 * sc)
    sh.append(blob([(*tb, .4 * sc), (*pt(tb, a + 55 * thumb, 2.0 * sc), .3 * sc)]))
    return sh

@register('cpr')
def cpr():
    s = ground(0, 44, 44)
    # A: side view, rescuer kneeling; casualty seen end-on from the head
    B = Body(2.0)
    # casualty: chest cross-section + head (crown toward us)
    cas = [f'M23.8,44 C23.8,38.8 27,37.4 30,37.4 C33,37.4 36.2,38.8 36.2,44 Z']
    shoulders = ['M21.2,44 C21.3,40.8 23.5,39.8 26,40 L34,40 C36.5,39.8 38.7,40.8 38.8,44 Z']
    head = [blob([(30, 41.3, 2.5)])]
    hip, knee, ank = (22.4, 34.6), (21.6, 43.0), (13.4, 43.0)
    shp = (29.4, 27.4)
    hc = pt(shp, -62, B.S['neck'])
    near_leg = B.leg(hip, knee, ank, 180 + 8)
    far_leg = B.leg((hip[0] + .6, hip[1]), (knee[0] + 1.4, knee[1]), (ank[0] + 1.4, ank[1]), 188)
    trunk = B.trunk(hip, shp, 0, hc, 62)
    target = (29.9, 37.0)
    el, wr = ik(shp, target, B.S['uarm'], B.S['farm'], 1)
    near_arm = B.arm(shp, el, wr, 92)
    s += layers([(far_leg, '#f2f2f2'), (shoulders, CASF), (cas, CASF), (head, CASF)], LW)
    s += P('M27.6,40.2 Q30,39.2 32.4,40.2', .18, G1)  # hairline
    s += layers([(near_leg, W), (trunk, W), (near_arm, W)], LW)
    # compression arrow + depth
    s += arrow(36.0, 28.5, 36.0, 35.2, .45, R, 1.2)
    s += dim_v(39.6, 37.4, 41.6, '5–6 cm', R)
    s += L(29.4, 22.4, 29.4, 36.6, .2, R, '0.8 0.6')
    s += lab(2, 20.0, 'shoulders\ndirectly over\nthe hands', w=700)
    s += leader(14.6, 21.2, 27.8, 26.4)
    s += lab(2, 31.0, 'arms\nlocked\nstraight')
    s += leader(9.0, 32.0, 28.6, 31.6)
    s += lab(44, 40.4 - 14.5, '', 'end')
    s += T(0.5, 47.6, 'casualty seen from the head end · let the chest rise fully', 1.85, G1)
    s += callout('A', 1.6, 1.8)
    # B: hand position on the chest (from above)
    ox = 47
    torso = blob([(ox + 6, 9.5, 3.4), (ox + 20, 9.5, 3.4), (ox + 7.5, 30, 3.2), (ox + 18.5, 30, 3.2)])
    neckp = blob([(ox + 13, 4.8, 2.2), (ox + 13, 7.6, 2.2)])
    s += layers([([neckp, torso], CASF)], LW)
    s += L(ox + 13, 8.5, ox + 13, 24.5, .35, G1)                      # sternum
    s += P(f'M{ox+13},8.5 m-1.6,0 l3.2,0', .3, G1)
    for y in (12.5, 16, 19.5, 23):                                       # ribs
        s += P(f'M{ox+12.2},{y} Q{ox+7.5},{y+.8} {ox+4.6},{y+3}', .15, G2) + P(f'M{ox+13.8},{y} Q{ox+18.5},{y+.8} {ox+21.4},{y+3}', .15, G2)
    s += L(ox + 4.5, 17.2, ox + 21.5, 17.2, .2, G1, '0.6 0.5')
    s += T(ox + 3.6, 17.8, 'nipples', 1.6, G1, 'end')
    s += layers([(hand_top(ox + 13, 21.0, -90, .95, W, 1), W)], .22)
    s += layers([(hand_top(ox + 13.2, 20.4, -78, .9, W, -1), W)], .22)
    s += C(ox + 13, 21.6, 1.2, .35, R, 'none')
    s += leader(ox + 3.0, 35.0, ox + 11.8, 22.2, R)
    s += T(ox + 13, 34.6, 'heel of hand on the', 1.9, K, 'middle', 700)
    s += T(ox + 13, 36.9, 'lower half of the breastbone', 1.9, K, 'middle', 700)
    s += T(ox + 13, 41.0, '100–120 / min', 2.6, R, 'middle', 700, MONO)
    s += T(ox + 13, 44.2, '30 : 2 or hands-only', 2.0, K, 'middle', 700, MONO)
    s += callout('B', ox, 1.8)
    return svg(75, 48.5, s)

def arm_side(x0, y0, sc=1.0, fill=CASF, cid='armc'):
    """left arm, side view, cut at the shoulder (break line at x0), extended right, thumb up."""
    S = lambda dx, dy: (x0 + dx * sc, y0 + dy * sc)
    sh, bic, el, fa, wr = S(-3, -.4), S(11, -.8), S(27, .3), S(36, -.2), S(50, .6)
    shapes = [blob([(*sh, 7.2 * sc), (*S(4, -.2), 6.4 * sc), (*bic, 5.1 * sc), (*S(20, 0), 4.5 * sc), (*el, 3.9 * sc)]),
              blob([(*el, 4.0 * sc), (*fa, 3.9 * sc), (*S(44, .3), 3.0 * sc), (*S(49.6, .6), 2.45 * sc)])]
    def pp(pts):
        return ' '.join(f'{S(a, b)[0]:.2f},{S(a, b)[1]:.2f}' for a, b in pts)
    hand = (f'M{pp([(49,-1.9)])} C{pp([(52,-2.2),(54,-2.9),(57,-3.6)])} C{pp([(59.5,-4.4),(61.2,-3.9),(60.6,-2.9)])} '
            f'C{pp([(60.2,-2.2),(58.5,-1.8),(58.0,-1.4)])} C{pp([(61,-1.6),(65,-1.3),(68.2,-.9)])} '
            f'C{pp([(69.6,-.7),(69.8,1.1),(68.4,1.3)])} C{pp([(65,1.6),(62,2.2),(59.5,2.6)])} C{pp([(56.5,3.4),(53,3.4),(49,3.0)])} Z')
    clip = f'<defs><clipPath id="{cid}"><rect x="{x0}" y="{y0-12*sc}" width="{80*sc}" height="{24*sc}"/></clipPath></defs>'
    s = clip + f'<g clip-path="url(#{cid})">' + layers([(shapes, fill)], LW) + '</g>'
    s += P(hand, LW, K, fill)
    s += P(f'M{pp([(49.15,-1.55)])} L{pp([(49.15,2.65)])}', LW * 1.6, fill)
    s += P(f'M{pp([(59.4,.1)])} L{pp([(67.8,.2)])}', .15, G1) + P(f'M{pp([(58.6,1.3)])} L{pp([(66.4,1.2)])}', .15, G1)
    # break line (technical drawing convention for a cut-off limb)
    yt, yb = y0 - 7.6 * sc, y0 + 7.4 * sc
    s += P(f'M{x0},{yt-.6} L{x0},{y0-2.5} l-1,1 l2,1.6 l-1,1 L{x0},{yb+.6}', .3, K)
    s += P(f'M{S(24.6,-2.4)[0]:.2f},{S(24.6,-2.4)[1]:.2f} q{1.4*sc:.2f},{2.4*sc:.2f} 0,{4.8*sc:.2f}', .18, G1)   # elbow crease
    s += P(f'M{S(55,-1.0)[0]:.2f},{S(55,-1.0)[1]:.2f} q{1.6*sc:.2f},{1.2*sc:.2f} {3.4*sc:.2f},{.9*sc:.2f}', .15, G1)  # thumb web
    return s, dict(sh=sh, el=el, wr=wr, S=S)

def cat_band(x, yt, yb, sc=1.0, rod=True, tag=None, rod_ang=-28):
    """CAT-style band across a limb between yt..yb at x (band width 3.8*sc)."""
    w = 3.8 * sc
    s = P(f'M{x-w/2:.2f},{yt:.2f} Q{x-w/2-1.2*sc:.2f},{(yt+yb)/2:.2f} {x-w/2:.2f},{yb:.2f} L{x+w/2:.2f},{yb:.2f} Q{x+w/2-1.2*sc:.2f},{(yt+yb)/2:.2f} {x+w/2:.2f},{yt:.2f} Z',
          LW, K, '#3a3a3a')
    s += P(f'M{x:.2f},{yt+.4:.2f} Q{x-1.2*sc:.2f},{(yt+yb)/2:.2f} {x:.2f},{yb-.4:.2f}', .15, '#9a9a9a', dash='0.5 0.4')   # stitching
    if rod:
        cy = yt + (yb - yt) * .42
        a = math.radians(rod_ang); l = 5.2 * sc
        x1, y1, x2, y2 = x - l * math.cos(a), cy - l * math.sin(a), x + l * math.cos(a), cy + l * math.sin(a)
        s += layers([([blob([(x1, y1, .75 * sc), (x2, y2, .75 * sc)])], '#fff')], LW)
        s += layers([([blob([(x - 1.6 * sc, cy - .9 * sc, 1.1 * sc), (x + 1.6 * sc, cy + .9 * sc, 1.1 * sc)])], '#7a7a7a')], .2)  # windlass housing
    if tag:
        s += Rect(x - 4.5 * sc, yt - 4.6 * sc, 9 * sc, 3.2 * sc, .3, R, '#fff', .4)
        s += T(x, yt - 2.4 * sc, tag, 1.9 * sc, R, 'middle', 700, MONO)
        s += L(x, yt - 1.4 * sc, x, yt, .2, R)
    return s

@register('tourniquet')
def tourniquet():
    s = ''
    arm, J = arm_side(4, 15.5, 1.0)
    s += arm
    S = J['S']
    # wound on mid upper arm (front), band 5–7 cm toward the heart
    wx = S(16.5, 0)[0]
    bx = wx - 9.0
    s += cat_band(bx, S(0, -5.7)[1], S(0, 5.6)[1], 1.0, True, 'T 14:32')
    s += P(f'M{wx-1.6:.2f},{S(0,-1.2)[1]:.2f} l1,.9 l.9,-.8 l.8,.9 l.9,-.7', .6, R)
    for i in range(3):
        s += P(f'M{wx-.6+i*.7:.2f},{S(0,0.2)[1]:.2f} q.2,1.4 -.1,2.4', .35, R)
    s += lab(wx + 2.4, 6.4, 'wound', c=R, w=700)
    s += leader(wx + 2.0, 6.8, wx + .4, S(0, -1.6)[1], R)
    # dimension: band edge → wound
    y = 24.4
    e = bx + 1.9
    s += L(e, S(0, 5.8)[1], e, y + 1, .15) + L(wx, S(0, 3.2)[1], wx, y + 1, .15)
    s += arrow(e + (wx - e) / 2, y, e + .1, y, .2, K, .7) + arrow(e + (wx - e) / 2, y, wx - .1, y, .2, K, .7)
    s += T((e + wx) / 2, y + 2.7, '5–7 cm', 2.0, K, 'middle', 700, MONO)
    s += T(wx + 1.2, y + 2.5, '(2–3 in)', 1.7, G1, 'start')
    # joint warning at elbow
    ex, ey = S(25.4, .2)          # on the elbow crease, on the limb
    s += L(ex - 1.5, ey - 1.5, ex + 1.5, ey + 1.5, 1.1, '#fff') + L(ex - 1.5, ey + 1.5, ex + 1.5, ey - 1.5, 1.1, '#fff')
    s += L(ex - 1.5, ey - 1.5, ex + 1.5, ey + 1.5, .5, R) + L(ex - 1.5, ey + 1.5, ex + 1.5, ey - 1.5, .5, R)
    s += T(ex, ey + 7.4, 'ELBOW', 1.6, G1, 'middle', 700, MONO)
    s += lab(ex + 4.2, 6.4, 'never over a joint', c=R, w=700)
    s += lab(ex + 4.2, 8.7, '(elbow, knee): go above it', c=G1)
    s += leader(ex + 4.0, 7.0, ex + 1.0, ey - 1.8, R)
    # labels
    s += lab(0.5, 2.4, 'windlass rod', w=700); s += leader(2.5, 3.2, bx - 3.2, S(0, -2.2)[1])
    s += lab(bx + 6.5, 2.4, 'time tag', c=R, w=700)
    s += arrow(19, 29.4, 1, 29.4, .3, K, .9); s += lab(20.2, 30.0, 'toward the heart', c=G1)
    s += T(74.5, 30.2, 'scale ≈ 1 : 10', 1.6, G1, 'end')
    # step panels
    y0 = 33.0; pw = 17.6; ph = 15.8
    steps = [('1', 'strap round the limb,\npull tight, fasten', 'route'), ('2', 'twist the rod until\nthe bleeding stops', 'twist'),
             ('3', 'lock the rod in\nthe clip, strap it', 'lock'), ('4', 'write the time;\nnever loosen it', 'time')]
    for i, (n, t, kind) in enumerate(steps):
        x = .4 + i * (pw + 1.2)
        s += Rect(x, y0, pw, ph, .25, K, '#fff')
        cy = y0 + 5.6
        s += layers([([blob([(x - 2, cy, 3.0), (x + pw + 2, cy, 2.7)])], CASF)], LW).replace('<path', '<path clip-path="url(#cp%d)"' % i)
        s = s.replace('', '')
        s += f'<defs><clipPath id="cp{i}"><rect x="{x+.15}" y="{y0+.15}" width="{pw-.3}" height="{ph-.3}"/></clipPath></defs>'
        bx2 = x + pw * .5
        s += cat_band(bx2, cy - 3.3, cy + 3.2, .7, kind != 'route', 'T 14:32' if kind == 'time' else None, -35 if kind != 'lock' else 0)
        if kind == 'route':
            s += P(f'M{bx2+1.4},{cy+3.2} q3.5,1.2 5.4,-1.4', .5, '#3a3a3a') + arrow(bx2 + 5.6, cy + 1.6, bx2 + 7.2, cy - 1.6, .35, R, .9)
        if kind == 'twist':
            s += P(f'M{bx2+3.6},{cy-3.6} A4.2,2 0 1 1 {bx2-3.8},{cy-2.2}', .35, R) + f'<path d="M{bx2-3.8},{cy-2.0} l.3,-1.3 l.9,.9 Z" fill="{R}"/>'
        if kind == 'lock':
            s += P(f'M{bx2+3.4},{cy-1.4} l1.4,0 l0,2.4 l-1.4,0', .45, R)
        s += callout(n, x + 1.7, y0 + 1.7, 1.2)
        s += lab(x + .8, y0 + ph - 3.0, t, size=1.6, lh=1.9)
    return svg(75, 50, s)

def supine(hx, cy, rh, near='side', far='side', knee=False, fill=CASF, roll=False):
    """casualty on the back seen from above; head left, feet right; near side = +y (bottom)."""
    B = Body(rh)
    S = B.S; w = 1.5 * rh
    sh = (hx - S['torso'], cy); hc = (sh[0] - S['neck'] - rh * .55, cy)
    tr = B.trunk((hx, cy), sh, 0, hc, 0, front=True)
    shN, shF = (sh[0] + .5 * rh, cy + w), (sh[0] + .5 * rh, cy - w)
    hipN, hipF = (hx, cy + .55 * w), (hx, cy - .55 * w)
    def side_arm(s0, d):
        return B.arm(s0, (s0[0] + S['uarm'], s0[1] + d * .25 * rh), (s0[0] + S['uarm'] + S['farm'], s0[1] + d * .35 * rh), open_hand=True)
    back, front = [], []
    if near == 'side': back += side_arm(shN, 1)
    else:   # right angle, palm up, elbow bent toward the head
        el = (shN[0] - .2 * rh, shN[1] + S['uarm']); wr = (el[0] - S['farm'], el[1] + .1 * rh)
        back += B.arm(shN, el, wr, 180, open_hand=True)
    if far == 'side': back += side_arm(shF, -1)
    else:   # across the chest, back of hand to the near cheek
        el, wr = ik(shF, (hc[0] + .6 * rh, cy + .9 * rh), S['uarm'], S['farm'], -1)
        front += B.arm(shF, el, wr, 175, open_hand=True)
    # legs
    legN = B.leg(hipN, (hx + S['thigh'], hipN[1] + .2 * rh), (hx + S['thigh'] + S['shin'], hipN[1] + .3 * rh), 0)
    if knee:   # far knee raised: thigh foreshortened, foot flat by the other knee
        kn = (hx + S['thigh'] * .72, cy - .1 * rh); an = (hx + S['thigh'] * 1.05, cy + .1 * rh)
        legF = [blob([(*hipF, B.r('th0')), (*kn, B.r('th1') * 1.15)]), blob([(*kn, B.r('th1') * 1.05), (*an, B.r('sh1'))])]
    else:
        legF = B.leg(hipF, (hx + S['thigh'], hipF[1] - .2 * rh), (hx + S['thigh'] + S['shin'], hipF[1] - .3 * rh), 0)
    s = layers([(back + legN + (legF if not knee else []), fill), (tr, fill), ((legF if knee else []) + front, fill)], LW * .85)
    if knee: s += C(kn[0], kn[1], B.r('th1') * .55, .15, G1)
    return s, dict(sh=sh, hc=hc, hip=(hx, cy), knee=kn if knee else None)

@register('recovery')
def recovery():
    s = ''
    pw, ph = 24.4, 17.0
    titles = [('1', 'near arm out at a right\nangle, palm up'), ('2', 'far hand to near cheek;\nfar knee up'), ('3', 'pull the knee:\nroll them toward you')]
    for i, (n, t) in enumerate(titles):
        x = .3 + i * (pw + .9); y = .3
        s += Rect(x, y, pw, ph, .25, K, W)
        rh = 1.05
        fig, J = supine(x + 13.0, y + 6.6, rh, near='angle', far='side' if i == 0 else 'cheek', knee=i > 0)
        s += fig
        if i == 0:
            s += arrow(x + 7.4, y + 9.6, x + 6.2, y + 12.2, .3, R, .8)
        if i == 2:
            kx, ky = J['knee']
            s += arrow(kx + .8, ky - .2, kx + 2.0, ky + 6.4, .35, R, .9)
            s += P(f'M{x+3.2},{y+3.0} A5,4 0 0 1 {x+3.6},{y+10.8}', .3, R) + f'<path d="M{x+3.6},{y+10.8} l-1.1,-.4 l.9,-.9 Z" fill="{R}"/>'
        s += callout(n, x + 1.8, y + 1.8, 1.2)
        s += lab(x + .9, y + ph - 2.8, t, size=1.6, lh=1.85)
    # 4: final position, from above
    y0 = 18.6; s += Rect(.3, y0, 74.4, 27.6, .25, K, W)
    s += callout('4', 2.1, y0 + 1.9, 1.2)
    rh = 1.75; B = Body(rh); S = B.S
    hip = (40.0, y0 + 9.0); sh = (hip[0] - S['torso'], hip[1] + .3)
    hc = pt(sh, 196, S['neck'] + rh * .4)
    tr = B.trunk(hip, sh, 90, hc, 142)
    # bottom (far) leg nearly straight; top leg knee at a right angle in front
    legB = B.leg((hip[0] + .4, hip[1] - .4), (hip[0] + S['thigh'], hip[1] + .6), (hip[0] + S['thigh'] + S['shin'] * .98, hip[1] - .2), 90)
    knT = pt(hip, 70, S['thigh']); anT = pt(knT, -12, S['shin'])
    legT = B.leg(hip, knT, anT, 85)
    # bottom arm out in front, palm up; top hand under the cheek
    shB = (sh[0] + .8, sh[1] + .9)
    elB = (shB[0] + .6, shB[1] + S['uarm'] * .95); wrB = (elB[0] - S['farm'], elB[1] + .4)
    armB = B.arm(shB, elB, wrB, 180, open_hand=True)
    elT, wrT = ik(sh, (hc[0] + .6, hc[1] + rh * 1.15), S['uarm'], S['farm'], 1)
    armT = B.arm(sh, elT, wrT, 200, open_hand=True)
    s += layers([(legB + armB, '#efefef'), (tr, CASF), (legT, CASF), (armT, CASF)], LW)
    # callouts
    s += lab(2.0, y0 + 7.0, 'head tilted back:\nairway open,\nmouth downward', w=700, size=1.75, lh=2.1)
    s += leader(13.6, y0 + 7.4, hc[0] - 1.3, hc[1] - .6)
    s += lab(2.0, y0 + 20.0, 'hand under\nthe cheek', size=1.75, lh=2.1)
    s += leader(10.6, y0 + 20.4, wrT[0] - .2, wrT[1] + .6)
    s += lab(24.0, y0 + 25.4, 'lower arm out, palm up', size=1.75, anchor='start')
    s += leader(23.6, y0 + 25.0, wrB[0] + 1.2, wrB[1] + .4)
    s += lab(54.0, y0 + 4.0, 'top knee bent at\na right angle:\nstops the roll', w=700, size=1.75, lh=2.1)
    s += leader(53.6, y0 + 7.6, knT[0] + .9, knT[1] - .4)
    s += lab(54.0, y0 + 19.4, 'check breathing\nevery minute;\nswap sides after\n30 min', c=R, size=1.75, lh=2.1, w=700)
    return svg(75, 46.5, s)
