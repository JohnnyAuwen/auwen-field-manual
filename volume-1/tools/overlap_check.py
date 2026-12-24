"""Text-overlap check: every page, every pair of text spans from different lines whose
(vertically shrunk) bounding boxes intersect. Writes qa/overlap.json and prints hits."""
import sys, json, pymupdf
pdf = sys.argv[1] if len(sys.argv) > 1 else 'pdf/AUWEN-Field-Manual-v09.pdf'
doc = pymupdf.open(pdf)
hits = []
seen = set()
for pno, page in enumerate(doc, 1):
    spans = []
    d = page.get_text('rawdict')
    for b in d['blocks']:
        for li, l in enumerate(b.get('lines', [])):
            for s in l['spans']:
                chars = [c for c in s['chars'] if c['c'].strip()]
                if not chars: continue
                # build tight boxes from glyph boxes, shrunk vertically to the x-height band
                x0 = min(c['bbox'][0] for c in chars); x1 = max(c['bbox'][2] for c in chars)
                y0 = min(c['bbox'][1] for c in chars); y1 = max(c['bbox'][3] for c in chars)
                h = y1 - y0; w = x1 - x0
                if l['dir'][0] > 0.5 or l['dir'][0] < -0.5:   # horizontal
                    box = (x0 + .3, y0 + h * .28, x1 - .3, y1 - h * .28)
                else:
                    box = (x0 + w * .28, y0 + .3, x1 - w * .28, y1 - .3)
                txt = ''.join(c['c'] for c in s['chars'])
                spans.append((box, txt, id(l)))
    n = len(spans)
    for i in range(n):
        a, ta, la = spans[i]
        for j in range(i + 1, n):
            b, tb, lb = spans[j]
            if la == lb: continue
            if ta.strip() == tb.strip() and abs(a[0]-b[0]) < 1 and abs(a[1]-b[1]) < 1: continue  # halo copy
            ix = min(a[2], b[2]) - max(a[0], b[0]); iy = min(a[3], b[3]) - max(a[1], b[1])
            if ix > 0.4 and iy > 0.4:
                key = (pno, ta.strip(), tb.strip())
                if key in seen: continue
                seen.add(key)
                hits.append({'page': pno, 'a': ta[:40], 'b': tb[:40], 'ix': round(ix, 1), 'iy': round(iy, 1)})
json.dump(hits, open('qa/overlap.json', 'w'), ensure_ascii=False, indent=1)
from collections import Counter
print(len(hits), 'hits on', len({h['page'] for h in hits}), 'pages')
print(sorted(Counter(h['page'] for h in hits).items()))
for h in hits[:400]: print(h['page'], repr(h['a']), '<>', repr(h['b']), h['ix'], h['iy'])
