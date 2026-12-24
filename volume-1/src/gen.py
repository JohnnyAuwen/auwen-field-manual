"""Section assembly + generated pages (contents, openers, index, notes)."""
import os, glob, html, re, json
import build
ROOT = build.ROOT
def section_pages(code, load_fm):
    pages = []
    f = os.path.join(ROOT, 'content', f'{code.lower()}.fm')
    if os.path.exists(f):
        pages += load_fm(f, code)
    import gen_sv; pages = gen_sv.apply(pages)
    mod = {'LG': 'gen_lang', 'CO': 'gen_countries', 'WD': 'gen_world', 'FM': 'gen_front', 'IX': 'gen_index'}.get(code)
    if mod:
        try:
            m = __import__(mod)
            pages = m.pages(pages, build.Page)
        except ImportError:
            pass
    return pages
def finalize(pages):
    for p in pages:
        if callable(getattr(p, 'late', None)):
            p.late(pages)
