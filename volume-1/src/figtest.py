import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import figs
from weasyprint import HTML
names = sys.argv[1:]
body = ''.join(f'<div style="margin:3mm;border:0.2pt solid #ccc;width:75mm">{figs.fig(n, **({"debug": "1"} if os.environ.get("DBG") else {}))}</div>' for n in names)
html = f'<html><head><link rel="stylesheet" href="fonts.css"><style>@page{{size:85mm {int(os.environ.get("H","150"))*len(names)}mm;margin:0}} body{{margin:0}} figure{{margin:0}}</style></head><body>{body}</body></html>'
HTML(string=html, base_url=os.path.dirname(os.path.abspath(__file__)) + '/').write_pdf('/tmp/figtest.pdf')
out=os.environ.get('OUT','/tmp/figtest'); os.system(f'pdftoppm -r 300 -png -singlefile /tmp/figtest.pdf {out}')
