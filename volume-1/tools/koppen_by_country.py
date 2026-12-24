"""Köppen–Geiger classes per country: Beck et al. 2023 (V3, 1991–2020, 0.1° reprojected COG), Natural Earth 50m polygons."""
import json, math, numpy as np, rasterio
from rasterio import features
from shapely.geometry import shape, mapping, Point
from shapely.ops import transform
R = 6378137.0
def merc(x, y, z=None):
    x = np.asarray(x); y = np.clip(np.asarray(y), -85, 85)
    return R * np.radians(x), R * np.log(np.tan(np.pi / 4 + np.radians(y) / 2))
src = rasterio.open('/workspace/auwen-data/koppen/1991-2020.tif'); A = src.read(1)
Z = json.load(open('/workspace/auwen-data/koppen/zones.json'))
H, W = A.shape
rows = np.arange(H); ys = src.transform.f + (rows + .5) * src.transform.e
lat = np.degrees(2 * np.arctan(np.exp(ys / R)) - np.pi / 2); wrow = np.cos(np.radians(lat)) ** 2   # mercator area correction
g = json.load(open('vendor/ne_50m_admin_0_countries.geojson'))
cs = json.load(open('data/countries.json'))
def key(f):
    p = f['properties']; return [p.get(k) for k in ('ISO_A2', 'ISO_A2_EH', 'WB_A2')]
out = {}
for c in cs:
    fs = [f for f in g['features'] if c['iso'] in key(f)]
    res = None
    if fs:
        geom = transform(merc, shape(fs[0]['geometry']))
        m = features.rasterize([(mapping(geom), 1)], out_shape=A.shape, transform=src.transform, all_touched=True).astype(bool)
        v = A[m]; w = np.broadcast_to(wrow[:, None], A.shape)[m]
        ok = v > 0
        if ok.sum():
            tot = w[ok].sum(); sh = {}
            for k in np.unique(v[ok]): sh[Z[str(int(k))]['code']] = float(w[ok][v[ok] == k].sum() / tot)
            res = sorted(sh.items(), key=lambda t: -t[1])
    if not res:   # microstates: pixel at capital
        import re
        mm = re.match(r'(\d+) (\d+) ([NS]), (\d+) (\d+) ([EW])', c.get('cap_coords') or '')
        la = (int(mm[1]) + int(mm[2]) / 60) * (1 if mm[3] == 'N' else -1); lo = (int(mm[4]) + int(mm[5]) / 60) * (1 if mm[6] == 'E' else -1)
        x, y = merc(lo, la); r, cl = src.index(float(x), float(y)); best = None
        for d in range(0, 6):
            win = A[max(r - d, 0):r + d + 1, max(cl - d, 0):cl + d + 1]; nz = win[win > 0]
            if nz.size: best = int(np.bincount(nz).argmax()); break
        res = [(Z[str(best)]['code'], 1.0)] if best else []
    out[c['iso']] = [(k, round(s, 3)) for k, s in res]
json.dump(out, open('data/koppen.json', 'w'))
for i in ['DE', 'US', 'EG', 'IN', 'SG', 'VA', 'MC', 'TV']: print(i, out.get(i, [])[:4])
