"""Render selected pages with WeasyPrint and list the boxes that stick out of the body (x or y)."""
import sys, re, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from weasyprint import HTML
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MM = 96 / 25.4
h = open(os.path.join(ROOT, 'src', 'book.html')).read()
head = h[:h.index('<section class="pg')]
codes = sys.argv[1:]
secs = [m.group(0) for m in re.finditer(r'<section class="pg[^"]*" id="p\d+" data-code="([^"]+)".*?</section>', h, re.S) if m.group(1) in codes]
doc = HTML(string=head + ''.join(secs) + '</body></html>', base_url=os.path.join(ROOT, 'src') + '/').render()
def walk(b):
    yield b
    for c in getattr(b, 'children', []) or []: yield from walk(c)
for code, page in zip(codes, doc.pages):
    body = next(b for b in walk(page._page_box) if getattr(b, 'element_tag', '') == 'div' and 'body' in (b.element.get('class') or '').split())
    right = body.content_box_x() + 75 * MM
    out = []
    for d in walk(body):
        if not hasattr(d, 'position_x'): continue
        try: xr = d.position_x + d.margin_width()
        except Exception: continue
        if xr > right + 0.8:
            el = getattr(d, 'element', None)
            txt = (''.join(el.itertext())[:60] if el is not None else '')
            out.append((round((xr - right) / MM, 1), getattr(d, 'element_tag', ''), (el.get('class') if el is not None else ''), txt))
    print('==', code, len(out))
    seen = set()
    for o in sorted(out, key=lambda t: -t[0])[:6]:
        if o[1:] in seen: continue
        seen.add(o[1:]); print('  ', o)
