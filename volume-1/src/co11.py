"""v11 country card: full Factbook micro-grid + Köppen + CDC overlay + colour flag."""
import json, os, re, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape
def _load(n):
    p = os.path.join(ROOT, 'data', n)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
F = {r['iso']: r for r in (_load('co11.json') or [])}
V = _load('co_verified.json'); C = _load('cdc.json')
NAME = {'Bosnia and Herzegovina': 'Bosnia & Herzegovina', 'Central African Republic': 'Central African Rep.', 'Sao Tome and Principe': 'São Tomé & Príncipe',
        'Antigua and Barbuda': 'Antigua & Barbuda', 'Saint Kitts and Nevis': 'St Kitts & Nevis', 'Saint Vincent and the Grenadines': 'St Vincent & Grenadines',
        'Trinidad and Tobago': 'Trinidad & Tobago', 'Papua New Guinea': 'Papua New Guinea'}
def em_line(v, v08):
    e = (v or {}).get('em')
    if not e:
        nums = list(dict.fromkeys(re.findall(r'\d{2,4}', v08.get('emergency', ''))))
        return ' · '.join(nums[:3]) + ' †' if nums else '—'
    by = {}
    for role, k in (('pol', 'police'), ('amb', 'amb'), ('fire', 'fire')):
        for n in (e.get(k) or '').split('/'):
            if n: by.setdefault(n, []).append(role)
    if len(by) == 1: return next(iter(by))
    if '112' in by and len(by) > 1:
        rest = [(n, r) for n, r in by.items() if n != '112']
        return '112 · ' + ' · '.join(f'{n} <i>{"/".join(dict.fromkeys(r))}</i>' for n, r in rest[:3])
    # numbers serving most roles first
    items = sorted(by.items(), key=lambda t: -len(t[1]))
    if all(len(set(r)) == 3 for _, r in items): return ' · '.join(n for n, _ in items[:4])
    return ' · '.join(n if len(set(r)) == 3 else f'{n} <i>{"/".join(dict.fromkeys(r))}</i>' for n, r in items[:4])
def num(s):
    m = re.search(r'[\d,]+(?:\.\d+)?', s or ''); return float(m.group(0).replace(',', '')) if m else None
def k(s, unit=''):
    n = num(s)
    if n is None: return '—'
    if n >= 1e6: return f'{n/1e6:.1f} M{unit}'
    if n >= 1e4: return f'{n/1e3:.0f} k{unit}'
    return f'{n:,.0f}'.replace(',', '\u2009') + unit
def pct(s): return re.sub(r'\s*\(.*', '', s).strip() if s else '—'
def clean_low(s):
    s = re.sub(r'\s+', ' ', s).strip()
    m = re.match(r'(.*?)\s*(-?[\d,.]+) m', s)
    return f'{m.group(1)} {m.group(2)} m'.replace('-', '−') if m else (s or '—')
# names that did not fit beside the emergency box at 8 pt (WeasyPrint check, v11): 1 = 7 pt, 2 = 7 pt and no ISO/TLD tag
NAME_TIER = {'Azerbaijan': 1, 'Equatorial Guinea': 1, 'France': 1, 'Liechtenstein': 1, 'Papua New Guinea': 1, 'San Marino': 1,
             'Bosnia & Herzegovina': 2, 'Montenegro': 2, 'Central African Rep.': 2, "Côte d'Ivoire": 2, 'Guatemala': 2, 'North Macedonia': 2, 'Trinidad & Tobago': 2, 'United Arab Emirates': 2}
