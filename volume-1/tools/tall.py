"""Render page codes unclipped (tall) for trimming: tall.py CODE... -> /tmp/tall-CODE.png"""
import re, subprocess, sys, os
from weasyprint import HTML
ROOT = os.path.join(os.path.dirname(__file__), '..')
h = open(os.path.join(ROOT, 'src/book.html')).read(); head = h[:h.index('<body>') + 6]
for c in sys.argv[1:]:
    sec = re.search(r'<section class="pg [^"]*" id="p\d+" data-code="%s".*?</section>' % c, h, re.S).group(0)
    css = '<style>@page{size:101mm 280mm} .pg{height:280mm!important} .body{height:auto!important} .rf{display:none}</style>'
    HTML(string=head + css + sec + '</body></html>', base_url=os.path.join(ROOT, 'src') + '/').write_pdf(f'/tmp/tall-{c}.pdf')
    subprocess.run(['pdftoppm', '-r', os.environ.get('DPI', '120'), '-singlefile', '-png', f'/tmp/tall-{c}.pdf', f'/tmp/tall-{c}'])
