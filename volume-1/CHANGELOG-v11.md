# AUWEN Field Manual — v11 CHANGELOG
Edition v11 · built 2026-12-08 (Pacific) · **320 pages = 160 leaves = 10 sewn sections × 32** (hard cap) · 95 × 165 mm, 3 mm grid · black + Notebook Red (spot) · IBM Plex

## Structure
FM · EM 救 · SV 生 · CR 工 · NV 導 · FA 銃 · CV 量 · MA 数 · NT 網 · LG 語 · WD 界 · CO 国 · PH 写 · IX. No NOTES pages are left; every content page is 92–100 % full (measured), with 0 overflow and 0 text overlap.

## New in v11
- **Writing systems (LG-34 to LG-42, new).** Each script has a full chart: the letter, its romanisation and its sound in IPA, plus native digits where the script has them.
  - **LG-34 Cyrillic:** all 33 Russian letters. A table shows what changes in Ukrainian, Belarusian, Serbian, Macedonian, Bulgarian, Kazakh and Mongolian. Also street signs, the six false friends and italic shapes.
  - **LG-35 Devanagari:** vowels, plus each vowel sign shown on क. Consonants are grouped by where they are said, with the nukta letters. Also conjunct examples, digits and the rule that drops the final a.
  - **LG-36 Perso-Arabic:** the 32 Persian letters, with the 4 that Arabic lacks in red. Also the Urdu additions (ٹ ڈ ڑ ں ھ ہ ی ے), the aspirate digraphs, the four joining shapes, and Arabic and Persian digits.
  - **LG-37 Bengali–Assamese:** vowels and their signs, consonants, conjuncts and digits. Also the Assamese letters ৰ ৱ.
  - **LG-38 Tamil:** 12 vowels, 18 consonants, the vowel signs on க, Grantha letters, four words, and the traditional numerals ௦–௯ ௰ ௱ ௲.
  - **LG-39 Ge'ez (Ethiopic):** the full fidel grid of 34 consonants × 7 vowel orders, built from Unicode and checked against the codepoint names. Amharic additions are in red. Also Ge'ez numerals.
  - **LG-40 Armenian and Georgian:** the 38 Armenian letters plus ու and և (Eastern sounds), and the 33 Mkhedruli letters, with ejectives marked. Also four words in each.
  - **LG-41 IPA:** the pulmonic consonant grid, the vowel chart, "say it like" examples, and diacritics.
  - **LG-42 Braille, runes and Ogham:** Braille a–z, number and capital signs, and the common UEB contractions. Also the Elder Futhark (24 runes) and Ogham (20 letters).
- **LG-00:** a WRITING SYSTEMS line lists every script page. The script pages already in the book are Greek, Arabic, Coptic, Hebrew, Thai, Zhuyin, Hangul and Kana.
- **Fonts added:** Noto Sans Tamil, Ethiopic, Armenian, Georgian, Runic and Ogham, all vendored and in the fallback stack. Braille uses Noto Sans Symbols 2. IPA and Latin-extended letters that Plex Condensed and Serif Italic lack are set in Noto Sans. The glyph check now reads 0 .notdef, 0 missing characters and 0 decomposed characters, down from 6 in v10.
- The new topics added earlier in the v11 run are covered in PROGRESS.md: growing food, keeping animals, sewing, engines and vehicles, psychological first aid, medicinal plants, household water, when the medicine runs out, the LG-23 tones page (with tone curves), and the Zhuyin rebuild.

## Cut to stay inside 320 pp (lowest value first; the photo pages PH-05 to PH-08 and all nine script pages were kept on request; the source is kept, and each cut can be undone in `src/build.py` CUT)
| Cut | Why |
|---|---|
| WD-12/13 Who called? (code → country) | The same data as WD-07…11, only sorted the other way. |
| LG-29 Giongo I: sounds | Onomatopoeia. The gitaigo pages for states and symptoms are kept. |
| FM-07 12 phrases × 5 languages | Its three most critical lines (help, ambulance, a doctor, in Spanish, French, Arabic, Hindi and Chinese) now sit in QUICK REFERENCE (FM-05). All languages remain in LG-00 and the LG pages. |
| CV-10 Fuel economy | Its formula now sits in the CV-02 gallon note (L/100 km = 235.2 ÷ mpg US = 282.5 ÷ mpg UK). |
Later codes in each affected section were renumbered, and every cross-reference was rewritten to match. FM-08 Data & Sources is now FM-06.

