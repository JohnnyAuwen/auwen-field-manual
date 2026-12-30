"""Arizona detailed maps & Phoenix Valley reference (WD-17..WD-20).
Data: US Census TIGER/Line 2024 (PD), Natural Earth 1:10m (PD), AZDHS Designated Trauma Centers (2026).
Pure grayscale + spot red (#D2232A); all SVG text >= 2.0 mm (>= 5.67 pt).
"""
import os, json, math, html
import build

E = html.escape
RED = '#D2232A'
AZ_DIR = os.path.join(build.ROOT, 'vendor', 'az')

def _load(name):
    with open(os.path.join(AZ_DIR, name), encoding='utf-8') as f:
        return json.load(f)['features']

def _hit(a, b, pad=0.45):
    return not (a[2] + pad < b[0] or b[2] + pad < a[0] or a[3] + pad < b[1] or b[3] + pad < a[1])

def _place(x, y, w, h, placed, W, H, offs=None):
    if offs is None:
        offs = [(0, 0), (0, -h*0.85), (0, h*0.95), (w*0.55, 0), (-w*0.55, 0),
                (w*0.45, -h*0.8), (-w*0.45, -h*0.8), (w*0.45, h*0.8), (-w*0.45, h*0.8)]
    for dx, dy in offs:
        cx, cy = x + dx, y + dy
        bx = (cx - w/2, cy - h/2, cx + w/2, cy + h/2)
        if bx[0] < 0.8 or bx[1] < 0.8 or bx[2] > W - 0.8 or bx[3] > H - 0.8:
            continue
        if any(_hit(bx, q) for q in placed):
            continue
        placed.append(bx)
        return cx, cy
    return None

def _halo(x, y, txt, sz=2.05, fill='#000', weight=600, anchor='middle', italic=False, hw=0.65, fam='IBM Plex Sans Condensed'):
    st = ' font-style="italic"' if italic else ''
    base = (f'x="{x:.2f}" y="{y:.2f}" font-family="{fam}" font-size="{sz:.2f}" '
            f'font-weight="{weight}"{st} text-anchor="{anchor}"')
    t = E(txt)
    return (f'<text {base} fill="none" stroke="#fff" stroke-width="{hw:.2f}" stroke-linejoin="round">{t}</text>'
            f'<text {base} fill="{fill}">{t}</text>')

