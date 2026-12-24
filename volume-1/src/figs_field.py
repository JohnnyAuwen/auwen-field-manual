from figs import *
import knot
from figs_med import person, ground

def _nb(t):
    n = len(t) - len(t.lstrip(' '))
    return '\u2007' * n + t[n:]

def label(x, y, txt, anchor='start', c=K, w=400, size=1.9, lh=2.4):
    return ''.join(T(x, y + i * lh, _nb(t), size, c, anchor, w) for i, t in enumerate(txt.split('\n')))

def knotpanel(ox, oy, title, lines, ropes, pre='', post='', debug=False, w=36.5, h=40.6, zmin=None, num=None):
    s = f'<g transform="translate({ox},{oy})">'
    s += Rect(0, 0, w, h, 0.25, K, 'none')
    s += Rect(0, 0, w, 3.4, 0, K, K)
    s += T(1.2, 2.5, title, 2.0, '#fff', 'start', 700, MONO, ls=0.12)
    if num: s += T(w - 1.2, 2.5, num, 2.0, R, 'end', 700, MONO)
    s += f'<g transform="translate({w*0.09:.2f},1.0) scale(0.82)">' + pre + knot.draw(ropes, debug=debug, zmin=zmin) + post + '</g>'
    y = h - 1.2 - 2.35 * (len(lines) - 1)
    s += L(1.2, y - 2.6, w - 1.2, y - 2.6, 0.15, G2)
    for i, t in enumerate(lines):
        k, _, v = t.partition(' ')
        s += T(1.2, y + i * 2.35, k, 1.65, R, 'start', 700, MONO)
        s += T(7.2, y + i * 2.35, v.strip(), 1.75, K, 'start', 400)
    s += '</g>'
    return s

def peg(x, y, r=1.8):
    return C(x, y, r, 0.3, K, G3)

def polebox(x1, y1, x2, y2):
    return Rect(x1, y1, x2 - x1, y2 - y1, 0.3, K, '#e4e4e4', 0.6) + L(x1 + 1.2, y1 + 1, x1 + 1.2, y2 - 1, 0.15, '#bbb')

# ---------------------------------------------------------------- knots I
F8 = [dict(pts=[(1, 19, 0), (10, 19, 0), (17, 19, 0), (23.5, 17.5, 0), (25.5, 12.5, 0), (21.5, 8.5, 0), (15.5, 10.5, 1), (13, 19, 1), (11.5, 24.5, 0),
                (6.5, 25.5, -1), (4.3, 19, -1), (6.5, 13.5, 0), (11.5, 12.5, 2), (17, 15, 1), (20.5, 19, -1), (24, 24, 0), (35, 25, 0)])]

BOW = [dict(pts=[(17, 3.6, 0), (17, 8.5, -0.5), (17.2, 12, -1), (21.5, 13.4, 0), (24, 17.2, 0), (21.5, 21.6, 0), (16.5, 22.6, 0), (11.5, 20.8, 0),
                 (10.2, 16.8, 0), (12.3, 13.3, 0.3), (17, 11.9, 0.3), (21.5, 10.2, 0.3), (26.5, 11, 0), (29.8, 18.5, 0), (27.5, 27, 0), (19, 30.5, 0),
                 (10, 29.5, 0), (6.3, 25.5, 0), (9.5, 24.8, 0), (14, 22.4, -1), (14.6, 17.5, 0), (14.8, 12.6, 1.5), (15, 9.2, 0.5), (17, 7, -1),
                 (19.4, 8.3, 0), (20, 10.7, 1.5), (20.3, 13.1, 1.5), (20.1, 18, 0), (19.7, 22.3, -1), (19.3, 27.3, 0)], end_len=5)]

CLOVE = [dict(pts=[(1, 11, 1), (12, 11, 1), (20, 11.2, 1), (23.4, 10.5, 0), (22, 8.5, -1), (14, 7, -1), (12.6, 8, 0), (15, 9, 2), (19, 15, 2),
                   (21.6, 18, 2), (23.4, 17.5, 0), (21, 14.5, -1), (14.5, 14, -1), (12.6, 15, 0), (15, 15.6, 1), (22, 15.6, 1), (35, 16, 1)])]

SHEET = [dict(pts=[(1, 11, 0), (20, 11, 0), (25, 12, 0), (26.5, 15, 0), (25, 18, 0), (20, 19, 0), (1, 19, 0)], color=G1, end_color=G1, tip=False),
         dict(pts=[(35, 15, 0), (29, 15, 0), (26, 15, -1), (22, 15, 0.5), (16, 14.5, 1), (12, 13, 1), (11, 8.5, 1), (9, 6.5, 0), (6.5, 8, -1), (6, 15, -1),
                   (6.5, 22, -1), (9, 23, 0), (12, 21.5, 1), (13.5, 17, 1), (15, 14.3, 0), (18, 12.8, 0.5), (21, 12.8, 0.5)], end_len=5)]

TAUT = [dict(pts=[(15.5, 31, 0), (15.5, 20, 0), (15.5, 9, 0), (16, 5.5, 0), (19, 4.2, 0), (21.5, 6, 0), (21.5, 12, 0), (21, 20, 0), (20, 22.5, 0),
                  (16, 21.5, 1), (12.5, 20.5, 0), (13, 19, -1), (16.5, 18.5, -1), (19.8, 17.5, 0), (16, 16.3, 1), (12.5, 15.5, 0), (13, 14, -1),
                  (16.5, 13.8, -1), (19.5, 14, 0), (21, 17, 1.5), (20, 24, 1.5), (16, 25.5, 1), (12.5, 25.5, 0), (13, 27, -1), (17, 27.5, -1),
                  (19.5, 26.5, 0), (18.5, 25, -0.5), (19, 23.2, 2), (22, 23.5, 2)], end_len=5)]

