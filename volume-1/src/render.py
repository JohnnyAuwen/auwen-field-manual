#!/usr/bin/env python3
"""Render src/book.html -> PDF, check every page for overflow, set print boxes."""
import os, sys, json
from weasyprint import HTML
import pikepdf
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MM = 96 / 25.4  # css px per mm

def walk(box):
    yield box
    for c in getattr(box, 'children', []) or []:
        yield from walk(c)

def check(doc):
    problems = []
    for i, page in enumerate(doc.pages, 1):
        for b in walk(page._page_box):
            el = getattr(b, 'element', None)
            if el is None or b.element_tag != 'div': continue
            cls = el.get('class') or ''
            if 'body' not in cls.split(): continue
            if getattr(b, 'style', None) is None: continue
            top = b.content_box_y(); limit = top + 141 * MM
            right = b.content_box_x() + 75 * MM
            bottom = top; wide = 0
            def walk2(x):
                yield x
                st = getattr(x, 'style', None)
                if x is not b and st is not None and st['overflow'] == 'hidden':
                    return
                for c in getattr(x, 'children', []) or []:
                    yield from walk2(c)
            for d in walk2(b):
                if d is b or not hasattr(d, 'position_y'): continue
                try:
                    yb = d.position_y + d.margin_height(); xr = d.position_x + d.margin_width()
                except Exception: continue
                bottom = max(bottom, yb); wide = max(wide, xr)
            if bottom > limit + 0.5:
                problems.append((i, 'overflow-y', round((bottom - limit) / MM, 1)))
            if wide > right + 0.8:
                problems.append((i, 'overflow-x', round((wide - right) / MM, 1)))
            break
    return problems

if __name__ == '__main__':
    src = os.path.join(ROOT, 'src', 'book.html')
    outdir = os.path.join(ROOT, 'pdf'); os.makedirs(outdir, exist_ok=True)
    doc = HTML(src, base_url=os.path.join(ROOT, 'src') + '/').render()
    probs = check(doc)
    json.dump(probs, open(os.path.join(ROOT, 'qa', 'overflow.json'), 'w'))
    print('pages', len(doc.pages), 'problems', probs[:60])
    raw = os.path.join(outdir, '_raw.pdf')
    doc.write_pdf(raw)
    bleed = 3 * 72 / 25.4
    pdf = pikepdf.open(raw)
    pdf.docinfo['/Title'] = 'AUWEN Field Manual Vol. I v11.3'
    pdf.docinfo['/Author'] = 'Johnny Auwen'
    for p in pdf.pages:
        x0, y0, x1, y1 = [float(v) for v in p.MediaBox]
        p.BleedBox = pikepdf.Array([x0, y0, x1, y1])
        p.TrimBox = pikepdf.Array([x0 + bleed, y0 + bleed, x1 - bleed, y1 - bleed])
    pdf.save(os.path.join(outdir, 'AUWEN-Field-Manual-Vol1-v11.3-print.pdf'))
    for p in pdf.pages:
        p.MediaBox = p.TrimBox; p.CropBox = p.TrimBox
    pdf.save(os.path.join(outdir, 'AUWEN-Field-Manual-Vol1-v11.3.pdf'))
    os.remove(raw)
