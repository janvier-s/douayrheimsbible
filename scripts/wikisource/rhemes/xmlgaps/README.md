# xmlgaps: fill the `<gap>`s in the 1609 OT XML

These scripts fill the `<gap>` elements in `original-douay-rheims-ot/A11777.xml` (EEBO-TCP, 1609 OT vol. 1). Each fill comes from the `odr-original` JSON and is confirmed by OCR or read on the scan. The first round covered Genesis to 3 Kings (2026-11-28). Its log is `docs/audits/xml-open-gaps-gen-3k.md`.

Paths are set in `paths.py` and can be overridden with environment variables:

- `ODR_OT_XML`: the XML file.
- `ODR_TK_SPLIT`: the per-page Transkribus split. The default is `~/facsimiles/transkribus-ot/split`.
- `ODR_OT_OCR`: the per-page Vision/Tesseract OCR. The default is `~/facsimiles/transkribus-ot/pages`.

Run every script as `python3 -I`.

## Steps

1. **Transkribus split** (once per volume part). This uses the existing splitter:
   ```
   T=~/facsimiles/transkribus-ot; S=$T/split
   mkdir -p /tmp/pent && ln -sf $T/pentateuch/Front_+_Pentateuch_*/page/*.xml /tmp/pent/
   python3 -I scripts/wikisource/rh.py ocr-split $T/pentateuch /tmp/pent $S --no-vision
   python3 -I scripts/wikisource/rh.py ocr-split $T/historical $T/historical/Historical/page $S --no-vision
   ```
2. **`gaps.py out/gaps.json`** lists every gap token. Each token is written with `●` for each lost letter and `⁂` for a lost word or span, and has 4 words of context on each side. The book range is the `BOOKS` list at the top of the script. The last entry only marks where the range ends.
3. **`fill.py out/gaps.json out/fill.json`** finds the JSON words that fit each gap and votes them against the Transkribus and Vision OCR. It sets a `verdict` on each row. Only `fill` rows are safe to apply without a scan. The OCR checks are:
   - exact match, or one letter off away from the gap;
   - a JSON neighbour read right beside the word;
   - Tesseract alone never confirms a fill;
   - rows decided by an OCR tie between JSON candidates go to the scans.
4. **`crops.py out/fill.json out/sc --only <verdicts>`** draws word-targeted collages (`sheet-NN.jpg`) of about 60 numbered tiles each, with a `key.tsv`. **`crops2.py`** draws line-window crops for the rows the word locator missed. **`ctx.py`** draws a wider crop for a few ids.
5. Write the scan readings as `dec.tsv`, one line per tile: `tile<TAB>reading`. Use `?` to defer a tile, and `!note` when the XML around the gap is wrong and the gap cannot be filled letter for letter. **`decide.py fill.json key.tsv dec.tsv dec.json`** turns the readings into `fills` (letters for each gap element), `manual` and `defer` lists.
6. **`applyxml.py rows.json [--write]`** replaces each gap element with its letters. Macrons are written as the letter plus `<g ref="char:cmbAbbrStroke">̄</g>`, which is the file's own convention. The script refuses a row whose marker groups do not map one-to-one onto its gap elements, or whose offsets no longer hold a `<gap>`. Run `gaps.py` again after every write, because ids are raw offsets and they shift.
7. **`wordfix.py edits.tsv [--write]`** is for the `manual` rows: it replaces whole XML words (gap included) with the print reading.

After a write, check that the XML still parses, that it is NFC, and that the gap count outside the target books has not changed.

Working files from round 1 (gaps, fills, scan decisions, collages) are in `~/facsimiles/xml-gaps-ot/round1-gen-3k/`. `pagemaps/` maps PDF page to split file number for books where the plain offset from `books.json` drifts.
