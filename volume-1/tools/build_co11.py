"""v11 country data: full factbook.json fields + Köppen + Wikipedia re-verification (+ CDC overlay if scraped)."""
import json, re, os, io, html, unicodedata, warnings, glob
warnings.filterwarnings('ignore')
import pandas as pd
FB = '/workspace/auwen-data/factbook.json'
cs = json.load(open('data/countries.json'))
KG = json.load(open('data/koppen.json'))
def T(x):
    if x is None: return ''
    if isinstance(x, dict): x = x.get('text', '')
    x = html.unescape(re.sub(r'<br\s*/?>', ' ', x)); x = re.sub(r'<[^>]+>', '', x)
    return re.sub(r'\s+', ' ', x).strip()
def sp(s):
    p = None
    while p != s: p = s; s = re.sub(r'\s*\([^()]*\)', '', s)
    return s.strip()
def g(d, *path):
    for k in path:
        if not isinstance(d, dict) or k not in d: return None
        d = d[k]
    return d
def thin(n): return f'{n:,.0f}'.replace(',', '\u2009')
def est_strip(s): return re.sub(r'\s*\((?:\d{4}|[^)]*est\.)[^)]*\)', '', s).strip(' ;,.')
def pct_list(s, n=3, minpct=0):
    s = est_strip(re.split(r';?\s*note\b', s)[0]).replace('&lt;', '<')
    out = []
    for part in re.split(r'[,;]\s*(?![^()]*\))', s):
        part = sp(part.strip())
        m = re.match(r'(.+?)\s+(<?\s?[\d.]+%)$', part)
        nm, pc = (m.group(1).strip(), m.group(2).replace(' ', '')) if m else (part, '')
        if not nm or re.fullmatch(r'(other|others|unspecified|unknown|other or unspecified|other/unspecified)', nm.lower()): continue
        nm = re.sub(r'^and\s+', '', nm)
        if nm.lower().startswith(('unspecified', 'other/', 'other ', 'others')) and not nm.lower().startswith(('other christian', 'other muslim', 'other protestant')): continue
        v = float(pc.strip('<%')) if pc else -1
        out.append((v, f'{nm} {pc}'.strip()))
    if all(v >= 0 for v, _ in out): out.sort(key=lambda t: -t[0])
    return ', '.join(t for _, t in out[:n])
def short(s, n):
    s = s.strip()
    if len(s) <= n: return s
    s = s[:n].rsplit(' ', 1)[0].rstrip(',;:-')
    return s + '…'
def num(s):
    m = re.search(r'-?[\d,]+(?:\.\d+)?', s or ''); return float(m.group(0).replace(',', '')) if m else None
def mpop(t):
    t = t.replace(' million', 'M').replace(',000', 'k').replace('k ', 'k ')
    return t
def urban(s):
    s = est_strip(T(s)); out = []
    for m in re.finditer(r'([\d.,]+ (?:million|thousand)?|[\d,]+)\s+([A-Z][^,;]+?)(?:\s*\(capital\))?(?=,|;|$)', s):
        n, nm = m.group(1).strip(), m.group(2).strip()
        v = num(n) * (1e6 if 'million' in n else 1)
        val = f'{v/1e6:.1f} M' if v >= 1e6 else f'{v/1e3:.0f} k'
        nm = nm.title() if nm.isupper() else nm
        out.append(f'{nm} {val}')
        if len(out) == 3: break
    return ' · '.join(out)
def borders(d):
    s = T(g(d, 'Geography', 'Land boundaries', 'border countries'))
    if not s: return ''
    s = re.sub(r'^\(\d+\):\s*', '', s); s = re.split(r';?\s*note', s)[0]
    acc = {}
    for part in re.split(r';|\band\b', s):
        m = re.match(r'(.+?)\s+([\d,.]+) km', part.strip())
        if m: n = sp(m.group(1)); acc[n] = acc.get(n, 0) + num(m.group(2))
    return ' · '.join(f'{n} {thin(k)}' for n, k in sorted(acc.items(), key=lambda t: -t[1]))