## Made denser to make room (no content dropped)
- **Index:** 8 pp → 6 pp. It is a run-in index with merged sub-entries (for example "Chlorine 78; solution 79"), set at 6 pt.
- **Contents:** 3 pp → 2 pp. Knots I–III, the five Dialing Codes pages and the country cards (eight per entry) are grouped. Full per-page detail is in the index.
- **QUICK REFERENCE (FM-05):** recovery position is folded into CPR and the rule of 3s into WATER; four rows are shortened. Nothing is dropped.

## Data fixes in v11
- **Emergency numbers:** the parser had split multi-part numbers. These are now whole: South Africa and Namibia 10 111, Comoros 772-03-73, Guinea 442-020, Chad 2251-4242.
- **Country data:** 185 v08 values were checked against the Wikipedia tables from December 2026: 123 emergency, 40 plugs, 19 power, 2 drive and 1 mains. Kosovo and Taiwan drive side and Vatican mains could not be confirmed, so they keep the v08 value with a †. The dialing tables and the country cards now draw on one verified source.
- **Firearms:** FA-03 adds 6.5×55, 7×57, 7.5×55 and 12.7×108. FA-04 adds 9×21 IMI and .32 S&W Long.
- **Other additions:** NT-01 adds Bluetooth and LoRa rates. SV-08 adds survival time without food. NV-12 has the day-length table.

## Type and layout
- **6 pt floor:** every text style is now at least 6 pt. Two exceptions stay at 5.5 pt: the CO card micro-fields (the ☎ header line is 5.8 pt) and the LG chart labels.
- **Contents:** split evenly across 2 pages, with short titles and no ellipses. The footer see-also lines are capped so they never clip.
- **Zhuyin:** the symbol numbers no longer touch the glyphs.

## Print (-print.pdf)
- 3 mm bleed with TrimBox and BleedBox.
- **Spot colour:** Notebook Red (#D2232A) and its 15 % tint are a Separation colour, "NotebookRed" (alternate CMYK 0/95/85/0).
- **Greys:** all neutral greys are converted to K only.
- **Left in RGB:** flags, the few colour figure elements and raster images. Flags need a CMYK or 4-colour decision from the printer.

## Paper, spine and weight (also in the colophon)
- **50 g/m² thin opaque** (Tomoe River class): 0.060 mm per leaf (Tomoegawa's stated 60 µm for 52 g/m²) gives a spine of **≈ 9.6 mm**. Paper weighs ≈ 125 g, ≈ 137 g with the cover.
- **70 g/m² uncoated offset:** 0.091 mm per leaf (bulk 1.3, a rule of thumb) gives **≈ 14.6 mm**. Bulky book wove would give ≈ 20 mm. Paper weighs ≈ 176 g, ≈ 188 g with the cover.
- Add ≈ 0.5 mm for the thread. The printer's blank dummy decides the final figure.

## Known open items
- **SVG figure labels below 6 pt:** 32 figure pages carry labels at 3.5–5.4 pt. These are the EM CPR, tourniquet and burns figures; the SV shelter, fire and trap figures; the CR knot cards; the NV compass and signal figures; the FA cartridge figure; MA-12 (the periodic table); and WD-01…06 (the maps). They are unchanged from v10. Enlarging them blindly would break the figures, so each needs a redraw. This is the main item for v11.1.
- **LG-27:** "7 nana/shichi" pokes 0.09 mm past its cell border. It is not clipped.

## QA on the final v11 PDF (320 pages)
- Render: 0 problems (no overflow, no clipping). Layout measure: 0 pages over; every content page 92–100 % full by tall-page measure.
- Glyph check: 0 .notdef, 0 missing, 0 decomposed. Text overlap: 0. Cell clipping: 0 (one 0.09 mm touch, LG-27, not clipped).
- **Ink-fill caveat:** by lowest visible ink, 34 content pages end between 89.9 % and 91.9 % of the body (the layout measure counts their full box). Not changed in this delivery.
- **Type below 6 pt:** the CO card micro-fields (5.5 pt, ~100 pages), CO header (5.8 pt), LG chart labels, and the 32 SVG figure pages listed under open items (3.5–5.4 pt).
