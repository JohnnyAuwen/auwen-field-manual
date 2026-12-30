"""WD section: calling-zone world map, regional dialing maps, dialing tables, time zones, plugs."""
import json, os, re, math, html, itertools, datetime
from zoneinfo import ZoneInfo
import phonenumbers
from phonenumbers import PhoneMetadata
import geo
VER = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'co_verified.json')))
ROOT = geo.ROOT
E = html.escape
RED = '#D2232A'

def countries():
    return json.load(open(os.path.join(ROOT, 'data', 'countries.json'), encoding='utf-8'))

def exit_code(iso):
    m = PhoneMetadata.metadata_for_region(iso)
    if not m or not m.international_prefix: return '—'
    pat = m.international_prefix
    if re.fullmatch(r'\d+', pat): return pat
    if m.preferred_international_prefix: return m.preferred_international_prefix.replace('~', '‿')
    hits = [s for n in range(2, 6) for s in (''.join(t) for t in itertools.product('0123456789', repeat=n)) if re.fullmatch(pat, s)]
    if '00' in hits: return '00'
    hits.sort(key=lambda s: (len(s), s))
    return f'{hits[0]}*' if hits else '—'

def dial(x):
    iso = x['iso']
    cc = phonenumbers.country_code_for_region(iso) if iso else 0
    cc = cc or x.get('dial') or 0
    m = PhoneMetadata.metadata_for_region(iso) if iso else None
    trunk = (m.national_prefix if m and m.national_prefix else '—')
    return cc, exit_code(iso) if iso else '—', trunk

def short_name(n):
    rep = {'Bosnia and Herzegovina': 'Bosnia & Herzegovina', 'Saint Vincent and the Grenadines': 'St Vincent & Gren.', 'Saint Kitts and Nevis': 'St Kitts & Nevis',
           'Antigua and Barbuda': 'Antigua & Barbuda', 'Trinidad and Tobago': 'Trinidad & Tobago', 'Sao Tome and Principe': 'São Tomé & Príncipe',
           'Democratic Republic of the Congo': 'Congo, Dem. Rep.', 'Republic of the Congo': 'Congo, Rep.', 'Central African Republic': 'Central African Rep.',
           'Saint Lucia': 'St Lucia', 'United Arab Emirates': 'UAE', 'Papua New Guinea': 'Papua New Guinea', 'Micronesia, Federated States of': 'Micronesia'}
    return rep.get(n, n)

REVSHORT = {'Bosnia & Herzegovina': 'Bosnia & Herz.', 'São Tomé & Príncipe': 'São Tomé & Pr.', 'Dominican Republic': 'Dominican Rep.', 'Central African Rep.': 'C. African Rep.'}

ZONE_TINT = {1: '#e4e4e4', 2: '#c6c6c6', 3: '#e4e4e4', 4: '#d5d5d5', 5: '#c6c6c6', 6: '#c6c6c6', 7: '#c6c6c6', 8: '#d5d5d5', 9: '#b0b0b0'}

def svg_wrap(inner, w, h, rotate=False):
    if rotate:
        inner = f'<g transform="translate(0,{w}) rotate(-90)">{inner}</g>'
        w, h = h, w
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}" style="display:block">{inner}</svg>'

def halo_text(x, y, t, size=1.6, fill='#000', weight=700, anchor='middle', fam='IBM Plex Mono', halo='#fff', hw=0.45):
    a = f'x="{x:.2f}" y="{y:.2f}" font-family="{fam}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}"'
    return (f'<text {a} fill="none" stroke="{halo}" stroke-width="{hw}" stroke-linejoin="round">{E(t)}</text>'
            f'<text {a} fill="{fill}">{E(t)}</text>')

OFFS = [(0, 0), (0, -1.6), (0, 1.6), (-2.6, 0), (2.6, 0), (0, -3.2), (0, 3.2), (-2.6, -1.6), (2.6, -1.6), (-2.6, 1.6), (2.6, 1.6),
        (-4.5, 0), (4.5, 0), (0, -4.6), (0, 4.6)]
def _hit(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])
def place(x, y, w, h, placed, W, H, offs=OFFS):
    """centre-anchored box w×h near (x,y) not hitting placed boxes; returns (x,y) or None"""
    for dx, dy in offs:
        bx = (x + dx - w / 2 - .25, y + dy - h / 2 - .2, x + dx + w / 2 + .25, y + dy + h / 2 + .2)
        if bx[0] < .5 or bx[1] < .5 or bx[2] > W - .5 or bx[3] > H - .5: continue
        if any(_hit(bx, q) for q in placed): continue
        placed.append(bx)
        return x + dx, y + dy
    return None