@register('knots1')
def knots1(debug=False):
    debug = bool(debug)
    W, H, gx, gy = 36.5, 40.6, 2, 1.2
    s = ''
    s += knotpanel(0, 0, 'FIGURE-8', ['USE stopper at a rope end', 'TIE loop, round the', '    standing part, down', '    through the first loop', 'NOTE base of the figure-8 loop'], F8, debug=debug, num='01')
    s += knotpanel(W + gx, 0, 'BOWLINE', ['USE fixed loop that won\'t slip', 'TIE small loop (end side on', '    top); rabbit up the hole,', '    round the tree, back down', 'NOTE leave a 10× diameter tail'], BOW, debug=debug, num='02')
    s += knotpanel(0, H + gy, 'CLOVE HITCH', ['USE fast tie-off to a pole', 'TIE round, cross over, round', '    again, tuck under the X', 'NOTE slips on a free end; add', '    two half hitches for load'], CLOVE, pre=polebox(13.6, 3.6, 22.4, 26), debug=debug, num='03', zmin=0)
    s += knotpanel(W + gx, H + gy, 'SHEET BEND', ['USE join two ropes, any sizes', 'TIE bight in the thick rope;', '    thin goes up through, round', '    the back, under itself', 'NOTE both tails same side'], SHEET, debug=debug, num='04')
    s += knotpanel(0, 2 * (H + gy), 'TAUT-LINE HITCH', ['USE adjustable tent guy-line', 'TIE round stake; 2 turns in-', '    side the loop, 1 outside', 'NOTE slide to tension; holds', '    under load'], TAUT, pre=peg(18.5, 5.8, 2.2), debug=debug, num='05')
    # key panel
    k = f'<g transform="translate({W + gx},{2 * (H + gy)})">'
    k += Rect(0, 0, W, H, 0.25, K, 'none') + Rect(0, 0, W, 3.4, 0, K, K) + T(1.2, 2.5, 'KEY & TERMS', 2.0, '#fff', 'start', 700, MONO, ls=0.12)
    k += L(2, 8, 12, 8, 1.15, K) + T(14, 8.6, 'standing part', 1.8)
    k += L(2, 12, 8, 12, 1.15, R) + C(8, 12, 0.7, 0, R, R) + T(14, 12.6, 'working end', 1.8)
    k += L(2, 16, 5.5, 16, 1.15, K) + L(8, 16, 12, 16, 1.15, K) + L(6.75, 14, 6.75, 18, 1.15, K) + T(14, 16.6, 'gap = passes under', 1.8)
    terms = [('BIGHT', 'U-fold; ends don\'t cross'), ('LOOP', 'fold whose legs cross'), ('TURN', 'one pass round an object'), ('ROUND TURN', 'two passes; 1¾ wraps'), ('DRESS', 'neaten: no twists'), ('SET', 'pull every strand tight')]
    for i, (a, b) in enumerate(terms):
        k += T(1.6, 20.5 + i * 3.25, a, 1.6, R, 'start', 700, MONO) + T(1.6, 22.3 + i * 3.25, b, 1.6)
    k += '</g>'
    s += k
    return svg(75, 3 * H + 2 * gy, s)


# ---------------------------------------------------------------- knots II
RT = [dict(pts=[(1, 16, 0), (10, 16, 0), (14.5, 15.5, 1), (17.5, 14.5, 1), (18.6, 12.8, 0), (16, 11.8, -1), (13.8, 13, 0), (15, 14.2, 1.4),
                (17.6, 13.2, 1.4), (19, 11, 0), (16, 10, -1), (13.6, 11, 0), (13, 14, 0.5), (12, 17.5, 0), (10, 19.5, 0),
                (8.5, 17.5, 1), (8.2, 14.5, 0), (6.5, 13.5, -1), (5, 15.5, 0), (5.5, 18.5, 0.5), (4.5, 20.5, 0), (2.8, 18, 1), (2.6, 14.5, 0),
                (1.8, 13, -1), (0.6, 15, 0), (0.8, 18.5, 0), (2.5, 22, 0)], end_len=4)]