def latest(d):
    if not isinstance(d, dict): return ''
    ks = sorted([k for k in d if re.search(r'\d{4}$', k)], reverse=True)
    return T(d[ks[0]]) if ks else T(d)
def val(s, unit=''):
    s = est_strip(T(s)); return s
def coord(s):
    m = re.match(r'(\d+) (\d+) ([NS]), (\d+) (\d+) ([EW])', s or '')
    return f'{m[1]}°{m[2]}′{m[3]} {m[4]}°{m[5]}′{m[6]}' if m else ''
def clean_mil(s):
    s = T(s); s = re.split(r'(?<=\.)\s|;', s)[0]
    s = re.sub(r'\s*\([^)]*\)?', '', s).rstrip('.')
    for x, y in [(r'years of age for ', ''), (r'\bmilitary service\b', ''), (r'for (both )?men and women', 'M+F'), (r'for men\b', 'men'), (r'for women\b', 'women'),
                 (r'\bvoluntary\b', 'volunt.'), (r'\bcompulsory\b', 'compuls.'), (r'\s+', ' '), (r' ,', ',')]:
        s = re.sub(x, y, s)
    s = re.sub(r'(\d+)-(\d+)', r'\1–\2', s).strip()
    return short(s, 70)
rows = []
for c in cs:
    f = glob.glob(f"{FB}/*/{c['fips']}.json"); d = json.load(open(f[0]))
    G, P, Gv, Ec, Tr, Co, Mi = (d.get(k, {}) for k in ('Geography', 'People and Society', 'Government', 'Economy', 'Transportation', 'Communications', 'Military and Security'))
    r = {'iso': c['iso']}
    r['coast'] = est_strip(T(G.get('Coastline'))).replace(' km', ' km')
    r['coast'] = '0 (landlocked)' if r['coast'].startswith('0 km') else re.sub(r'\s*note.*', '', r['coast'])
    r['borders'] = borders(d)
    r['terrain'] = short(sp(est_strip(T(G.get('Terrain')))), 110)
    low = T(g(G, 'Elevation', 'lowest point')); r['low'] = sp(low)
    r['mean_elev'] = T(g(G, 'Elevation', 'mean elevation'))
    r['climate'] = short(sp(T(G.get('Climate'))), 90)
    r['koppen'] = [k for k, s in KG.get(c['iso'], []) if s >= .08][:4] or [k for k, s in KG.get(c['iso'], [])[:1]]
    r['religions'] = pct_list(T(P.get('Religions')), 3)
    r['ethnic'] = pct_list(T(P.get('Ethnic groups')), 3)
    r['median_age'] = est_strip(T(g(P, 'Median age', 'total'))).replace(' years', '')
    r['life'] = est_strip(T(g(P, 'Life expectancy at birth', 'total population'))).replace(' years', '')
    lit = T(g(P, 'Literacy', 'total population')); r['literacy'] = est_strip(lit)
    r['gdp_pc'] = est_strip(latest(Ec.get('Real GDP per capita')))
    def acc(field):
        t = T(g(P, field, 'improved: total'))
        if t: return est_strip(t.replace('total: ', '').replace(' of population', ''))
        u = T(g(P, field, 'improved: urban'))
        return (est_strip(u.replace('urban: ', '').replace(' of population', '')) + ' urb') if u else ''
    r['water'] = acc('Drinking water source'); r['sanit'] = acc('Sanitation facility access')
    r['physicians'] = est_strip(T(P.get('Physician density'))).replace(' physicians/1,000 population', '')
    r['indep'] = short(sp(est_strip(T(Gv.get('Independence')))), 70)
    r['holiday'] = short(est_strip(T(Gv.get('National holiday'))), 70)
    r['urban'] = urban(P.get('Major urban areas - population'))
    r['airports'] = est_strip(T(Tr.get('Airports')))
    r['rail'] = est_strip(T(g(Tr, 'Railways', 'total'))).split(' km')[0] + (' km' if g(Tr, 'Railways', 'total') else '')
    iu = T(g(Co, 'Internet users', 'percent of population')); r['internet'] = est_strip(iu)
    r['military'] = clean_mil(Mi.get('Military service age and obligation'))
    fl = T(Gv.get('Flag')); fl = re.sub(r'^description:\s*', '', fl); fl = re.split(r'\s*(?:history|meaning|note):', fl)[0]
    r['flag'] = short(fl.split(';')[0], 120)
    r['cap_coords'] = coord(c.get('cap_coords'))
    r['lit_none'] = not lit
    En = d.get('Energy', {}); Env = d.get('Environment', {})
    def lst(x, n): 
        t = est_strip(sp(T(x))); parts = [p.strip() for p in re.split(r',\s*', t) if p.strip()]
        return ', '.join(parts[:n])
    X = []
    X.append(('HAZARDS', short(sp(est_strip(T(G.get('Natural hazards')))).replace('; ', '; '), 160)))
    X.append(('CROPS', lst(Ec.get('Agricultural products'), 7)))
    X.append(('RESOURCES', lst(G.get('Natural resources'), 8)))
    rv = T(G.get('Major rivers (by length in km)'))
    rivers = []
    for part in re.split(r';|\xa0', rv):
        m = re.search(r'-\s*([\d,]+) km', part)
        if not m: continue
        nm = part[:m.start()].strip()
        en = re.match(r'[^()]*?\(([A-Z][A-Za-z .\'-]+)\)', nm)
        nm = en.group(1) if en and 'shared' not in en.group(1) else re.split(r'\s*\(|\s+river\b', nm)[0]
        rivers.append(f"{nm.strip()} {thin(num(m.group(1)))}")
    X.append(('RIVERS', ' · '.join(rivers[:4]) + (' km' if rivers else '')))
    ea = est_strip(T(g(En, 'Electricity access', 'electrification - total population')))
    gs = g(En, 'Electricity generation sources') or {}
    mix = sorted(((k, num(T(v))) for k, v in gs.items() if num(T(v))), key=lambda t: -t[1])[:3]
    mixs = ', '.join(f'{k.replace("hydroelectricity", "hydro").replace("fossil fuels", "fossil")} {v:.0f}%' for k, v in mix)
    X.append(('POWER', ' · '.join(t for t in (f'grid access {ea}' if ea else '', mixs) if t)))
    ex = lst(Ec.get('Exports - commodities'), 4); ep = lst(Ec.get('Exports - partners'), 3)
    X.append(('EXPORTS', ex + (f' → {ep}' if ep else '')))
    up = est_strip(T(g(P, 'Urbanization', 'urban population'))).replace(' of total population', '')
    fr = est_strip(T(P.get('Total fertility rate'))).replace(' children born/woman', '')
    mob = est_strip(T(g(Co, 'Telephones - mobile cellular', 'subscriptions per 100 inhabitants')))
    X.append(('SOCIETY', ' · '.join(t for t in (f'urban {up}' if up else '', f'fertility {fr}' if fr else '', f'mobiles/100 {mob}' if mob else '') if t)))
    envs = [sp(p).strip() for p in T(Env.get('Environmental issues')).split(';') if p.strip()]
    X.append(('ENVIRON', short('; '.join(envs[:3]), 150)))
    r['extras'] = [(a, b) for a, b in X if b]
    rows.append(r)
json.dump(rows, open('data/co11.json', 'w'), ensure_ascii=False, indent=0)
import random
for r in rows:
    if r['iso'] in ('DE', 'CN', 'NG', 'TV', 'BR'): print(json.dumps(r, ensure_ascii=False, indent=0))
