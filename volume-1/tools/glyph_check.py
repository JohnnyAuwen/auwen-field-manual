"""Missing-glyph check over a rendered PDF. Two independent tests, zero allowed:
 A) .notdef: any rendered char whose glyph id is 0 in the font actually used (PyMuPDF texttrace).
 B) coverage: every char (incl. ligature/cluster members, gid -1) must be in the cmap of the
    source font family that the PDF says was used (fontTools, via fontconfig file list).
Usage: glyph_check.py PDF [report.md]"""
import sys, re, unicodedata, subprocess, collections, pymupdf
from fontTools.ttLib import TTFont, TTCollection
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
import os, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fam = collections.defaultdict(set); full = {}
def index(f, prefer):
    try:
        fonts = TTCollection(f).fonts if f.lower().endswith(('.ttc', '.otc')) else [TTFont(f, lazy=True)]
    except Exception: return
    for t in fonts:
        nm = t['name']
        for i in (4, 6):
            v = nm.getDebugName(i)
            if v and (prefer or norm(v) not in full): full[norm(v)] = {f}
        for i in (1, 16):
            v = nm.getDebugName(i)
            if v: fam[norm(v)].add(f)
# the book's own vendored fonts win over system copies (they are what WeasyPrint embeds)
for f in subprocess.run(['fc-list', '--format', '%{file}\n'], capture_output=True, text=True).stdout.splitlines(): index(f, False)
for f in glob.glob(os.path.join(ROOT, 'vendor', 'fonts', '*')): index(f, True)
_cm = {}
def cmap_of(files):
    key = tuple(sorted(files))
    if key not in _cm:
        s = set()
        for f in files:
            try:
                fonts = TTCollection(f).fonts if f.lower().endswith(('.ttc', '.otc')) else [TTFont(f, lazy=True)]
                for t in fonts: s |= set(t.getBestCmap() or {})
            except Exception as e: print('warn', f, e)
        _cm[key] = s
    return _cm[key]
def files_for(pdfname):
    base = pdfname.split(',')[0].split('+')[-1]
    toks = base.split('-')
    if norm(base) in full: return full[norm(base)]
    if norm(base) + 'regular' in full: return full[norm(base) + 'regular']
    for k in range(len(toks), 0, -1):
        n = norm(''.join(toks[:k]))
        if n in fam: return fam[n]
    return None
IGN = {9, 10, 13, 32, 160, 0xad, 0x200b, 0x200c, 0x200d, 0xfffd}
doc = pymupdf.open(sys.argv[1]); A = collections.defaultdict(set); B = collections.defaultdict(set); U = collections.defaultdict(set); C = collections.defaultdict(set); n = 0
for pno, page in enumerate(doc, 1):
    for sp in page.get_texttrace():
        fs = files_for(sp['font'])
        for ch in sp['chars']:
            u, gid = ch[0], ch[1]
            if u in IGN or u < 0: continue
            n += 1
            if gid == 0: A[(u, sp['font'])].add(pno)
            if fs is None: U[sp['font']].add(pno)
            elif u not in cmap_of(fs):
                d = unicodedata.normalize('NFD', chr(u))
                if len(d) > 1 and all(ord(c) in cmap_of(fs) for c in d): C[(u, sp['font'])].add(pno)
                else: B[(u, sp['font'])].add(pno)
out = [f'# Glyph check: {sys.argv[1]}', f'{n} rendered characters on {len(doc)} pages.', '',
       f'A) .notdef (gid 0): {sum(len(v) for v in A.values())} char·page hits']
out += [f'- U+{u:04X} {chr(u)} in {f}: pages {sorted(p)}' for (u, f), p in sorted(A.items())]
out += ['', f'B) char not in the cmap of the font used: {len(B)} distinct']
out += [f'- U+{u:04X} {chr(u)} in {f}: pages {sorted(p)[:15]}' for (u, f), p in sorted(B.items())]
out += ['', f'OK via decomposition (base + combining mark both in font, HarfBuzz composes): {len(C)} distinct']
out += [f'- U+{u:04X} {chr(u)} = {" + ".join("U+%04X" % ord(c) for c in unicodedata.normalize("NFD", chr(u)))} in {f}: pages {sorted(p)[:15]}' for (u, f), p in sorted(C.items())]
out += ['', f'Unmapped PDF font names (not checked by B): {dict((k, sorted(v)[:5]) for k, v in U.items())}']
print('\n'.join(out))
if len(sys.argv) > 2: open(sys.argv[2], 'w').write('\n'.join(out) + '\n')
sys.exit(1 if A or B else 0)