@register('knots2')
def knots2(debug=False):
    debug = bool(debug)
    W = 75
    s = ''
    # 06 round turn & two half hitches (post at right, hitches march left)
    g = Rect(0, 0, W, 34.5, 0.25, K, 'none') + Rect(0, 0, W, 3.4, 0, K, K)
    g += T(1.2, 2.5, 'ROUND TURN & TWO HALF HITCHES', 2.0, '#fff', 'start', 700, MONO, ls=0.12) + T(W - 1.2, 2.5, '06', 2.0, R, 'end', 700, MONO)
    g += Rect(55, 4.6, 5, 21, 0.3, K, '#e4e4e4', 0.6) + L(56.2, 5.6, 56.2, 24.6, 0.15, '#bbb')
    hx1, hx2 = 41, 29
    pts = [(2, 12, 0), (30, 12, 0), (50, 12, 0), (55, 12.2, 1), (60.6, 13.4, 1), (61.4, 11.8, 0), (59, 10.4, -1), (55.6, 10.2, -1),
           (54.3, 11.5, 0), (55.5, 14.6, 1.2), (60.3, 16.4, 1.2), (61.3, 17.8, 0), (58.6, 19.2, -1), (55, 19.2, -1), (53.5, 19, 0),
           (46, 18.6, 0), (hx1 + 1.2, 18, 0), (hx1, 15.5, 0.5), (hx1 - 0.6, 12, 1.4), (hx1 - 1.8, 8.6, 0.5), (hx1 - 4, 7.8, 0), (hx1 - 5.8, 9.4, 0),
           (hx1 - 5.6, 12, -1.4), (hx1 - 4.2, 15, -0.5), (hx1 - 0.8, 16.2, -1.4), (hx1 + 0.6, 17.4, -0.4), (hx1 - 1, 20, 0), (hx1 - 6, 19.8, 0),
           (hx2 + 1.2, 18, 0), (hx2, 15.5, 0.5), (hx2 - 0.6, 12, 1.4), (hx2 - 1.8, 8.6, 0.5), (hx2 - 4, 7.8, 0), (hx2 - 5.8, 9.4, 0),
           (hx2 - 5.6, 12, -1.4), (hx2 - 4.2, 15, -0.5), (hx2 - 0.8, 16.2, -1.4), (hx2 + 0.6, 17.4, -0.4), (hx2 - 1, 20.2, 0), (hx2 - 7, 21, 0)]
    g += knot.draw([dict(pts=pts, end_len=5)], debug=debug)
    g += callout('1', 58, 27.6, 1.2) + callout('2', hx1 - 3, 23.2, 1.2) + callout('3', hx2 - 3, 23.6, 1.2)
    g += L(1.2, 25.6, 45, 25.6, 0.15, G2)
    g += label(1.2, 28.2, '1 two full wraps (the round turn takes the load)\n2 half hitch round the standing part\n3 second half hitch, same direction; snug both', size=1.72)
    g += label(62.5, 8, 'post,\nring,\nrail;\nany\nangle', size=1.6)
    s += g
    # 07 square lashing (front view; crossbar in front, dashed = behind)
    oy = 36
    g = f'<g transform="translate(0,{oy})">' + Rect(0, 0, W, 31, 0.25, K, 'none') + Rect(0, 0, W, 3.4, 0, K, K)
    g += T(1.2, 2.5, 'SQUARE LASHING', 2.0, '#fff', 'start', 700, MONO, ls=0.12) + T(W - 1.2, 2.5, '07', 2.0, R, 'end', 700, MONO)
    cx, cy = 18, 17.2
    g += Rect(cx - 2.6, 4.6, 5.2, 25.2, 0.3, K, '#ececec', 0.5)                  # upright (behind)
    for d in (-1.2, 0, 1.2):                                                       # wraps behind the upright: dashed
        g += L(cx - 2.6, cy - 5.2 + d * 0.8, cx + 2.6, cy - 5.2 + d * 0.8, 0.45, K, '0.6 0.5') + L(cx - 2.6, cy + 5.2 + d * 0.8, cx + 2.6, cy + 5.2 + d * 0.8, 0.45, K, '0.6 0.5')
    g += Rect(3, cy - 2.6, 30, 5.2, 0.3, K, '#f6f6f6', 0.5)                       # crossbar (front)
    for d in (-1.3, 0, 1.3):                                                       # wraps over the crossbar
        g += L(cx - 4.4 + d, cy - 5.8, cx - 4.4 + d, cy + 5.8, 0.8, K) + L(cx + 4.4 + d, cy - 5.8, cx + 4.4 + d, cy + 5.8, 0.8, K)
    for sx in (-1, 1):                                                             # frapping turns between the spars
        for sy in (-1, 1):
            g += L(cx + sx * 2.2, cy + sy * 3.1, cx + sx * 6.4, cy + sy * 3.1, 0.7, R)
    g += label(36, 7.6, '1 clove hitch on the upright,\n   below the crossbar\n2 3–4 wraps: in front of the\n   crossbar, behind the upright\n3 2–3 frapping turns between\n   the spars (red); pull hard\n4 clove hitch on the crossbar\n   dashed = behind the spar', size=1.72, lh=2.6)
    s += g + '</g>'
    return svg(W, oy + 31, s)

# ---------------------------------------------------------------- shelters
@register('shelters')
def shelters():
    s = ''
    W = 75
    def panel(ox, w, title, n):
        return Rect(ox, 0, w, 30, 0.25, K, 'none') + Rect(ox, 0, w, 3.4, 0, K, K) + T(ox + 1.2, 2.5, title, 1.9, '#fff', 'start', 700, MONO, ls=0.1) + T(ox + w - 1.2, 2.5, n, 1.9, R, 'end', 700, MONO)
    # A: lean-to + fire + reflector (side view)
    s += panel(0, 24.5, 'LEAN-TO', 'A')
    s += ground(1, 23.5, 25)
    s += L(3, 25, 3, 11, 0.6, G1) + P('M3,11 L13.5,24.8', 1.6, K) + L(2.5, 11, 13, 11, 0.5, G1)        # pole + roof (tarp)
    s += P('M3.5,24.8 L12.5,24.8', 1.2, G1)                                                          # bed
    s += P('M15.5,24.6 l1.2,-2.8 l1.2,2.8 z', 0, R, R) + P('M16,24.6 l0.7,-1.6 l0.7,1.6 z', 0, '#fff', '#fff')   # fire
    s += Rect(20.5, 17.5, 1.6, 7.3, 0.25, K, G2)                                                     # reflector logs
    s += P('M21.5,19 C19,17.5 17,18 14,17', 0.3, R, extra=' marker-end=""') + arrow(15, 17.2, 12.6, 16.8, 0.3, R, 0.9)
    s += label(1.2, 28.6, 'open side to the fire', size=1.6)
    # B: A-frame tarp
    s += panel(25.25, 24.5, 'A-FRAME', 'B')
    ox = 25.25
    s += ground(ox + 1, ox + 23.5, 25)
    s += L(ox + 2, 9, ox + 22.5, 9, 0.35) + P(f'M{ox+3},25 L{ox+12.25},9.4 L{ox+21.5},25', 1.6, K)
    s += P(f'M{ox+12.25},9.4 L{ox+12.25},25', 0.2, G1, dash='0.6 0.6')
    s += L(ox + 3, 25, ox + 1.3, 25.8, 0.3) + L(ox + 21.5, 25, ox + 23.2, 25.8, 0.3)
    s += label(ox + 1.2, 28.6, 'ridge line taut; rain', size=1.6)
    # C: debris hut
    ox = 50.5
    s += panel(ox, 24.5, 'DEBRIS HUT', 'C')
    s += ground(ox + 1, ox + 23.5, 25)
    s += P(f'M{ox+2},25 Q{ox+4},14 {ox+8},12.6 L{ox+22.5},24.8 Z', 0, K, G2)          # leaf pile
    s += L(ox + 3.5, 13.5, ox + 22.5, 24.8, 0.7, K)                                     # ridgepole
    s += Rect(ox + 2.6, 13.5, 1.6, 11.5, 0, K, K)                                        # stump
    s += P(f'M{ox+5},24.8 Q{ox+5.5},19.5 {ox+8},18.5 L{ox+16},23 L{ox+16},24.8 Z', 0, K, '#fff')   # hollow
    s += label(ox + 1.2, 28.6, 'leaves ≥ arm deep', size=1.6)
    return svg(W, 30, s)

