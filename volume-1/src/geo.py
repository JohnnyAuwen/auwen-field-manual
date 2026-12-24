"""Tiny map engine: Natural Earth GeoJSON -> SVG paths (Robinson for the world, scaled equirectangular for regions)."""
import json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_cache = {}
def load(res='50m'):
    if res not in _cache:
        g = json.load(open(os.path.join(ROOT, 'vendor', f'ne_{res}_admin_0_countries.geojson'), encoding='utf-8'))
        for f in g['features']:
            p = f['properties']
            iso = p['ISO_A2'] if p['ISO_A2'] not in ('-99', None) else p.get('ISO_A2_EH')
            if p['NAME'] in ('Indian Ocean Ter.', 'Ashmore and Cartier Is.'): iso = 'AU'
            p['_iso'] = iso if iso and iso != '-99' else None
        _cache[res] = g['features']
    return _cache[res]

RX = [1.0000, 0.9986, 0.9954, 0.9900, 0.9822, 0.9730, 0.9600, 0.9427, 0.9216, 0.8962, 0.8679, 0.8350, 0.7986, 0.7597, 0.7186, 0.6732, 0.6213, 0.5722, 0.5322]
RY = [0.0000, 0.0620, 0.1240, 0.1860, 0.2480, 0.3100, 0.3720, 0.4340, 0.4958, 0.5571, 0.6176, 0.6769, 0.7346, 0.7903, 0.8435, 0.8936, 0.9394, 0.9761, 1.0000]
def robinson(lon, lat):
    a = min(abs(lat), 89.999) / 5.0; i = int(a); t = a - i
    X = RX[i] + (RX[i + 1] - RX[i]) * t; Y = RY[i] + (RY[i + 1] - RY[i]) * t
    return 0.8487 * X * math.radians(lon), 1.3523 * Y * (1 if lat >= 0 else -1)

def equirect(lat0):
    k = math.cos(math.radians(lat0))
    return lambda lon, lat: (math.radians(lon) * k, math.radians(lat))

def dp(pts, tol):
    if len(pts) < 4: return pts
    keep = [False] * len(pts); keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        (x1, y1), (x2, y2) = pts[a], pts[b]
        dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1e-9
        best, bi = -1, None
        for i in range(a + 1, b):
            x0, y0 = pts[i]
            d = abs(dy * x0 - dx * y0 + x2 * y1 - y2 * x1) / L
            if d > best: best, bi = d, i
        if bi is not None and best > tol:
            keep[bi] = True; stack += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]

def rings(geom):
    if geom['type'] == 'Polygon': return [geom['coordinates']]
    return geom['coordinates']

def area(r):
    return 0.5 * sum(r[i][0] * r[i + 1][1] - r[i + 1][0] * r[i][1] for i in range(len(r) - 1))

class Map:
    """proj(lon,lat)->(u,v) in radians-ish; fit bbox (lon0,lat0,lon1,lat1) into W x H mm."""
    def __init__(self, proj, bbox, W, H, tol=0.12, center_lon=0):
        self.proj, self.W, self.H, self.tol, self.c = proj, W, H, tol, center_lon
        lo0, la0, lo1, la1 = bbox
        us, vs = [], []
        for lo in [lo0 + (lo1 - lo0) * i / 20 for i in range(21)]:
            for la in [la0 + (la1 - la0) * j / 20 for j in range(21)]:
                u, v = proj(lo - center_lon, la); us.append(u); vs.append(v)
        self.u0, self.u1, self.v0, self.v1 = min(us), max(us), min(vs), max(vs)
        self.s = min(W / (self.u1 - self.u0), H / (self.v1 - self.v0))
        self.ox = (W - (self.u1 - self.u0) * self.s) / 2; self.oy = (H - (self.v1 - self.v0) * self.s) / 2
    def xy(self, lon, lat):
        lon = ((lon - self.c + 180) % 360) - 180
        u, v = self.proj(lon, lat)
        return self.ox + (u - self.u0) * self.s, self.oy + (self.v1 - v) * self.s
    def path(self, geom, min_area=0.0):
        out = []
        for poly in rings(geom):
            for k, ring in enumerate(poly):
                pts = [self.xy(lo, la) for lo, la in ring]
                # break rings that jump across the antimeridian
                if max(p[0] for p in pts) - min(p[0] for p in pts) > self.W * 0.9: continue
                if max(lo for lo, la in ring) - min(lo for lo, la in ring) > 300: continue
                h = len(pts) // 2
                pts = dp(pts[:h + 1], self.tol)[:-1] + dp(pts[h:], self.tol)
                if len(pts) < 3: continue
                if k == 0 and abs(area(pts + [pts[0]])) < min_area: continue
                if max(p[0] for p in pts) < -2 or min(p[0] for p in pts) > self.W + 2 or max(p[1] for p in pts) < -2 or min(p[1] for p in pts) > self.H + 2: continue
                out.append('M' + 'L'.join(f'{x:.2f},{y:.2f}' for x, y in pts) + 'Z')
        return ''.join(out)
    def graticule(self, step=30, color='#bdbdbd', w=0.12):
        parts = []
        for lon in range(-180, 181, step):
            pts = [self.xy(lon if lon < 180 else 179.999, la) for la in range(-90, 91, 2)]
            parts.append('M' + 'L'.join(f'{x:.2f},{y:.2f}' for x, y in pts))
        for lat in range(-90 + step, 90, step):
            pts = [self.xy(lo + .001, lat) for lo in range(-180, 181, 2)]
            parts.append('M' + 'L'.join(f'{x:.2f},{y:.2f}' for x, y in pts))
        return f'<path d="{"".join(parts)}" fill="none" stroke="{color}" stroke-width="{w}"/>'
