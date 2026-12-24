"""Cell-border check: every text fragment inside a table cell must lie within the cell's border box.
Usage: python tools/cell_check.py  (renders src/book.html; writes qa/cells.json)."""
import json, os, sys
from weasyprint import HTML
from weasyprint.layout import boxes as _b
from weasyprint.formatting_structure import boxes as B
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MM = 96 / 25.4
doc = HTML(os.path.join(ROOT, 'src', 'book.html'), base_url=os.path.join(ROOT, 'src') + '/').render()
hits = []
def walk(x):
    yield x
    for c in getattr(x, 'children', []) or []:
        yield from walk(c)
for pno, pg in enumerate(doc.pages, 1):
    for cell in walk(pg._page_box):
        if not isinstance(cell, B.TableCellBox): continue
        L = cell.border_box_x(); R = L + cell.border_width()
        T = cell.border_box_y(); Bt = T + cell.border_height()
        clip = cell.style['overflow'] == 'hidden'
        for t in walk(cell):
            if not isinstance(t, B.TextBox) or not t.text.strip(): continue
            x0 = t.position_x; x1 = x0 + t.width
            over = max(L - x0, x1 - R)
            if over > 0.3:
                hits.append({'page': pno, 'text': t.text[:40], 'over_mm': round(over / MM, 2), 'clipped': clip})
json.dump(hits, open(os.path.join(ROOT, 'qa', 'cells.json'), 'w'), ensure_ascii=False, indent=1)
print(len(hits), 'cell hits;', sum(1 for h in hits if h['clipped']), 'clipped')
for h in hits[:60]: print(h)