# ---------------------------------------------------------------- fire lays
def flame(x, y, h=4.5, c=R):
    return P(f'M{x},{y} c{-h*0.45},{-h*0.35} {-h*0.15},{-h*0.7} {0},{-h} c{h*0.15},{h*0.35} {h*0.6},{h*0.45} {0},{h} z', 0, c, c)

@register('firelays')
def firelays():
    s = ''
    W, w = 75, 18
    def panel(i, title, body, cap):
        ox = i * (w + 1)
        g = f'<g transform="translate({ox},0)">' + Rect(0, 0, w, 26, 0.25, K, 'none') + Rect(0, 0, w, 3.4, 0, K, K)
        g += T(1, 2.5, title, 1.75, '#fff', 'start', 700, MONO, ls=0.05)
        g += L(1, 19.5, w - 1, 19.5, 0.35) + body
        g += label(1, 22.2, cap, size=1.55, lh=2.0)
        return g + '</g>'
    # teepee
    b = flame(9, 19.2, 3.2) + ''.join(L(9 + dx * 0.15, 7.2, 9 + dx, 19.3, 0.7, K) for dx in (-6, -3.6, -1.2, 1.2, 3.6, 6))
    s += panel(0, 'TEEPEE', b, 'fast, hot;\nfor cooking start')
    # log cabin
    b = flame(9, 19.2, 3.5)
    for k in range(4):
        y = 18.6 - k * 2.4
        if k % 2 == 0:
            b += C(3.6, y, 1.05, 0.3, K, G2) + C(14.4, y, 1.05, 0.3, K, G2)
        else:
            b += Rect(2.5, y - 1.05, 13, 2.1, 0.3, K, G2, 1)
    s += panel(1, 'LOG CABIN', b, 'steady coals;\ncooking, light')
    # lean-to lay
    b = Rect(2, 15.8, 14, 3.4, 0.3, K, G2, 1.6) + flame(9, 19.2, 3.6)
    for x in (4.5, 7.5, 10.5, 13.5):
        b += L(x, 15.4, x - 2.5, 19.3, 0.6, K) if False else L(x - 3, 19.3, x + 0.5, 11.5, 0.6, K)
    s += panel(2, 'LEAN-TO', b, 'windy days: log\nis the windbreak')
    # star
    b = flame(9, 19.2, 3.2)
    for dx, dy in ((-7, 0.3), (7, 0.3), (-4.5, -0.6), (4.5, -0.6)):
        b += L(9 + dx * 0.25, 18.6 + dy * 0.2, 9 + dx, 18.4 + dy, 1.4, K)
    s += panel(3, 'STAR', b, 'push logs in as\nthey burn; thrifty')
    return svg(W, 26, s)

