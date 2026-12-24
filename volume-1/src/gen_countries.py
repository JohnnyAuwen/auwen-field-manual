"""CO section: one card per country, packed by height, alphabetical."""
import json, os, re, html, math
import phonenumbers
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape

def num(s):
    m = re.search(r'[\d,]+(?:\.\d+)?', s or '')
    return float(m.group(0).replace(',', '')) if m else None

def pop(s):
    n = num(s)
    if n is None: return '—'
    if n >= 1e9: return f'{n/1e9:.2f} bn'
    if n >= 1e7: return f'{n/1e6:.0f} M'
    if n >= 1e6: return f'{n/1e6:.1f} M'
    if n >= 1e3: return f'{n/1e3:.0f} k'
    return f'{n:.0f}'

def thin(n):
    return f'{n:,.0f}'.replace(',', '\u2009')

def area(s):
    n = num(s)
    m = re.search(r'[\d.,]+\s*(million|billion)', s or '')
    if n is not None and m: n *= 1e6 if m.group(1) == 'million' else 1e9
    return f'{thin(n)} km²' if n is not None else '—'

def strip_par(s):
    prev = None
    while prev != s:
        prev = s; s = re.sub(r'\s*[\(\[][^\(\)\[\]]*[\)\]]', '', s)
    return s.strip()

def capital(s):
    s = re.split(r';?\s*note\s*-', s)[0]
    parts = [strip_par(p).strip(' ,;') for p in re.split(r';|, (?=[A-Z][a-z]+ \()', s)]
    parts = [p for p in parts if p]
    return ' / '.join(parts[:2]) if parts else s

def gov(s):
    s = re.split(r';|\(| - ', s)[0].strip()
    return s if len(s) <= 64 else s[:62].rsplit(' ', 1)[0] + '…'

def langs(s):
    s = re.split(r'\(\d{4} est\.\)|note', s)[0]
    out = []
    for p in re.split(r',|;', strip_par(s)):
        p = re.sub(r'\d+(\.\d+)?%', '', p).strip(' .')
        p = re.sub(r'\s+', ' ', p)
        if not p or p.lower().startswith(('other', 'unspecified', 'and ', 'none', 'multilingual')): continue
        out.append(p)
        if len(out) == 3: break
    return ', '.join(out) or '—'

def money(s):
    if not s: return 'US dollar (USD)'
    s = s.replace('(MRO)', '(MRU)')
    s = s.replace('per US dollar -', '').strip()
    m = re.search(r'\(([A-Z]{3})\)', s)
    name = strip_par(s)
    if name.lower().startswith('the '): name = name[4:]
    return f'{name} ({m.group(1)})' if m else name

from zoneinfo import ZoneInfo
import datetime
_ZT = None
def zonetab():
    global _ZT
    if _ZT is None:
        _ZT = {}
        for line in open('/usr/share/zoneinfo/zone.tab', encoding='utf-8'):
            if line.startswith('#'): continue
            f = line.rstrip('\n').split('\t')
            c = f[1]; m = re.match(r'([+-])(\d{2})(\d{2})(\d{2})?([+-])(\d{3})(\d{2})(\d{2})?', c)
            la = (int(m.group(2)) + int(m.group(3)) / 60) * (1 if m.group(1) == '+' else -1)
            lo = (int(m.group(6)) + int(m.group(7)) / 60) * (1 if m.group(5) == '+' else -1)
            _ZT.setdefault(f[0], []).append((la, lo, f[2]))
    return _ZT

