"""Re-verify drive side, plugs, mains, emergency numbers against Wikipedia (revision fetched 2026-12-08)."""
import json, re, io, unicodedata, warnings; warnings.filterwarnings('ignore')
import pandas as pd
W = '/workspace/auwen-data/wiki/'
def tabs(p): return pd.read_html(io.StringIO(json.load(open(W + p + '.json'))['parse']['text']))
def clean(x): return re.sub(r'\[[^\]]*\]', '', str(x)).strip() if str(x) != 'nan' else ''
def norm(s):
    s = unicodedata.normalize('NFKD', clean(s)).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\(.*?\)', '', s); s = re.sub(r'^the |, the$', '', s.strip())
    return re.sub(r'[^a-z]', '', s)
cs = json.load(open('data/countries.json'))
ALIAS = {'myanmarburma': ['myanmar', 'burma'], 'drcongo': ['democraticrepublicofthecongo', 'congodemocraticrepublicofthe', 'drc', 'democraticrepublicofcongo'],
         'congorepublic': ['republicofthecongo', 'congo', 'congorepublicofthe'], 'cotedivoire': ['ivorycoast', 'cotedivoire'],
         'czechia': ['czechrepublic', 'czechia'], 'eswatini': ['eswatini', 'swaziland'], 'timorleste': ['easttimor', 'timorleste'],
         'vaticancity': ['vaticancity', 'holysee'], 'turkey': ['turkey', 'turkiye'], 'caboverde': ['capeverde', 'caboverde'],
         'northmacedonia': ['northmacedonia', 'macedonia'], 'micronesia': ['federatedstatesofmicronesia', 'micronesia'],
         'saotomeandprincipe': ['saotomeandprincipe'], 'gambia': ['gambia', 'thegambia'], 'bahamas': ['bahamas', 'thebahamas'],
         'northkorea': ['northkorea', 'koreanorth', 'democraticpeoplesrepublicofkorea'], 'southkorea': ['southkorea', 'korearepublicof', 'korea', 'republicofkorea'],
         'unitedstates': ['unitedstates', 'unitedstatesofamerica'], 'unitedkingdom': ['unitedkingdom', 'unitedkingdomandoverseasterritories'], 'congo': ['congo', 'republicofthecongo', 'congorepublicofthe', 'republicofcongo'], 'china': ['china', 'peoplesrepublicofchina'], 'taiwan': ['taiwan', 'republicofchina'], 'palestine': ['palestine', 'stateofpalestine']}
def lookup(table, name):
    n = norm(name)
    for k in [n] + ALIAS.get(n, []):
        if k in table: return table[k]
    return None
# drive
t = tabs('Left-_and_right-hand_traffic')[3]
DRV = {}
for _, r in t.iterrows():
    DRV.setdefault(norm(r['Country']), clean(r['Road traffic']))
    DRV.setdefault(norm(r['Country.1']), clean(r['Road traffic']))
# mains
t = tabs('Mains_electricity_by_country')[0]
MN = {}
for _, r in t.iterrows():
    MN[norm(r['Country or territory'])] = (clean(r['Plug type[a]']), clean(r['Nominal supply voltage[19]']), clean(r['Supply frequency']))
# emergency
EMG = {}
for t in tabs('List_of_emergency_telephone_numbers'):
    if 'Police' in t.columns and 'Country' in t.columns:
        for _, r in t.iterrows():
            EMG[norm(r['Country'])] = (clean(r['Police']), clean(r['Ambulance']), clean(r['Fire']))
def plugset(s): return sorted(set(re.findall(r'\b([A-O])\b', s.replace('/', ' ').replace(',', ' '))))
def volts(s):
    m = re.findall(r'(\d{3})\s*V', s.replace('/', ' V ')) or re.findall(r'(\d{3})', s)
    return m[0] if m else ''
def em_nums(s):
    """'10 111' -> '10111' (one short number); '772-03-73' stays hyphenated; never split a number into two."""
    out = []
    for t in re.findall(r'\d+(?:[ -]\d+)*', s):
        d = re.sub(r'\D', '', t)
        if len(d) < 2: continue
        out.append(d if len(d) <= 5 else re.sub(r' ', '-', t))
    return out
log, out = [], {}
for c in cs:
    v = c.get('v08') or {}; nm = c['name']; o = {}
    d = lookup(DRV, nm)
    if d:
        wd = 'Left' if d.startswith('LHT') else 'Right' if d.startswith('RHT') else None
        o['drive'] = wd or v.get('drive')
        if wd and wd != v.get('drive'): log.append((nm, 'drive', v.get('drive'), wd))
    else: o['drive'] = v.get('drive'); log.append((nm, 'drive', 'no Wikipedia row', 'kept v08 †'))
    m = lookup(MN, nm)
    if m:
        ps = plugset(m[0]); vv = volts(m[1]); hz = re.findall(r'\d{2}', m[2])
        pw = f'{vv} V · {"/".join(dict.fromkeys(hz))} Hz' if vv and hz else v.get('power')
        if ps and ps != plugset(v.get('plugs', '')): log.append((nm, 'plugs', v.get('plugs'), '/'.join(ps)))
        if pw != v.get('power'): log.append((nm, 'power', v.get('power'), pw))
        o['plugs'] = '/'.join(ps) or v.get('plugs'); o['power'] = pw
    else: o['plugs'], o['power'] = v.get('plugs'), v.get('power'); log.append((nm, 'mains', 'no Wikipedia row', 'kept v08 †'))
    e = lookup(EMG, nm)
    if e:
        pol, amb, fire = e; nums = [em_nums(x) for x in e]
        o['em'] = {'police': '/'.join(nums[0][:2]), 'amb': '/'.join(nums[1][:2]), 'fire': '/'.join(nums[2][:2])}
        old = set(em_nums(v.get('emergency', ''))); new = set(sum(nums, []))
        if old != new: log.append((nm, 'emergency', v.get('emergency'), f'police {o["em"]["police"]} · amb {o["em"]["amb"]} · fire {o["em"]["fire"]}'))
    else:
        o['em'] = None; log.append((nm, 'emergency', 'no Wikipedia row', 'kept v08 †'))
    out[c['iso']] = o
json.dump(out, open('data/co_verified.json', 'w'), indent=0)
with open('qa/co_verify.md', 'w') as f:
    f.write('# CO re-verification vs Wikipedia (Left-/right-hand traffic; Mains electricity by country [IEC World Plugs-sourced]; List of emergency telephone numbers), fetched 2026-12-08\n\n| country | field | v08 | now |\n|---|---|---|---|\n')
    for r in log: f.write('| ' + ' | '.join(str(x) for x in r) + ' |\n')
import collections
print(len(log), collections.Counter(r[1] for r in log)); print([r for r in log if 'no Wiki' in str(r[2])][:30])
