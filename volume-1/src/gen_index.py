"""IX section: index from page index terms, dot-grid notes to the signature, colophon."""
import html, re, build, os
build.os = os
E = html.escape
TARGET_MULT = 32

def _terms(pages):
    terms = {}
    for p in pages:
        if p.sec == 'IX' or p.kind == 'cards': continue
        ts = p.index_terms or [t.strip() for t in p.opts.get('index', '').split(';') if t.strip()]
        for t in ts:
            k = t.strip()
            if not k: continue
            k = k[0].upper() + k[1:]
            terms.setdefault(k, []).append(p)
    cards = [p for p in pages if p.kind == 'cards']
    if cards: terms.setdefault('Countries A–Z', []).append(cards[0])
    return sorted(terms.items(), key=lambda kv: (re.sub(r'[^a-z0-9]', '', kv[0].lower()) or kv[0].lower(), kv[0]))

# v11: run-in index (entries flow like a paragraph, sub-entries with the same first word are merged) so the index fits 6 pp.
COLS = 3
IX_FS, IX_LH = 6.0, 2.4
ROWS = 56
COLW = (75 - 2 * 2) / 3           # mm
from PIL import ImageFont
_F = {}
def _w(t, mono=False):
    k = 'm' if mono else 's'
    if k not in _F:
        _F[k] = ImageFont.truetype(build.os.path.join(build.ROOT, 'vendor', 'fonts', 'IBMPlexMono-Medium.ttf' if mono else 'IBMPlexSansCondensed-Regular.ttf'), 200)
    return _F[k].getlength(t) / 200 * IX_FS * 25.4 / 72      # mm

def _first(k): return re.split(r'[\s,:]', k.strip())[0].lower()

def _entries(terms, folio):
    """merge consecutive terms that share a first word: 'Chlorine 78; solution 79' -> [(letter, term-html, folio-html, plain width)]"""
    out, i = [], 0
    def fl(ps):
        fs = sorted({folio(p) for p in ps})
        return ', '.join(map(str, fs[:4])) + (' …' if len(fs) > 4 else '')
    cw = COLW * 0.97
    while i < len(terms):
        head, hp = terms[i]
        parts = [(head, fl(hp))]
        j = i + 1
        def width(ps):
            m = []
            for t, n in ps:
                if m and m[-1][1] == n: m[-1] = (m[-1][0] + ', ' + t, n)
                else: m.append((t, n))
            return m, sum(_w(t + ' ') + _w(n, True) for t, n in m) + _w('; ') * (len(m) - 1)
        while j < len(terms) and _first(terms[j][0]) == _first(head) and len(head.split()) <= 3 and len(parts) < 4:
            k, ps = terms[j]
            sub = k[len(head):].lstrip(' ,:') if k.lower().startswith(head.lower()) and len(k) > len(head) else k
            if width(parts + [(sub, fl(ps))])[1] > cw: break
            parts.append((sub, fl(ps))); j += 1
        merged, w = width(parts)
        txt = '; '.join(f'{E(t)} <span>{n}</span>' for t, n in merged)
        out.append((head[0].upper(), txt, w))
        i = j
    return out

