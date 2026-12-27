# 1582 Rhemes New Testament: open work

The one living queue for the New Testament: everything still open. Close an item by deleting it in the commit that settles it (put the commit or ledger id in the message). Book status is in [BOOKS.md](../../wikisource/1582-rhemes-nt/BOOKS.md); finished reports are archived under `~/Data/11.01-douayrheimsbible/archive/audits/`; the OT has its own queue, [OT.md](OT.md).

Reviewed against the print on 2026-12-18. Working files named `~/facsimiles/...` are outside the repo.

How A16049.xml marks a star: `<note n="*">` means the margin note itself starts with `*`. The NT print usually sets the `*` in the text only.

## 1. For the owner

| Where | Question |
|---|---|
| Ornaments | 19 ornament files for Commons (initials, a headpiece, a tailpiece; in `~/facsimiles/ornaments-1582-nt/commons`). Only Hebrews has `ornaments: true` in `books.json`. Upload them, or leave ornaments off? |

## 2. Unsettled words

- **`ocr-open` rows with no XML reading:** 123 open rows from Acts to the Apocalypse (`~/facsimiles/push-2026-12-18/ocr2-open.tsv`; mostly OCR noise) and Gospels rows (`~/facsimiles/nt-review-2026-12/ocr-open.tsv`). All 10 previously missed-crop `w/vv` rows were scan-verified and settled (2026-12-26).

### Settled by the owner

Read on enlarged crops beside clean letters from the page and confirmed by the owner on 2026-12-27, against cyberdevm's collation (original-douay-rheims#2). Do not reopen without a better copy.

- **Matthew 23 and Apocalypse 22, annotations:** `Ieſus`, not `Ieſu` (pp. 95, 773).
- **2 Thessalonians 2, annotations:** `proofe`, not `proufe` (p. 588).
- **1 Timothy 4, annotations:** `eare`, not `care` (p. 602; worn e; reversed the same day after comparison with the page's other letters and `giue eare` on p. 712).

## 3. Kept as printed (verse numbering)

The 1582 verse division differs from Challoner's; `odr-original` follows the print and `odr` follows Challoner:

- John 19:15 / 19:17: the print itself heads the annotation "15."; `odr` uses 17.
- John 10:11 / 10:12: the heading *The good Paſtor giueth his life for his ſheepe.*

## 4. Website (`odr`) only

- **Reference letters (decide once):** the print's a, b, c are kept in `odr-original` and dropped in `odr` at John arg:0 (9 letters), 4:10, 5:6, 8:12, 9:7, 10:16, 10:30, 11:13, 12:24, 14:16, 20:11. At 5:6/note1, 11:13/note1 and 14:16/note1, `odr` has a `c` in the note instead. Nothing on the Wikisource pages is affected.

## 5. Small items

- **Generator:** an Argument note that begins `<i>*` rather than `*` gets no `*` in the text (`rhemes/generate.py`, intro notes without `star`); `star_text` already allows for the italic.

## 6. Wikisource status

All 800 pages in `wikisource/1582-rhemes-nt/manifest.json` are posted on Wikisource (`0` local pages differ from posted `sha1`). `paths.FACSIMILES` centralizes the scan directory (honoring `RHEMES_FACSIMILES`, defaulting to `~/Data/21.03-facsimiles`).

## 7. ODR site data: older questions (2026-11, not re-checked)

- **Mark 16:18 gloss:** not located in the print.
- **14 lectionary notes** whose saints or dates are not in the print margin at that verse: perhaps another edition's lectionary, or a page not read. The list is archived in `~/Data/11.01-douayrheimsbible/archive/audits/odr-scan-apply-audit.md`.
- **Possessives** in original-spelling notes whose print form needs the scan (saints' days such as `S. Matthew's eue`, and `enemy's`, `fool's`), mostly in the Gospels.
