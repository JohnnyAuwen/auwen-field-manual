# AUWEN Field Manual

Johnny Auwen's pocket field manual series: dense, practical reference books in a
95 × 165 mm pocket format, designed as a military field manual crossed with a
1970s technical handbook, a Japanese reference book and an engineer's notebook.

| Volume | Title | Status |
|---|---|---|
| I | AUWEN Field Manual, Volume I | v11.2, press-ready, 320 pages |
| II | Deep-learning pocket manual | In development (see `volume-2/`) |

## Volume I at a glance

- **Edition:** v11.2 (2026-12-17)
- **Pages:** 320 (hard cap), laid out as 10 sections of 32 pages
- **Trim size:** 95 × 165 mm, plus 3 mm bleed on every side (print PDF is 101 × 171 mm)
- **Colour:** grayscale plus one red ("Notebook Red", #D2232A, spot plate "NotebookRed", alternate CMYK 0/95/85/0). Pages 207–304 carry colour country flags.
- **Type:** IBM Plex and Noto families (all vendored except Noto Sans CJK TC, which comes from the system fonts)
- **Sections:** front matter, emergency medicine, survival, craft and power, navigation and signals, firearms, measures, math and science, network and IT, language, world, countries, photography, index

## Repository layout

```
.
├── README.md            this file
├── .gitignore
├── volume-1/            Volume I source (v11.2)
│   ├── content/         page text in .fm markup (one file per section)
│   ├── src/             build scripts, stylesheet, fonts.css, SVG/PNG artwork, flags
│   │   ├── run.sh       full build: HTML, then PDF
│   │   ├── build.py     content + generators -> src/book.html
│   │   └── render.py    src/book.html -> pdf/ (WeasyPrint), sets TrimBox/BleedBox
│   ├── data/            country, language, climate and health data (JSON)
│   ├── import/          earlier draft text and raw data used to build the content
│   ├── tools/           data preparation and QA scripts (see below)
│   ├── vendor/          fonts (IBM Plex, Noto; SIL OFL), Natural Earth maps, CIA World Factbook JSON (CC0)
│   ├── pdf/             build output (not tracked; finished PDFs go on GitHub Releases)
│   ├── qa/              QA output (not tracked, except the card-height cache)
│   └── CHANGELOG*.md
└── volume-2/            Volume II placeholder
```

## Building Volume I

Requirements: Python 3 with WeasyPrint, pikepdf, PyMuPDF and Pillow, plus the
system font **Noto Sans CJK TC** (for example the `fonts-noto-cjk` package on Debian/Ubuntu).

```bash
cd volume-1
python3 -m venv .venv
.venv/bin/pip install weasyprint pikepdf pymupdf pillow

bash src/run.sh
# writes src/book.html, then
#   pdf/AUWEN-Field-Manual-Vol1-v11.2-print.pdf  (with 3 mm bleed, TrimBox set)
#   pdf/AUWEN-Field-Manual-Vol1-v11.2.pdf        (trimmed viewing copy)

# Spot-colour / K-only prepress pass for commercial printing:
.venv/bin/python tools/prepress.py pdf/AUWEN-Field-Manual-Vol1-v11.2-print.pdf pdf/AUWEN-Field-Manual-Vol1-v11.2-press.pdf
```

All paths are relative to `volume-1/`, so run the commands from inside that folder.

## QA scripts (run from `volume-1/`)

| Script | What it checks |
|---|---|
| `tools/glyph_check.py <pdf>` | missing glyphs / .notdef characters, using the vendored fonts |
| `tools/overlap_check.py <pdf>` | overlapping text spans (pass the PDF path; the default points at an old v09 file) |
| `tools/cell_check.py` | table-cell borders and clipped cell content |
| `tools/tall.py` | pages whose content runs past the body area |
| `tools/measure.py`, `tools/visfill.py` | how full each page is |
| `tools/pagepng.py`, `tools/figpreview.py`, `tools/cardpreview.py` | PNG proofs of pages, figures and country cards |
| `tools/prepress_audit.py <pdf>` | fonts embedded, colour spaces, image resolution, page boxes |

## Versioning

Each released edition is tagged (for example `vol1-v11.2`). The compiled print and
viewing PDFs are attached to GitHub Releases rather than committed, which keeps the
repository small.

## Licensing note

The vendored fonts are under the SIL Open Font License. Natural Earth map data is
public domain, the CIA World Factbook data is CC0, and the flag SVGs come from
flag-icons (MIT, see `volume-1/src/flags/LICENSE-flag-icons`). The book's text and
original artwork are © Johnny Auwen; no license is granted for them unless one is added here.
