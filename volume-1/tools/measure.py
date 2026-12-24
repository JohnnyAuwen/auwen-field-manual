"""Measure natural content height of pages (by code) with an unclipped tall page. Usage: measure.py CODE... (or ALL)
Prints code, needed mm, limit 141, fill % and overflow."""
import sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from weasyprint import HTML
ROOT = os.path.join(os.path.dirname(__file__), '..')
h = open(os.path.join(ROOT, 'src', 'book.html'), encoding='utf-8').read()
head = h[:h.index('<body>') + 6]
secs = re.findall(r'(<section class="pg [^"]*" id="p\d+" data-code="([^"]*)".*?</section>)', h, flags=re.S)
want = sys.argv[1:]
sel = [(s, c) for s, c in secs if ('ALL' in want or c in want or any(c.startswith(w.rstrip('*')) for w in want if w.endswith('*')))]
css = ('<style>@page{size:101mm 600mm} .pg{height:600mm!important} .body{height:auto!important}</style>')
MM = 96 / 25.4
doc = HTML(string=head + css + ''.join(s for s, _ in sel) + '</body></html>', base_url=os.path.join(ROOT, 'src') + '/').render()
def walk(b):
    yield b
    for c in getattr(b, 'children', []) or []: yield from walk(c)
for (s, code), page in zip(sel, doc.pages):
    for b in walk(page._page_box):
        el = getattr(b, 'element', None)
        if el is None or getattr(b, 'element_tag', '') != 'div' or 'body' not in (el.get('class') or '').split(): continue
        top = b.content_box_y(); bottom = top
        for d in walk(b):
            if d is b or not hasattr(d, 'position_y'): continue
            try: bottom = max(bottom, d.position_y + d.margin_height())
            except Exception: pass
        need = (bottom - top) / MM
        print(f'{code:8s} {need:6.1f} mm  fill {need/141*100:5.1f}%  {"OVER +%.1f" % (need-141) if need > 141.4 else ""}')
        break
