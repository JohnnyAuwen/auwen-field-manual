"""Generate content/ph.fm (Photography). Tables computed from the exposure-value, DoF and angle-of-view formulas.
Film data: Ilford HP5 Plus and Kodak Tri-X datasheets. Rewritten from v08 PH-01..12 as a lookup database."""
import math, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = []
def w(*a): out.extend(a)
def esc(c): return str(c).replace(' | ', ' ¦ ')
def tbl(cap, hdr, rows, cls=None, right=()):
    if cap: w(f'|# {cap}')
    if cls: w(f'|. {cls}')
    if hdr and any(h.strip() for h in hdr): w('|h ' + ' | '.join(hdr))
    for r in rows: w('| ' + ' | '.join(('>' if i in right else '') + esc(c) for i, c in enumerate(r)))
FSTOPS = [1.4, 2, 2.8, 4, 5.6, 8, 11, 16, 22]
SH = [(1, '1'), (1/2, '1/2'), (1/4, '1/4'), (1/8, '1/8'), (1/15, '1/15'), (1/30, '1/30'), (1/60, '1/60'), (1/125, '1/125'), (1/250, '1/250'), (1/500, '1/500'), (1/1000, '1/1000')]
def dist(m):
    if m == math.inf: return '∞'
    return f'{m:.1f}' if m < 10 else f'{m:.0f}'

# PH-00
w('@page PH-00 | PHOTOGRAPHY | Light, glass and silver: making a record when there is no cloud to upload it to.', '@jp 写真', '@opt kind=opener',
  '@opt joke=The answer is f/8 and be there. (42 was taken.)', '@opt index=exposure;EV;exposure triangle;stop', '@raw <div class="opener-num">PH</div>',
  'First principles: a photograph is a measured dose of light. One **stop** doubles or halves it. Aperture, shutter and ISO each move the dose in stops and each charge a price: depth, motion, noise.')
tbl('THE EXPOSURE TRIANGLE', ['dial', 'one stop more light', 'price'], [('aperture', 'f/8 → f/5.6', 'less depth of field'), ('shutter', '1/250 → 1/125', 'more motion blur'),
    ('ISO', '100 → 200', 'more noise or grain')])
w('1. **Motion matters?** Set the shutter first: handheld ≥ 1/(focal length × crop); action 1/500+.', '2. **Depth matters?** Set the aperture first: f/8–f/11 deep, f/1.4–f/2.8 shallow.',
  '3. **ISO fills the gap,** last and only as far as needed. Grain beats blur.')
rows = [('15–16', 'full sun, snow, sand'), ('13–14', 'hazy sun, light overcast'), ('12', 'heavy overcast, open shade'), ('10–11', 'sunset; storefronts at night'),
        ('7–8', 'bright interior; floodlit stadium'), ('5–6', 'home interior at night'), ('2–3', 'floodlit buildings, campfire faces'), ('−3 to −2', 'landscape by full moon'),
        ('−6', 'Milky Way, no moon')]
tbl('TYPICAL SCENE EV AT ISO 100', ['EV', 'scene'], rows, right=(0,))
w('== EV = log₂(N² ⁄ t) at ISO 100 · +1 EV per ISO doubling · f/16 at 1/125 = EV 15', '@see PH-01, PH-02', '')

# PH-01 Sunny 16
w('@page PH-01 | SUNNY 16 & FRIENDS | A light meter you cannot leave at home: the sun.', '@opt index=sunny 16;looney 11;500 rule;night exposure')
w('== Bright sun: f/16 at shutter 1/ISO', '~ Sunlight on Earth is nearly constant; clouds are the only dimmer. Full sun ≈ EV 15 at ISO 100.')
isos = [50, 100, 200, 400, 800, 1600, 3200]
near = {50: '1/60', 100: '1/125', 200: '1/250', 400: '1/500', 800: '1/1000', 1600: '1/2000', 3200: '1/4000'}
rows = [(l, f, *[near[i] for i in isos]) for l, f in [('snow, sand', 'f/22'), ('bright sun', 'f/16'), ('hazy sun', 'f/11'), ('overcast', 'f/8'),
        ('heavy overcast', 'f/5.6'), ('shade, sunset', 'f/4')]]
