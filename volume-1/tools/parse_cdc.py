"""CDC Travelers' Health destination pages (Yellow Book 2026 recommendations) -> compact health line per country."""
import json, re, html, glob, os
def text(fn):
    s = open(fn, encoding='utf-8', errors='ignore').read()
    s = re.sub(r'<script.*?</script>|<style.*?</style>', '', s, flags=re.S)
    t = html.unescape(re.sub(r'<[^>]+>', '\n', s)); t = re.sub(r'[ \t\xa0]+', ' ', t)
    return [l.strip() for l in t.split('\n') if l.strip()]
VAX = ['Chikungunya', 'Cholera', 'Hepatitis A', 'Hepatitis B', 'Japanese Encephalitis', 'Malaria', 'Measles', 'Meningococcal disease', 'Polio', 'Rabies', 'Tick-borne Encephalitis', 'Typhoid', 'Yellow Fever']
SHORT = {'Hepatitis A': 'hep A', 'Hepatitis B': 'hep B', 'Japanese Encephalitis': 'JE', 'Meningococcal disease': 'mening.', 'Tick-borne Encephalitis': 'TBE', 'Typhoid': 'typhoid',
         'Cholera': 'cholera', 'Rabies': 'rabies', 'Polio': 'polio', 'Chikungunya': 'chikungunya'}
NV = ['Dengue', 'Zika', 'Leishmaniasis', 'Schistosomiasis', 'Chagas', 'Lassa', 'Leptospirosis', 'Plague', 'Crimean-Congo', 'Ebola', 'Marburg', 'Oropouche', 'Sleeping sickness', 'African Tick-Bite Fever', 'Melioidosis', 'Hantavirus', 'Avian']
NVS = {'Crimean-Congo': 'CCHF', 'Sleeping sickness': 'sleeping sickness', 'African Tick-Bite Fever': 'tick-bite fever', 'Avian': 'avian flu'}
HDR = set(VAX) | {'Routine vaccines', 'COVID-19', 'Measles', 'Monkeypox', 'Mpox', 'Dengue', 'Chikungunya'}
def block(L, i):
    out = []
    for l in L[i + 1:]:
        if l in HDR or l.startswith('Non-Vaccine'): break
        out.append(l)
    return ' '.join(out)
ABBR = [('Atovaquone-proguanil', 'AP'), ('atovaquone-proguanil', 'AP'), ('doxycycline', 'doxy'), ('mefloquine', 'mefl'), ('tafenoquine', 'taf'),
        ('primaquine', 'prim'), ('hydroxychloroquine', 'HCQ'), ('chloroquine', 'CQ'), ('Chloroquine', 'CQ')]