def world_zone_map():
    W, H = 141.0, 75.0
    M = geo.Map(geo.robinson, (-180, -58, 180, 84), W, H - 1, tol=0.10)
    feats = geo.load('110m')
    iso2cc = {}
    parts = [f'<rect x="0" y="0" width="{W}" height="{H}" fill="#fff"/>', M.graticule(30)]
    for f in feats:
        iso = f['properties']['_iso']
        if f['properties']['NAME'] == 'Antarctica': continue
        cc = phonenumbers.country_code_for_region(iso) if iso else 0
        z = int(str(cc)[0]) if cc else 0
        fill = ZONE_TINT.get(z, '#eeeeee')
        parts.append(f'<path d="{M.path(f["geometry"], 0.05)}" fill="{fill}" stroke="#fff" stroke-width="0.16"/>')
    # zone numerals
    Z = {1: (-100, 42), 2: (18, 6), 3: (-4, 41), 4: (13, 52), 5: (-62, -12), 6: (132, -25), 7: (95, 63), 8: (106, 33), 9: (60, 30)}
    placed = [(3, 49, 49, 52 + 8 * 2.6 + 4.2)]   # legend box
    for z, (lo, la) in Z.items():
        x, y = M.xy(lo, la)
        placed.append((x - 2, y - 2.6, x + 2, y + 2.6))
        parts.append(halo_text(x, y + 2.2, str(z), size=6.4, fill=RED, fam='IBM Plex Sans Condensed', hw=0.9))
    # big-country codes
    for f in feats:
        p = f['properties']; iso = p['_iso']
        if not iso or p['NAME'] == 'Antarctica' or (p.get('LABELRANK') or 9) > 2 or (p.get('POP_EST') or 0) < 2.5e7: continue
        cc = phonenumbers.country_code_for_region(iso)
        if not cc: continue
        x, y = M.xy(p['LABEL_X'], p['LABEL_Y'])
        t = f'+{cc}'
        q = place(x, y - 0.65, len(t) * 1.20, 1.95, placed, W, H)
        if q: parts.append(halo_text(q[0], q[1] + 0.65, t, size=1.95, hw=0.45))
    leg = ['1 North America & Caribbean (NANP)', '2 Africa', '3 · 4 Europe', '5 Mexico, Central & South America', '6 SE Asia & Oceania',
           '7 Russia & Kazakhstan', '8 East Asia · 800/808/870/881/882 special', '9 Middle East, South & Central Asia']
    lx, ly = 4, 52
    parts.append(f'<rect x="{lx-1}" y="{ly-3}" width="46" height="{len(leg)*2.6+4.4}" fill="#fff" stroke="#000" stroke-width="0.2"/>')
    parts.append(f'<text x="{lx}" y="{ly}" font-family="IBM Plex Sans Condensed" font-size="2.12" font-weight="700" letter-spacing=".06">WORLD NUMBERING ZONES · ITU-T E.164</text>')
    for i, t in enumerate(leg):
        z, rest = t.split(' ', 1)
        yy = ly + 3 + i * 2.6
        parts.append(f'<text x="{lx}" y="{yy:.2f}" font-family="IBM Plex Sans Condensed" font-size="2.12"><tspan fill="{RED}" font-weight="700">{E(z)}</tspan> {E(rest)}</text>')
    return svg_wrap(''.join(parts), W, H, rotate=True)

REGIONS = [
    ('AMERICAS', ('north-america', 'central-america-n-caribbean', 'south-america'), (-128, -56, -34, 60), 15, 0, False),
    ('EUROPE', ('europe',), (-24, 34, 45, 71), 52, 0, False),
    ('AFRICA', ('africa',), (-19, -35, 52, 37.5), 0, 0, False),
    ('MIDDLE EAST & ASIA', ('middle-east', 'central-asia', 'south-asia', 'east-n-southeast-asia'), (26, -11, 146, 56), 25, 0, True),
    ('OCEANIA & PACIFIC', ('australia-oceania',), (110, -48, 190, 20), -15, 150, True),
]