tbl('SUNNY 16: SHUTTER BY ISO (nearest marked speed)', ['light', 'f/'] + [str(i) for i in isos], rows, 'code', right=tuple(range(2, 9)))
tbl('NIGHT RULES OF THUMB', ['rule', 'setting', 'note'], [('Looney 11', 'f/11 at 1/ISO', 'the full Moon itself (sunlit rock)'), ('full-moon landscape', 'f/4, ISO 400, 30–60 s', 'bracket ±1 stop'),
    ('500 rule', 't ≤ 500 ⁄ (focal × crop) s', 'stars stay dots: 24 mm FF → 20 s'), ('fireworks', 'f/8–f/11, ISO 100, bulb 2–8 s', 'tripod, focus ∞'), ('light trails', 'f/11, ISO 100, 10–30 s', 'tripod')])
w('~ The 500 rule is generous on modern high-resolution sensors; use 300 for pin-sharp stars.', '? The Moon is a sunny-16 subject that happens to be at night. That is the Looney 11 in one sentence.', '@see PH-00, PH-02', '')

# PH-02 stops
w('@page PH-02 | STOPS: APERTURE, SHUTTER, ISO | Every number on the dial, and why it is that number.', '@opt index=f-stop;shutter speed;third stops;equivalent exposure')
w('== N = focal length ⁄ aperture diameter · light ∝ 1 ⁄ N² · one stop = ×√2 in N')
w('|# MARKED VALUES', '|. mono', '|h step | aperture', '| full | 1 · 1.4 · 2 · 2.8 · 4 · 5.6 · 8 · 11 · 16 · 22 · 32',
  '| 1/2 | 1.2 · 1.7 · 2.4 · 3.4 · 4.8 · 6.7 · 9.5 · 13 · 19 · 27', '| 1/3 | 1.1 1.2 · 1.6 1.8 · 2.2 2.5 · 3.2 3.5 · 4.5 5 · 6.3 7.1 · 9 10 · 13 14 · 18 20 · 25 29',
  '| shutter | 30 · 15 · 8 · 4 · 2 · 1 · 1/2 · 1/4 · 1/8 · 1/15 · 1/30 · 1/60 · 1/125 · 1/250 · 1/500 · 1/1000 · 1/2000 · 1/4000 · 1/8000',
  '| ISO | 50 · 100 · 200 · 400 · 800 · 1600 · 3200 · 6400 · 12800')
out[out.index('|. mono', len(out) - 8)] = '|. cond'
rows = []
for f in [2, 2.8, 4, 5.6, 8, 11, 16]:
    r = [f'f/{f:g}']
    for t, lab in SH[3:]:
        r.append(f'{math.log2(f*f/t):.0f}')
    rows.append(r)
tbl('EV AT ISO 100 = log₂(N²/t)', ['N \\ t'] + [lab for _, lab in SH[3:]], rows, 'mono', right=tuple(range(1, 9)))
w('~ Any cell with the same EV is the same exposure: f/8 at 1/250 = f/5.6 at 1/500 = f/11 at 1/125. Marked values are rounded; true f/11 is 11.3, 1/125 is 1/128.', '@see PH-00, PH-03', '')

# PH-03 DoF / hyperfocal
w('@page PH-03 | DEPTH OF FIELD & HYPERFOCAL | Focus at H and everything from H/2 to infinity is sharp.', '@opt index=depth of field;hyperfocal;circle of confusion;diffraction')
w('== H = f² ⁄ (N · c) + f · near = H·s ⁄ (H + s) · far = H·s ⁄ (H − s)', '~ c (circle of confusion): full frame / 35 mm film 0.030 mm · APS-C (Fuji X) 0.020 mm · Micro 4/3 0.015 mm. Lengths in m.')
for cname, c, fls in [('FULL FRAME (c = 0.030 mm)', 0.030, [21, 24, 28, 35, 50, 85]), ('APS-C, ×1.5 (c = 0.020 mm)', 0.020, [16, 18, 23, 27, 35, 56])]:
    rows = []
    for fl in fls:
        rows.append([f'{fl} mm'] + [dist((fl * fl / (N * c) + fl) / 1000) for N in [2.8, 4, 5.6, 8, 11, 16]])
    tbl(f'HYPERFOCAL DISTANCE H (m) · {cname}', ['lens', 'f/2.8', 'f/4', 'f/5.6', 'f/8', 'f/11', 'f/16'], rows, 'mono', right=tuple(range(1, 7)))