# ---------------------------------------------------------------- charcoal
@register('charcoal')
def charcoal():
    s = ''
    W = 75
    s += Rect(0, 0, 44, 32, 0.25) + Rect(0, 0, 44, 3.4, 0, K, K) + T(1.2, 2.5, 'EARTH PIT (CROSS-SECTION)', 1.9, '#fff', 'start', 700, MONO, ls=0.08)
    # ground + pit
    s += P('M1,13 L9,13 L11,27 L33,27 L35,13 L43,13', 0.35)
    s += P('M1,13 L9,13 L11,27 L33,27 L35,13 L43,13 L43,31 L1,31 Z', 0, K, '#ececec')
    for r in range(5):
        for c in range(8 - (1 if r % 2 else 0)):
            x = 12.5 + c * 2.7 + (1.35 if r % 2 else 0); y = 25.6 - r * 2.5
            if 9.5 + (27 - y) * -0.14 < x < 34.5 - (27 - y) * -0.14 or True:
                s += C(x, y, 1.15, 0.25, K, '#9a9a9a')
    s += P('M8.5,12.5 Q22,6.5 35.5,12.5', 1.8, '#5a5a5a')                     # soil cap
    s += P('M9,12.4 Q22,7.6 35,12.4', 0.6, G1, dash='0.8 0.5')                   # green leaves layer
    for x in (14, 22, 30):
        s += L(x, 9.8, x, 8.6, 0.6, '#fff')
    s += P('M22,8.3 c-1.2,-1.4 1.2,-2.2 0,-3.6', 0.5, G2) + P('M14,9 c-1,-1.2 1,-1.9 0,-3.2', 0.5, G2) + P('M30,9 c-1,-1.2 1,-1.9 0,-3.2', 0.5, G2)
    s += callout('1', 4, 22, 1.3) + callout('2', 39.5, 21, 1.3) + callout('3', 39.5, 7.5, 1.3)
    s += T(5.8, 22.7, 'pit', 1.6) + T(37.6, 21.7, 'wood', 1.6, K, 'end') + T(37.6, 8.2, 'soil + leaves', 1.6, K, 'end')
    # retort
    ox = 45.5
    s += Rect(ox, 0, 29.5, 32, 0.25) + Rect(ox, 0, 29.5, 3.4, 0, K, K) + T(ox + 1.2, 2.5, 'CAN RETORT', 1.9, '#fff', 'start', 700, MONO, ls=0.08)
    s += Rect(ox + 7, 10, 15, 14, 0.45, K, '#fff', 0.6) + L(ox + 6.5, 10, ox + 22.5, 10, 0.9)
    for r in range(4):
        s += Rect(ox + 8.2, 11.6 + r * 3, 12.6, 2.1, 0.2, K, '#9a9a9a', 0.9)
    s += C(ox + 14.5, 10, 0.6, 0.25, K, '#fff')                                    # vent hole
    s += flame(ox + 14.5, 9.5, 3.0)                                                   # wood gas burning at vent
    s += ''.join(flame(ox + x, 28, 3.6) for x in (6, 10, 14.5, 19, 23))              # fire around/below
    s += L(ox + 2, 28.2, ox + 27.5, 28.2, 0.35)
    s += label(ox + 1.2, 6.4, 'vent jet dies = done', size=1.6)
    s += label(ox + 1.2, 30.8, 'fire around the can', size=1.5)
    return svg(W, 32, s)

# ---------------------------------------------------------------- ground-to-air signals
@register('groundsignals')
def groundsignals():
    s = ''
    W = 75
    syms = [('V', 'require\nassistance'), ('X', 'require medical\nassistance'), ('N', 'no /\nnegative'), ('Y', 'yes /\naffirmative'), ('→', 'proceeding in\nthis direction')]
    w = 14.2
    for i, (g, m) in enumerate(syms):
        ox = i * (w + 1)
        s += Rect(ox, 0, w, 22, 0.25, K, 'none')
        cx = ox + w / 2
        if g == 'V': s += P(f'M{cx-4},4 L{cx},13 L{cx+4},4', 1.5, K, join='miter', cap='butt')
        if g == 'X': s += L(cx - 4, 4, cx + 4, 13, 1.5, R, cap='butt') + L(cx + 4, 4, cx - 4, 13, 1.5, R, cap='butt')
        if g == 'N': s += P(f'M{cx-3.6},13 L{cx-3.6},4 L{cx+3.6},13 L{cx+3.6},4', 1.5, K, join='miter', cap='butt')
        if g == 'Y': s += L(cx - 4, 4, cx, 8.6, 1.5, K, cap='butt') + L(cx + 4, 4, cx, 8.6, 1.5, K, cap='butt') + L(cx, 8.2, cx, 13, 1.5, K, cap='butt')
        if g == '→': s += L(cx - 4.5, 8.5, cx + 2.5, 8.5, 1.5, K, cap='butt') + P(f'M{cx+4.8},8.5 L{cx+1},5 L{cx+1},12 Z', 0, K, K)
        s += label(ox + 1, 17.2, m, size=1.6, lh=2.0)
    s += T(0, 25.6, 'ICAO / IAMSAR ground-to-air symbols. Each ≥ 3 m (10 m better), contrasting, with shadows.', 1.6, G1)
    # body signals
    oy = 28
    def fig_y(ox, up):
        parts = [('h', ox, oy + 3.6, 1.6), ('l', [(ox, oy + 5.4), (ox, oy + 12)], 2.2),
                 ('l', [(ox - 0.6, oy + 11.6), (ox - 1.3, oy + 18.5)], 1.4), ('l', [(ox + 0.6, oy + 11.6), (ox + 1.3, oy + 18.5)], 1.4)]
        if up:
            parts += [('l', [(ox - 0.8, oy + 6), (ox - 4.2, oy + 1.2)], 1.1), ('l', [(ox + 0.8, oy + 6), (ox + 4.2, oy + 1.2)], 1.1)]
        else:
            parts += [('l', [(ox - 0.8, oy + 6), (ox - 4.2, oy + 1.2)], 1.1), ('l', [(ox + 0.8, oy + 6), (ox + 3.6, oy + 11.4)], 1.1)]
        return person(parts, K, 0)
    s += Rect(0, oy - 0.5, 36.5, 22, 0.25) + fig_y(7, True) + label(13, oy + 7, 'BOTH ARMS UP (Y)\nyes: we need\nhelp, land here', size=1.65)
    s += Rect(38.5, oy - 0.5, 36.5, 22, 0.25) + fig_y(45.5, False) + label(51.5, oy + 7, 'ONE UP, ONE DOWN\nno: we do not\nneed help', size=1.65)
    s += Rect(13, oy + 2.4, 0, 0, 0)
    return svg(W, oy + 21.5, s)


