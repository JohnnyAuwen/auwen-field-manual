"""One-time importer: v08 country cards -> import/countries_v08.json (fields not in the Factbook: drive, plugs, power, emergency, in-brief)."""
import sys, re, json, pymupdf as fitz
d = fitz.open(sys.argv[1]); out = []
for pn in range(30, 102):
    p = d[pn-1]
    lines = []
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            t = ''.join(s['text'] for s in l['spans']).strip()
            if t: lines.append((l['bbox'][1], l['bbox'][0], t, l['spans'][0]))
    lines.sort()
    # card titles: white condensed bold on black bar, size 7
    heads = [(y, t) for y, x, t, sp in lines if sp['color'] == 0xffffff and sp['size'] >= 6.9 and x < 60]
    for i, (hy, name) in enumerate(heads):
        y2 = heads[i+1][0] if i+1 < len(heads) else 445
        L = [(y, x, t) for y, x, t, sp in lines if hy+4 < y < y2-2]
        left = ' \n'.join(t for y, x, t in L if x < 128)
        right = ' '.join(t for y, x, t in L if x >= 128 and not t.startswith('IN BRIEF') and not re.fullmatch(r'T\s?R-\d+|TR', t))
        c = {'name': name, 'page': pn}
        flat = ' '.join(t for y, x, t in L if x < 128)
        def g(rx):
            m = re.search(rx, flat); return m.group(1).strip() if m else ''
        c['drive'] = g(r'DRIVE\s+(\w+)')
        c['plugs'] = g(r'PLUGS\s+([A-N/ ,]+?)(?=\s+POWER|$)')
        c['power'] = g(r'POWER\s+(.+?)\s*·\s*UTC')
        c['emergency'] = g(r'EMERGENCY\s+(.+)$')
        c['dial_v08'] = g(r'DIAL\s+(\+[\d\s-]+)')
        c['brief'] = right.strip()
        c['left_raw'] = flat
        out.append(c)
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1)
print(len(out))
