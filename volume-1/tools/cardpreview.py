import sys, os, json, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R + '/src'); os.chdir(R + '/src')
import gen_countries as G
from weasyprint import HTML
cs = {c['iso']: c for c in json.load(open('../data/countries.json'))}
isos = sys.argv[1].split(','); out = sys.argv[2]
body = ''
for i in isos:
    x = cs[i]; body += G.card(x)[0]
HTML(string=f'<html><head><link rel="stylesheet" href="style.css"><style>@page{{size:85mm 165mm;margin:5mm}} body{{width:75mm}}</style></head><body>{body}</body></html>', base_url='.').write_pdf('/tmp/cp.pdf')
os.system(f'pdftoppm -r 300 -png -singlefile /tmp/cp.pdf {out}')