# ---------------------------------------------------------------- compass
def compass_body(cx, cy, rot=0, housing=0, needle=0, scale=1.0, travel=True, detail=True):
    """Baseplate compass, baseplate rotated `rot` deg, housing rotated `housing`, needle at `needle` (deg from page-up)."""
    k = scale
    g = f'<g transform="translate({cx},{cy}) rotate({rot}) scale({k})">'
    g += Rect(-13, -30, 26, 52, 0.35 / k, K, '#f4f4f4', 2.5)
    if travel:
        g += P('M0,-29 L-2.2,-24.5 L-0.8,-24.5 L-0.8,-17 L0.8,-17 L0.8,-24.5 L2.2,-24.5 Z', 0, R, R)
    if detail:
        for i in range(0, 41):
            x = -12.4
            y = -26 + i
            g += L(x, y, x + (1.6 if i % 10 == 0 else 1.0 if i % 5 == 0 else 0.6), y, 0.12 / k, K)
        g += C(0, 15.5, 3.4, 0.25 / k, K, '#fff') + C(0, 15.5, 2.6, 0.12 / k, G1)
    # housing
    g += f'<g transform="translate(0,-2) rotate({housing})">'
    g += C(0, 0, 11, 0.35 / k, K, '#fff') + C(0, 0, 8.6, 0.2 / k, K, 'none')
    for a in range(0, 360, 5):
        r1 = 8.6; r2 = 10.8 if a % 30 == 0 else 9.9 if a % 10 == 0 else 9.3
        x1, y1 = r1 * math.sin(math.radians(a)), -r1 * math.cos(math.radians(a))
        x2, y2 = r2 * math.sin(math.radians(a)), -r2 * math.cos(math.radians(a))
        g += L(x1, y1, x2, y2, 0.15 / k, K)
    if detail:
        for a, t in ((0, 'N'), (90, 'E'), (180, 'S'), (270, 'W')):
            g += f'<g transform="rotate({a})">' + T(0, -6.0, t, 2.2, R if t == 'N' else K, 'middle', 700, MONO) + '</g>'
    for x in (-5.4, -2.7, 2.7, 5.4):
        g += L(x, -7.4 if abs(x) < 4 else -6.0, x, 7.4 if abs(x) < 4 else 6.0, 0.15 / k, R)
    g += P('M0,-5.2 L-2.6,-1.8 L-1.2,-1.8 L-1.2,5.5 L1.2,5.5 L1.2,-1.8 L2.6,-1.8 Z', 0.35 / k, R, 'none')   # orienting arrow (outline)
    g += '</g>'
    # needle
    g += f'<g transform="translate(0,-2) rotate({needle})">'
    g += P('M0,-7.6 L-1.15,0 L1.15,0 Z', 0, R, R) + P('M0,7.6 L-1.15,0 L1.15,0 Z', 0.2 / k, K, '#fff') + C(0, 0, 0.6, 0, K, K)
    g += '</g>'
    g += L(0, -13.2, 0, -11, 0.5 / k, K)   # index line
    return g + '</g>'

@register('compass')
def compass():
    W = 75
    s = ''
    s += compass_body(17, 33, scale=1.0)
    items = [('1', 'direction-of-travel arrow', 0), ('2', 'index line: read the bearing here', 0), ('3', 'needle: red end = magnetic north', 0),
             ('4', 'rotating housing, 2° or 5° marks', 0), ('5', 'orienting arrow (outline): "the shed"', 0), ('6', 'orienting lines (red): meridians', 0),
             ('7', 'magnifier', 0), ('8', 'baseplate edge + ruler / map scales', 0)]
    tx = 36
    targets = {'1': (17.6, 9.5), '2': (17.3, 20.6), '3': (17.5, 25.2), '4': (27.9, 30), '5': (18.2, 35.5), '6': (22.4, 37.5), '7': (20.4, 48.5), '8': (4.6, 55)}
    for i, (n, t, _) in enumerate(items):
        y = 6 + i * 6.6
        x2, y2 = targets[n]
        s += L(tx - 1.2, y - 0.6, x2, y2, 0.15, G1) + C(x2, y2, 0.45, 0, K, K)
        s += callout(n, tx + 0.4, y - 0.6, 1.25) + label(tx + 2.6, y, t, size=1.75)
    # steps
    oy = 62
    s += Rect(0, oy, W, 3.4, 0, K, K) + T(1.2, oy + 2.5, 'MAP → BEARING → WALK', 1.9, '#fff', 'start', 700, MONO, ls=0.1)
    pw, ph = 24.3, 34
    def mapgrid(ox, oy2):
        g = Rect(ox, oy2, pw, 24, 0.2, K, '#fbfbfb')
        for x in range(4, int(pw), 6):
            g += L(ox + x, oy2, ox + x, oy2 + 24, 0.18, G2)
        g += arrow(ox + pw - 2, oy2 + 7, ox + pw - 2, oy2 + 2, 0.25, K, 0.8) + T(ox + pw - 2, oy2 + 9.2, 'N', 1.6, K, 'middle', 700)
        g += C(ox + 4.5, oy2 + 20, 0.9, 0.25, K, R) + T(ox + 2.6, oy2 + 22.8, 'A', 1.7, K, 'middle', 700)
        g += C(ox + 16.5, oy2 + 5, 0.9, 0.25, K, K) + T(ox + 18.6, oy2 + 4.2, 'B', 1.7, K, 'middle', 700)
        return g
    ang = math.degrees(math.atan2(12, 15))      # A->B bearing in page terms: dx 12, dy -15
    brg = round(90 - math.degrees(math.atan2(15, 12)))
    y0 = oy + 5
    # 1
    g = mapgrid(0, y0) + compass_body(0 + 10.5, y0 + 12.5, rot=brg, housing=0, needle=-brg + 25, scale=0.36, detail=False)
    g += L(4.5, y0 + 20, 16.5, y0 + 5, 0.25, R, '0.6 0.5')
    s += g + callout('1', 2, y0 + 2, 1.2)
    # 2
    ox = pw + 1.05
    g = mapgrid(ox, y0) + compass_body(ox + 10.5, y0 + 12.5, rot=brg, housing=-brg, needle=-brg + 25, scale=0.36, detail=False)
    s += g + callout('2', ox + 2, y0 + 2, 1.2)
    # 3
    ox = 2 * (pw + 1.05)
    g = Rect(ox, y0, pw, 24, 0.2, K, '#fbfbfb') + compass_body(ox + pw / 2, y0 + 13, rot=0, housing=-brg, needle=-brg, scale=0.36, detail=False)
    g += T(ox + pw / 2, y0 + 23, f'reads {brg:03d}°', 1.6, R, 'middle', 700, MONO)
    s += g + callout('3', ox + 2, y0 + 2, 1.2)
    s += label(0, y0 + 27.5, 'edge from A to B,\ntravel arrow toward B', size=1.6, lh=2.0)
    s += label(pw + 1.05, y0 + 27.5, 'turn housing: lines ∥ to\nnorth grid, N to map N', size=1.6, lh=2.0)
    s += label(2 * (pw + 1.05), y0 + 27.5, 'turn YOURSELF till red\nis in the shed; walk', size=1.6, lh=2.0)
    # notes row
    oy3 = y0 + 33
    s += Rect(0, oy3, W, 3.4, 0, K, K) + T(1.2, oy3 + 2.5, 'FIELD → BEARING · BACK BEARING', 1.9, '#fff', 'start', 700, MONO, ls=0.1)
    s += label(0, oy3 + 6.4, 'Point the travel arrow at the landmark. Turn the housing till red is in the shed.\nRead at the index. Back bearing = bearing ± 180° (062° → 242°): to return,\nor to check you are still on the line. Keep away from steel, phones, cars, power\nlines and magnets: all deflect the needle. Add or subtract declination (NV-02).', size=1.72, lh=2.45)
    return svg(W, oy3 + 16.5, s)