w('1. **Aperture** is the big lever; **distance** next (close focus = thin zone); focal length rides along with distance.', '2. About 1/3 of the zone lies in front of the focus point, 2/3 behind: focus a little past the subject.')
w('!! DIFFRACTION Past f/11 on full frame (f/8 APS-C, f/5.6 Micro 4/3) the whole image softens. For landscapes f/8–f/11, not f/22.', '@see PH-04, PH-05', '')

# PH-04 zone focus
w('@page PH-04 | ZONE FOCUS | Pre-set the sharp zone and never miss the decisive half-second.', '@opt index=zone focusing;scale focus;street photography')
w('1. Set **f/8** (f/5.6 dim, f/11 bright). 2. Set the focus distance from the table. 3. Shoot without touching the ring; tape it.')
def zone(fl, N, c, s):
    H = fl * fl / (N * c) / 1000 + fl / 1000
    near = H * s / (H + s); far = H * s / (H - s) if s < H else math.inf
    return f'{dist(near)}–{dist(far)}'
for cname, c, fls in [('FULL FRAME / 35 mm FILM', 0.030, [28, 35, 50]), ('APS-C (FUJI X)', 0.020, [18, 23, 35])]:
    rows = []
    for fl in fls:
        for N in [5.6, 8, 11]:
            rows.append([f'{fl} mm', f'f/{N:g}'] + [zone(fl, N, c, s) for s in [1.5, 2, 3, 5]])
    tbl(f'SHARP ZONE (m) · {cname}', ['lens', 'N', '@ 1.5 m', '@ 2 m', '@ 3 m', '@ 5 m'], rows, 'mono', right=(2, 3, 4, 5))
w('~ Computed from the hyperfocal formula (PH-03). The APS-C rows use the c for a 1.5× sensor, so they match what you see at the same print size.', '@see PH-03', '')

# PH-05 focal length
w('@page PH-05 | FOCAL LENGTH, CROP & ANGLE OF VIEW | A 50 mm lens is always 50 mm; the sensor decides how much of it you keep.', '@opt index=focal length;crop factor;angle of view;equivalent focal length')
rows = []
for fl in [14, 16, 18, 21, 24, 28, 35, 40, 50, 56, 85, 100, 135, 200, 300, 400]:
    aov = lambda d: 2 * math.degrees(math.atan(d / (2 * fl)))
    rows.append([f'{fl}', f'{aov(43.27):.0f}°', f'{aov(36):.0f}°', f'{fl*1.5:.0f}', f'{fl*1.6:.0f}', f'{fl*2:.0f}', f'{fl*2.7:.0f}'])
tbl('ANGLE OF VIEW (FULL FRAME) AND EQUIVALENTS', ['mm', 'diag', 'horiz', '×1.5', '×1.6', '×2', '×2.7'], rows, 'mono', right=tuple(range(0, 7)))
w('== equivalent focal length = focal length × crop · AOV = 2·atan(d ⁄ 2f), d = 43.3 mm (diag), 36 mm (horiz)')
tbl('WHAT EACH RANGE IS FOR (FF EQUIVALENT)', ['mm', 'use'], [('< 35', 'environment, architecture, interiors'), ('40–60', 'normal: roughly what the eye attends to'), ('85–135', 'portrait: flattering compression, working distance'),
    ('200 +', 'reach: wildlife, sport, details across the street')])
