"""Render selected page codes at real size to /tmp/pp-CODE.png (150 dpi). Usage: pagepng.py CODE..."""
import sys, os, re, subprocess
from weasyprint import HTML
ROOT = os.path.join(os.path.dirname(__file__), '..')
h = open(os.path.join(ROOT, 'src', 'book.html'), encoding='utf-8').read()
head = h[:h.index('<body>') + 6]
secs = dict((c, s) for s, c in re.findall(r'(<section class="pg [^"]*" id="p\d+" data-code="([^"]*)".*?</section>)', h, flags=re.S))
for code in sys.argv[1:]:
    HTML(string=head + secs[code] + '</body></html>', base_url=os.path.join(ROOT, 'src') + '/').write_pdf(f'/tmp/pp-{code}.pdf')
    subprocess.run(['pdftoppm', '-r', os.environ.get('DPI', '150'), '-singlefile', '-png', f'/tmp/pp-{code}.pdf', f'/tmp/pp-{code}'])
    print(f'/tmp/pp-{code}.png')
