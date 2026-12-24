"""Prepress for the -print PDF: Notebook Red (#D2232A) and its 15 % tint -> Separation spot 'NotebookRed'
(alternate CMYK 0/95/85/0); neutral greys (r=g=b) -> DeviceGray K-only (as CMYK 0/0/0/k);
pure-grayscale DeviceRGB raster images -> 8-bit DeviceGray (K-only).
Other colours (CO flags) are left in RGB. Usage: prepress.py in.pdf out.pdf"""
import sys, collections, zlib
import pikepdf
from pikepdf import Name, Array, Dictionary, Operator
from PIL import Image
RED = (0.824, 0.137, 0.165); TINT = (0.969, 0.851, 0.855)
src, dst = sys.argv[1], sys.argv[2]
pdf = pikepdf.open(src)
fn = pdf.make_indirect(Dictionary(FunctionType=2, Domain=Array([0, 1]), C0=Array([0, 0, 0, 0]), C1=Array([0, .95, .85, 0]), N=1))
SEP = pdf.make_indirect(Array([Name('/Separation'), Name('/NotebookRed'), Name('/DeviceCMYK'), fn]))
stats = collections.Counter(); done = set(); done_img = set()
def close(a, b): return all(abs(x - y) < 0.004 for x, y in zip(a, b))

def fix_image(x):
    if x.objgen in done_img and x.objgen != (0, 0): return
    done_img.add(x.objgen)
    stats['raster images'] += 1
    cs = x.get('/ColorSpace')
    if cs != Name('/DeviceRGB'):
        return
    try:
        pim = pikepdf.PdfImage(x)
        pil = pim.as_pil_image()
        if pil.mode != 'RGB':
            return
        # Check if pure grayscale (R == G == B for every pixel)
        r, g, b = pil.split()
        if r.tobytes() == g.tobytes() == b.tobytes():
            raw = r.tobytes()
            x.write(zlib.compress(raw), filter=Name('/FlateDecode'))
            x['/ColorSpace'] = Name('/DeviceGray')
            x['/BitsPerComponent'] = 8
            if '/DecodeParms' in x:
                del x['/DecodeParms']
            stats['rgb_img->gray'] += 1
    except Exception as e:
        stats['img_err'] += 1

def fix(obj):
    if obj.objgen in done and obj.objgen != (0, 0): return
    done.add(obj.objgen)
    res = obj.get('/Resources')
    if res is None:
        res = obj.Resources = Dictionary()
    out = []
    for operands, op in pikepdf.parse_content_stream(obj if isinstance(obj, pikepdf.Stream) else pikepdf.Page(obj)):
        o = str(op)
        if o in ('rg', 'RG') and len(operands) == 3:
            v = tuple(float(x) for x in operands); fill = o == 'rg'
            if close(v, RED) or close(v, TINT):
                t = 1.0 if close(v, RED) else 0.15
                out.append(([Name('/CSNRed')], Operator('cs' if fill else 'CS')))
                out.append(([t], Operator('scn' if fill else 'SCN'))); stats['spot'] += 1; continue
            if abs(v[0] - v[1]) < 0.002 and abs(v[1] - v[2]) < 0.002:
                out.append(([0, 0, 0, round(1 - v[0], 4)], Operator('k' if fill else 'K'))); stats['grey->K'] += 1; continue
            stats['rgb kept'] += 1
        out.append((operands, op))
    data = pikepdf.unparse_content_stream(out)
    if isinstance(obj, pikepdf.Stream): obj.write(data)
    else: obj.Contents.write(data)
    cs = res.get('/ColorSpace')
    if cs is None: res.ColorSpace = cs = Dictionary()
    cs['/CSNRed'] = SEP
    for n, x in (res.get('/XObject') or {}).items():
        if x.get('/Subtype') == '/Form': fix(x)
        elif x.get('/Subtype') == '/Image': fix_image(x)
    for n, x in (res.get('/Pattern') or {}).items():
        if x.get('/PatternType') == 1: fix(x)
for p in pdf.pages:
    p.contents_coalesce()
    fix(p.obj)
pdf.save(dst)
print(dict(stats))
