# Book status: 1582 Rhemes NT on Wikisource

State on 2026-11-21. Update it by hand when a book's state changes.

- **Checked:** the data (`odr-original`, and `odr` for content) was read against the 1582 scans and fixed.
- **Generated:** `rh.py generate` writes the pages, and a golden test (`books.json` `golden: true`) holds them byte for byte.
- **Proofread:** a person read the pages against the scan (Wikisource level 3 or more, with a named proofreader).
- **Posted:** the live page equals `pages/<n>.wiki` (`manifest.json` `status: posted`).
- **Transcluded:** its main-namespace page `Bible (Douay-Rheims Original)/<Book>` (and, with `chapter_pages`, its `…/Chapter N` subpages) is live and equals `wikisource/mainspace/pages` (`wikisource/mainspace/manifest.json`). The 1609 Old Testament (Tome 1) and the 1582 New Testament are transcluded in full, one subpage per chapter (2026-12-01).

| Pages   | Book or part                                                                  | Checked against the scans               | Generated                       | Proofread | Posted           | Transcluded      |
| ------- | ----------------------------------------------------------------------------- | --------------------------------------- | ------------------------------- | --------- | ---------------- | ---------------- |
| 1–30    | Front matter                                                                  | XML audited against the scans (NT repo) | no (frozen)                     | 15 of 30  | yes (2026-11-21) | yes (2026-11-30) |
| 31–113  | Matthew                                                                       | yes (2026-11-17)                        | yes, golden                     | no        | yes (2026-11-21) | yes (2026-12-01) |
| 114–160 | Mark (Argument 114)                                                           | yes (2026-11-18)                        | yes, golden                     | no        | yes (2026-11-21) | yes (2026-12-01) |
| 161–241 | Luke (Argument 161)                                                           | yes (2026-11-19)                        | yes, golden                     | no        | yes (2026-11-21) | yes (2026-12-01) |
| 242–308 | John (Argument 242)                                                           | yes (2026-11-19)                        | yes, golden                     | no        | yes (2026-11-21) | yes (2026-12-01) |
| 309–313 | Tables (Evangelical History)                                                  | XML audited (NT repo)                   | no (frozen)                     | no        | yes (2026-11-21) | yes (2026-11-30) |
| 314–401 | Acts (Argument 314–316)                                                       | yes (2026-11-25)                        | yes, golden                     | no        | yes (2026-11-25) | yes (2026-12-01) |
| 402–404 | Tables after Acts                                                             | XML audited (NT repo)                   | no (frozen)                     | no        | yes (2026-11-24) | yes (2026-11-30) |
| 405–451 | Romans (Epistles' Argument and own 405–409)                                   | yes (2026-11-25)                        | yes, golden                     | no        | yes (2026-11-25) | yes (2026-12-01) |
| 452–496 | 1 Corinthians (Argument 452)                                                  | yes (2026-11-23)                        | yes, golden                     | no        | yes (2026-11-23) | yes (2026-12-01) |
| 497–521 | 2 Corinthians                                                                 | yes (2026-11-23)                        | yes, golden                     | no        | yes (2026-11-23) | yes (2026-12-01) |
| 522–539 | Galatians (Argument 522)                                                      | yes (2026-11-23)                        | yes, golden                     | no        | yes (2026-11-23) | yes (2026-12-01) |
| 540–552 | Ephesians (Argument 540)                                                      | yes (2026-11-23)                        | yes, golden                     | no        | yes (2026-11-23) | yes (2026-12-01) |
| 553–562 | Philippians (Argument 553)                                                    | yes (2026-11-23)                        | yes, golden                     | no        | yes (2026-11-23) | yes (2026-12-01) |
| 563–572 | Colossians (Argument 563)                                                     | yes (2026-11-24)                        | yes, golden                     | no        | yes (2026-11-24) | yes (2026-12-01) |
| 573–580 | 1 Thessalonians (Argument 573)                                                | yes (2026-11-24)                        | yes, golden                     | no        | yes (2026-11-24) | yes (2026-12-01) |
| 581–590 | 2 Thessalonians                                                               | yes (2026-11-24)                        | yes, golden                     | no        | yes (2026-11-24) | yes (2026-12-01) |
| 591–613 | 1 Timothy (Argument 591)                                                      | yes (2026-11-24)                        | yes, golden                     | no        | yes (2026-11-24) | yes (2026-12-01) |
| 614–622 | 2 Timothy                                                                     | yes (2026-11-24)                        | yes, golden                     | no        | yes (2026-11-24) | yes (2026-12-01) |
| 623–627 | Titus                                                                         | yes (2026-11-24)                        | yes, golden                     | no        | yes (2026-11-24) | yes (2026-12-01) |
| 628–630 | Philemon                                                                      | yes (2026-11-24)                        | yes, golden                     | no        | yes (2026-11-24) | yes (2026-12-01) |
| 631–667 | Hebrews                                                                       | yes (2026-11-24)                        | yes, golden                     | no        | yes (2026-11-24) | yes (2026-12-01) |
| 668–681 | James                                                                         | yes (2026-11-24)                        | yes, golden                     | no        | yes (2026-11-24) | yes (2026-12-01) |
| 682–694 | 1 Peter                                                                       | yes (2026-11-24)                        | yes, golden                     | no        | yes (2026-11-24) | yes (2026-12-01) |
| 695–701 | 2 Peter                                                                       | yes (2026-11-24)                        | yes, golden                     | no        | yes (2026-11-24) | yes (2026-12-01) |
| 702–716 | 1 John (Argument of S. Johns three epistles 702)                              | yes (2026-11-24)                        | yes, golden                     | no        | yes (2026-11-24) | yes (2026-12-01) |
| 717–718 | 2 John (Epistle 717, Annotations 717–718)                                     | yes (2026-11-24)                        | yes, golden                     | no        | yes (2026-11-24) | yes (2026-12-01) |
| 719     | 3 John (Argument & 1:1–7 on 718; 1:8–14 on 719)                               | yes (2026-11-24)                        | yes, golden                     | no        | yes (2026-11-24) | yes (2026-12-01) |
| 720–723 | Jude (Argument 720, Epistle & Annot. 721–723)                                 | yes (2026-11-24)                        | yes, golden                     | no        | yes (2026-11-24) | yes (2026-12-01) |
| 724–773 | Apocalypse (Argument 724–725, Text & Annot. 726–773)                          | yes (2026-11-24)                        | yes, golden                     | no        | yes (2026-11-24) | yes (2026-12-01) |
| 774–800 | Back matter (Tables of Epistles & Gospels, Controversies, Hard Words, Errata) | yes (2026-11-24)                        | no (frozen; `rh.py backmatter`) | no        | yes (2026-11-24) | yes (2026-11-30) |

The NT-wide passes fixed one class of error across the whole NT without reading each book in full: variant readings, lectionary notes (vpon → vpō), annotation margin notes, and a few one-offs.

History: the per-book rounds for Matthew to John are in [docs/archive/audits/2026-11-17-books-log.md](../../docs/archive/audits/2026-11-17-books-log.md), and the reconciliation of all six books in [docs/archive/audits/2026-11-21-phase1-reconcile.md](../../docs/archive/audits/2026-11-21-phase1-reconcile.md). Open items are listed at the end of [RULES.md](RULES.md#open-items).

## Review against the print (2026-12-05)

The NT was reviewed the way the 1609 OT Vol. 1 was, with no scan reading beyond a spot-check. Everything that needs the scans, with page links, is in [docs/audits/NT.md](../../docs/audits/NT.md).

- **The print's `*` notes** (37a307c2, e2e3f35a). In A16049.xml, `<note n="*">` marks a star at the head of the **margin note** (Mark 2:25 on the scan: the text has `ſo *` and the margin has no star; its XML note has no `n`). The data keeps a margin star in the note text (RULES §5.3), and 87 notes already had it. 34 more that were matched to exactly one data note got `* ` (Matthew 1, 2 and 7 citations, Luke 17:26, and annotation notes in John, Acts, 1 Cor, Col, 2 Thes, Hebrews). The NT `star: true` notes that c2c3046f gave a margin star are for the owner to check, because the XML and the Mark 2:25 scan suggest the margin has none.
- **Joined notes** (2a2c2c45). 46 notes joined a citation (or a Greek word) to the gloss with `·`. In 42 of them the joined part was already the verse's cross reference or note, so the page printed it twice. The copy is dropped in odr-original (odr never had it). Apoc 18:7, 19:13 and 20:7 cross references follow the XML and both OCRs (`Eſ.`, `Eſ. 63`, `Ezec.`). Four are left for the scans.
- **Margin headings.** 31 headings (the Holy Week days in Luke and John; Acts topics such as "Contrition.", "Theudas.") print as `∷` glosses, but the XML sets them with no mark. This is for the owner to decide on three pages (queue §1).
- **Words** (e2e3f35a, aaabc87e). `rh.py diff ocr` was run on every book. Applied where the XML and both OCRs agree against the data: 108 words, mostly spellings that had been modernised in annotations, summaries and Arguments, and 1,022 w → vv in Luke, John, Acts, Romans, James and 1–2 Peter. Two readings that contradict earlier scan reads were left alone.
- **ſh against sh:** every s before h in the data is ſ. The pixel test settles 3,438 words as ſ. The OT's round-s threshold does not hold here, so 1,573 crops wait for agy (queue §2). **Result (2026-12-06):** two agy runs (`gemini-4-hydrogen-low`) read all 1,573 crops: 1,490 long in both, 0 round, 83 `?` or split. A third run with `gemini-4-neon-medium` on the three most extreme sheets read 89 of 90 as long, and Claude checked sheet 35 by eye (30/30 long). The 1582 print sets ſh throughout, so the data is right and nothing changes.
- Posted: 17 pages for the `*` round, then 254 pages for the joined notes and the words (2026-12-05).

## Review against the print (2026-12-18)

Commits `dd78aa2d`..`0444f412` (35 touching this folder; 581 ledger lines added or updated; 255 pages regenerated). Nothing posted: 257 pages are `changed`.

- Margin `*` removed from 41 starred notes on 29 pages (the print sets it in the text only); margin headings print as headings, not ∷ glosses.
- About 250 w/vv and split-form words in annotations, and 70 `ocr-open` rows settled; 24 margin notes of the 1 Cor 14:27 declaration restored (pp. 488–491).
- Margin strips of Matthew and Mark read; stray, missing and misplaced notes fixed; `odr` synced with the original in Mark and John.
- Still open: [NT.md](../../docs/audits/NT.md).
