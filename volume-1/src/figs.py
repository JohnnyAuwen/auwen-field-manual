"""Diagrams for the AUWEN Field Manual, drawn as SVG in millimetres on the 3 mm grid.
Ink: black, gray tints of black, Notebook Red."""
import math
K, G1, G2, G3, R, R15 = '#000', '#666', '#bbb', '#e6e6e6', '#D2232A', '#F7D9DA'
FONT = "IBM Plex Sans Condensed"
MONO = "IBM Plex Mono"
REG = {}
def register(name):
    def deco(f): REG[name] = f; return f
    return deco

def svg(w, h, inner, cap=''):
    s = (f'<figure><svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}" '
         f'font-family="{FONT}">{inner}</svg>')
    if cap: s += f'<figcaption>{cap}</figcaption>'
    return s + '</figure>'

def T(x, y, s, size=2.12, fill=K, anchor='start', weight=400, fam=None, italic=False, rot=0, ls=0):
    size = max(float(size), 1.95)
    f = f' font-family="{fam}"' if fam else ''
    st = ' font-style="italic"' if italic else ''
    r = f' transform="rotate({rot} {x} {y})"' if rot else ''
    l = f' letter-spacing="{ls}"' if ls else ''
    s = str(s).replace('&', '&amp;').replace('<', '&lt;')
    return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}"{f}{st}{r}{l}>{s}</text>'

def L(x1, y1, x2, y2, w=0.25, c=K, dash=None, cap='round'):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{w}" stroke-linecap="{cap}"{d}/>'

def P(d, w=0.25, c=K, fill='none', dash=None, join='round', cap='round', extra=''):
    ds = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="{fill}" stroke-linejoin="{join}" stroke-linecap="{cap}"{ds}{extra}/>'

def C(x, y, r, w=0.25, c=K, fill='none'):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" stroke="{c}" stroke-width="{w}" fill="{fill}"/>'

def Rect(x, y, w, h, sw=0.25, c=K, fill='none', rx=0):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx}" stroke="{c}" stroke-width="{sw}" fill="{fill}"/>'

def arrow(x1, y1, x2, y2, w=0.35, c=K, head=1.4):
    a = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - head * math.cos(a - 0.45), y2 - head * math.sin(a - 0.45)
    hx2, hy2 = x2 - head * math.cos(a + 0.45), y2 - head * math.sin(a + 0.45)
    return L(x1, y1, x2, y2, w, c) + f'<path d="M{x2:.2f},{y2:.2f} L{hx1:.2f},{hy1:.2f} L{hx2:.2f},{hy2:.2f} Z" fill="{c}"/>'

def callout(n, x, y, r=1.5, fill=K):
    return C(x, y, r, 0, fill=fill) + T(x, y + 0.75, n, 2.12, '#fff', 'middle', 700, MONO)

def grid(w, h):
    s = ''
    for x in range(0, int(w) + 1, 3): s += L(x, 0, x, h, 0.05, G2)
    for y in range(0, int(h) + 1, 3): s += L(0, y, w, y, 0.05, G2)
    return s

def fig(name, **kw):
    if name not in REG:
        return f'<p class="r">[missing figure {name}]</p>'
    return REG[name](**kw)

import figs_med, figs_field, figs_tech, figs_med2, figs_art, figs_knots, figs_fm, figs_fa  # noqa: E402,F401  (later modules override)