w('~ ×1.5 = Fujifilm X and Nikon DX · ×1.6 = Canon APS-C · ×2 = Micro 4/3 · ×2.7 = 1-inch. A 35 mm lens on an X-T5 frames like 52 mm on film.', '@see PH-03, CV-01', '')

# PH-06 metering & WB
w('@page PH-06 | METERING & WHITE BALANCE | The meter assumes the world is mid-gray. You know better.', '@opt index=metering;18% gray;exposure compensation;white balance;Kelvin')
tbl('WHEN THE METER LIES', ['scene', 'meter does', 'you dial'], [('snow, beach, white dress', 'underexposes (gray snow)', '+1 to +2 EV'), ('black cat, dark rock', 'overexposes', '−1 to −2 EV'),
    ('backlit subject', 'silhouettes the subject', '+1.5 EV or spot on the face'), ('spot on a stage', 'burns the actor', '−1 to −2 EV')])
w('1. **Meter a known midtone:** grass, weathered asphalt, clear north sky (N. hemisphere), a gray card.', '2. **Palm method:** meter your palm in the subject\'s light, then open up about **1 stop** for light skin; measure your own offset once against a gray card.',
  '3. Lock it (AE-L or manual) and recompose.')
tbl('COLOUR TEMPERATURE', ['source', 'K', 'camera preset'], [('candle', '1 800–1 900', 'tungsten (still warm)'), ('incandescent / tungsten', '2 700–3 200', 'tungsten'), ('warm-white LED', '2 700–3 000', 'tungsten'),
    ('fluorescent (cool white)', '4 000–4 500', 'fluorescent'), ('daylight, flash', '5 000–5 600', 'daylight / flash'), ('overcast', '6 000–7 000', 'cloudy'), ('open shade', '7 000–9 000', 'shade')], right=(1,))
w('~ RAW: ignore white balance in the field. JPEG and video bake it in: shoot a gray card or white paper once per light. Mixed light: pick the source that matters.', '@see PH-00, PH-07', '')

# PH-07 flash
w('@page PH-07 | FLASH | Flash exposure is aperture and distance; the shutter only decides how much ambient leaks in.', '@opt index=flash;guide number;sync speed;fill flash;inverse square')
w('== GN = distance × N (ISO 100) · N = GN ⁄ distance · light ∝ 1 ⁄ d² · GN × √2 per ISO doubling')
gns = [12, 20, 28, 36, 45, 60]
rows = []
for d in [1, 1.5, 2, 3, 4, 5, 7, 10]:
    rows.append([f'{d:g} m'] + [f'{g/d:.1f}' if g / d < 10 else f'{g/d:.0f}' for g in gns])
tbl('APERTURE N FOR GUIDE NUMBER × DISTANCE (ISO 100)', ['d \\ GN'] + [str(g) for g in gns], rows, 'mono', right=tuple(range(1, 7)))
w('1. **Sync speed** (focal-plane shutters): usually 1/180–1/250 s. Faster gives a black band unless high-speed sync (HSS/FP) is on.', '2. **Fill flash:** expose for ambient, then flash at −1 to −2 EV.',
  '3. **Bounce** off a white ceiling or wall: effective GN drops ≈ 2 stops, light improves ≫ 2 stops.', '4. **Drag the shutter** (1/30–1/60) indoors to keep the room lit behind the subject.')
w('~ GN is in metres at ISO 100 and at the stated zoom head setting; manufacturers quote it at the longest zoom, so the real number is usually lower.', '@see PH-02, PH-06', '')

# PH-08 film
w('@page PH-08 | FILM | What to load, when to push it, and when the meter stops telling the truth.', '@opt index=film;push processing;reciprocity failure;HP5;Tri-X;Portra')
tbl('STOCKS', ['film', 'ISO', 'use'], [('Kodak Ektar 100', '100', 'finest-grain colour negative; saturated landscapes'), ('Kodak Portra 160 / 400', '160 · 400', 'skin tones, wide latitude'),
    ('CineStill 800T', '800 (tungsten)', 'night, neon; halation glow'), ('Ilford HP5 Plus', '400', 'B&W workhorse; pushes to 1600–3200'), ('Kodak Tri-X 400', '400', 'contrasty classic B&W grain')])
