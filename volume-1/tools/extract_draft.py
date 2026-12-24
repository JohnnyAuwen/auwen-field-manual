"""One-time importer: turns the v08 draft PDF into first-pass v09 source (.fm text).
Kept for provenance; the .fm files in content/ are now the source of truth."""
import sys, re, pymupdf as fitz, collections
d = fitz.open(sys.argv[1]); first, last = int(sys.argv[2]), int(sys.argv[3])

def unspace(t):
    toks = t.split(' ')
    if len(toks) > 4 and sum(len(x) <= 2 for x in toks) / len(toks) > 0.7:
        return re.sub(r'(?<=\S) (?=\S)', '', t.replace('  ', '\x00')).replace('\x00', ' ')
    return t

def span_text(sp):
    t = sp['text']
    if 'Bold' in sp['font'] and t.strip() and sp['size'] < 9:
        return '**' + t.strip() + '**' + (' ' if t.endswith(' ') else '')
    return t

out = []
for pn in range(first, last + 1):
    p = d[pn - 1]
    lines = []
    raw_heads = {}
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            chars = [c for sp in l['spans'] for c in sp['chars'] if c['c'] != ' ']
            if len(chars) < 4: continue
            gaps = [chars[i+1]['bbox'][0]-chars[i]['bbox'][2] for i in range(len(chars)-1)]
            sg = sorted(g for g in gaps)
            med = sg[len(sg)//2]
            if med < 0.8: continue
            t = ''
            for i,c in enumerate(chars):
                if c['c'] == ' ': continue
                t += c['c']
                if i < len(gaps):
                    # gap to next non-space char
                    j = i+1
                    while j < len(chars) and chars[j]['c']==' ': j+=1
                    if j < len(chars) and chars[j]['bbox'][0]-c['bbox'][2] > med*1.9 + 1: t += ' '
            raw_heads[(round(l['bbox'][1]), round(l['bbox'][0]))] = t.strip()
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sps = [s for s in l['spans'] if s['text'].strip()]
            if not sps: continue
            x, y = l['bbox'][0], l['bbox'][1]
            if sps[0]['color']==0xffffff and 'Mono' in sps[0]['font'] and sps[0]['text'].strip().isdigit(): y -= 5
            lines.append((round(y), x, sps))
    lines.sort(key=lambda t: (t[0], t[1]))
    code = title = sub = ''
    refs = []
    body = []
    for y, x, sps in lines:
        f = sps[0]; txt = ''.join(span_text(s) for s in sps).strip()
        raw = ''.join(s['text'] for s in sps).strip()
        if y < 24:
            if re.search(r'[A-Z]\s?[A-Z]\s?-\s?\d', raw): code = raw.replace(' ', '')
            continue
        if y > 445:
            refs += re.findall(r'([A-Z]{2}-\d+)', raw); continue
        if x > 250 and len(raw) <= 3: continue
        col = f"{f['color']:06x}"
        if not title and 'Bold' in f['font'] and f['size'] >= 9:
            title = raw; continue
        if title and not sub and f['size'] == 7.0 and col == '555555' and y < 62:
            sub = raw; continue
        kind = 'p'
        if col == 'ffffff' and 'Mono' in f['font'] and re.fullmatch(r'\d+', raw): kind = 'num'
        elif 'Condensed' in f['font'] and f['size'] <= 6.5 and len(raw) < 60 and (raw.isupper() or ' ' in raw and unspace(raw) != raw):
            kind = 'head'
        elif 'Mono' in f['font']: kind = 'mono'
        elif col == '555555' and f['size'] <= 6.0: kind = 'note'
        if kind == 'head':
            k = min(raw_heads, key=lambda k: abs(k[0]-y)+abs(k[1]-x), default=None)
            txt = raw_heads[k] if k and abs(k[0]-y)+abs(k[1]-x) < 4 else unspace(txt)
        body.append((y, x, kind, txt, sps))
    out.append(f"\n@page {code} | {title} | {sub}")
    prev = None
    for y, x, kind, txt, sps in body:
        if kind == 'num':
            out.append(f"{txt}."); prev = 'stepnum'; continue
        if kind == 'head':
            out.append(f"\n## {txt}"); prev = 'head'; continue
        if kind == 'mono':
            # split into cells by x gaps
            cells, cur, lastx = [], '', None
            for s in sps:
                if lastx is not None and s['bbox'][0] - lastx > 8:
                    cells.append(cur.strip()); cur = ''
                cur += s['text']; lastx = s['bbox'][2]
            cells.append(cur.strip())
            out.append(f"| {x:.0f} | " + ' | '.join(cells)); prev = 'mono'; continue
        tag = {'note': '~ ', 'p': ''}[kind]
        if kind=='p' and 27 < x < 40 and prev not in ('step','stepnum'): tag = '> '
        if txt.startswith('**⚠**'):
            out.append('\n!! ' + txt[5:].strip()); prev='warn'; continue
        if prev=='warn' and kind=='p': out[-1]+=' '+txt; continue
        if prev == 'stepnum':
            out[-1] = out[-1] + ' ' + txt; prev = 'step'; continue
        if prev in ('step', 'p', 'note') and kind in ('p', 'note') and prev == ('step' if prev=='step' else kind) and not txt.startswith('**'):
            out[-1] = out[-1] + ' ' + txt; continue
        out.append(tag + txt); prev = kind if prev != 'step' or kind != 'p' else 'step'
    if refs: out.append('@see ' + ', '.join(dict.fromkeys(refs)))
print('\n'.join(out))
