# AUWEN Field Manual — Volume I (v11.3) Commercial Prepress Specifications

**Date:** 30 December 2026  
**Edition:** Volume I · v11.3 (Family Ops & Arizona Maps Release)  
**Interior Print File:** `AUWEN-Field-Manual-Vol1-v11.3-print.pdf`  
**Digital Viewing File:** `AUWEN-Field-Manual-Vol1-v11.3.pdf`  

---

## 1. Format, Trim, Bleed & Signatures

| Parameter | Specification |
|---|---|
| **Page count** | **352 pages** (176 leaves), locked |
| **Signatures** | **11 sewn signatures of 32 pages** (pp. 1–32, 33–64, …, 321–352) |
| **Trim size** | **95 × 165 mm** (TrimBox: `[3, 3, 98, 168] mm`) |
| **Bleed** | **3.0 mm on all four sides** (MediaBox & BleedBox: **101 × 171 mm**) |
| **Live / body area** | 75 × 141 mm on a 3 mm baseline grid |
| **Bleed coverage** | 311 pages extend full 3.0 mm into bleed (staggered edge tabs on 12 sections; EM bleeds red; FM-00 cover bleeds black/grid). The 41 non-bleed pages are front matter (pp. 2–10), index (pp. 321–326), dot-grid notes (pp. 327–351), and colophon (p. 352). |
| **Binding** | Smyth / section-sewn, exposed spine (lay-flat) or drawn-on cover per printer dummy |

---

## 2. Paper Stock & Spine Bulk Options (176 Leaves)

| Stock option | Est. caliper / leaf | Text-block spine | Thread allowance | Est. book weight (with cover) |
|---|---|---|---|---|
| **50 g/m² thin opaque** (e.g., 52 gsm Tomoe River / Bible opaque) | ≈ 0.060 mm | **≈ 10.6 mm** | + ≈ 0.5 mm | ≈ 150 g |
| **70 g/m² uncoated offset** (bulk ~1.3) | ≈ 0.091 mm | **≈ 16.0 mm** | + ≈ 0.5 mm | ≈ 206 g |

*Note: Final cover spine width must be confirmed against the commercial printer's blank dummy on the chosen stock.*

---

## 3. Ink, Color Spaces & Signature Color Breakdown

The print PDF (`-print.pdf`) is prepress-processed for commercial offset or digital production:

- **Black & Neutral Grays:** 100% **K-only** (`DeviceCMYK 0/0/0/k` for vectors; 8-bit `DeviceGray` for all 6 raster images). Zero RGB blacks or RGB grays on non-flag pages.
- **Spot Accent Ink:** Separation color space **`NotebookRed`** (alternate CMYK `0 / 95 / 85 / 0`, matching `#D2232A` at 100% and `#F7D9DA` at 15% tint).
  - *Digital / 4-color CMYK workflow:* RIP automatically converts `NotebookRed` using its built-in `0/95/85/0` CMYK alternate.
  - *Offset 2-color + 4-color workflow:* Can run as a dedicated Pantone/spot plate on 2-color signatures.
- **Full-Color (RGB / 4-Color) Pages:** **Exactly 98 pages — pp. 214–311** (the Country Guide `CO` section, containing 196 vector country flags).
  - **Zero** other pages in the 352-page book contain RGB or 4-color elements. All new Family Ops pages (`FM-02..04`) and Arizona/Phoenix maps (`WD-17..20`) are pure K + Spot Red and add **zero** 4-color signatures.

### Signature-by-Signature Ink Map (for Printer Quoting)

| Signature | Pages | Ink Requirement | Notes |
|---|---|---|---|
| **Sig 1** | 1–32 | **2-color (K + Spot Red)** | Front matter, Family Ops (pp. 3–5), EM start; all 6 First Aid rasters (pp. 14, 15, 17) are `DeviceGray` (K-only) |
| **Sig 2** | 33–64 | **2-color (K + Spot Red)** | EM end, SV, CR start |
| **Sig 3** | 65–96 | **2-color (K + Spot Red)** | CR, NV |
| **Sig 4** | 97–128 | **2-color (K + Spot Red)** | FA (incl. 6mm ARC on p. 100), CV, MA start |
| **Sig 5** | 129–160 | **2-color (K + Spot Red)** | MA, NT, LG start |
| **Sig 6** | 161–192 | **2-color (K + Spot Red)** | LG |
| **Sig 7** | 193–224 | **4-color (CMYK/RGB flags)** | WD (incl. AZ maps pp. 209–212, K+Red) + CO flags start at **p. 214** |
| **Sig 8** | 225–256 | **4-color (CMYK/RGB flags)** | CO flags (pp. 225–256) |
| **Sig 9** | 257–288 | **4-color (CMYK/RGB flags)** | CO flags (pp. 257–288) |
| **Sig 10** | 289–320 | **4-color (CMYK/RGB flags)** | CO flags end at **p. 311**; PH (pp. 312–320) |
| **Sig 11** | 321–352 | **2-color (K + Spot Red)** | Index (pp. 321–326), 25 dot-grid Notes (pp. 327–351), Colophon (p. 352) |

**Summary:** **7 signatures** (224 pp.) are 2-color (K + Spot Red) and **4 signatures** (128 pp.) require 4-color printing — identical 4-color signature count to v11.2.

---

## 4. Quality Assurance Results (v11.3)

- **Page count:** 352 pp. (0 overflow-y, 0 overflow-x)
- **Fonts:** 100% embedded; **0** `.notdef` glyphs and **0** missing cmap chars across 520,225 rendered characters
- **Overlaps:** **0** hits on 0 pages (`overlap_check.py`)
- **Cell borders:** **0** hits, 0 clipped (`cell_check.py`)
- **Type floor:** ≥ 6.00 pt body text; ≥ 5.67 pt SVG labels on all new Arizona & Phoenix maps
- **Raster images:** 6 placements, all `DeviceGray`, effective DPI **862–1,556 dpi**
- **PDF Boxes:** MediaBox = BleedBox = 101 × 171 mm; TrimBox = 95 × 165 mm on all 352 pages
