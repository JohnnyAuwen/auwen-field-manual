#!/usr/bin/env python3
"""AUWEN FIELD MANUAL v10 — build script.
   python src/build.py            -> out-pdf/AUWEN-Field-Manual-v10-print.pdf (+bleed) and -reader.pdf (trim)
"""
import os, re, sys, json, html, glob, importlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))
import fm, figs

EDITION = 'v11.2'
DATE = '2026-12-17'
SECTIONS = [  # code, running-head name, tab glyph, title  (first-principles order)
    ('FM', 'Front matter', None, 'Front matter'),
    ('EM', 'Emergency', '救', 'Emergency medicine'),
    ('SV', 'Survival', '生', 'Survival: shelter, water, fire, food'),
    ('CR', 'Craft & power', '工', 'Craft: knots, tools, materials, power, chemistry'),
    ('NV', 'Find & signal', '導', 'Navigation, signals & radio'),
    ('FA', 'Firearms', '銃', 'Firearms & ammunition (reference)'),
    ('CV', 'Measures', '量', 'Measures & conversions'),
    ('MA', 'Math & science', '数', 'Mathematics & science'),
    ('NT', 'Network & IT', '網', 'Network & IT'),
    ('LG', 'Language', '語', 'Language'),
    ('WD', 'World', '界', 'World: maps, dialing, time'),
    ('CO', 'Countries', '国', 'Countries (CIA World Factbook)'),
    ('PH', 'Photography', '写', 'Photography'),
    ('IX', 'Index', None, 'Index & notes'),
]
SEC = {s[0]: s for s in SECTIONS}
TABBED = [s[0] for s in SECTIONS if s[2]]
TAB_TOP, TAB_STEP = 12.0, 12.2   # mm from top of bleed box; 12 tabs, 11.6 mm tall

class Page:
    def __init__(self, sec, code, title='', kick='', body='', see=(), jp='', kind='std', toc=True, opts=None):
        self.sec, self.code, self.title, self.kick, self.body = sec, code, title, kick, body
        self.see, self.jp, self.kind, self.toc, self.opts = list(see), jp, kind, toc, opts or {}
        self.folio = None; self.index_terms = []

def load_fm(path, sec):
    pages = []
    for p in fm.parse(open(path, encoding='utf-8').read()):
        body = fm.render_body(p['lines'], figs.fig)
        pg = Page(sec, p['code'], p['title'], p['kick'], body, p['see'], p['jp'], p['opts'].get('kind', 'std'),
                  p['opts'].get('toc', '1') == '1', p['opts'])
        if 'index' in p['opts']:
            pg.index_terms = [t.strip() for t in p['opts']['index'].split(';') if t.strip()]
        pages.append(pg)
    return pages

# v11 writing-systems block: lowest-value pages cut to stay inside the 320 pp cap (see CHANGELOG v11)
CUT = {'WD-12', 'WD-13', 'LG-29', 'CV-10'}
CUT_LOG = []

def apply_cuts(pages):
    import re as _re
    keep = [p for p in pages if p.code not in CUT]
    remap, nxt = {}, {}
    for p in keep:
        m = _re.match(r'([A-Z]{2})-(\d\d)$', p.code or '')
        if not m: continue
        sec, n = m.group(1), int(m.group(2))
        if sec not in {c[:2] for c in CUT}: continue
        k = nxt.get(sec, 0 if n == 0 else n)
        if n != k: remap[p.code] = f'{sec}-{k:02d}'
        nxt[sec] = k + 1
    pat = _re.compile(r'\b(' + '|'.join(sorted(set(remap) | CUT, key=len, reverse=True)) + r')\b')
    def sub(t):
        if not isinstance(t, str): return t
        def r(m):
            c = m.group(1)
            if c in CUT: CUT_LOG.append(c); return c
            return remap[c]
        return pat.sub(r, t)
    for p in keep:
        if p.code in remap: p.code = remap[p.code]
        p.body = sub(p.body); p.kick = sub(p.kick)
        p.see = [remap.get(c, c) for c in p.see if c not in CUT]
    return keep