def off(z, month):
    d = datetime.datetime(2027, month, 15, 12, tzinfo=ZoneInfo(z)).utcoffset()
    m = int(d.total_seconds() // 60); sg = '+' if m >= 0 else '−'; m = abs(m)
    v = f'{sg}{m//60}' + (f':{m%60:02d}' if m % 60 else '')
    return '±0' if v in ('+0',) else v

def utc_tz(x):
    zs = zonetab().get(x['iso'])
    if not zs: return None
    m = re.match(r'(\d+) (\d+) ([NS]), (\d+) (\d+) ([EW])', x.get('cap_coords') or '')
    if m:
        la = (int(m.group(1)) + int(m.group(2)) / 60) * (1 if m.group(3) == 'N' else -1)
        lo = (int(m.group(4)) + int(m.group(5)) / 60) * (1 if m.group(6) == 'E' else -1)
        z = min(zs, key=lambda t: (t[0] - la) ** 2 + ((t[1] - lo) * math.cos(math.radians(la))) ** 2)[2]
    else:
        z = zs[0][2]
    def mins(z, mth):
        return datetime.datetime(2027, mth, 15, 12, tzinfo=ZoneInfo(z)).utcoffset().total_seconds()
    a, b = off(z, 1), off(z, 7)
    if mins(z, 1) > mins(z, 7): a, b = b, a
    v = a if a == b else f'{a} ({b} summer)'
    n = len({off(t[2], 1) for t in zs})
    return v + (f' · {n} zones' if n > 1 else '')

def utc(s, dst):
    m = re.search(r'UTC([+-−]?\d+(?:\.\d+)?)', s or '')
    if not m: return '—'
    v = m.group(1).replace('-', '−')
    if '.' in v:
        h, f = v.split('.'); v = f'{h}:{int(round(float("0." + f) * 60)):02d}'
    if v in ('0', '+0'): v = '±0'
    return v + (' · DST' if dst else '')

def high(s):
    s = strip_par(s)
    m = re.search(r'([\d,]+) m', s)
    nm = s[:m.start()].strip(' ,') if m else s
    return f'{nm} {thin(num(m.group(1)))} m' if m else s

def card(x):
    v = x.get('v08') or {}
    cc = phonenumbers.country_code_for_region(x['iso']) or x.get('dial')
    em = []
    for t in re.findall(r'\d{2,4}', v.get('emergency', '')):
        if t not in em: em.append(t)
    emh = ' · '.join(em[:4]) or '—'
    tz = utc_tz(x) or utc(x.get('cap_utc'), x.get('dst'))
    rows = [('CAPITAL', capital(x['capital']), 'POP', pop(x['pop'])),
            ('AREA', area(x['area']), 'GOVT', gov(x['gov'])),
            ('LANG', langs(x['lang']), 'MONEY', money(x.get('currency'))),
            ('UTC', tz, 'HIGHEST', high(x.get('high', ''))),
            ('DRIVE', (v.get('drive') or '—').lower() + (' ◀' if v.get('drive') == 'Left' else ''), 'PLUGS', f'{v.get("plugs") or "—"} · {v.get("power") or "—"}')]
    t = ''.join(f'<tr><th>{a}</th><td>{E(b)}</td><th>{c}</th><td>{E(d)}</td></tr>' for a, b, c, d in rows)
    brief = v.get('brief', '')
    name = {'Bosnia and Herzegovina': 'Bosnia & Herzegovina', 'Central African Republic': 'Central African Rep.', 'Sao Tome and Principe': 'São Tomé & Príncipe',
            'Antigua and Barbuda': 'Antigua & Barbuda', 'Saint Kitts and Nevis': 'St Kitts & Nevis', 'Saint Vincent and the Grenadines': 'St Vincent & Grenadines',
            'Trinidad and Tobago': 'Trinidad & Tobago'}.get(x['name'], x['name'])
    if len(name) + len(emh) > 30: emh = ' · '.join(em[:3])
    if os.environ.get('CO11', '1') == '1':
        import co11
        h = co11.card(x, {'capital': capital(x['capital']), 'pop': pop(x['pop']), 'area': area(x['area']), 'gov': gov(x['gov']), 'lang': langs(x['lang']),
                          'money': money(x.get('currency')), 'utc': tz, 'high': high(x.get('high', '')), 'cc': cc})
        return h, 60.0
    h = (f'<div class="card"><div class="ch"><span class="cn">{E(name)}</span><span class="ci">{x["iso"]} · {E(x["tld"].split()[0] if x.get("tld") else "")}</span>'
         f'<span class="cd">+{cc}</span><span class="ce">☎ {E(emh)}</span></div>'
         f'<table class="cf"><colgroup><col style="width:9mm"><col style="width:27.5mm"><col style="width:9.5mm"><col></colgroup><tbody>{t}</tbody></table>'
         + (f'<p class="cb">{E(brief)}</p>' if brief else '') + '</div>')
    lines = math.ceil(len(brief) / 92) if brief else 0
    est = 4.2 + 5 * 3.0 + lines * 2.7 + 2.4 + (sum(1 for r in rows for c in (r[1], r[3]) if len(c) > 30) * 2.7)
    return h, est

def measure(htmls):
    """Render every card in a 75 mm column with the real stylesheet; return heights in mm."""
    import hashlib
    from weasyprint import HTML
    css = open(os.path.join(ROOT, 'src', 'style.css'), encoding='utf-8').read()
    key = hashlib.md5((css + ''.join(htmls)).encode()).hexdigest()
    cache = os.path.join(ROOT, 'qa', 'card_heights.json')
    try:
        c = json.load(open(cache))
        if c.get('key') == key: return c['h']
    except Exception: pass
    body = ''.join(f'<div class="mc" id="m{i}">{h}</div>' for i, h in enumerate(htmls))
    doc = HTML(string=f'<html><head><link rel="stylesheet" href="style.css"><style>@page{{size:75mm 3000mm;margin:0}} .mc{{width:75mm;display:flow-root}}</style></head><body>{body}</body></html>',
               base_url=os.path.join(ROOT, 'src') + '/').render()
    MM = 96 / 25.4
    hs = {}
    def walk(b):
        yield b
        for ch in getattr(b, 'children', []) or []: yield from walk(ch)
    for page in doc.pages:
        for b in walk(page._page_box):
            el = getattr(b, 'element', None)
            if el is not None and getattr(b, 'element_tag', '') == 'div' and (el.get('class') or '') == 'mc':
                i = int(el.get('id')[1:])
                hs[i] = hs.get(i, 0) + b.margin_height() / MM
    h = [round(hs[i], 2) for i in range(len(htmls))]
    json.dump({'key': key, 'h': h}, open(cache, 'w'))
    return h

def pages(existing, Page):
    cs = sorted(json.load(open(os.path.join(ROOT, 'data', 'countries.json'), encoding='utf-8')), key=lambda x: x['name'])
    if os.environ.get('CO11', '1') == '1':
        return existing + pages11(cs, Page)
    cards = [(x, *card(x)) for x in cs]
    hs = measure([h for _, h, _ in cards])
    cards = [(x, h, m) for (x, h, _), m in zip(cards, hs)]
    # optimal alphabetical partition: fewest pages, then the best minimum fill
    LIMIT = 140.6
    n = len(cards); H = [m for _, _, m in cards]
    INF = (10**9, 0)
    best = [INF] * (n + 1); cut = [0] * (n + 1); best[0] = (0, -10**9)
    for j in range(1, n + 1):
        tot = 0.0
        for i in range(j - 1, -1, -1):
            tot += H[i]
            if tot > LIMIT: break
            if best[i][0] >= 10**9: continue
            cand = (best[i][0] + 1, -min(-best[i][1] if i else 10**9, tot))
            # minimise pages, then maximise the smallest page fill
            if cand[0] < best[j][0] or (cand[0] == best[j][0] and -cand[1] > -best[j][1]):
                best[j] = cand; cut[j] = i
    P = best[n][0]
    # rebalance with the page count fixed: minimise the sum of squared slack
    cost = [[float('inf')] * (n + 1) for _ in range(P + 1)]; arg = [[0] * (n + 1) for _ in range(P + 1)]
    cost[0][0] = 0.0
    for k in range(1, P + 1):
        for j in range(1, n + 1):
            tot = 0.0
            for i in range(j - 1, -1, -1):
                tot += H[i]
                if tot > LIMIT: break
                c = cost[k - 1][i] + (LIMIT - tot) ** 2
                if c < cost[k][j]: cost[k][j] = c; arg[k][j] = i
    out, j, k = [], n, P
    while j > 0:
        i = arg[k][j]; out.append([(x, h) for x, h, _ in cards[i:j]]); j = i; k -= 1
    out.reverse()
    out_unused, j = [], n
    # fill page slack with Factbook HAZARDS, then CLIMATE lines (verified source, survival-relevant)
    Hm = {id(x): m for x, _, m in cards}
    def extra(label, text, maxl):
        parts = [strip_par(t).strip() for t in re.split(r';\s*', text or '') if t.strip()]
        out, lines = '', 0
        for k in range(len(parts), 0, -1):
            t = '; '.join(parts[:k])
            n = math.ceil((len(label) + 1 + len(t)) / 80)
            if n <= maxl: out, lines = t, n; break
        if not out: return '', 0
        return f'<p class="cb cx"><b>{label}</b> {E(out)}</p>', lines
    new_out = []
    # measured correction (tools/measure.py): the height model over-estimates some pages
    SLACK_FIX = {} if os.environ.get('CO11', '1') == '1' else {9: 18.0}
    for gi, grp in enumerate(out, 1):
        slack = LIMIT - sum(Hm[id(x)] for x, _ in grp) - 1.6 + SLACK_FIX.get(gi, 0.0)
        grp = [list(t) for t in grp]
        for label, key in ((('HAZARDS', 'hazards'),) if os.environ.get('CO11', '1') == '1' else (('HAZARDS', 'hazards'), ('CLIMATE', 'climate'))):
            for t in grp:
                if slack < 3.0: break
                html, n = extra(label, t[0].get(key, ''), max(1, min(4 if gi in SLACK_FIX else 2, int(slack // 2.7))))
                if not html: continue
                need = n * 2.55 + 0.4
                if need > slack: continue
                t[1] = t[1][:-6] + html + '</div>'; slack -= need
        new_out.append([tuple(t) for t in grp])
    out = new_out
    pages_ = []
    intro = how_to(Page, len(cs))
    pages_.append(intro)
    for i, grp in enumerate(out, 1):
        a, b = grp[0][0]['name'], grp[-1][0]['name']
        pg = Page('CO', f'CO-{i:02d}', '', '', ''.join(h for _, h in grp), kind='cards',
                  opts={'index': ';'.join(x['name'] for x, _ in grp), 'range': f'{a} – {b}'})
        pg.toc = False
        pages_.append(pg)
    return existing + pages_

def left_table():
    import co11
    cs = sorted(json.load(open(os.path.join(ROOT, 'data', 'countries.json'), encoding='utf-8')), key=lambda x: x['name'])
    left = [x['name'].replace(' and ', ' & ') for x in cs
            if (co11.V.get(x.get('iso') or '', {}).get('drive') or (x.get('v08') or {}).get('drive')) == 'Left']
    return (f'<table class="cond"><caption>DRIVE LEFT ◀ · {len(left)} · LOOK RIGHT FIRST</caption><tbody><tr><td class="wrapall">'
            + E(' · '.join(left)) + '</td></tr></tbody></table>')

def how_to(Page, n):
    R = lambda a, b: f'<tr><td>{a}</td><td>{b}</td></tr>'
    body = ('<p>' + str(n) + ' countries (UN members, observers, Taiwan), two a page, A–Z. Factbook snapshot 2026-09-11; drive, plugs, mains, emergency numbers '
            'checked against Wikipedia, Dec 2026; health from the CDC Yellow Book 2026.</p>'
            '<table class="cond"><caption>READING A CARD</caption><tbody>'
            + R('head', 'flag · name · ISO · .tld · <b>+code</b> · <span class="r">☎</span> one number = all services; else tagged pol, amb, fire')
            + R('grid', 'capital + coordinates · population · area · government · top languages · currency · UTC · drive (<span class="r">LEFT ◀</span>) · IEC plug letters · mains V/Hz · highest and lowest point')
            + R('strip', 'median age · life exp. · literacy (— = Factbook dropped it) · GDP/head PPP US$ · internet % · doctors /1 000 · safe water, sanitation % (<i>urb</i> = urban only) · airports · rail · coast · mean elev.')
            + R('lines', 'borders · terrain · climate + Köppen · religion · ethnic · cities · independence · holiday · service · flag; if room: hazards, crops, resources, exports, power, environment, rivers')
            + R('<span class="r">CDC</span>', 'YF = yellow-fever vaccine/certificate rule · malaria areas; drugs AP atovaquone-proguanil, doxy, mefl mefloquine, taf tafenoquine, CQ chloroquine, prim primaquine · vax beyond routine (* = some travellers) · risk: other diseases (lepto, hanta omitted: everywhere)')
            + R('NOTE', 'one-line v08 travel note, opinionated, unverified')
            + '</tbody></table>'
            '<table class="cond"><caption>KÖPPEN CLIMATE CODES (Beck et al. 2023)</caption><tbody>'
            + R('A tropical', 'f rainforest · m monsoon · w/s savanna')
            + R('B dry', 'W desert · S steppe · h hot · k cold')
            + R('C mild · D cold', 'f no dry season · s dry summer · w dry winter · a hot, b warm, c cool summer, d very cold winter')
            + R('E polar', 'T tundra · F ice cap')
            + '</tbody></table>'
            + left_table() +
            '')
    return Page('CO', 'CO-00', 'COUNTRIES', 'The world, two cards a page. Mostly harmless.', body, jp='国', kind='opener',
                opts={'kind': 'opener', 'joke': 'Earth: mostly harmless.', 'index': 'countries;World Factbook;country cards;Köppen climate;CDC travel health'}, see=['WD-00', 'LG-00'])


def pages11(cs, Page):
    """v11: exactly two cards per page, alphabetical; slack filled with extra Factbook rows (hazards, crops, resources …)."""
    import co11
    base = [card(x)[0] for x in cs]
    nonote = [re.sub(r'<p class="cr nt">.*?</p>', '', h) for h in base]
    ex = [co11.extras(x) for x in cs]
    flat = [e for es in ex for e in es]
    hs = measure(base + nonote + flat)
    n = len(cs); Hb, Hn, He = hs[:n], hs[n:2 * n], hs[2 * n:]
    k = 0; EH = []
    for es in ex: EH.append(He[k:k + len(es)]); k += len(es)
    LIMIT = 140.6 - 0.8
    pages_, log = [how_to(Page, len(cs))], []
    for p, i in enumerate(range(0, n, 2), 1):
        idx = [j for j in (i, i + 1) if j < n]
        html = {j: base[j] for j in idx}; h = {j: Hb[j] for j in idx}
        tot = lambda: sum(h.values())
        for j in sorted(idx, key=lambda j: -h[j]):
            if tot() > LIMIT and Hn[j] < Hb[j]: html[j], h[j] = nonote[j], Hn[j]; log.append(f'{cs[j]["name"]}: NOTE dropped (page full)')
        if tot() > LIMIT: log.append(f'OVER: {[cs[j]["name"] for j in idx]} {tot():.1f}')
        add = {j: [] for j in idx}; nxt = {j: 0 for j in idx}
        progress = True
        while progress:
            progress = False
            for j in idx:
                if nxt[j] < len(ex[j]):
                    e, eh = ex[j][nxt[j]], EH[j][nxt[j]]
                    if tot() + eh <= LIMIT:
                        add[j].append(e); h[j] += eh; nxt[j] += 1; progress = True
                    else:
                        nxt[j] = len(ex[j])     # keep priority order: stop this card at the first row that does not fit
        body = ''.join(html[j].replace('<!--X-->', ''.join(add[j])) for j in idx)
        a_, b_ = cs[idx[0]]['name'], cs[idx[-1]]['name']
        pg = Page('CO', f'CO-{p:02d}', '', '', body, kind='cards', opts={'index': ';'.join(cs[j]['name'] for j in idx), 'range': f'{a_} – {b_}'})
        pg.toc = False
        pages_.append(pg)
        log.append(f'CO-{p:02d} {a_} / {b_}: {tot():.1f} mm of {LIMIT:.1f}')
    open(os.path.join(ROOT, 'qa', 'co11_pack.txt'), 'w').write('\n'.join(log))
    return pages_