# ---------------------------------------------------------------- declination
@register('declination')
def declination():
    W = 75
    s = ''
    def dia(ox, east):
        g = Rect(ox, 0, 36.5, 30, 0.25)
        cx, by = ox + 18.25, 26
        g += L(cx, by, cx, 5, 0.45, K) + P(f'M{cx},3.2 l0.6,1.4 1.5,0.1 -1.15,1 0.35,1.45 -1.3,-0.8 -1.3,0.8 0.35,-1.45 -1.15,-1 1.5,-0.1 z', 0, K, K)
        a = 14 if east else -14
        x2 = cx + 21 * math.sin(math.radians(a)); y2 = by - 21 * math.cos(math.radians(a))
        g += L(cx, by, x2, y2, 0.45, R) + P(f'M{x2:.2f},{y2:.2f} l{-1.2 if east else 1.2},2.6 l{1.0 if east else -1.0},-0.2 z', 0, R, R)
        g += T(cx - 1, 6.2, 'TN', 1.7, K, 'end', 700, MONO) + T(x2 + (1 if east else -1), y2 + 1.8, 'MN', 1.7, R, 'start' if east else 'end', 700, MONO)
        g += P(f'M{cx},{by-12} A12,12 0 0,{1 if east else 0} {cx + 12*math.sin(math.radians(a)):.2f},{by - 12*math.cos(math.radians(a)):.2f}', 0.25, K)
        g += T(ox + 1.2, 28.6, ('EAST' if east else 'WEST') + ' declination', 1.7, K, 'start', 700)
        g += T(ox + 35.3, 28.6, ('map→compass: −' if east else 'map→compass: +'), 1.6, R, 'end', 700, MONO)
        return g
    s += dia(0, True) + dia(38.5, False)
    return svg(W, 30, s)