def collect():
    import gen
    pages = []
    for code, *_ in SECTIONS:
        pages += gen.section_pages(code, load_fm)
    pages = apply_cuts(pages)
    import gen_index
    return gen_index.pad(pages, Page)

def page_html(pg, n, titles):
    side = 'recto' if n % 2 == 1 else 'verso'
    sec = SEC[pg.sec]
    parts = [f'<section class="pg {side} s-{pg.sec} k-{pg.kind}" id="p{n}" data-code="{pg.code}">']
    if pg.kind == 'raw':
        parts.append(pg.body); parts.append('</section>'); return ''.join(parts)
    if pg.kind == 'notes':
        pg.title = ''
    if pg.sec in TABBED:
        k = TABBED.index(pg.sec)
        parts.append(f'<div class="tab" style="top:{TAB_TOP + k*TAB_STEP:.2f}mm"><span class="tc">{pg.sec}</span><span class="tk">{sec[2]}</span></div>')
    if pg.sec == 'EM':
        parts.append('<div class="edge"></div>')
    parts.append(f'<header class="rh"><span class="sec"><b>{pg.sec}</b>{html.escape(sec[1])}</span><span class="code">{html.escape(pg.code)}</span></header>')
    parts.append('<div class="body">')
    if pg.title:
        jp = f'<span class="jp" lang="ja">{html.escape(pg.jp)}</span>' if pg.jp else ''
        parts.append(f'<h1>{html.escape(pg.title)}{jp}</h1>')
    if pg.kick:
        parts.append(f'<p class="kick">{fm.inline(pg.kick)}</p>')
    parts.append(pg.body)
    parts.append('</div>')
    items, total = [], 0
    for c in pg.see:
        full = f'{c} {titles.get(c, "")}'.strip()
        if total + len(full) + 3 > 48: full = c
        if total + len(full) + 3 > 50: break
        items.append(full); total += len(full) + 3
    refs = html.escape('→ ' + ' · '.join(items)) if items else ''
    if not refs and pg.opts.get('joke'):
        refs = f'<span class="joke">{html.escape(pg.opts["joke"])}</span>'
    parts.append(f'<footer class="rf"><span class="refs">{refs}</span><span class="folio">{n}</span></footer>')
    parts.append('</section>')
    return nf_wrap(''.join(parts))

# Latin-extended / IPA letters missing from IBM Plex Sans Condensed or Plex Serif Italic: set them in Noto Sans
# so they are real glyphs, not base letter + combining mark (glyph_check). Bopomofo tone marks are left to the CJK font.
import re as _re2
_NF = _re2.compile('[^\\s·/,;:()\\[\\]]*(?:[\u01c0-\u01dc\u01e6-\u01f0\u0250-\u02c6\u02c8\u02cc-\u02d8\u02da-\u02ff\u1e00-\u1e9f])+[^\\s·/,;:()\\[\\]]*')
def nf_wrap(html_):
    def txt(m):
        return '>' + _NF.sub(lambda k: '<span class="nf">' + k.group(0) + '</span>', m.group(1)) + '<'
    return _re2.sub(r'>([^<>]+)<', txt, html_)

def build(pages, out_html):
    titles = {p.code: p.title for p in pages if p.code}
    for i, p in enumerate(pages, 1): p.folio = i
    import gen
    gen.finalize(pages)   # fills contents / index pages now that folios are known
    titles = {p.code: p.title for p in pages if p.code}
    body = '\n'.join(page_html(p, i, titles) for i, p in enumerate(pages, 1))
    doc = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>AUWEN Field Manual {EDITION}</title>' \
          f'<link rel="stylesheet" href="style.css"></head><body>{body}</body></html>'
    open(out_html, 'w', encoding='utf-8').write(doc)
    return pages

if __name__ == '__main__':
    pages = collect()
    out_html = os.path.join(ROOT, 'src', 'book.html')
    build(pages, out_html)
    print(len(pages), 'pages ->', out_html)
