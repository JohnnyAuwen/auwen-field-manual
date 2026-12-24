"""Visual fill from the rendered reader PDF: lowest ink (text, vector, image) inside the body box,
as % of the 141 mm body height. Usage: visfill.py PDF [pagemap] -> qa/visfill.json, prints pages under THRESH."""
import sys, json, pymupdf
MM = 72 / 25.4
pdf = sys.argv[1]; th = float(sys.argv[2]) if len(sys.argv) > 2 else 92
pm = {}
try:
    for l in open('qa/pagemap.txt'):
        a = l.split(); pm[int(a[0])] = a[1] if len(a) > 1 else ''
except Exception: pass
BT, BB = 15.0 - 3, 156.0 - 3     # body top / bottom in trim coords (mm)
doc = pymupdf.open(pdf); out = {}
for i, pg in enumerate(doc, 1):
    ys = []
    for b in pg.get_text('dict')['blocks']:
        x0, y0, x1, y1 = b['bbox']
        if y0 / MM >= BT - 1 and y1 / MM <= BB + .5 and 7 < x0 / MM and x1 / MM < 89: ys.append(y1 / MM)
    for d in pg.get_drawings():
        r = d['rect']
        if r.y0 / MM >= BT - 1 and r.y1 / MM <= BB + .5 and 7 < r.x0 / MM and r.x1 / MM < 89 and r.height / MM < 140: ys.append(r.y1 / MM)
    for im in pg.get_image_info():
        r = pymupdf.Rect(im['bbox'])
        if r.y1 / MM <= BB + .5 and r.y0 / MM >= BT - 1: ys.append(r.y1 / MM)
    f = (max(ys) - BT) / 141 * 100 if ys else 0
    out[i] = (pm.get(i, ''), round(f, 1))
json.dump(out, open('qa/visfill.json', 'w'), indent=0)
low = [(i, c, f) for i, (c, f) in out.items() if f < th]
print(len(low), 'pages under', th)
print(' | '.join(f'{i}:{c} {f}' for i, c, f in low))
