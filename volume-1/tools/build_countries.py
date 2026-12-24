"""Builds data/countries.json from: CIA World Factbook (final 2026 edition, factbook.json mirror),
Google libphonenumber (calling code, international/trunk prefix), and v08 card fields that the
Factbook does not carry (drive side, plugs, mains power, emergency numbers, IN BRIEF)."""
import json, glob, re, html, pycountry, phonenumbers
from phonenumbers import PhoneMetadata
FB = 'vendor/factbook.json-master'
v08 = json.load(open('import/countries_v08.json'))
def nz(s): return re.sub(r'[^a-z]', '', s.lower())
fb = {}
for f in glob.glob(f'{FB}/*/*.json'):
    d = json.load(open(f))
    try: n = d['Government']['Country name']['conventional short form']['text']
    except Exception: continue
    if n == 'none': n = d['Government']['Country name'].get('conventional long form', {}).get('text', n)
    fb[nz(n)] = (f, d)
ALIAS = {'czechia':'czechia','vaticancity':'holysee(vaticancity)','ivorycoast':"cotedivoire",'drcongo':'democraticrepublicofthecongo',
 'republicofthecongo':'republicofthecongo','capeverde':'caboverde','myanmar':'burma','northkorea':'northkorea','southkorea':'southkorea',
 'unitedstates':'unitedstates','eswatini':'eswatini','gambia':'thegambia','bahamas':'thebahamas','timorleste':'timorleste','micronesia':'federatedstatesofmicronesia',
 'saotomeandprincipe':'saotomeandprincipe','unitedkingdom':'unitedkingdom'}
ISO = {'Kosovo':'XK','Vatican City':'VA','DR Congo':'CD','Republic of the Congo':'CG','Ivory Coast':'CI','North Korea':'KP','South Korea':'KR',
 'Laos':'LA','Russia':'RU','Iran':'IR','Syria':'SY','Taiwan':'TW','Vietnam':'VN','Bolivia':'BO','Venezuela':'VE','Tanzania':'TZ','Moldova':'MD',
 'Brunei':'BN','Micronesia':'FM','Cape Verde':'CV','Turkey':'TR','Czechia':'CZ','Timor-Leste':'TL','Eswatini':'SZ','Gambia':'GM','Bahamas':'BS'}
def t(x): 
    return html.unescape(re.sub(r'<[^>]+>', '', x or '')).strip() if isinstance(x, str) else ''
def get(d, *path):
    for p in path:
        if not isinstance(d, dict): return ''
        d = d.get(p, {})
    return t(d.get('text')) if isinstance(d, dict) else t(d)
out, miss = [], []
for c in v08:
    name = re.sub(r'(?<=\S) (?=\S)', '', c['name']).strip()
    # restore word spaces from v08 left_raw is impossible; use pycountry/factbook names instead
    key = nz(name); key = ALIAS.get(key, key)
    FIPS = {'vaticancity':'europe/vt','republicofthecongo':'africa/cf','drcongo':'africa/cg','ivorycoast':'africa/iv','turkey':'middle-east/tu','dominicanrepublic':'central-america-n-caribbean/dr'}
    hit = fb.get(key)
    if nz(name) in FIPS:
        f0 = f"{FB}/{FIPS[nz(name)]}.json"; hit = (f0, json.load(open(f0)))
    if not hit:
        cand = [k for k in fb if key in k or k in key]
        hit = fb[cand[0]] if len(cand) == 1 else None
    if not hit: miss.append(name); continue
    f, d = hit
    cn = d['Government']['Country name']
    fname = html.unescape(cn['conventional short form']['text'])
    if fname == 'none': fname = html.unescape(cn['conventional long form']['text'])
    DISP = {'DRC':'DR Congo','Congo (Brazzaville)':'Congo (Republic)','Holy See (Vatican City)':'Vatican City','Burma':'Myanmar (Burma)',
            'Micronesia, Federated States of':'Micronesia','Gambia, The':'Gambia','Bahamas, The':'Bahamas','Korea, North':'North Korea','Korea, South':'South Korea','The Bahamas':'Bahamas','The Gambia':'Gambia','Federated States of Micronesia':'Micronesia'}
    fname = DISP.get(fname, fname)
    G, P, Geo, E, Cm = d['Government'], d['People and Society'], d['Geography'], d['Economy'], d['Communications']
    iso = None
    try: iso = pycountry.countries.lookup(fname).alpha_2
    except LookupError: pass
    ISO.update({'Myanmar (Burma)':'MM','DR Congo':'CD','Congo (Republic)':'CG',"Côte d'Ivoire":'CI','Vatican City':'VA'})
    for k, v in ISO.items():
        if nz(k) == nz(name) or nz(k) == nz(fname): iso = v
    lang = get(P, 'Languages', 'Languages') or get(P, 'Languages')
    cur = get(E, 'Exchange rates', 'Currency')
    xr = get(E, 'Exchange rates', 'Exchange rates 2024')
    meta = PhoneMetadata.metadata_for_region(iso) if iso else None
    rec = dict(name=fname, iso=iso, fips=f.split('/')[-1][:-5], region=f.split('/')[-2],
        capital=get(G, 'Capital', 'name'), cap_coords=get(G, 'Capital', 'geographic coordinates'),
        cap_utc=get(G, 'Capital', 'time difference'), dst=get(G, 'Capital', 'daylight saving time'),
        pop=get(P, 'Population', 'total') or get(P, 'Population'), area=get(Geo, 'Area', 'total '),
        gov=get(G, 'Government type'), lang=lang, currency=cur, xr2024=xr,
        tld=get(Cm, 'Internet country code'), high=get(Geo, 'Elevation', 'highest point'),
        climate=get(Geo, 'Climate'), hazards=get(Geo, 'Natural hazards'),
        dial=(meta.country_code if meta else None), intl_prefix=(meta.international_prefix if meta else None),
        trunk=(meta.national_prefix if meta else None),
        dial_note=('+379 is assigned to Vatican City but unused; calls route via +39 06 698' if iso=='VA' else ''),
        v08=dict(name=name, drive=c['drive'], plugs=c['plugs'], power=c['power'], emergency=c['emergency'],
                 dial=c['dial_v08'], brief=re.sub(r'^I ?N ?B ?R ?I ?E ?F ', '', c['brief']), left=c['left_raw']))
    out.append(rec)
json.dump(out, open('data/countries.json', 'w'), ensure_ascii=False, indent=1)
print(len(out), 'missing:', miss)
for r in out:
    if not r['iso'] or not r['dial']: print('NOISO', r['name'], r['iso'])
    elif r['v08']['dial'] and r['v08']['dial'].replace(' ','').split('-')[0] != f"+{r['dial']}": print('DIALDIFF', r['name'], r['v08']['dial'], r['dial'])
