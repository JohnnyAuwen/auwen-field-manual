"""Tiny knot-diagram engine: Catmull-Rom ropes, automatic crossings, gaps at under-passes."""
import math
from figs import P, L, C, T, K, R, G1, MONO

def spline(pts, n=14):
    if len(pts[0]) == 3:
        xy = spline([(p[0], p[1]) for p in pts], n)
        zz = spline([(i, p[2]) for i, p in enumerate(pts)], n)
        return [(a[0], a[1], b[1]) for a, b in zip(xy, zz)]
    out = []
    pts = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(pts[-2])
    return out

def seg_int(a, b, c, d):
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = a, b, c, d
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(den) < 1e-9: return None
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
    u = -((x1 - x2) * (y1 - y3) - (y1 - y2) * (x1 - x3)) / den
    if 0 <= t < 1 and 0 <= u < 1: return t, u
    return None

def arclen(poly):
    s = [0.0]
    for i in range(1, len(poly)):
        s.append(s[-1] + math.dist(poly[i - 1], poly[i]))
    return s

def draw(ropes, width=0.95, gap=1.05, debug=False, orders=None, zmin=None):
    """ropes: list of dict(pts=[...], color=K, end_color=R, end_len=6). orders: per rope 'OUOU..' overrides."""
    polys3 = [spline(r['pts']) for r in ropes]
    Z = [[(p[2] if len(p) == 3 else 0) for p in poly] for poly in polys3]
    polys = [[(p[0], p[1]) for p in poly] for poly in polys3]
    has_z = any(len(r['pts'][0]) == 3 for r in ropes)
    S = [arclen(p) for p in polys]
    cross = []  # (ri, si, rj, sj, pt)
    for i, pi in enumerate(polys):
        for j in range(i, len(polys)):
            pj = polys[j]
            for a in range(len(pi) - 1):
                for b in range(len(pj) - 1):
                    if i == j and b <= a + 2: continue
                    r = seg_int(pi[a], pi[a + 1], pj[b], pj[b + 1])
                    if r:
                        t, u = r
                        sa = S[i][a] + t * (S[i][a + 1] - S[i][a]); sb = S[j][b] + u * (S[j][b + 1] - S[j][b])
                        x = pi[a][0] + t * (pi[a + 1][0] - pi[a][0]); y = pi[a][1] + t * (pi[a + 1][1] - pi[a][1])
                        za = Z[i][a] + t * (Z[i][a + 1] - Z[i][a]); zb = Z[j][b] + u * (Z[j][b + 1] - Z[j][b])
                        cross.append([i, sa, j, sb, (x, y), za, zb])
    # assign over/under: walk ropes in order, alternate per rope unless overridden
    events = []
    for k, c in enumerate(cross):
        events.append((c[0], c[1], k, 0)); events.append((c[2], c[3], k, 1))
    events.sort()
    state = {}
    counters = {}
    for ri, s_, k, side in events:
        n = counters.get(ri, 0); counters[ri] = n + 1
        if k in state: continue
        if orders and orders.get(ri):
            o = orders[ri][n] if n < len(orders[ri]) else ('O' if n % 2 == 0 else 'U')
        else:
            o = 'O' if n % 2 == 0 else 'U'
        # side 0 is rope i at sa; mark who is under
        under_side = 1 if o == 'O' else 0
        state[k] = under_side
    if has_z:
        for k, c in enumerate(cross):
            state[k] = 1 if c[5] >= c[6] else 0
    gaps = {i: [] for i in range(len(ropes))}
    for k, c in enumerate(cross):
        u = state.get(k, 1)
        if u == 0: gaps[c[0]].append(c[1])
        else: gaps[c[2]].append(c[3])
    out = ''
    for i, (poly, s) in enumerate(zip(polys, S)):
        col = ropes[i].get('color', K); ecol = ropes[i].get('end_color', R); elen = ropes[i].get('end_len', 7)
        total = s[-1]
        cur = []
        def flush(pts, c):
            if len(pts) > 1:
                return P('M' + ' L'.join(f'{x:.2f},{y:.2f}' for x, y in pts), width, c, cap='butt')
            return ''
        segs = []
        prev_c = None
        for idx, (pt, si) in enumerate(zip(poly, s)):
            hidden = any(abs(si - g) < gap for g in gaps[i]) or (zmin is not None and Z[i][idx] < zmin)
            c = ecol if (ropes[i].get('end', 'tail') == 'tail' and si > total - elen) or (ropes[i].get('end') == 'head' and si < elen) else col
            if hidden:
                out += flush(cur, prev_c or c); cur = []; prev_c = c; continue
            if prev_c is not None and c != prev_c and cur:
                cur.append(pt); out += flush(cur, prev_c); cur = [pt]
            else:
                cur.append(pt)
            prev_c = c
        out += flush(cur, prev_c)
        # end marker: arrow-ish tip
        if ropes[i].get('tip', True):
            (x1, y1), (x2, y2) = poly[-2], poly[-1]
            a = math.atan2(y2 - y1, x2 - x1)
            out += f'<circle cx="{x2:.2f}" cy="{y2:.2f}" r="{width*0.62:.2f}" fill="{ecol}"/>'
    if debug:
        for k, c in enumerate(cross):
            out += T(c[4][0] + 0.8, c[4][1] - 0.8, f"{k}:{c[5]:.1f}/{c[6]:.1f}", 1.1, '#0a0')
    return out
