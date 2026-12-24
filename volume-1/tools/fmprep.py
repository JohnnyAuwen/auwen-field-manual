"""Prepare FM 21-76 (public domain) figures: flip, find the drawn frame, crop inside it, erase label boxes, vectorize."""
import sys, os, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import vectorize

def load(i):
    im = Image.open(f'refs/fmi/x-{i}.png').convert('L').transpose(Image.FLIP_TOP_BOTTOM)
    a = np.array(im) < 128
    h, w = a.shape
    rows = np.where(a.mean(axis=1) > .6)[0]; cols = np.where(a.mean(axis=0) > .5)[0]
    if len(rows) >= 2 and len(cols) >= 2:
        y0, y1 = rows[0], rows[-1]; x0, x1 = cols[0], cols[-1]
        im = im.crop((x0 + 4, y0 + 4, x1 - 3, y1 - 3))
    return im

def prep(i, out, crop=None, erase=(), scale=5, thr=150):
    im = load(i)
    if crop:
        W, H = im.size; im = im.crop((int(crop[0] * W), int(crop[1] * H), int(crop[2] * W), int(crop[3] * H)))
    dr = ImageDraw.Draw(im); W, H = im.size
    for e in erase: dr.rectangle([e[0] * W, e[1] * H, e[2] * W, e[3] * H], fill=255)
    tmp = '/tmp/_fmprep.png'; im.save(tmp)
    (VW, VH), d = vectorize.trace(tmp, cut=False, scale=scale, thr=thr)
    open(out, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}"><path fill-rule="evenodd" d="{d}"/></svg>')
    return VW, VH

def grid(i, crop=None):
    from PIL import ImageDraw
    im = load(i).convert('RGB')
    if crop:
        W, H = im.size; im = im.crop((int(crop[0] * W), int(crop[1] * H), int(crop[2] * W), int(crop[3] * H)))
    im = im.resize((im.size[0] * 2, im.size[1] * 2)); w, h = im.size; d = ImageDraw.Draw(im)
    for k in range(1, 20):
        c = (255, 0, 0) if k % 2 == 0 else (255, 190, 190)
        d.line([(w * k / 20, 0), (w * k / 20, h)], fill=c); d.line([(0, h * k / 20), (w, h * k / 20)], fill=(0, 0, 255) if k % 2 == 0 else (190, 190, 255))
        if k % 2 == 0: d.text((w * k / 20 + 2, 2), f'.{k//2}', fill='red'); d.text((2, h * k / 20 + 2), f'.{k//2}', fill='blue')
    return im

if __name__ == '__main__':
    if sys.argv[1] == 'grid':
        ims = [grid(i) for i in sys.argv[3:]]
        W = max(im.size[0] for im in ims); H = sum(im.size[1] + 6 for im in ims)
        sh = Image.new('RGB', (W, H), 'white'); y = 0
        for im in ims: sh.paste(im, (0, y)); y += im.size[1] + 6
        sh.save(sys.argv[2])
