# 1610 Douai Old Testament, Tome 2 (Wikisource)

The second tome of the Douai Old Testament (Psalms to 4 Esdras), for [Index:1610 Douai Old Testament.pdf](https://en.wikisource.org/wiki/Index:1610_Douai_Old_Testament.pdf). The rules are the 1582 NT's ([RULES.md](../1582-rhemes-nt/RULES.md), [PLAYBOOK.md](../1582-rhemes-nt/PLAYBOOK.md)); select this volume with `RHEMES_VOLUME=1610-douai-ot-vol2`.

Status (2026-12-20): all wiki pages 3–1129 are posted to Wikisource, the Index lists the front and back matter and all books and chapters, and the main-namespace pages (books, chapters, essays, front and back matter) are transcluded and posted (1,465 pages). Pages 1–2 already existed and were left untouched; the other foreign pages were adopted under the owner's approval. Each book's progress is in [BOOKS.md](BOOKS.md). Before starting a book, read [PLAYBOOK.md](PLAYBOOK.md): it puts every correction Vol. 1 needed after posting in front of the first post.

## Sources

- The XML is `A11777.xml`, the same file as tome 1. It is a `<group>` of two `<text>`s and tome 2 is the second one. Tome 2's printed page numbers start again at 1, so 1096 printed numbers occur in both tomes. Every lookup by printed page is scoped to a book span, and `xmlspan.spans` cuts the file per tome (`back-1`, `front-2`). Tome 2's title, approbation and the Psalms preface (printed pp. 3–14) are in `front-2`, so no book covers them, and `xml-gaps --books psalms` does not see them.
- Transkribus/Vision/Tesseract pages: `~/facsimiles/transkribus-ot/pages/<book>/` (`tk_dir`). The Transkribus split (`tk_split`, made by `rh.py ocr-split`) has no tome-2 book yet.
- The PDF has 1129 pages. The Index pagelist is `1=Title 2=Approbatio 3=3 1005=Apocrypha 1006=1002 1129=Errata`. So the offset is 0 up to wiki 1004 and 4 from wiki 1006 (`page_offset_from`): the print numbers pp. 1002–1004 again after the Apocrypha divider.
- **The Commons file was faulty (found 2026-12-11, fixed 2026-12-12):** scans 270–271 repeat printed pp. 268–269 and pp. 294–295 are missing. A corrected copy (`~/facsimiles/pdf-fix-1610/build/`) drops the repeats and inserts the two pages from the Princeton copy (`archive.org/details/holiebiblefaithf02engl`) after p. 293; the Boston scan behind the Commons file (`holiebiblefaithf00mart`) never had them, so scan = printed page and nothing from 296 on moves. The 2026-12-11 upload was refused by Commons abuse filter 290 (only autopatrolled users may overwrite another user's file); after an approved request at Commons:Overwriting existing files/Requests, the corrected file went live on 2026-12-12 (sha1 `189909f5…`, 1129 pages), so pp. 270–295 can be posted. The local scans and Kraken reads already follow the corrected order (originals in `~/facsimiles/pdf-fix-1610/faulty-270-295/`).

## Pages other editors made (resolved)

These 14 pages originally existed (checked 2026-11-30). Under the owner's direction, page 15 and 331, 333–342 were overwritten with the generated text; pages 1–2 were already correct and left untouched:

| Page | Last editor            | Date       | Quality       |
| ---- | ---------------------- | ---------- | ------------- |
| 1    | CalendulaAsteraceae    | 2025-01-24 | Validated     |
| 2    | CalendulaAsteraceae    | 2025-01-19 | Proofread     |
| 15   | ShakespeareFan00       | 2026-01-05 | Not proofread |
| 331  | FELBACQ Antoine Paris3 | 2026-04-20 | Proofread     |
| 333  | CitationsFreak         | 2025-02-01 | Validated     |
| 334  | ShakespeareFan00       | 2025-09-19 | Validated     |
| 335  | ShakespeareFan00       | 2026-05-07 | Validated     |
| 336  | ShakespeareFan00       | 2025-09-14 | Validated     |
| 337  | CalendulaAsteraceae    | 2025-01-14 | Proofread     |
| 338  | ShakespeareFan00       | 2025-09-14 | Validated     |
| 339  | CalendulaAsteraceae    | 2025-01-14 | Proofread     |
| 340  | ShakespeareFan00       | 2025-09-14 | Not proofread |
| 341  | CalendulaAsteraceae    | 2025-01-14 | Not proofread |
| 342  | ShakespeareFan00       | 2025-09-14 | Not proofread |

## Book ranges: proposed, not confirmed

These come from the XML `<pb n>` of each book span, and wiki = printed + offset. "mid" means the book starts mid-page, on the previous book's last page. Confirm each range with `rh.py page-breaks` and the scans before it goes into `books.json`. Misprinted page numbers in the print, and in the XML, shift single pages.

| Book                                   | Printed   | Wiki (proposed) | Starts mid-page |
| -------------------------------------- | --------- | --------------- | --------------- |
| psalms                                 | 15–267    | 15–267          |                 |
| proverbs                               | 267–316   | 267–316         | mid             |
| ecclesiastes                           | 317–333   | 317–333         |                 |
| canticle-of-canticles                  | 333–342   | 333–342         | mid             |
| wisdom                                 | 342–372   | 342–372         | mid             |
| ecclesiasticus                         | 372–451   | 372–451         | mid             |
| isaie                                  | 451–546   | 451–546         | mid             |
| jeremie                                | 547–649   | 547–649         |                 |
| lamentations                           | 650–660   | 650–660         |                 |
| baruch                                 | 661–674   | 661–674         |                 |
| ezechiel                               | 674–768   | 674–768         | mid             |
| daniel                                 | 769–809   | 769–809         |                 |
| osee … malachie                        | 809–891   | 809–891         | most mid        |
| 1-machabees                            | 893–946   | 893–946         |                 |
| 2-machabees                            | 946–1004  | 946–1004        | mid             |
| (Apocrypha divider)                    | –         | 1005            |                 |
| prayer-of-manasses, 3-esdras, 4-esdras | 1002–1071 | 1006–1075       | mid             |
| back (tables, errata)                  | 1072–1124 | 1076–1129       |                 |

Page numbers the XML gives out of sequence in tome 2 (check each against the scan; a real misprint becomes a `running_overrides` entry): 30–33 (twice), 78, 170, 204, 302, 345, 354, 780–781, 790, 852, 1013, 1040–1043, and 1002–1004 (the real repeat above).