def region_map(name, regs, bbox, lat0, clon, rot, cs):
    W, H = (141.0, 75.0) if rot else (75.0, 112.0)
    lo0, la0, lo1, la1 = bbox
    M = geo.Map(geo.equirect(lat0), (lo0, la0, lo1, la1), W, H, tol=0.06, center_lon=clon)
    feats = geo.load('50m')
    regiso = {x['iso'] for x in cs if x['region'] in regs}
    parts = [f'<defs><clipPath id="c{name[:3]}"><rect x="0" y="0" width="{W}" height="{H}"/></clipPath></defs><g clip-path="url(#c{name[:3]})">',
             f'<rect x="0" y="0" width="{W}" height="{H}" fill="#fff"/>']
    labels = []
    for f in feats:
        p = f['properties']; iso = p['_iso']
        if p['NAME'] == 'Antarctica': continue
        inr = iso in regiso
        d = M.path(f['geometry'], 0.02)
        if not d: continue
        parts.append(f'<path d="{d}" fill="{"#e2e2e2" if inr else "#c4c4c4"}" stroke="#fff" stroke-width="0.18"/>')
        if inr:
            cc = phonenumbers.country_code_for_region(iso)
            # label size by projected bbox
            xs, ys = [], []
            for poly in geo.rings(f['geometry']):
                for lo, la in poly[0]:
                    x, y = M.xy(lo, la); xs.append(x); ys.append(y)
            big = (max(xs) - min(xs)) * (max(ys) - min(ys))
            x, y = M.xy(p['LABEL_X'], p['LABEL_Y'])
            if 0 < x < W and 0 < y < H and big > 6:
                labels.append((x, y, cc, iso, big))
    parts.append('</g>')
    placed = []
    if rot:
        bx, by = TITLEPOS[name]
        placed.append((bx, by, bx + 31, by + 60))
    kept = []
    for x, y, cc, iso, big in sorted(labels, key=lambda t: -t[4]):
        sz = 2.12 if big > 60 else 1.95
        iso_sz = 1.95
        t = f'+{cc}'
        w = max(len(t) * sz * 0.61, len(iso) * iso_sz * 0.55)
        h = sz * 0.8 + iso_sz * 0.8 + 0.6
        q = place(x, y - 0.7, w, h, placed, W, H)
        if not q: continue
        qx, qy = q[0], q[1] + 0.7
        kept.append((x, y, cc, iso, big))
        parts.append(halo_text(qx, qy + 0.35, t, size=sz, hw=0.45))
        parts.append(halo_text(qx, qy - sz * 0.85, iso, size=iso_sz, fill='#666', weight=500, hw=0.35))
    labels = kept
    parts.append(f'<rect x="0.1" y="0.1" width="{W-0.2}" height="{H-0.2}" fill="none" stroke="#000" stroke-width="0.25"/>')
    if rot:
        labeled = {i for *_, i, _ in labels}
        small = sorted([x for x in cs if x['region'] in regs and x['iso'] not in labeled], key=lambda x: x['name'])
        bx, by = TITLEPOS[name]
        lines = [f'{short_name(x["name"])} +{phonenumbers.country_code_for_region(x["iso"])}' for x in small]
        two_col = len(lines) > 8
        bw = 45.0 if two_col else 34.0
        nrows = (len(lines) + 1) // 2 if two_col else len(lines)
        hh = 5.2 + (2.45 * nrows + 3.4 if lines else 0)
        if by + hh > H - 1.5:
            by = max(1.5, H - hh - 1.5)
        if bx + bw > W - 1.5:
            bx = W - bw - 1.5
        parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{hh:.1f}" fill="#fff" stroke="#000" stroke-width="0.25"/>')
        parts.append(f'<text x="{bx+1.2:.1f}" y="{by+3.6:.1f}" font-family="IBM Plex Sans Condensed" font-weight="700" font-size="3.2">{E(name)}</text>')
        if lines:
            parts.append(f'<text x="{bx+1.2:.1f}" y="{by+7.0:.1f}" font-family="IBM Plex Mono" font-weight="700" font-size="1.95" letter-spacing=".06">TOO SMALL TO LABEL</text>')
            for k, t in enumerate(lines):
                col = k // nrows if two_col else 0
                row = k % nrows if two_col else k
                tx = bx + 1.2 + col * 21.8
                parts.append(f'<text x="{tx:.1f}" y="{by+9.6+row*2.45:.2f}" font-family="IBM Plex Sans Condensed" font-size="2.12">{E(t)}</text>')
    return svg_wrap(''.join(parts), W, H, rotate=rot), {i for *_, i, _ in labels}

