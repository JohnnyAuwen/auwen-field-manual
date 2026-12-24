import sys, os, subprocess, re, glob
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
import figs
from weasyprint import HTML
dpi = 400
for f in glob.glob('/tmp/figprev-*.png'): os.remove(f)
for n in sys.argv[1:]:
    s = figs.fig(n)
    m = re.search(r'height="([\d.]+)mm"', s)
    if os.environ.get('GRID'):
        g = ''.join(f'<line x1="{x}" y1="0" x2="{x}" y2="200" stroke="#0af" stroke-width="{.12 if x%10 else .25}"/>' for x in range(0, 80, 5))
        g += ''.join(f'<line x1="0" y1="{y}" x2="80" y2="{y}" stroke="#0af" stroke-width="{.12 if y%10 else .25}"/>' for y in range(0, 200, 5))
        s = s.replace('</svg></figure>', g + '</svg></figure>')
    h = float(m.group(1)) + 2
    html = f'<html><head><style>@page{{size:77mm {h}mm;margin:1mm}} body{{margin:0}} figure{{margin:0}}</style></head><body>{s}</body></html>'
    HTML(string=html).write_pdf(f'/tmp/fp_{n}.pdf')
    subprocess.run(['pdftoppm', '-r', str(dpi), '-png', '-singlefile', f'/tmp/fp_{n}.pdf', f'/tmp/figprev-{n}'])
print(sorted(glob.glob('/tmp/figprev-*.png')))
