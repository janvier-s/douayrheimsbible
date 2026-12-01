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

History: the per-book rounds for Matthew to John are in [docs/audits/2026-11-17-books-log.md](../../docs/audits/2026-11-17-books-log.md), and the reconciliation of all six books in [docs/audits/2026-11-21-phase1-reconcile.md](../../docs/audits/2026-11-21-phase1-reconcile.md). Open items are listed at the end of [RULES.md](RULES.md#open-items).