TITLEPOS = {'MIDDLE EAST & ASIA': (1.5, 50), 'OCEANIA & PACIFIC': (105, 2)}

def page(Page, code, title, kick, body, **kw):
    return Page('WD', code, title, kick, body, **kw)

def opener(Page, cs):
    rows = [('00', 'most of the world (ITU recommendation)'), ('011', 'USA, Canada and the Caribbean (NANP)'), ('010', 'Japan'), ('0011', 'Australia'),
            ('8‿10', 'Russia, Kazakhstan (dial 8, wait for tone, dial 10)'), ('001 · 002 · 005', 'South Korea, Taiwan, Thailand and others: carrier prefixes'), ('+', 'any mobile phone: replaces the exit code')]
    t = ''.join(f'<tr><td class="m">{E(a)}</td><td>{E(b)}</td></tr>' for a, b in rows)
    body = (f'<div class="opener-num">WD</div>'
            '<p>Every phone on Earth has one number in the global plan (ITU-T E.164): a 1–3 digit country code, at most 15 digits in all. '
            'Dial abroad as <b>exit code + country code + number without its trunk 0</b>. On a mobile, type <b>+</b> and forget the exit code.</p>'
            '<div class="box formula"><div class="bh">THE DIAL STRING</div>exit · country · area (no trunk 0) · number<br>'
            'US → London 020 7946 0000: <b>011 44 20 7946 0000</b><br>'
            'Mobile, anywhere: <b>+44 20 7946 0000</b></div>'
            f'<table class="cond"><caption>EXIT CODES · dial these first to leave the country</caption><tbody>{t}</tbody></table>'
            '<div class="box warn"><div class="bh">EMERGENCY</div><p><b>112</b> works on any GSM mobile in the EU and in most of the world, and is routed to the local number; '
            '<b>911</b> is redirected in many countries. Phones without SIM or credit can usually still call them. Local numbers: WD-07 and the CO cards.</p></div>'
            '<table class="cond"><caption>SPECIAL CODES</caption><tbody>'
            '<tr><td class="m">+800</td><td>international freephone (UIFN)</td></tr><tr><td class="m">+870</td><td>Inmarsat satellite phones</td></tr>'
            '<tr><td class="m">+881</td><td>global mobile satellite (Iridium 8816/8817, Globalstar 8818/8819)</td></tr><tr><td class="m">+882 · +883</td><td>international networks</td></tr></tbody></table>')
    return page(Page, 'WD-00', 'WORLD', 'Maps, codes and clocks: how to reach anyone, and what time it is when you do.', body, jp='界', kind='opener',
                opts={'kind': 'opener', 'joke': 'Space is big. Long-distance rates were, too.', 'index': 'dialing;exit codes;country codes;E.164;satellite phone'},
                see=['WD-01', 'CO-00'])

def ref_table(cs):
    rows = sorted(((dial(x)[0], x['name']) for x in cs), key=lambda t: (str(t[0]), t[1]))
    return rows