def card(x, base):
    """base = dict from the v10 helpers: capital, pop, area, gov, lang, money, utc, high"""
    iso = x['iso']; f = F.get(iso, {}); v = V.get(iso, {}); c = C.get(iso); v08 = x.get('v08') or {}
    name = NAME.get(x['name'], x['name'])
    flag = f'<img class="fl" src="flags/{iso.lower()}.svg" alt="">' if os.path.exists(os.path.join(ROOT, 'src', 'flags', iso.lower() + '.svg')) else ''
    drive = (v.get('drive') or v08.get('drive') or '—')
    drv = 'LEFT ◀' if drive == 'Left' else drive.lower()
    grid = [('CAPITAL', f'{base["capital"]} <span class="cc">{E(f.get("cap_coords", ""))}</span>', 'POP', E(base['pop'])),
            ('AREA', E(base['area']), 'GOVT', E(base['gov'])),
            ('LANG', E(base['lang']), 'MONEY', E(base['money'])),
            ('UTC', E(base['utc']), 'DRIVE', f'<b class="{"r" if drive == "Left" else ""}">{E(drv)}</b>'),
            ('PLUGS', E(v.get('plugs') or v08.get('plugs') or '—'), 'MAINS', E(v.get('power') or v08.get('power') or '—')),
            ('HIGH', E(base['high']), 'LOW', E(clean_low(f.get('low', ''))))]
    g = ''.join(f'<tr><th>{a}</th><td>{b}</td><th>{c_}</th><td>{d}</td></tr>' for a, b, c_, d in grid)
    gdp = f.get('gdp_pc', '') or '—'
    st = [('MED AGE', f.get('median_age') or '—'), ('LIFE EXP', f.get('life') or '—'), ('LITERACY', pct(f.get('literacy'))), ('GDP/CAP', gdp.replace('$', '$\u2009') if gdp != '—' else '—'),
          ('INTERNET', pct(f.get('internet'))), ('DOCS/1k', f.get('physicians') or '—'),
          ('SAFE WATER', pct(f.get('water'))), ('SANITATION', pct(f.get('sanit'))), ('AIRPORTS', f.get('airports') or '—'), ('RAIL', k(f.get('rail'), ' km') if f.get('rail') else '—'),
          ('COAST', '0 · landlocked' if (f.get('coast') or '').startswith('0') else k(f.get('coast'), ' km')), ('MEAN ELEV', f.get('mean_elev') or '—')]
    srow = lambda part: '<tr class="sl">' + ''.join(f'<th>{a}</th>' for a, _ in part) + '</tr><tr>' + ''.join(f'<td>{E(b)}</td>' for _, b in part) + '</tr>'
    s = f'<table class="cst"><tbody>{srow(st[:6])}{srow(st[6:])}</tbody></table>'
    rows = []
    def seg(lbl, txt): return f'<b>{lbl}</b> {txt}' if txt else ''
    def P(*segs, cls=''):
        t = '<span class="sep">│</span>'.join(x for x in segs if x)
        if t: rows.append(f'<p class="cr{" " + cls if cls else ""}">{t}</p>')
    kg = f.get('koppen') or []
    P(seg('BORDERS', E(f.get('borders', '')) + (' km' if f.get('borders') else '')))
    P(seg('TERRAIN', E(f.get('terrain', ''))), seg('CLIMATE', (f'<span class="kg">{" ".join(kg)}</span> ' if kg else '') + E(f.get('climate', ''))))
    P(seg('RELIGION', E(f.get('religions', ''))), seg('ETHNIC', E(f.get('ethnic', ''))), seg('CITIES', E(f.get('urban', ''))))
    ind = f.get('indep', '')
    ind = '' if not ind or ind.lower().startswith('none') else re.split(r';', ind)[0].rstrip('…').strip()
    hol = re.sub(r'\s*\(.*?\)', '', f.get('holiday', '')).rstrip('…').strip()
    P(seg('INDEP', E(ind)), seg('HOLIDAY', E(hol)), seg('SERVICE', E(f.get('military', ''))), seg('FLAG', E(f.get('flag', ''))))
    if c:
        h = []
        if c.get('yf'): h.append(f'<b class="r">{E(c["yf"])}</b>')
        h.append('<b class="r">malaria</b> ' + E(c['mal']) if c.get('mal') else 'no malaria')
        if c.get('vax'): h.append('vax ' + E(', '.join(c['vax'])))
        if c.get('risks'): h.append('risk ' + E(', '.join(c['risks'][:7])))
        P(seg('CDC', ' · '.join(h)), cls='hl')
    brief = v08.get('brief', '')
    if brief:
        first = re.split(r'(?<=[.!?])\s', brief)[0]
        if len(first) > 120:
            cut = first[:118]; i = max(cut.rfind(';'), cut.rfind(':'), cut.rfind(','), cut.rfind(' – '))
            first = cut[:i].rstrip() + '.' if i > 50 else cut.rsplit(' ', 1)[0] + '…'
        P(seg('NOTE', E(first)), cls='nt')
    em = em_line(v, v08)
    tier = NAME_TIER.get(name, 0)
    ci = '' if tier >= 2 else f'<span class="ci">{iso} · {E(x["tld"].split()[0] if x.get("tld") else "")}</span>'
    head = (f'<div class="ch">{flag}<span class="cn{" t1" if tier else ""}">{E(name)}</span>{ci}'
            f'<span class="cd">+{base["cc"]}</span><span class="ce">☎ {em}</span></div>')
    return f'<div class="card k11" data-iso="{iso}">{head}<table class="cf2"><colgroup><col style="width:9.6mm"><col style="width:28.4mm"><col style="width:9mm"><col></colgroup><tbody>{g}</tbody></table>{s}{"".join(rows)}<!--X--></div>'
def extras(x):
    f = F.get(x['iso'], {})
    return [f'<p class="cr cx"><b>{a}</b> {E(b)}</p>' for a, b in f.get('extras', [])]