out = {}
for fn in sorted(glob.glob('/workspace/auwen-data/cdc/pages/*.html')):
    iso = os.path.basename(fn)[:2]; L = text(fn)
    idx = [i for i, l in enumerate(L) if l == 'Non-Vaccine-Preventable Diseases']
    if len(idx) < 2: continue
    try: a = L.index('Vaccines for disease')
    except ValueError: a = idx[0]
    V = L[a:idx[1]]
    rec = []
    for i, l in enumerate(V):
        if l in SHORT:
            b = block(V, i).lower()
            if not b.startswith(('recommended', 'cdc recommends', 'consider', 'vaccination may', 'in ', 'dogs', 'travelers', 'there')): continue
            if l == 'Polio' and 'has been identified' not in b: continue
            if l == 'Rabies':
                if re.search(r'are commonly found', b): rec.append('rabies (dogs)')
                continue
            if re.match(r'recommended for (most|all|unvaccinated travelers (of all ages|one year|\d|≥))', b): rec.append(SHORT[l])
            elif 'recommend' in b or 'consider' in b: rec.append(SHORT[l] + '*')
    rec = list(dict.fromkeys(rec))
    yf = ''
    if 'Yellow Fever' in V:
        b = block(V, V.index('Yellow Fever'))
        r = re.search(r'CDC recommendations:(.*?)Country entry requirements:', b); e = re.search(r'Country entry requirements:(.*)', b)
        r = r.group(1) if r else ''; e = e.group(1) if e else ''
        if re.search(r'recommended for all travelers', r): yf = 'YF vax: all ≥9 mo'
        elif re.search(r'recommended for travelers', r) or 'recommended' in r and 'not' not in r[:60]: yf = 'YF vax: some areas'
        elif 'generally not recommended' in r.lower(): yf = 'YF vax: gen. not rec.'
        if re.search(r'required for (all )?(arriving )?travelers[^.]*(arriving )?from all countries', e, re.I) or re.search(r'From all countries[^.]*required', e, re.I): yf += (' · ' if yf else '') + 'YF cert: all arrivals'
        elif re.search(r'risk for YF virus transmission: Vaccine is required', e): yf += (' · ' if yf else '') + 'YF cert: if from YF country'
    mal = ''
    if 'Malaria' in V:
        i = V.index('Malaria'); seg = []
        for l in V[i + 1:]:
            if l.startswith(('Updated', 'See footnotes', 'Malaria - CDC')): break
            seg.append(l)
        b = ' '.join(seg)
        intro = seg[0] if seg else ''
        def between(k1, ks):
            if k1 not in seg: return ''
            j = seg.index(k1); o = []
            for l in seg[j + 1:]:
                if l in ks: break
                o.append(l)
            return ' '.join(o)
        area = between('Transmission areas', ('Drug resistance', 'Species', 'Recommended chemoprophylaxis'))
        prof = between('Recommended chemoprophylaxis', ())
        prof = re.sub(r'\s+\d+(\s|$)', ' ', prof).strip()
        for x, y in ABBR: prof = prof.replace(x, y)
        area = re.sub(r'\s*\([^)]*\)', '', area).replace('Throughout the country', 'throughout').strip()
        drugs = [d for d in ('AP', 'doxy', 'mefl', 'taf', 'prim', 'CQ', 'HCQ') if re.search(r'\b' + d + r'\b', prof)]
        prof = ', '.join(drugs) + (' (some areas: bites only)' if drugs and 'avoidance' in prof.lower() else '') if drugs else 'bite avoidance only'
        area = between('Transmission areas', ('Drug resistance', 'Species', 'Recommended chemoprophylaxis')).split(' No malaria')[0].split(' Rare ')[0]
        area = re.split(r'\s(?=Present\b|Primarily\b|All areas\b|Rare\b|None\b)', area)[0] if not area.startswith(('Present', 'Primarily')) else re.split(r'\s(?=All areas\b|Rare\b|None\b)', area)[0]
        area = re.sub(r'\s*\([^)]*\)', '', area).replace('Throughout the country', 'throughout').strip()
        if not area and 'No malaria' in b: mal = ''
        else: mal = (area[:80].rsplit(' ', 1)[0] + '…' if len(area) > 80 else area or 'present') + (f' — {prof}' if prof else '')
    S = L[idx[1]:idx[1] + 400]
    nv = [NVS.get(d, d.lower()) for d in NV if any(l.startswith(d) for l in S[:max(1, next((k for k, l in enumerate(S) if l == 'Stay Healthy and Safe'), 400))])]
    UNIVERSAL = {'leptospirosis', 'hantavirus'}  # CDC lists these on every destination page -> not informative per country
    out[iso] = {'vax': rec, 'yf': yf, 'mal': mal, 'risks': [r for r in dict.fromkeys(nv) if r not in UNIVERSAL]}
json.dump(out, open('data/cdc.json', 'w'), indent=0, ensure_ascii=False)
for k in ['NG', 'DE', 'BR', 'IN', 'AF', 'TH', 'AO', 'FR', 'KE']:
    print(k, out.get(k))
print(len(out))