class Proj:
    """Equirectangular local projection scaled by cos(lat0) into W x H mm."""
    def __init__(self, lon0, lat0, lon1, lat1, W, H, pad=1.5):
        self.lon0, self.lat0, self.lon1, self.lat1 = lon0, lat0, lon1, lat1
        self.W, self.H = W, H
        self.coslat = math.cos(math.radians((lat0 + lat1) / 2.0))
        dx = (lon1 - lon0) * self.coslat
        dy = (lat1 - lat0)
        sx = (W - 2*pad) / dx
        sy = (H - 2*pad) / dy
        self.s = min(sx, sy)
        self.ox = (W - dx * self.s) / 2.0
        self.oy = (H - dy * self.s) / 2.0

    def xy(self, lon, lat):
        x = self.ox + (lon - self.lon0) * self.coslat * self.s
        y = self.oy + (self.lat1 - lat) * self.s
        return x, y

    def poly_d(self, coords):
        parts = []
        for ring in coords:
            if len(ring) < 3:
                continue
            pts = [self.xy(lo, la) for lo, la in ring]
            parts.append('M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + 'Z')
        return ''.join(parts)

    def line_d(self, coords):
        parts = []
        for seg in coords:
            if len(seg) < 2:
                continue
            pts = [self.xy(lo, la) for lo, la in seg]
            # Keep only if at least one point is near viewport
            if not any(-15 <= x <= self.W + 15 and -15 <= y <= self.H + 15 for x, y in pts):
                continue
            parts.append('M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts))
        return ''.join(parts)

def _geom_paths(proj, geom):
    t = geom['type']
    c = geom['coordinates']
    if t == 'Polygon':
        return proj.poly_d(c)
    if t == 'MultiPolygon':
        return ''.join(proj.poly_d(p) for p in c)
    if t == 'LineString':
        return proj.line_d([c])
    if t == 'MultiLineString':
        return proj.line_d(c)
    return ''

# ---------------------------------------------------------------------------
# MAP 1: ARIZONA STATEWIDE OVERVIEW (WD-17)
# ---------------------------------------------------------------------------
def az_state_svg():
    W, H = 75.0, 90.0
    P = Proj(-114.95, 31.22, -108.92, 37.10, W, H, pad=2.0)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}" class="azmap">']
    parts.append('<defs><clipPath id="azclip"><rect x="0.3" y="0.3" width="74.4" height="89.4"/></clipPath></defs>')
    parts.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#fff"/>')
    parts.append('<g clip-path="url(#azclip)">')

    # 1. Tribal lands fill
    for f in _load('az_tribal.geojson'):
        d = _geom_paths(P, f['geometry'])
        if d:
            parts.append(f'<path d="{d}" fill="#eaeaea" stroke="#c8c8c8" stroke-width="0.14"/>')

    # 2. Counties
    for f in _load('az_counties.geojson'):
        d = _geom_paths(P, f['geometry'])
        if d:
            parts.append(f'<path d="{d}" fill="none" stroke="#888" stroke-width="0.18" stroke-dasharray="1.2 0.8"/>')

    # State outer silhouette (all counties stroked cleanly)
    for f in _load('az_counties.geojson'):
        d = _geom_paths(P, f['geometry'])
        if d:
            parts.append(f'<path d="{d}" fill="none" stroke="#000" stroke-width="0.22" opacity="0.25"/>')

    # 3. Rivers & Lakes
    for f in _load('az_water.geojson'):
        d = _geom_paths(P, f['geometry'])
        if not d:
            continue
        if f['properties']['kind'] == 'lake':
            parts.append(f'<path d="{d}" fill="#b8b8b8" stroke="#555" stroke-width="0.2"/>')
        else:
            parts.append(f'<path d="{d}" fill="none" stroke="#666" stroke-width="0.45"/>')

    # Hand-verified key AZ river/lake overlays missing from NE 10m (Salt, Verde, Little Colorado, Roosevelt, Pleasant)
    EXTRA_RIVERS = [
        # Little Colorado River
        [(-109.35, 34.10), (-109.65, 34.60), (-110.15, 34.90), (-110.70, 35.02), (-111.15, 35.45), (-111.42, 35.85), (-111.78, 36.19)],
        # Salt River + Roosevelt Lake to Phoenix
        [(-109.90, 33.80), (-110.50, 33.80), (-111.12, 33.67), (-111.55, 33.55), (-111.95, 33.43), (-112.30, 33.38)],
        # Verde River
        [(-112.45, 34.86), (-112.05, 34.74), (-111.84, 34.56), (-111.69, 34.05), (-111.66, 33.55)],
        # San Pedro River
        [(-110.15, 31.33), (-110.22, 31.72), (-110.30, 32.00), (-110.50, 32.55), (-110.78, 32.98)],
    ]
    for seg in EXTRA_RIVERS:
        d = P.line_d([seg])
        parts.append(f'<path d="{d}" fill="none" stroke="#666" stroke-width="0.38"/>')

    # 4. Highways (State/US in gray, Interstates in black)
    hwys = _load('az_highways.geojson')
    for kind, stroke, sw in [('S', '#777', 0.22), ('U', '#444', 0.30), ('I', '#000', 0.52)]:
        ds = [_geom_paths(P, f['geometry']) for f in hwys if f['properties']['kind'] == kind]
        d = ''.join(x for x in ds if x)
        if d:
            parts.append(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')

    # Phoenix Metro inset box (matches WD-18/19)
    px0, py0 = P.xy(-112.50, 33.72)
    px1, py1 = P.xy(-111.62, 33.28)
    parts.append(f'<rect x="{px0:.1f}" y="{py0:.1f}" width="{px1-px0:.1f}" height="{py1-py0:.1f}" fill="none" stroke="{RED}" stroke-width="0.45"/>')

    placed = [(px0 - 1, py0 - 1, px1 + 1, py1 + 1)]
    # Reserve bottom-left legend box
    placed.append((0.5, 75.5, 31.5, 89.5))
    # Reserve top-right north/scale box
    placed.append((54.0, 0.5, 74.5, 9.5))
    # 8. Cities & Towns (verified coordinates)
    CITIES = [
        (-112.07, 33.45, 'Phoenix', True, (8.0, -4.0)),
        (-110.97, 32.22, 'Tucson', True, (0, -2.2)),
        (-111.65, 35.20, 'Flagstaff', True, (6.5, -0.5)),
        (-114.62, 32.69, 'Yuma', False, (4.5, -1.5)),
        (-112.47, 34.54, 'Prescott', False, (-6.0, -1.6)),
        (-114.05, 35.19, 'Kingman', False, (0, -2.2)),
        (-114.32, 34.48, 'Lake Havasu', False, (5.0, 2.2)),
        (-111.45, 36.91, 'Page', False, (0, 2.3)),
        (-110.03, 34.25, 'Show Low', False, (5.5, 0.5)),
        (-111.32, 34.23, 'Payson', False, (-4.5, 2.0)),
        (-110.79, 33.39, 'Globe', False, (0, -2.1)),
        (-111.76, 32.88, 'Casa Grande', False, (-3.5, 2.3)),
        (-110.28, 31.55, 'Sierra Vista', False, (5.5, 1.5)),
        (-110.93, 31.34, 'Nogales', False, (-5.5, 0.5)),
        (-109.71, 32.83, 'Safford', False, (4.5, -1.5)),
    ]
    for lo, la, nm, major, pref in CITIES:
        x, y = P.xy(lo, la)
        r = 1.05 if major else 0.7
        fill = RED if nm == 'Phoenix' else '#000'
        parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{fill}" stroke="#fff" stroke-width="0.3"/>')
        offs = [pref, (0, -2.2), (0, 2.4), (5.5, 0), (-5.5, 0)]
        q = _place(x, y, len(nm)*1.12, 2.2, placed, W, H, offs=offs)
        if q:
            parts.append(_halo(q[0], q[1] + 0.7, nm, sz=2.15 if major else 2.0, fill=fill, weight=700 if major else 600))

    # 5. Mountain ranges / Sky Islands (triangles)
    PEAKS = [
        (-111.68, 35.35, 'SF Peaks 3851m'),
        (-109.56, 33.91, 'White Mts'),
        (-110.79, 32.44, 'Catalinas'),
        (-109.29, 31.85, 'Chiricahuas'),
    ]

    for lo, la, nm in PEAKS:
        x, y = P.xy(lo, la)
        parts.append(f'<polygon points="{x:.1f},{y-1.1:.1f} {x-1.0:.1f},{y+0.7:.1f} {x+1.0:.1f},{y+0.7:.1f}" fill="#555"/>')
        q = _place(x, y + 2.4, len(nm)*1.05, 2.2, placed, W, H)
        if q:
            parts.append(_halo(q[0], q[1] + 0.7, nm, sz=2.0, fill='#555', weight=500, italic=True))

    # 6. Tribal / Region subtle labels
    REGIONS = [
        (-109.95, 36.25, 'NAVAJO NATION'),
        (-110.60, 35.80, 'HOPI'),
        (-111.95, 32.08, "TOHONO O'ODHAM"),
        (-110.35, 33.55, 'APACHE'),
        (-110.95, 34.45, 'Mogollon Rim'),
    ]
    for lo, la, nm in REGIONS:
        x, y = P.xy(lo, la)
        q = _place(x, y, len(nm)*1.05, 2.1, placed, W, H)
        if q:
            parts.append(_halo(q[0], q[1] + 0.65, nm, sz=2.0, fill='#666', weight=500, italic=(nm == 'Mogollon Rim'), hw=0.45))

    # 7. Highway shields (clean compact labels)
    SHIELDS = [
        (-113.20, 35.22, 'I-40'), (-110.20, 34.92, 'I-40'),
        (-111.88, 34.55, 'I-17'), (-113.65, 33.65, 'I-10'),
        (-110.05, 32.22, 'I-10'), (-113.30, 32.85, 'I-8'),
        (-110.98, 31.70, 'I-19'), (-113.45, 34.65, 'US-93'),
        (-111.55, 36.50, 'US-89'),
    ]
    for lo, la, nm in SHIELDS:
        x, y = P.xy(lo, la)
        q = _place(x, y, len(nm)*1.15, 2.2, placed, W, H)
        if q:
            parts.append(_halo(q[0], q[1] + 0.7, nm, sz=2.0, fill='#000', weight=700, fam='IBM Plex Mono', hw=0.6))

    # Legend box (bottom-left)
    parts.append('<rect x="1.0" y="76.0" width="30.0" height="13.0" fill="#fff" stroke="#000" stroke-width="0.22"/>')
    parts.append('<line x1="2.5" y1="79.0" x2="7.5" y2="79.0" stroke="#000" stroke-width="0.52"/>')
    parts.append('<text x="9.0" y="79.7" font-family="IBM Plex Sans Condensed" font-size="2.0" fill="#000">Interstate / US Hwy</text>')
    parts.append('<line x1="2.5" y1="82.3" x2="7.5" y2="82.3" stroke="#666" stroke-width="0.45"/>')
    parts.append('<text x="9.0" y="83.0" font-family="IBM Plex Sans Condensed" font-size="2.0" fill="#000">River / Lake</text>')
    parts.append('<rect x="2.5" y="84.6" width="5.0" height="2.4" fill="#eaeaea" stroke="#aaa" stroke-width="0.2"/>')
    parts.append('<text x="9.0" y="86.5" font-family="IBM Plex Sans Condensed" font-size="2.0" fill="#000">Tribal · Red = WD-20/WD-21</text>')

    # Scale bar + North arrow (top-right)
    # 100 miles = 160.9 km; 1 deg lat = 111.1 km -> 1.448 deg
    sb = 0.724 * P.s
    parts.append('<rect x="54.5" y="1.0" width="19.5" height="8.0" fill="#fff" stroke="#000" stroke-width="0.2"/>')
    parts.append(f'<line x1="56.0" y1="6.8" x2="{56.0+sb:.1f}" y2="6.8" stroke="#000" stroke-width="0.45"/>')
    parts.append(f'<text x="56.0" y="4.8" font-family="IBM Plex Mono" font-size="2.0" font-weight="700" fill="#000">0  50 mi</text>')
    parts.append('<text x="72.5" y="7.5" font-family="IBM Plex Mono" font-size="2.1" font-weight="700" text-anchor="end" fill="#000">N↑</text>')

    parts.append('</g>')
    parts.append(f'<rect x="0.15" y="0.15" width="{W-0.3}" height="{H-0.3}" fill="none" stroke="#000" stroke-width="0.25"/>')
    parts.append('</svg>')
    return ''.join(parts)

# ---------------------------------------------------------------------------
# MAPS 2 & 3: PHOENIX METRO WEST VALLEY (WD-18) & EAST VALLEY (WD-19) SPREAD
# ---------------------------------------------------------------------------
# Verified AZDHS Level I Trauma Centers & Arizona Burn Center (Maricopa County)
TRAUMA = [
    (1, -112.3536, 33.4648, 'Abrazo West', '13677 W McDowell, Goodyear', 'W', False, False),
    (2, -112.1790, 33.6114, 'Banner Thunderbird', '5555 W Thunderbird, Glendale', 'W', False, False),
    (3, -112.1173, 33.6660, 'HH Deer Valley', '19829 N 27th Ave, Phoenix', 'W', False, False),
    (4, -112.0789, 33.4806, "St. Joseph’s", '350 W Thomas Rd, Phoenix', 'W', False, False),
    (5, -112.0581, 33.4653, 'Banner UMC Phx', '1111 E McDowell Rd, Phoenix', 'B', False, False),
    (6, -112.0258, 33.4576, 'Valleywise + Burn', '2601 E Roosevelt, Phoenix', 'E', True, False),
    (7, -112.0402, 33.4792, "Phx Children’s", '1919 E Thomas Rd, Phoenix', 'E', False, True),
    (8, -112.0706, 33.5678, 'HH JC Lincoln', '250 E Dunlap Ave, Phoenix', 'E', False, False),
    (9, -111.9225, 33.4876, 'HH Scottsdale Osborn', '7400 E Osborn, Scottsdale', 'E', False, False),
    (10, -111.8748, 33.3895, 'Banner Desert', '1400 S Dobson Rd, Mesa', 'E', False, False),
    (11, -111.8768, 33.2974, 'Chandler Regional', '1955 W Frye Rd, Chandler', 'E', False, False),
]

# Simplified mountain preserve outlines (lon, lat)
PRESERVES = [
    ('White Tank Mts', [(-112.56,33.63),(-112.48,33.63),(-112.44,33.56),(-112.47,33.51),(-112.56,33.52)]),
    ('Estrella Mts', [(-112.42,33.36),(-112.31,33.36),(-112.26,33.30),(-112.35,33.25),(-112.44,33.30)]),
    ('South Mtn Park', [(-112.14,33.36),(-112.02,33.37),(-111.98,33.33),(-112.05,33.30),(-112.15,33.32)]),
    ('Phoenix Mts', [(-112.04,33.59),(-111.99,33.59),(-111.97,33.53),(-112.03,33.54)]),
    ('Camelback', [(-111.98,33.525),(-111.94,33.525),(-111.94,33.505),(-111.98,33.505)]),
    ('McDowell Mts', [(-111.85,33.72),(-111.73,33.72),(-111.73,33.61),(-111.82,33.60),(-111.87,33.66)]),
    ('San Tan Mts', [(-111.72,33.29),(-111.62,33.29),(-111.62,33.22),(-111.71,33.23)]),
    ('Superstition Mts', [(-111.58,33.50),(-111.48,33.50),(-111.48,33.38),(-111.57,33.40)]),
]

def phx_valley_svg(side):
    """side == 'W' (West Valley) or 'E' (East Valley). Identical scale; joins along Central Ave (-112.07)."""
    W, H = 75.0, 106.0
    if side == 'W':
        lon0, lon1 = -112.50, -112.04
    else:
        lon0, lon1 = -112.08, -111.62
    lat0, lat1 = 33.26, 33.72
    P = Proj(lon0, lat0, lon1, lat1, W, H, pad=1.0)
    clip_id = f'phxclip_{side}'
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}" class="azmap">']
    parts.append(f'<defs><clipPath id="{clip_id}"><rect x="0.3" y="0.3" width="{W-0.6}" height="{H-0.6}"/></clipPath></defs>')
    parts.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#fff"/>')
    parts.append(f'<g clip-path="url(#{clip_id})">')

    # 1. Mountain preserves
    for nm, poly in PRESERVES:
        d = P.poly_d([poly])
        if d:
            parts.append(f'<path d="{d}" fill="#e6e6e6" stroke="#b0b0b0" stroke-width="0.2"/>')

    # 2. Mile-grid surface arterials (egress routes: crisp dark gray/black)
    arts = _load('phx_arterials.geojson')
    art_ds = [_geom_paths(P, f['geometry']) for f in arts]
    parts.append(f'<path d="{"".join(x for x in art_ds if x)}" fill="none" stroke="#444" stroke-width="0.22"/>')

    # 3. Rivers & Canals (barriers & water features)
    water = _load('phx_water.geojson')
    riv_ds = [_geom_paths(P, f['geometry']) for f in water if f['properties']['kind'] == 'river']
    can_ds = [_geom_paths(P, f['geometry']) for f in water if f['properties']['kind'] == 'canal']
    if riv_ds:
        parts.append(f'<path d="{"".join(x for x in riv_ds if x)}" fill="none" stroke="#9a9a9a" stroke-width="0.85" stroke-linecap="round"/>')
        parts.append(f'<path d="{"".join(x for x in riv_ds if x)}" fill="none" stroke="#fff" stroke-width="0.22" stroke-dasharray="1.6 1.2"/>')
    if can_ds:
        parts.append(f'<path d="{"".join(x for x in can_ds if x)}" fill="none" stroke="#666" stroke-width="0.38" stroke-dasharray="1.2 0.6"/>')

    # 4. Freeways & Loops (SPOT RED DASHED = AVOID IN GRIDLOCK)
    fwys = _load('phx_freeways.geojson')
    fwy_ds = [_geom_paths(P, f['geometry']) for f in fwys]
    parts.append(f'<path d="{"".join(x for x in fwy_ds if x)}" fill="none" stroke="#fff" stroke-width="0.95"/>')
    parts.append(f'<path d="{"".join(x for x in fwy_ds if x)}" fill="none" stroke="{RED}" stroke-width="0.52" stroke-dasharray="2.0 1.0"/>')

    # Central Ave seam line (0 meridian)
    cx0, cy0 = P.xy(-112.0738, lat1)
    cx1, cy1 = P.xy(-112.0738, lat0)
    parts.append(f'<line x1="{cx0:.1f}" y1="{cy0:.1f}" x2="{cx1:.1f}" y2="{cy1:.1f}" stroke="#000" stroke-width="0.25" stroke-dasharray="0.6 0.9"/>')

    placed = []
    # Reserve scale/north box (bottom-right for W, bottom-right for E)
    placed.append((51.0, 96.5, 74.5, 105.5))

    # 5. Trauma centers (highest priority — place markers & numbers first!)
    for num, lo, la, nm, addr, zone, is_burn, is_ped in TRAUMA:
        if not (lon0 - 0.01 <= lo <= lon1 + 0.01 and lat0 <= la <= lat1):
            continue
        x, y = P.xy(lo, la)
        # Red circle with white + and number badge
        parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="1.85" fill="{RED}" stroke="#fff" stroke-width="0.35"/>')
        parts.append(f'<text x="{x:.2f}" y="{y+0.75:.2f}" font-family="IBM Plex Mono" font-size="2.1" font-weight="700" text-anchor="middle" fill="#fff">{num}</text>')
        placed.append((x - 2.1, y - 2.1, x + 2.1, y + 2.1))

    # 6. Cities, Preserves, Freeways, Arterials & Water labels
    if side == 'W':
        LABELS = [
            # Cities (bold black)
            (-112.358, 33.435, 'GOODYEAR', 'city'),
            (-112.465, 33.370, 'BUCKEYE', 'city'),
            (-112.330, 33.495, 'LITCHFIELD PK', 'city'),
            (-112.310, 33.418, 'AVONDALE', 'city'),
            (-112.365, 33.630, 'SURPRISE', 'city'),
            (-112.238, 33.580, 'PEORIA', 'city'),
            (-112.186, 33.538, 'GLENDALE', 'city'),
            (-112.275, 33.600, 'SUN CITY', 'city'),
            (-112.100, 33.448, 'PHOENIX', 'city'),
            # Freeways (red bold)
            (-112.425, 33.462, 'I-10', 'fwy'),
            (-112.165, 33.462, 'I-10', 'fwy'),
            (-112.115, 33.595, 'I-17', 'fwy'),
            (-112.410, 33.575, 'L-303', 'fwy'),
            (-112.265, 33.530, 'L-101', 'fwy'),
            (-112.195, 33.365, 'L-202', 'fwy'),
            # Key Surface Arterials (black)
            (-112.280, 33.639, 'Bell Rd', 'art'),
            (-112.310, 33.510, 'Camelback Rd', 'art'),
            (-112.220, 33.495, 'Indian School', 'art'),
            (-112.420, 33.480, 'Thomas Rd', 'art'),
            (-112.255, 33.466, 'McDowell Rd', 'art'),
            (-112.405, 33.428, 'MC-85 / Van Buren', 'art'),
            (-112.240, 33.378, 'Baseline Rd', 'art'),
            (-112.358, 33.545, 'Litchfield', 'art'),
            (-112.272, 33.445, '99th Ave', 'art'),
            (-112.203, 33.445, '67th Ave', 'art'),
            (-112.152, 33.518, '43rd Ave', 'art'),
            (-112.074, 33.620, 'Central', 'art'),
            (-112.305, 33.588, 'Grand Ave', 'art'),
            # Water / Preserves (gray italic)
            (-112.435, 33.338, 'Gila River', 'water'),
            (-112.210, 33.412, 'Salt River', 'water'),
            (-112.325, 33.555, 'Agua Fria', 'water'),
            (-112.220, 33.695, 'CAP Canal', 'water'),
            (-112.475, 33.565, 'White Tank Mts', 'mtn'),
            (-112.350, 33.310, 'Estrella Mts', 'mtn'),
            (-112.095, 33.335, 'South Mtn', 'mtn'),
        ]
    else:
        LABELS = [
            # Cities (bold black)
            (-112.045, 33.448, 'PHOENIX', 'city'),
            (-111.926, 33.505, 'SCOTTSDALE', 'city'),
            (-111.940, 33.425, 'TEMPE', 'city'),
            (-111.831, 33.415, 'MESA', 'city'),
            (-111.841, 33.306, 'CHANDLER', 'city'),
            (-111.789, 33.353, 'GILBERT', 'city'),
            (-111.655, 33.415, 'APACHE JCT', 'city'),
            (-111.943, 33.531, 'PARADISE VLY', 'city'),
            # Freeways (red bold)
            (-111.970, 33.340, 'I-10', 'fwy'),
            (-112.035, 33.545, 'SR-51', 'fwy'),
            (-111.890, 33.585, 'L-101', 'fwy'),
            (-111.750, 33.465, 'L-202', 'fwy'),
            (-111.740, 33.290, 'L-202', 'fwy'),
            (-111.770, 33.386, 'US-60', 'fwy'),
            # Key Surface Arterials (black)
            (-111.930, 33.640, 'Bell Rd', 'art'),
            (-111.835, 33.582, 'Shea Blvd', 'art'),
            (-111.985, 33.509, 'Camelback Rd', 'art'),
            (-111.845, 33.480, 'McKellips Rd', 'art'),
            (-111.720, 33.415, 'Main St', 'art'),
            (-111.725, 33.379, 'Baseline Rd', 'art'),
            (-111.890, 33.364, 'Guadalupe Rd', 'art'),
            (-111.785, 33.320, 'Ray Rd', 'art'),
            (-111.735, 33.306, 'Chandler Blvd', 'art'),
            (-111.926, 33.560, 'Scottsdale Rd', 'art'),
            (-111.841, 33.440, 'Country Club', 'art'),
            (-111.755, 33.350, 'Val Vista', 'art'),
            (-111.685, 33.350, 'Power Rd', 'art'),
            (-112.074, 33.620, 'Central', 'art'),
            # Water / Preserves (gray italic)
            (-111.855, 33.460, 'Salt River', 'water'),
            (-111.740, 33.550, 'CAP Canal', 'water'),
            (-111.990, 33.488, 'AZ Canal', 'water'),
            (-111.890, 33.350, 'Western Cnl', 'water'),
            (-112.010, 33.565, 'Phoenix Mts', 'mtn'),
            (-111.785, 33.665, 'McDowell Mts', 'mtn'),
            (-112.035, 33.335, 'South Mtn', 'mtn'),
            (-111.675, 33.270, 'San Tan Mts', 'mtn'),
        ]

    for lo, la, nm, kind in LABELS:
        x, y = P.xy(lo, la)
        if not (1.5 < x < W - 1.5 and 1.5 < y < H - 1.5):
            continue
        sz = 2.15 if kind == 'city' else (2.05 if kind == 'fwy' else 2.0)
        w = len(nm) * (1.12 if kind in ('city', 'fwy') else 0.98)
        q = _place(x, y, w, 2.2, placed, W, H)
        if not q:
            continue
        if kind == 'city':
            parts.append(_halo(q[0], q[1] + 0.7, nm, sz=sz, fill='#000', weight=700, hw=0.65))
        elif kind == 'fwy':
            parts.append(_halo(q[0], q[1] + 0.7, nm, sz=sz, fill=RED, weight=700, fam='IBM Plex Mono', hw=0.65))
        elif kind == 'art':
            parts.append(_halo(q[0], q[1] + 0.65, nm, sz=sz, fill='#222', weight=500, hw=0.55))
        else:
            parts.append(_halo(q[0], q[1] + 0.65, nm, sz=sz, fill='#555', weight=500, italic=True, hw=0.50))

    # Scale bar (5 mi = 8.05 km = 0.0724 deg lat) + North arrow (bottom-right)
    sb = 0.0724 * P.s
    parts.append('<rect x="51.5" y="97.0" width="22.5" height="8.0" fill="#fff" stroke="#000" stroke-width="0.22"/>')
    parts.append(f'<line x1="53.0" y1="102.8" x2="{53.0+sb:.1f}" y2="102.8" stroke="#000" stroke-width="0.5"/>')
    parts.append('<text x="53.0" y="100.7" font-family="IBM Plex Mono" font-size="2.0" font-weight="700" fill="#000">0   5 mi</text>')
    parts.append('<text x="72.5" y="103.4" font-family="IBM Plex Mono" font-size="2.1" font-weight="700" text-anchor="end" fill="#000">N↑</text>')

    parts.append('</g>')
    parts.append(f'<rect x="0.15" y="0.15" width="{W-0.3}" height="{H-0.3}" fill="none" stroke="#000" stroke-width="0.25"/>')
    parts.append('</svg>')
    return ''.join(parts)

# ---------------------------------------------------------------------------
# PAGE BUILDERS (WD-17..WD-20 after cuts)
# ---------------------------------------------------------------------------
def pages(Page, start_n):
    out = []

    # 1. Arizona Statewide Overview
    state_tbl = (
        '<table class="cond" style="margin-top:1.5mm"><caption>REMOTE STRETCHES &amp; WATER NOTES</caption><tbody>'
        '<tr><td><b>I-10 West</b></td><td>Tonopah–Quartzsite (~90 mi): sparse fuel/water; high heat.</td></tr>'
        '<tr><td><b>I-8 West</b></td><td>Gila Bend–Yuma (~115 mi): extreme desert; carry ≥ 4 L/person.</td></tr>'
        '<tr><td><b>US-93 / N AZ</b></td><td>Wickenburg–Kingman (~125 mi); US-160/191 long gaps on Navajo Nation.</td></tr>'
        '<tr><td><b>Water</b></td><td>Perennial: Colorado, Salt–Verde lakes, Mogollon Rim springs. Dry washes <b class="r">flash-flood</b> in monsoon (Jul–Sep); never camp or drive in washes.</td></tr>'
        '<tr><td><b>Trauma (state)</b></td><td>Level I outside Phoenix: Flagstaff Medical Ctr · Banner UMC &amp; Carondelet St. Joseph’s (Tucson).</td></tr>'
        '</tbody></table>'
    )
    out.append(Page(
        'WD', f'WD-{start_n:02d}', 'ARIZONA STATEWIDE MAP',
        'Highways, counties, tribal lands, rivers & remote stretches.',
        az_state_svg() + state_tbl,
        see=[f'WD-{start_n+1:02d}', f'WD-{start_n+2:02d}', f'WD-{start_n+3:02d}'],
        opts={'index': 'Arizona map;statewide map;tribal lands;Colorado River;Mogollon Rim'}
    ))

    # 2. Phoenix Metro West Valley (verso, left of spread)
    w_leg = (
        '<table class="cond" style="margin-top:1.2mm"><tbody>'
        '<tr><td><b class="r">- - Red</b></td><td>Interstates &amp; loops (AVOID in gridlock) · <b>Solid</b>: mile-grid egress arterials</td></tr>'
        '<tr><td><b>Water</b></td><td>Gray bands: Salt/Gila/Agua Fria rivers · Dashed: CAP &amp; SRP canals (barriers)</td></tr>'
        '<tr><td><b class="r">● 1–5</b></td><td>Level I Trauma: <b>1</b> Abrazo West · <b>2</b> Banner Thunderbird · <b>3</b> HH Deer Valley · <b>4</b> St. Joseph’s · <b>5</b> Banner UMC. Joins East Valley →</td></tr>'
        '</tbody></table>'
    )
    out.append(Page(
        'WD', f'WD-{start_n+1:02d}', 'PHOENIX METRO · WEST VALLEY',
        'Goodyear, Buckeye, Surprise, Peoria, Glendale → Central Ave.',
        phx_valley_svg('W') + w_leg,
        see=[f'WD-{start_n+2:02d}', f'WD-{start_n+3:02d}', 'FM-03'],
        opts={'index': 'Phoenix map;West Valley;Goodyear;egress routes;canals;trauma centers'}
    ))

    # 3. Phoenix Metro East Valley (recto, right of spread)
    e_leg = (
        '<table class="cond" style="margin-top:1.2mm"><tbody>'
        '<tr><td><b class="r">- - Red</b></td><td>Interstates &amp; loops (AVOID in gridlock) · <b>Solid</b>: mile-grid egress arterials</td></tr>'
        '<tr><td><b>Water</b></td><td>Gray bands: Salt River · Dashed: CAP, Arizona, Western &amp; Consolidated canals</td></tr>'
        '<tr><td><b class="r">● 5–11</b></td><td>Level I Trauma: <b>5</b> Banner UMC · <b class="r">6 Valleywise + AZ Burn</b> · <b class="r">7 Phx Children’s</b> · <b>8</b> HH Lincoln · <b>9</b> HH Osborn · <b>10</b> Banner Desert · <b>11</b> Chandler Reg.</td></tr>'
        '</tbody></table>'
    )
    out.append(Page(
        'WD', f'WD-{start_n+2:02d}', 'PHOENIX METRO · EAST VALLEY',
        '← Central Ave → Scottsdale, Tempe, Mesa, Chandler, Gilbert.',
        phx_valley_svg('E') + e_leg,
        see=[f'WD-{start_n+1:02d}', f'WD-{start_n+3:02d}', 'FM-03'],
        opts={'index': 'Phoenix map;East Valley;Mesa;Chandler;Scottsdale;Tempe;Arizona Burn Center'}
    ))

    # 4. Phoenix Valley Grid Key, Trauma Directory & Sonoran Hazards
    t_rows = []
    for num, lo, la, nm, addr, zone, is_burn, is_ped in TRAUMA:
        tag = ' <b class="r">BURN</b>' if is_burn else (' <b class="r">PED</b>' if is_ped else '')
        t_rows.append(f'<tr><td class="n b r">{num}</td><td><b>{E(nm)}</b>{tag}</td><td>{E(addr)}</td></tr>')
    grid_body = (
        '<div class="box key"><div class="bh">VALLEY MILE-GRID KEY · DEAD-RECKONING</div>'
        '<p>Origin <b>(0, 0) = Central Ave &amp; Washington St</b>. <b>8 blocks = 1 mile</b> (800 numbers/mi). '
        'West of Central = <b>Avenues</b> (7th, 19th, 43rd, 67th, 99th Ave); East = <b>Streets</b> (7th, 24th, 44th St; 72nd St = Scottsdale Rd). '
        'Divide any address by 800 for miles from origin (e.g., 13600 W McDowell ≈ 17 mi W of Central, 1.5 mi N of Washington).</p></div>'
        '<table class="cond"><caption>MILE-GRID ANCHORS FROM CENTRAL &amp; WASHINGTON</caption><tbody>'
        '<tr><td><b>North</b></td><td>1 mi McDowell · 2 mi Thomas · 3 mi Indian School · 4 mi Camelback · 6 mi Glendale · 11 mi Thunderbird · 13 mi Bell</td></tr>'
        '<tr><td><b>South</b></td><td>1 mi Buckeye · 2 mi Broadway · 3 mi Southern · 4 mi Baseline · 6 mi Elliot · 8 mi Ray · 9 mi Chandler Blvd</td></tr>'
        '<tr><td><b>West</b></td><td>3 mi 27th Ave · 6 mi 51st Ave · 9 mi 75th Ave · 12 mi 99th Ave · 17 mi Litchfield Rd · 21 mi Estrella Pkwy</td></tr>'
        '<tr><td><b>East</b></td><td>3 mi 24th St · 6 mi 48th St · 9 mi Scottsdale/Rural · 12 mi Country Club/AZ Ave · 16 mi Val Vista · 20 mi Power Rd</td></tr>'
        '</tbody></table>'
        '<table class="cond"><caption>MARICOPA LEVEL I TRAUMA &amp; BURN CENTERS (AZDHS)</caption><tbody>'
        + ''.join(t_rows) +
        '</tbody></table>'
        '<table class="cond"><caption>SONORAN URBAN HAZARDS</caption><tbody>'
        '<tr><td><b class="r">Heat ≥ 43 °C</b></td><td>Move pre-dawn/night; ≥ 1 L/h water + salt; treat confusion as heat stroke (EM-15).</td></tr>'
        '<tr><td><b class="r">Flash Flood</b></td><td>Never cross flowing washes (AZ Stupid Motorist Law); canals have steep slick walls.</td></tr>'
        '<tr><td><b class="r">Haboob / Fire</b></td><td>Dust storm: pull <b>off</b> pavement, lights <b>OFF</b>, foot off brake. Smoke: N95, recirculate HVAC.</td></tr>'
        '</tbody></table>'
    )
    out.append(Page(
        'WD', f'WD-{start_n+3:02d}', 'PHOENIX GRID, TRAUMA & HAZARDS',
        'Eight blocks to the mile. Central & Washington is zero.',
        grid_body,
        see=[f'WD-{start_n+1:02d}', f'WD-{start_n+2:02d}', 'EM-15', 'FM-03'],
        opts={'index': 'Phoenix grid;mile grid;dead reckoning;trauma centers;Valleywise;burn center;haboob;monsoon;flash flood'}
    ))
    return out
