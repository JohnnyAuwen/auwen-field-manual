"""Vectorize PD engravings (Verrill 1912) with potrace: upscale, threshold, trace; drop the printed caption."""
import sys, os, potrace, numpy as np
from PIL import Image

def caption_cut(a):
    rows = a.any(axis=1)
    ys = np.where(rows)[0]
    if len(ys) == 0: return a.shape[0]
    # find last blank band of >=4 rows above the final ink block
    h = a.shape[0]; y = ys[-1]
    while y > 0 and rows[y]: y -= 1         # bottom ink block (caption)
    blk_top = y
    gap = 0
    while y > 0 and not rows[y]: y -= 1; gap += 1
    if gap >= 3 and (h - blk_top) < h * 0.22: return blk_top
    return h

def trace(src, cut=True, scale=4, thr=150, crop=None, erase=()):
    im = Image.open(src).convert('L')
    if erase:
        from PIL import ImageDraw
        dr = ImageDraw.Draw(im); iw, ih = im.size
        for e in erase: dr.rectangle([e[0] * iw, e[1] * ih, e[2] * iw, e[3] * ih], fill=255)
    if crop: im = im.crop(crop)
    a0 = np.array(im) < thr
    if cut:
        c = caption_cut(a0); im = im.crop((0, 0, im.size[0], c)); a0 = a0[:c]
    ys, xs = np.where(a0)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    im = im.crop((max(0, x0 - 2), max(0, y0 - 2), min(im.size[0], x1 + 2), min(im.size[1], y1 + 2)))
    w, h = im.size
    big = im.resize((w * scale, h * scale), Image.LANCZOS)
    a = np.array(big) < thr
    bm = potrace.Bitmap(~a)
    pl = bm.trace(turdsize=8, alphamax=1.0, opticurve=True, opttolerance=0.25)
    parts = []
    for c in pl:
        s = c.start_point; d = f'M{s.x:.1f},{s.y:.1f}'
        for seg in c.segments:
            if seg.is_corner: d += f'L{seg.c.x:.1f},{seg.c.y:.1f}L{seg.end_point.x:.1f},{seg.end_point.y:.1f}'
            else: d += f'C{seg.c1.x:.1f},{seg.c1.y:.1f} {seg.c2.x:.1f},{seg.c2.y:.1f} {seg.end_point.x:.1f},{seg.end_point.y:.1f}'
        parts.append(d + 'Z')
    return (w * scale, h * scale), ' '.join(parts)

if __name__ == '__main__':
    out = sys.argv[1]
    for spec in sys.argv[2:]:
        name, src = spec.split('=')
        crop = None; erase = []
        if '#' in src:
            src, es = src.split('#')
            erase = [[float(v) for v in e.split(',')] for e in es.split(';')]
        if '@' in src:
            src, fr = src.split('@'); f = [float(v) for v in fr.split(',')]
            iw, ih = Image.open(src).size; crop = (int(f[0] * iw), int(f[1] * ih), int(f[2] * iw), int(f[3] * ih))
        (W, H), d = trace(src, cut=crop is None, crop=crop, erase=erase)
        open(os.path.join(out, name + '.svg'), 'w').write(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><path fill-rule="evenodd" d="{d}"/></svg>')
        print(name, W, H, len(d))