# ---------------------------------------------------------------- navigation without a compass
@register('nocompass')
def nocompass():
    W = 75
    s = ''
    pw, ph = 36.5, 27
    def box(ox, oy, title, n):
        return Rect(ox, oy, pw, ph, 0.25) + Rect(ox, oy, pw, 3.4, 0, K, K) + T(ox + 1.2, oy + 2.5, title, 1.8, '#fff', 'start', 700, MONO, ls=0.08) + T(ox + pw - 1.2, oy + 2.5, n, 1.8, R, 'end', 700, MONO)
    # 1 shadow stick (seen from above)
    s += box(0, 0, 'SHADOW STICK (FROM ABOVE)', '1')
    bx, by = 24, 22
    s += L(bx, by, 8, 9, 0.9, G2) + L(bx, by, 15, 7, 0.9, G2)
    s += C(bx, by, 1.1, 0, K, K) + T(bx + 1.8, by + 0.6, 'stick', 1.5)
    s += C(8, 9, 0.9, 0, K, K) + C(15, 7, 0.9, 0, R, R)
    s += T(8, 12.6, '1st', 1.5, K, 'middle') + T(15.6, 10.4, '2nd', 1.5, R, 'middle')
    s += L(8, 9, 15, 7, 0.3, R, '0.6 0.4') + arrow(15, 7, 21.5, 5.15, 0.35, R, 1.0)
    s += T(5.2, 9.8, 'W', 1.8, K, 'middle', 700, MONO) + T(24, 6.2, 'E', 1.8, R, 'middle', 700, MONO)
    s += arrow(33, 21.5, 31.1, 14.7, 0.3, K, 0.9) + T(30.6, 13.6, 'N', 1.6, K, 'middle', 700, MONO)
    s += label(1.2, 17.5, 'mark, wait\n15 min, mark;\n1st → 2nd = W → E', size=1.5, lh=2.0)
    # 2 watch
    s += box(38.5, 0, 'WATCH (N. HEMISPHERE)', '2')
    cx, cy = 50, 15.5
    s += C(cx, cy, 8, 0.5, K, '#fff')
    for h in range(12):
        a = math.radians(h * 30)
        s += L(cx + 7 * math.sin(a), cy - 7 * math.cos(a), cx + 8 * math.sin(a), cy - 8 * math.cos(a), 0.3, K)
    ah = math.radians(4 * 30)          # 4 o'clock
    s += L(cx, cy, cx + 5 * math.sin(ah), cy - 5 * math.cos(ah), 0.8, K)
    sx, sy = cx + 11 * math.sin(ah) , cy - 11 * math.cos(ah)
    s += C(sx + 2.5, sy + 1.8, 1.6, 0, R, R) + T(sx + 2.5, sy + 5.3, 'sun', 1.5, R, 'middle')
    am = math.radians(2 * 30)          # bisector at 2 o'clock
    s += L(cx - 7.5 * math.sin(am), cy + 7.5 * math.cos(am), cx + 7.5 * math.sin(am), cy - 7.5 * math.cos(am), 0.3, R, '0.7 0.5')
    s += T(cx - 9.6 * math.sin(am), cy + 9.6 * math.cos(am) + 0.8, 'N', 1.8, K, 'middle', 700, MONO) + T(cx + 9.4 * math.sin(am), cy - 9.4 * math.cos(am), 'S', 1.8, R, 'middle', 700, MONO)
    s += label(60.5, 8.5, 'hour hand\nat the sun;\nsouth is\nhalfway to 12\n(1 o’clock in\nsummer time)', size=1.5, lh=2.0)
    # 3 Polaris
    oy = ph + 2
    s += box(0, oy, 'POLARIS · NORTH', '3')
    st = [(3.5, 21.0), (6.8, 19.9), (9.6, 20.2), (12.3, 20.8), (12.8, 23.4), (16.6, 23.8), (16.3, 20.8)]   # Alkaid..Megrez, Phecda, Merak, Dubhe
    st = [(x, y + oy) for x, y in st]
    s += P('M' + ' L'.join(f'{x:.2f},{y:.2f}' for x, y in st[:5]) + f' L{st[5][0]:.2f},{st[5][1]:.2f} L{st[6][0]:.2f},{st[6][1]:.2f} L{st[3][0]:.2f},{st[3][1]:.2f}', 0.2, G1)
    for x, y in st: s += C(x, y, 0.65, 0, K, K)
    (mx, my), (dx_, dy_) = st[5], st[6]
    gx_, gy_ = dx_ - mx, dy_ - my
    px_, py_ = dx_ + 5 * gx_, dy_ + 5 * gy_
    s += L(dx_, dy_, px_, py_ + 1.0, 0.25, R, '0.7 0.5')
    s += P(f'M{px_:.2f},{py_-1.6:.2f} l0.45,1.0 1.1,0.1 -0.85,0.75 0.25,1.05 -0.95,-0.55 -0.95,0.55 0.25,-1.05 -0.85,-0.75 1.1,-0.1 z', 0, R, R)
    s += T(px_ + 2.2, py_ + 0.4, 'Polaris', 1.6, R, 'start', 700) + T(px_ + 2.2, py_ + 2.4, '≈ 5× the pointer gap', 1.5, R)
    s += T(dx_ + 1.4, dy_ + 0.5, 'pointers', 1.4, G1) + T(3.5, oy + 24.6, 'Big Dipper (Plough)', 1.5, G1)
    # fix: dipper drawn a bit low; shift via group not needed
    # 4 Southern Cross
    s += box(38.5, oy, 'SOUTHERN CROSS · SOUTH', '4')
    gx, gy = 45, oy + 7.5
    cross = [(gx, gy), (gx + 1.6, gy + 5.2), (gx - 1.6, gy + 2.6), (gx + 2.4, gy + 2.2)]  # Gacrux, Acrux, Mimosa, Delta
    s += L(cross[0][0], cross[0][1], cross[1][0], cross[1][1], 0.2, G1) + L(cross[2][0], cross[2][1], cross[3][0], cross[3][1], 0.2, G1)
    for x, y in cross: s += C(x, y, 0.75, 0, K, K)
    ex, ey = cross[1][0] + 1.6 * 4.5, cross[1][1] + 5.2 * 4.5
    s += L(cross[1][0], cross[1][1], cross[1][0] + 1.6 * 2.6, cross[1][1] + 5.2 * 2.6, 0.25, R, '0.7 0.5')
    px, py2 = cross[1][0] + 1.6 * 2.6, cross[1][1] + 5.2 * 2.6
    s += C(px, py2, 0.8, 0.3, R, 'none') + T(px + 1.6, py2 + 0.6, 'S. celestial pole', 1.5, R)
    s += L(px, py2, px, oy + ph - 3.2, 0.25, K, '0.5 0.4') + L(39.5, oy + ph - 3.2, 74, oy + ph - 3.2, 0.35, K)
    s += T(px, oy + ph - 0.9, 'S', 1.8, R, 'middle', 700, MONO)
    s += label(52, oy + 7, 'long axis × 4.5\nfrom the foot,\nthen straight down', size=1.5, lh=2.0)
    return svg(W, 2 * ph + 2, s)
