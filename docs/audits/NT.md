# 1582 Rhemes New Testament: open work

The one living queue for the New Testament: everything still open. Close an item by deleting it in the commit that settles it (put the commit or ledger id in the message). Book status is in [BOOKS.md](../../wikisource/1582-rhemes-nt/BOOKS.md); finished reports are in [`docs/archive/audits/`](../archive/audits); the OT has its own queue, [OT.md](OT.md).

Reviewed against the print on 2026-12-18. Working files named `~/facsimiles/...` are outside the repo.

How A16049.xml marks a star: `<note n="*">` means the margin note itself starts with `*`. The NT print usually sets the `*` in the text only.

## 1. For the owner

| Where | Question |
|---|---|
| 1 Cor 14 | The site-only article in `chapters[13].articles[0]` ("More ample declaration", modern text) now duplicates annotation 14:27, which has its 24 margin notes. Keep it or drop it? |
| Ornaments | 19 ornament files for Commons (initials, a headpiece, a tailpiece; in `~/facsimiles/ornaments-1582-nt/commons`). Only Hebrews has `ornaments: true` in `books.json`. Upload them, or leave ornaments off? |

## 2. Unsettled words

- **w/vv, 10 rows** where the crop missed the word: Acts 5:15 ſhadovv, Romans 5:20 new, Romans 9:10 who, 1 Cor 6:7 vvas, 1 Thes 1:6 vvithout, Hebrews 7:12 vnlawful, Hebrews 11:33 working, Apocalypse 3:16 lukewarme, Apocalypse 2:6 Who, Galatians 1:18 notwithſtanding.
- **`ocr-open` rows with no XML reading:** 191 from Acts to the Apocalypse (`~/facsimiles/push-2026-12-18/ocr2-open.tsv`; mostly OCR word noise) and 62 in the Gospels (rows in `~/facsimiles/nt-review-2026-12/ocr-open.tsv`).

## 3. Kept as printed (verse numbering)

The 1582 verse division differs from Challoner's; `odr-original` follows the print and `odr` follows Challoner:

- John 19:15 / 19:17: the print itself heads the annotation "15."; `odr` uses 17.
- John 10:11 / 10:12: the heading *The good Paſtor giueth his life for his ſheepe.*

## 4. Website (`odr`) only

- **Reference letters (decide once):** the print's a, b, c are kept in `odr-original` and dropped in `odr` at John arg:0 (9 letters), 4:10, 5:6, 8:12, 9:7, 10:16, 10:30, 11:13, 12:24, 14:16, 20:11. At 5:6/note1, 11:13/note1 and 14:16/note1, `odr` has a `c` in the note instead. Nothing on the Wikisource pages is affected.

## 5. Small items

- **Luke 11:15** note 2 is set as a lectionary note; not confirmed on the scan (page 198).
- **Matthew 1:7** "2 Par. 3, 10" (`source: sancta`) is not printed on the page.
- **Generator:** an Argument note that begins `<i>*` rather than `*` gets no `*` in the text (`rhemes/generate.py`, intro notes without `star`); `star_text` already allows for the italic.

## 6. Not posted

257 of the 800 pages in `wikisource/1582-rhemes-nt/manifest.json` are `changed` (the page differs from the last posted text). Posting stays with the owner (`rh.py post`).

`rh.py status` over-counts (765 here) because `live_base` in `volume.json` still points at a November commit that no longer equals live; the statuses were set from the posted-text `sha1` instead.

**Scan paths (tooling, all volumes):** the scripts in `scripts/wikisource/rhemes/` (`sources.py`, `cropsheet.py`, `ornaments.py`, `kraken_tsv.py`, `commentary.py`, `agyread.py`) hard-code `Path.home() / 'facsimiles/…'`. That folder moved to `~/Data/21.03-facsimiles` on 2026-12-13; a symlink `~/facsimiles` → `~/Data/21.03-facsimiles` was restored on 2026-12-18 so the generator runs. Move the paths to one constant (or an environment variable) pointing at the new home, then remove the symlink.

## 7. ODR site data: older questions (2026-11, not re-checked)

- **Mark 16:18 gloss:** not located in the print.
- **14 lectionary notes** whose saints or dates are not in the print margin at that verse: perhaps another edition's lectionary, or a page not read. The list is in [`odr-scan-apply-audit.md`](../archive/audits/odr-scan-apply-audit.md).
- **Possessives** in original-spelling notes whose print form needs the scan (saints' days such as `S. Matthew's eue`, and `enemy's`, `fool's`), mostly in the Gospels.