w('== push: rate 400 film at 800 (+1) or 1600 (+2) and tell the lab · pull: overexpose, underdevelop', '~ Push = more speed and contrast, more grain, less shadow detail. Colour negative tolerates +2 to +3 stops of overexposure better than any underexposure.')
rows = [[f'{t:g} s', f'{t**1.31:.0f} s' if t ** 1.31 >= 10 else f'{t**1.31:.1f} s'] for t in [1, 2, 4, 8, 15, 30, 60]]
tbl('RECIPROCITY · ILFORD HP5 PLUS: Tc = Tm^1.31', ['metered', 'expose'], rows, 'mono', right=(0, 1))
tbl('RECIPROCITY · KODAK TRI-X', ['metered', 'open up', 'or expose'], [('1 s', '+1 stop', '2 s'), ('10 s', '+2 stops', '50 s'), ('100 s', '+3 stops', '1 200 s')], 'mono')
w('~ From the manufacturers\' datasheets. Colour stocks: check the datasheet; slide film fails fastest. Bracket all night exposures.', '@see PH-02, PH-01', '')

# PH-09 composition & care
w('@page PH-09 | COMPOSITION & CAMERA CARE | The few rules that survive contact with reality, and how to keep the machine alive.', '@opt index=composition;rule of thirds;camera care;condensation;batteries')
tbl('COMPOSITION', ['rule', 'do'], [('thirds', 'put the subject on a third line, horizon on the top or bottom third'), ('fill the frame', 'take a step closer; then another'),
    ('leading lines', 'roads, rivers, fences into the subject'), ('light first', 'early and late sun; side light for texture'), ('background', 'check the edges and behind the head before you press'),
    ('eye level', 'for children and animals: get down to theirs'), ('odd numbers', 'three or five objects look natural; two compete')], right=())
tbl('FIELD CARE', ['problem', 'fix'], [('cold', 'batteries lose capacity below 0 °C: carry spares inside your jacket, swap and rewarm'),
    ('condensation', 'going cold → warm: seal the camera in a bag before you go in, open it 1 h later'), ('sand, dust', 'change lenses inside a bag or not at all; blow, never wipe, the sensor'),
    ('rain', 'plastic bag + rubber band over the lens hood; dry with the bag open, not with heat'), ('salt spray', 'wipe with a cloth damp with fresh water, then dry'),
    ('film in heat', 'keep below 25 °C; never in a parked car; X-ray: carry on, ask for hand check above ISO 800')])
tbl('FREEZE MOTION · rule of thumb, subject crossing the frame', ['subject', 'shutter'], [('people walking', '1/125 s'), ('running, cycling', '1/500 s'),
    ('cars, birds in flight', '1/1000–1/2000 s'), ('water as silk', '½–2 s, tripod')], right=(1,))
tbl('HANDHELD WITHOUT BLUR', ['rule', 'do'], [('reciprocal', '1/(focal length × crop) s: 50 mm on APS-C (×1.5) → 1/75 → use 1/80'),
    ('high-res sensor', 'double that speed'), ('stabilisation', 'gains vary by maker and lens: test yours at 1/(f) ÷ 2, ÷ 4, ÷ 8')], right=())
w('? Take the picture. The best camera is the one with a battery in it.', '@see PH-00, SV-00', '')
fixed = []
for l in out:
    if l.startswith('== '):
        fixed += ['== FORMULA', '> ' + l[3:]]
    elif l.startswith('!! '):
        m = re.match(r'!! ([A-Z][A-Z0-9 &/]+?) ([A-Z][a-z].*)', l)
        fixed += ['!! ' + m.group(1), '> ' + m.group(2)] if m else [l]
    else:
        fixed.append(l)
open(os.path.join(ROOT, 'content', 'ph.fm'), 'w', encoding='utf-8').write('\n'.join(fixed) + '\n')
print('ok', len(out))