def _chunk(entries):
    """greedy line packing. Each column is a list of ('L', letter) | ('R', [entry html, ...], extra_lines).
    Every packed line is rendered as its own nowrap block, so what is simulated is what is printed."""
    sep = _w("\u2009· ")
    cw = COLW * 0.97
    pages_, cols = [], []
    st = {'cur': [], 'line': 0.0, 'x': 0.0, 'row': None}
    def new_col():
        nonlocal cols
        cols.append(st['cur']); st.update(cur=[], line=0.0, x=0.0, row=None)
        if len(cols) == COLS: pages_.append(cols); cols = []
    last = None
    for L, h, w0 in entries:
        head = L.isalpha() and L != last
        for attempt in (0, 1):
            w = w0 + (5.8 if head else 0)        # run-in letter label on the first line of each letter / column
            wide = w > cw
            extra = int(w // cw) if wide else 0
            fresh = head or wide or st['row'] is None or st['x'] + sep + w > cw or attempt
            cost = (0.2 if head else 0) + ((1 + extra) if fresh else 0)
            if st['line'] + cost <= ROWS or attempt: break
            new_col(); head = L.isalpha()
        if head: st['cur'].append(('L', L)); st['row'] = None
        if fresh or st['row'] is None:
            st['row'] = ['R', [h], extra, wide]; st['cur'].append(st['row']); st['x'] = w - extra * cw if not wide else cw
            st['line'] += cost
        else:
            st['row'][1].append(h); st['x'] += sep + w
        last = L
    if st['cur']: cols.append(st['cur'])
    if cols: pages_.append(cols)
    return pages_

class IndexFill:
    def __init__(self, pg, cols): self.pg, self.cols = pg, cols
    def __call__(self, pages):
        h = ['<div class="cols2 c3 ix">']
        for col in self.cols:
            h.append('<div>'); pend = None
            for it in col:
                if it[0] == 'L': pend = it[1]; continue
                else:
                    body = '<i>\u2009·</i> '.join(f'<span class="ixe">{x}</span>' for x in it[1])
                    lab = f'<b class="ixl">{pend}</b>' if pend else ''
                    h.append(f'<div class="il{" wr" if it[3] else ""}{" hd" if pend else ""}">{lab}{body}</div>'); pend = None
            h.append('</div>')
        h.append('</div>')
        self.pg.body = ''.join(h)

def notes_page(Page, i):
    dots = ''.join(f'<circle cx="{x}" cy="{y}" r=".22" fill="#9a9a9a"/>' for x in range(0, 76, 3) for y in range(0, 142, 3))
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="75mm" height="141mm" viewBox="-0.5 -0.5 76 142" class="dotgrid">{dots}</svg>'
    p = Page('IX', 'NOTES', '', '', svg, kind='notes', opts={})
    p.toc = False
    return p

def colophon(Page):
    body = ('<div class="colo"><p class="big">AUWEN FIELD MANUAL · VOLUME I · v11.2</p>'
            '<p>Volume I, edition v11.2, 17 December 2026. 320 pages, 160 leaves, in 10 sewn sections of 32. Set in IBM Plex Sans, Sans Condensed, Mono and Serif, '
            'with Plex JP, KR, Arabic, Devanagari, Thai and Hebrew, and Noto for Traditional Chinese, Bengali, Khmer, Coptic, Tamil, Ethiopic, Armenian, Georgian, runes, Ogham, braille and IPA. '
            'Black plus one spot colour, Notebook Red; greys are tints of black; flags print in colour.</p>'
            '<table class="cond"><caption>SPECIFICATION</caption><tbody>'
            '<tr><td>trim</td><td>95 × 165 mm · 3 mm bleed · 3 mm grid · body 75 × 141 mm</td></tr>'
            '<tr><td>binding</td><td>section-sewn, exposed spine (lies flat); 12 staggered edge tabs, EM bleeds red</td></tr>'
            '<tr><td>paper</td><td>thin opaque ≈ 50 g/m², ≈ 0.060 mm a leaf; or 70 g/m² uncoated offset, ≈ 0.091 mm</td></tr>'
            '<tr><td>spine</td><td>160 leaves: <b>≈ 9.6 mm</b> on 50 g/m² · <b>≈ 14.6 mm</b> on 70 g/m², + ≈ 0.5 mm thread</td></tr>'
            '<tr><td>weight</td><td>paper ≈ 125 g / 176 g; with cover ≈ 137 g / 188 g</td></tr>'
            '<tr><td>cover</td><td>water-resistant synthetic or laminated 300 g/m² board, flaps optional</td></tr></tbody></table>'
            '<table class="cond"><caption>ART & EDITIONS</caption><tbody>'
            '<tr><td>FM 21-76</td><td>US Army <i>Survival</i> (1992), PD: shelters, fire, traps, signals</td></tr>'
            '<tr><td>MD0532</td><td>US Army AMEDD, PD: CPR, choking, airway</td></tr>'
            '<tr><td>Verrill</td><td><i>Knots, Splices and Rope Work</i> (1912), PD: knot cards</td></tr>'
            '<tr><td>CC0 · drawn</td><td>Wikimedia Commons figures; tourniquet, cartridges, litter; Natural Earth maps</td></tr>'
            '<tr><td>editions</td><td>v08 208 pp · v09.1 224 · v10 256 · <b>v11.2 320</b> (see CHANGELOG)</td></tr></tbody></table>'
            '<p class="note">Caliper assumed: 60 µm, Tomoegawa\'s stated thickness for 52 g/m² Tomoe River; 70 g/m² × bulk 1.3 = 91 µm (uncoated offset rule of thumb). Bulky 70 g/m² book wove would give ≈ 20 mm. The printer\'s blank dummy decides.</p>'
            '<p class="note"><span class="r">†</span> = approximate or not independently verified. Every derived table is computed from its formula by the build scripts.</p>'
            '<div class="ice"><div class="il">YOUR CORRECTIONS · PAGE / WHAT / SOURCE</div><div class="iw"></div><div class="iw"></div><div class="iw"></div><div class="iw"></div></div>'
            '<p class="quip">Share and Enjoy.</p></div>')
    p = Page('IX', 'IX-Z', 'COLOPHON', '', body, opts={'joke': 'So long, and thanks for all the fish.'})
    return p

def pages(existing, Page):
    return existing

def pad(pages, Page):
    """Insert dot-grid notes so the total is a multiple of TARGET_MULT (colophon last)."""
    col = colophon(Page)
    folio = lambda p: pages.index(p) + 1
    chunks = _chunk(_entries(_terms(pages), folio))
    idx = []
    for i, cols in enumerate(chunks):
        p = Page('IX', f'IX-{i+1:02d}', 'INDEX' if i == 0 else f'INDEX ({i+1}/{len(chunks)})', '', '', opts={})
        p.late = IndexFill(p, cols)
        idx.append(p)
    pages = pages + idx
    n = len(pages) + 1
    target = ((n + TARGET_MULT - 1) // TARGET_MULT) * TARGET_MULT
    notes = [notes_page(Page, i + 1) for i in range(target - n)]
    for k, p in enumerate(notes):
        p.title = ''
    return pages + notes + [col]