def pages(existing, Page):
    cs = countries()
    out = [opener(Page, cs)]
    out.append(Page('WD', 'WD-01', '', '', f'<div class="fullmap">{world_zone_map()}</div>', kind='map', opts={'index': 'world map;calling zones', 'maptitle': 'World Map · Calling Zones'}))
    for i, (nm, regs, bbox, lat0, clon, rot) in enumerate(REGIONS):
        svg, labeled = region_map(nm, regs, bbox, lat0, clon, rot, cs)
        members = sorted([x for x in cs if x['region'] in regs], key=lambda x: x['name'])
        small = [x for x in members if x['iso'] not in labeled]
        if rot:
            body = f'<div class="fullmap">{svg}</div>'
            kind = 'map'
            title = ''
        else:
            sm = ' · '.join(f'{E(short_name(x["name"]))} <b>+{dial(x)[0]}</b>' for x in small)
            body = svg + (f'<p class="note maplist"><b>Too small to label:</b> {sm}</p>' if small else '')
            kind = 'std'; title = nm
        out.append(Page('WD', f'WD-{i+2:02d}', title, '', body, kind=kind, opts={'index': f'map {nm.lower()};dialing codes {nm.lower()}', 'maptitle': nm, 'small': small}))
    # dialing A-Z
    rows = []
    for x in sorted(cs, key=lambda x: x['name']):
        cc, ex, tr = dial(x)
        vv = VER.get(x.get('iso') or '', {}).get('em')
        if vv:
            raw = [vv['police'], vv['amb'], vv['fire']]
        else:
            raw = [(x.get('v08') or {}).get('emergency', '')]
        nums = []
        for t in (re.findall(r'\d+(?:-\d+)*', ' '.join(raw).replace('/', ' ')) if vv else re.findall(r'\d{2,4}', ' '.join(raw))):
            if t not in nums: nums.append(t)
        for gen in ('911', '112'):
            if gen in nums: nums.remove(gen); nums.insert(0, gen)
        em = ' · '.join(nums[:4]) or '—'
        rows.append((short_name(x['name']), x['iso'] or '', cc, ex, tr, em))
    per = 40
    chunks = [rows[i:i + per] for i in range(0, len(rows), per)]
    for k, ch in enumerate(chunks):
        t = ['<table class="dial"><colgroup><col style="width:23mm"><col style="width:5mm"><col style="width:8mm"><col style="width:8mm"><col style="width:7mm"><col></colgroup><thead><tr><th>country</th><th>ISO</th><th class="n">+code</th><th class="n">exit</th><th class="n">trunk</th><th>emergency</th></tr></thead><tbody>']
        for nm, iso, cc, ex, tr, em in ch:
            t.append(f'<tr><td>{E(nm)}</td><td class="iso">{iso}</td><td class="n b">+{cc}</td><td class="n">{E(ex)}</td><td class="n">{E(tr)}</td><td class="em">{E(em)}</td></tr>')
        t.append('</tbody></table>')
        if k == len(chunks) - 1:
            t.append('<div class="box"><div class="bh">HOW TO DIAL ABROAD</div><p>Mobile: type <b>+</b> (hold 0), country code, then the number without its trunk 0. '
                     'London 020 7946 0000 → <b>+44 20 7946 0000</b>; US landline: 011 44 20 ….'
                     'Italy and San Marino keep the 0 (+39 06 …). Emergency numbers need no prefix.</p></div>')
        rng = f'{ch[0][0][:3].upper()}–{ch[-1][0][:3].upper()}'
        out.append(Page('WD', f'WD-{7+k:02d}', f'DIALING CODES {k+1}/{len(chunks)} · {rng}', '' if k else 'Exit: dial to call out. Trunk: drop it calling in. * = carrier code.',
                        ''.join(t), opts={'index': 'dialing codes;emergency numbers;trunk prefix'}, see=['WD-00', 'CO-00']))
    n = 7 + len(chunks)
    # reverse
    rv = ref_table(cs)
    per = 3 * 41
    for k in range(0, len(rv), per):
        ch = rv[k:k + per]
        cpc = -(-len(ch) // 3)
        cols = [ch[i:i + cpc] for i in range(0, len(ch), cpc)]
        h = ['<div class="cols2 c3">']
        for c in cols:
            h.append('<div><table class="rev"><colgroup><col style="width:7.5mm"><col></colgroup><tbody>' + ''.join(f'<tr><td class="n b">+{cc}</td><td>{E(REVSHORT.get(short_name(nm), short_name(nm)))}</td></tr>' for cc, nm in c) + '</tbody></table></div>')
        h.append('</div>')
        if k + per >= len(rv):
            h.append('<table class="cond"><caption>CODES THAT AREN\'T COUNTRIES</caption><tbody>'
                     '<tr><td>+800 · +808</td><td>international freephone · shared-cost numbers</td></tr>'
                     '<tr><td>+870</td><td>Inmarsat satellite phones and terminals</td></tr>'
                     '<tr><td>+8816 · +8817</td><td>Iridium satellite phones</td></tr>'
                     '<tr><td>+8818 · +8819</td><td>Globalstar satellite phones</td></tr>'
                     '<tr><td>+882 · +883</td><td>international networks (Thuraya +88216, some roaming SIMs)</td></tr>'
                     '<tr><td>+979</td><td>international premium rate: don\'t call back</td></tr></tbody></table>'
                     '<p class="note">Missed call from an unknown far-away code (one ring, then silence)? The "wangiri" scam wants you to call a premium number back. Don\'t. The same trick hides behind +1 numbers that look domestic but are Caribbean: +1 876 Jamaica, +1 809/829/849 Dominican Republic, +1 473 Grenada, +1 284 British Virgin Islands, +1 268 Antigua, +1 649 Turks &amp; Caicos, +1 664 Montserrat, +1 767 Dominica. +1 900 is premium-rate everywhere in the plan.</p><p class="note">+7 is shared: Russia, and Kazakhstan on +7 6xx and +7 7xx. +1 covers the US, Canada and 20-odd Caribbean and Pacific territories, each with its own 3-digit area code.</p>')
        out.append(Page('WD', f'WD-{n:02d}', 'WHO CALLED? CODE → COUNTRY', '' if k else 'Sorted as dialled, digit by digit: +1, +20, +211 …', ''.join(h),
                        opts={'index': 'reverse lookup;who called'}, see=['WD-07']))
        n += 1
    out.append(timezones(Page, n)); n += 1
    out.append(plugs(Page, n)); n += 1
    # fm travel pages renumbered after
    mp = {}
    for p in existing:
        mp[p.code] = f'WD-{n:02d}'; p.code = mp[p.code]; n += 1
    for p in out + existing:
        p.see = [mp.get(x, x) for x in p.see]
    import gen_az
    az = gen_az.pages(Page, n)
    return out + existing + az

CITIES = [('Honolulu', 'Pacific/Honolulu'), ('Anchorage', 'America/Anchorage'), ('Los Angeles', 'America/Los_Angeles'), ('Denver', 'America/Denver'), ('Phoenix', 'America/Phoenix'),
          ('Chicago', 'America/Chicago'), ('Mexico City', 'America/Mexico_City'), ('New York', 'America/New_York'), ('Bogotá', 'America/Bogota'), ('Halifax', 'America/Halifax'),
          ('Santiago', 'America/Santiago'), ('São Paulo', 'America/Sao_Paulo'), ('Buenos Aires', 'America/Argentina/Buenos_Aires'), ('Reykjavík', 'Atlantic/Reykjavik'),
          ('London', 'Europe/London'), ('Lisbon', 'Europe/Lisbon'), ('Lagos', 'Africa/Lagos'), ('Paris', 'Europe/Paris'), ('Berlin', 'Europe/Berlin'), ('Cairo', 'Africa/Cairo'),
          ('Johannesburg', 'Africa/Johannesburg'), ('Helsinki', 'Europe/Helsinki'), ('Athens', 'Europe/Athens'), ('Kyiv', 'Europe/Kyiv'), ('Jerusalem', 'Asia/Jerusalem'),
          ('Istanbul', 'Europe/Istanbul'), ('Moscow', 'Europe/Moscow'), ('Nairobi', 'Africa/Nairobi'), ('Riyadh', 'Asia/Riyadh'), ('Tehran', 'Asia/Tehran'), ('Dubai', 'Asia/Dubai'),
          ('Karachi', 'Asia/Karachi'), ('Delhi', 'Asia/Kolkata'), ('Kathmandu', 'Asia/Kathmandu'), ('Dhaka', 'Asia/Dhaka'), ('Bangkok', 'Asia/Bangkok'), ('Phnom Penh', 'Asia/Phnom_Penh'),
          ('Jakarta', 'Asia/Jakarta'), ('Beijing', 'Asia/Shanghai'), ('Hong Kong', 'Asia/Hong_Kong'), ('Taipei', 'Asia/Taipei'), ('Manila', 'Asia/Manila'), ('Seoul', 'Asia/Seoul'),
          ('Tokyo', 'Asia/Tokyo'), ('Adelaide', 'Australia/Adelaide'), ('Sydney', 'Australia/Sydney'), ('Nouméa', 'Pacific/Noumea'), ('Auckland', 'Pacific/Auckland'),
          ('Apia', 'Pacific/Apia'), ('Nukuʻalofa', 'Pacific/Tongatapu')]

def fmt(td):
    m = int(td.total_seconds() // 60); s = '+' if m >= 0 else '−'; m = abs(m)
    return f'{s}{m//60}' + (f':{m%60:02d}' if m % 60 else '')

def timezones(Page, n):
    jan = datetime.datetime(2027, 1, 15, 12); jul = datetime.datetime(2027, 7, 15, 12)
    rows = []
    for c, z in CITIES:
        a = jan.replace(tzinfo=ZoneInfo(z)).utcoffset(); b = jul.replace(tzinfo=ZoneInfo(z)).utcoffset()
        rows.append((a.total_seconds(), c, fmt(a), fmt(b) if b != a else '='))
    rows.sort()
    half = (len(rows) + 1) // 2
    t = ['<table class="tz"><thead><tr><th>city</th><th class="n">Jan</th><th class="n">Jul</th><th>city</th><th class="n">Jan</th><th class="n">Jul</th></tr></thead><tbody>']
    for i in range(half):
        r = ''
        for j in (i, i + half):
            if j < len(rows):
                _, c, a, b = rows[j]
                r += f'<td>{E(c)}</td><td class="n b">{a}</td><td class="n{" r" if b != "=" else ""}">{b}</td>'
            else: r += '<td></td><td></td><td></td>'
        t.append(f'<tr>{r}</tr>')
    t.append('</tbody></table>')
    mil = [('Z', '0'), ('A', '+1'), ('B', '+2'), ('C', '+3'), ('D', '+4'), ('E', '+5'), ('F', '+6'), ('G', '+7'), ('H', '+8'), ('I', '+9'), ('K', '+10'), ('L', '+11'), ('M', '+12'),
           ('N', '−1'), ('O', '−2'), ('P', '−3'), ('Q', '−4'), ('R', '−5'), ('S', '−6'), ('T', '−7'), ('U', '−8'), ('V', '−9'), ('W', '−10'), ('X', '−11'), ('Y', '−12')]
    m = '<table class="mil"><caption>MILITARY / NATO ZONE LETTERS · J (Juliett) = local time</caption><tbody><tr>' + ''.join(f'<td><b>{a}</b><br>{b}</td>' for a, b in mil[:13]) + '</tr><tr>' + ''.join(f'<td><b>{a}</b><br>{b}</td>' for a, b in mil[13:]) + '<td></td></tr></tbody></table>'
    body = ('<div class="box formula"><div class="bh">LOCAL = UTC + OFFSET</div>Tokyo (+9) at 09:00 → UTC 00:00 → New York (−5) 19:00 the day before.<br>'
            '15° of longitude = 1 hour of sun; 4 min per degree.</div>' + ''.join(t) +
            '<p class="note">UTC offsets from the IANA tz database, January and July 2027; red = daylight-saving time. '
            'DST rules change by law. Delhi +5:30, Kathmandu +5:45 are real.</p>' + m)
    return Page('WD', f'WD-{n:02d}', 'TIME ZONES', 'Fifty cities, two seasons. Zulu is the only clock everyone agrees on.', body, opts={'index': 'time zones;UTC;Zulu time;military time zones;DST'}, see=['MA-00', 'CV-12'])

PLUGS = [('A', 'two flat blades', 'N. & C. America, Japan', [('r', -1.6, 0, 0.5, 2.6), ('r', 1.6, 0, 0.5, 2.6)]),
         ('B', 'A + round earth', 'N. & C. America', [('r', -1.6, -0.8, 0.5, 2.4), ('r', 1.6, -0.8, 0.5, 2.4), ('c', 0, 2.1, 0.55)]),
         ('C', 'two round 4.0–4.8 mm', 'Europe (Europlug), most of the world', [('c', -1.9, 0, 0.6), ('c', 1.9, 0, 0.6)]),
         ('D', 'three large round, triangle', 'India, Nepal, parts of Africa', [('c', -2.0, 1.0, 0.65), ('c', 2.0, 1.0, 0.65), ('c', 0, -1.9, 0.85)]),
         ('E', 'two round + earth hole', 'France, Belgium, Poland, Czechia', [('c', -1.9, 0, 0.6), ('c', 1.9, 0, 0.6), ('o', 0, -1.9, 0.5)]),
         ('F', 'two round + side earth clips', 'Germany, most of Europe, Russia, Korea', [('c', -1.9, 0, 0.6), ('c', 1.9, 0, 0.6), ('r', 0, -2.9, 1.6, 0.45), ('r', 0, 2.9, 1.6, 0.45)]),
         ('G', 'three rectangular', 'UK, Ireland, Malaysia, Singapore, Hong Kong, Gulf', [('r', -2.2, 1.2, 1.4, 0.6), ('r', 2.2, 1.2, 1.4, 0.6), ('r', 0, -1.8, 0.6, 1.6)]),
         ('H', 'three flat, V', 'Israel', [('r', -1.7, 0.6, 0.45, 1.8, 30), ('r', 1.7, 0.6, 0.45, 1.8, -30), ('r', 0, -1.9, 0.45, 1.6)]),
         ('I', 'two angled flat (+ earth)', 'Australia, NZ, China, Argentina, Pacific', [('r', -1.6, -0.6, 0.45, 1.8, -30), ('r', 1.6, -0.6, 0.45, 1.8, 30), ('r', 0, 1.9, 0.45, 1.6)]),
         ('J', 'three round, offset earth', 'Switzerland, Liechtenstein', [('c', -2.0, 0, 0.55), ('c', 2.0, 0, 0.55), ('c', 0, 1.6, 0.55)]),
         ('K', 'two round + D earth', 'Denmark, Greenland', [('c', -1.9, -0.6, 0.6), ('c', 1.9, -0.6, 0.6), ('d', 0, 1.9, 0.8)]),
         ('L', 'three round in a line', 'Italy, Chile', [('c', -2.2, 0, 0.55), ('c', 0, 0, 0.55), ('c', 2.2, 0, 0.55)]),
         ('M', 'three large round (15 A)', 'South Africa, Lesotho', [('c', -2.3, 1.1, 0.8), ('c', 2.3, 1.1, 0.8), ('c', 0, -2.0, 1.0)]),
         ('N', 'three round, compact', 'Brazil; South Africa (new)', [('c', -1.9, 0.5, 0.5), ('c', 1.9, 0.5, 0.5), ('c', 0, -1.0, 0.5)])]

def plug_svg(shapes):
    p = ['<rect x="-4.4" y="-4.4" width="8.8" height="8.8" rx="1.6" fill="#f0f0f0" stroke="#000" stroke-width=".22"/>']
    for s in shapes:
        if s[0] == 'c': p.append(f'<circle cx="{s[1]}" cy="{s[2]}" r="{s[3]}" fill="#000"/>')
        elif s[0] == 'o': p.append(f'<circle cx="{s[1]}" cy="{s[2]}" r="{s[3]}" fill="#fff" stroke="#000" stroke-width=".25"/>')
        elif s[0] == 'd': p.append(f'<path d="M{s[1]-s[3]},{s[2]-s[3]*0.4} h{2*s[3]} v{s[3]*0.3} a{s[3]},{s[3]} 0 0 1 {-2*s[3]},0 Z" fill="#000"/>')
        else:
            rot = s[5] if len(s) > 5 else 0
            p.append(f'<rect x="{s[1]-s[3]/2}" y="{s[2]-s[4]/2}" width="{s[3]}" height="{s[4]}" fill="#000" transform="rotate({rot} {s[1]} {s[2]})"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="9mm" height="9mm" viewBox="-4.5 -4.5 9 9">{"".join(p)}</svg>'

def plugs(Page, n):
    cells = [f'<td><div class="pl">{plug_svg(s)}</div><b>{k}</b> <span class="pd">{E(d)}</span><br><span class="pw">{E(w)}</span></td>' for k, d, w, s in PLUGS]
    rows = ''.join('<tr>' + ''.join(cells[i:i + 2]) + '</tr>' for i in range(0, len(cells), 2))
    body = (f'<table class="plugs"><tbody>{rows}</tbody></table>'
            '<table class="cond"><caption>MAINS POWER</caption><tbody>'
            '<tr><td>100 V · 50/60 Hz</td><td>Japan (50 Hz east of Shizuoka, 60 Hz west)</td></tr>'
            '<tr><td>110–127 V · 60 Hz</td><td>USA, Canada, Mexico, Taiwan, much of C. America</td></tr>'
            '<tr><td>220–240 V · 50 Hz</td><td>Europe, Africa, Asia, Australia: most of the world</td></tr>'
            '<tr><td>check the label</td><td><b>INPUT 100–240 V ~ 50/60 Hz</b> = adapter only. A single voltage = converter, or smoke.</td></tr></tbody></table>'
            '<p class="note">Plug faces as seen looking at the plug pins (IEC World Plugs letters). Many countries take several types; C fits most sockets of types E, F, J, K, L and N. '
            'Per-country plugs and voltage: CO cards (checked against the Wikipedia mains-power table, 2026). Japan: 100 V, 50 Hz east of the Fuji River (Tokyo), 60 Hz west (Osaka). Brazil: 127 V or 220 V depending on the city, same type N socket.</p>')
    return Page('WD', f'WD-{n:02d}', 'PLUGS & POWER', 'Fifteen ways to put electricity into a wall, and every one of them is somebody\'s national pride.', body,
                opts={'index': 'plugs;adapters;voltage;mains frequency'}, see=['CO-00', 'MA-11'])
