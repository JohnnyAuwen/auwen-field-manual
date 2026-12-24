"""Line-art figure engine: bodies as unions of tapered capsules, outlined per depth layer.
Each layer is drawn as (black, stroked 2·lw) then (fill) so overlapping parts in one layer merge
into a single clean silhouette, and front layers get their own outline over back layers.
Units: millimetres. Angles: degrees, SVG convention (0 = right, 90 = down)."""
import math
K = '#000'

def _circ(x, y, r, n=36):
    return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

def _hull(pts):
    pts = sorted(set((round(x, 3), round(y, 3)) for x, y in pts))
    if len(pts) < 3: return pts
    def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]

def blob(circles):
    """convex hull of circles [(x,y,r),...] -> path d"""
    pts = []
    for x, y, r in circles: pts += _circ(x, y, r)
    h = _hull(pts)
    return 'M' + ' L'.join(f'{x:.2f},{y:.2f}' for x, y in h) + ' Z'

def poly(pts, close=True):
    return 'M' + ' L'.join(f'{x:.2f},{y:.2f}' for x, y in pts) + (' Z' if close else '')

def layers(ls, lw=0.3, ink=K):
    """ls: list of (list_of_path_d, fill)"""
    out = []
    for shapes, fill in ls:
        if not shapes: continue
        out += [f'<path d="{d}" fill="{ink}" stroke="{ink}" stroke-width="{2*lw:.2f}" stroke-linejoin="round"/>' for d in shapes]
        out += [f'<path d="{d}" fill="{fill}"/>' for d in shapes]
    return ''.join(out)

def pt(a, ang, l):
    return (a[0] + l * math.cos(math.radians(ang)), a[1] + l * math.sin(math.radians(ang)))

def ik(a, t, l1, l2, bend=1):
    """two-bone IK: from a toward target t; returns middle joint and end (clamped)."""
    dx, dy = t[0] - a[0], t[1] - a[1]
    d = max(1e-6, min(math.hypot(dx, dy), l1 + l2 - 1e-3))
    base = math.atan2(dy, dx)
    c = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
    off = math.acos(max(-1, min(1, c)))
    m = (a[0] + l1 * math.cos(base + bend * off), a[1] + l1 * math.sin(base + bend * off))
    e = (a[0] + d * math.cos(base), a[1] + d * math.sin(base))
    return m, e

class Body:
    """Side- or front-view human. rh = head radius (mm). All lengths in head radii."""
    SEG = dict(torso=5.0, neck=1.75, uarm=3.0, farm=2.6, hand=1.5, thigh=4.1, shin=4.0, foot=1.9)
    def __init__(self, rh=2.0, child=False, infant=False):
        self.rh = rh
        k = 1.0
        if child: k = 0.8
        if infant: k = 0.6
        self.k = k
        self.S = {n: v * rh * k for n, v in self.SEG.items()}
        if infant: self.S['neck'] = 1.6 * rh * k
    # radii
    def r(self, name):
        rh, k = self.rh, self.k
        return {'neck': .55, 'sh': 1.12, 'chest': 1.25, 'waist': 1.0, 'hip': 1.12, 'ua0': .55, 'ua1': .42, 'fa1': .3,
                'fist': .42, 'th0': .82, 'th1': .52, 'sh1': .33, 'heel': .36, 'toe': .24}[name] * rh * (k if name != 'neck' else k)

    def arm(self, sh, el, wr, hand_dir=None, open_hand=False, fill='#fff'):
        r = self.r
        hd = hand_dir if hand_dir is not None else math.degrees(math.atan2(wr[1] - el[1], wr[0] - el[0]))
        tip = pt(wr, hd, self.S['hand'])
        shapes = [blob([(*sh, r('ua0')), (*el, r('ua1'))]), blob([(*el, r('ua1')), (*wr, r('fa1'))])]
        if open_hand:
            shapes.append(blob([(*wr, r('fa1')), (*pt(wr, hd, self.S['hand'] * .55), r('fist') * .95), (*tip, r('fa1') * .55)]))
        else:
            shapes.append(blob([(*wr, r('fa1')), (*pt(wr, hd, self.S['hand'] * .5), r('fist'))]))
        return shapes

    def leg(self, hip, kn, an, foot_dir, fill='#fff'):
        r = self.r
        toe = pt(an, foot_dir, self.S['foot'])
        return [blob([(*hip, r('th0')), (*kn, r('th1'))]), blob([(*kn, r('th1')), (*an, r('sh1'))]),
                blob([(*an, r('heel')), (*pt(an, foot_dir + 180, r('heel') * .6), r('heel') * .85), (*toe, r('toe'))])]

    def trunk(self, hip, sh, front_dir, head_c, face_dir, front=False):
        """front_dir: direction the chest faces (deg). side view unless front=True."""
        r = self.r; rh = self.rh * self.k
        if front:
            # front view torso: shoulders wide
            ang = math.degrees(math.atan2(sh[1] - hip[1], sh[0] - hip[0]))
            perp = ang + 90
            w = 1.55 * rh
            pts = [(*pt(sh, perp, w), r('sh') * .8), (*pt(sh, perp + 180, w), r('sh') * .8),
                   (*pt(hip, perp, w * .72), r('hip') * .9), (*pt(hip, perp + 180, w * .72), r('hip') * .9),
                   (*pt(pt(hip, ang, self.S['torso'] * .45), perp, w * .62), r('waist') * .8),
                   (*pt(pt(hip, ang, self.S['torso'] * .45), perp + 180, w * .62), r('waist') * .8)]
            tr = blob(pts)
        else:
            mid = pt(hip, math.degrees(math.atan2(sh[1] - hip[1], sh[0] - hip[0])), self.S['torso'] * .62)
            chest = pt(mid, front_dir, r('chest') * .35)
            back = pt(mid, front_dir + 180, r('chest') * .15)
            tr = blob([(*hip, r('hip')), (*sh, r('sh')), (*chest, r('chest')), (*back, r('chest') * .95)])
        nk = blob([(*sh, r('neck')), (*pt(sh, math.degrees(math.atan2(head_c[1] - sh[1], head_c[0] - sh[0])), self.S['neck'] * .7), r('neck'))])
        hd = self.head(head_c, face_dir, front)
        return [tr, nk, hd]

    def head(self, c, face_dir, front=False):
        rh = self.rh * self.k * (1.25 if self.k < .7 else (1.1 if self.k < 1 else 1))
        if front:
            return blob([(*c, rh), (*pt(c, 90, rh * .35), rh * .85)])
        # cranium + face + jaw: face_dir is where the nose points
        jaw = face_dir + 90 if self._down(face_dir) else face_dir - 90
        return blob([(*c, rh), (*pt(c, face_dir, rh * .42), rh * .7), (*pt(pt(c, face_dir, rh * .3), jaw, rh * .55), rh * .55),
                     (*pt(pt(c, face_dir, rh * .95), jaw, rh * .05), rh * .16)])

    @staticmethod
    def _down(face_dir):
        # jaw sits "below" the face relative to the head's own up; approximate by choosing the side toward +y for faces pointing left/right
        return math.cos(math.radians(face_dir)) >= 0
