#!/usr/bin/env python3
"""Comprehensive commercial-printer prepress audit for AUWEN Field Manual PDFs."""
import sys, collections
import pymupdf as fitz
import pikepdf

pdf_path = sys.argv[1]
doc = fitz.open(pdf_path)
print(f"PDF: {pdf_path}")
print(f"Page count: {len(doc)}")

# 1. PDF Boxes
boxes = collections.Counter()
for p in doc:
    mb = tuple(round(x * 25.4 / 72, 2) for x in p.mediabox)
    tb = tuple(round(x * 25.4 / 72, 2) for x in p.trimbox)
    bb = tuple(round(x * 25.4 / 72, 2) for x in p.bleedbox)
    cb = tuple(round(x * 25.4 / 72, 2) for x in p.cropbox)
    boxes[(mb, tb, bb, cb)] += 1
print("\n--- PDF Boxes (mm) ---")
for (mb, tb, bb, cb), v in boxes.items():
    print(f"  count={v}:")
    print(f"    MediaBox: {mb} ({round(mb[2]-mb[0],2)} x {round(mb[3]-mb[1],2)} mm)")
    print(f"    TrimBox:  {tb} ({round(tb[2]-tb[0],2)} x {round(tb[3]-tb[1],2)} mm)")
    print(f"    BleedBox: {bb} ({round(bb[2]-bb[0],2)} x {round(bb[3]-bb[1],2)} mm)")
    print(f"    CropBox:  {cb} ({round(cb[2]-cb[0],2)} x {round(cb[3]-cb[1],2)} mm)")

# 2. Bleed extension check
bleed_pages = []
bleed_details = []
for i, p in enumerate(doc):
    tb = p.trimbox
    mb = p.mediabox
    max_ext = 0.0
    for d in p.get_drawings():
        r = d["rect"]
        # ignore full-page white backgrounds if any, or check fill
        fill = d.get("fill")
        if fill == (1.0, 1.0, 1.0) or fill == (0.0, 0.0, 0.0, 0.0):
            continue
        ext = max(tb.x0 - r.x0, tb.y0 - r.y0, r.x1 - tb.x1, r.y1 - tb.y1)
        if ext > 0.5:
            max_ext = max(max_ext, ext)
    if max_ext > 0.5:
        bleed_pages.append(i + 1)
        if len(bleed_details) < 10:
            bleed_details.append((i + 1, round(max_ext * 25.4 / 72, 2)))
print(f"\n--- Bleed Extension ---")
print(f"Pages with non-white vector drawings extending >0.5pt past TrimBox: {len(bleed_pages)}")
print(f"Sample (page, max_bleed_mm): {bleed_details}")
no_bleed = [i+1 for i in range(len(doc)) if (i+1) not in bleed_pages]
print(f"Pages WITHOUT drawings extending past TrimBox ({len(no_bleed)}): {no_bleed[:30]}")

# 3. Raster Images & Effective DPI
img_info = []
for i, p in enumerate(doc):
    for img in p.get_images(full=True):
        xref = img[0]
        w, h = img[2], img[3]
        cs = img[5]
        for r in p.get_image_rects(xref):
            dpi_x = w / (r.width / 72.0) if r.width > 0 else 0
            dpi_y = h / (r.height / 72.0) if r.height > 0 else 0
            img_info.append((i + 1, xref, w, h, round(dpi_x, 1), round(dpi_y, 1), cs, round(r.width*25.4/72,1), round(r.height*25.4/72,1)))
print(f"\n--- Raster Images ({len(img_info)} placements) ---")
for x in img_info:
    print(f"  p.{x[0]}: xref={x[1]} {x[2]}x{x[3]}px, effDPI={x[4]}x{x[5]}, cs={x[6]}, size={x[7]}x{x[8]}mm")

# 4. Color Spaces & Inks per page
pk = pikepdf.open(pdf_path)
rgb_pages = {}
non_k_cmyk_pages = {}
spot_pages = set()
img_pages = {}

def scan_stream(obj, page_num, seen):
    if obj.objgen in seen and obj.objgen != (0,0): return
    seen.add(obj.objgen)
    res = obj.get('/Resources') or {}
    for operands, op in pikepdf.parse_content_stream(obj if isinstance(obj, pikepdf.Stream) else pikepdf.Page(obj)):
        o = str(op)
        if o in ('rg', 'RG') and len(operands) == 3:
            v = tuple(round(float(x), 3) for x in operands)
            rgb_pages.setdefault(page_num, set()).add(v)
        elif o in ('k', 'K') and len(operands) == 4:
            v = tuple(round(float(x), 3) for x in operands)
            if v[0] > 0.001 or v[1] > 0.001 or v[2] > 0.001:
                non_k_cmyk_pages.setdefault(page_num, set()).add(v)
        elif o in ('cs', 'CS') and len(operands) == 1:
            if str(operands[0]) == '/CSNRed':
                spot_pages.add(page_num)
    for n, x in (res.get('/XObject') or {}).items():
        if x.get('/Subtype') == '/Form':
            scan_stream(x, page_num, seen)
        elif x.get('/Subtype') == '/Image':
            cs = str(x.get('/ColorSpace'))
            img_pages.setdefault(page_num, set()).add(cs)
    for n, x in (res.get('/Pattern') or {}).items():
        if x.get('/PatternType') == 1:
            scan_stream(x, page_num, seen)

for idx, p in enumerate(pk.pages):
    scan_stream(p.obj, idx + 1, set())

print(f"\n--- Color Spaces & Inks ---")
print(f"Spot NotebookRed pages: {len(spot_pages)}")
print(f"Non-K CMYK operator pages: {len(non_k_cmyk_pages)}")
print(f"RGB vector operator pages: {len(rgb_pages)}")
print(f"RGB vector page list: {sorted(rgb_pages.keys())}")
near_grey = {pg: [c for c in cols if max(c)-min(c) < 0.02] for pg, cols in rgb_pages.items()}
near_grey = {k: v for k, v in near_grey.items() if v}
print(f"Near-grey RGB remaining (max-min < 0.02): {near_grey}")

color_img_pages = {pg for pg, css in img_pages.items() if any('RGB' in c or 'CMYK' in c for c in css)}
all_4color_pages = sorted(set(rgb_pages.keys()) | set(non_k_cmyk_pages.keys()) | color_img_pages)
print(f"Raster image color spaces by page: { {k: list(v) for k,v in sorted(img_pages.items())} }")
print(f"TOTAL pages with RGB / 4-color elements: {len(all_4color_pages)}")
print(f"All 4-color page numbers: {all_4color_pages}")

print("\nNon-CO RGB vector pages (outside p.230-315):")
for pg in sorted(rgb_pages.keys()):
    if pg < 230 or pg > 315:
        txt = doc[pg-1].get_text("text").splitlines()
        hdr = " | ".join(t.strip() for t in txt[:3] if t.strip())[:70]
        print(f"  p.{pg}: {len(rgb_pages[pg])} colors {sorted(rgb_pages[pg])[:5]}, hdr={hdr!r}")
