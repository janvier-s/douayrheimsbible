# Book status: 1609 Doway Old Testament, Vol. 1, on Wikisource

[Index:1609 Doway Old Testament.pdf](https://en.wikisource.org/wiki/Index:1609_Doway_Old_Testament.pdf), wiki pages 1–1135 (Genesis to Job, with front and back matter). Every page is posted at quality level 1. The rules and the evidence ladder are the NT's ([RULES.md](../1582-rhemes-nt/RULES.md), [PLAYBOOK.md](../1582-rhemes-nt/PLAYBOOK.md)); fixes go in `fixes/<book>.jsonl`.

## Review against the print (started 2026-12-05)

Counts before any fix, from `RHEMES_VOLUME=wikisource/1609-douai-ot-vol1 rh.py triage` (A11777.xml against `odr-original`; verses split at the verse-start †, because the XML's milestones sit mid-verse) and `rh.py diff ocr` (Apple Vision and Tesseract on the cut pages; a finding is a word both OCRs read alike and differently from the data).

- **XML: long s** is mostly the XML's ſh against the body's round s before h, which the 1609 body text prints (Genesis mixes them): expected, not a fault.
- **OCR: word findings** are mostly OCR misreadings of ſ (f, th) and of worn letters; "both attested" counts those where both readings are real words. The essays (articles) are not in `diff ocr`'s data stream, so their pages show as missing text there (Genesis 11–12).
- What the first pass found: the LLM transcription modernised some sections (annotations, Arguments, essays, margin notes: `heart`, `give`, `Holy`, `God's`, `Christ`, `with` for `hart`, `geue`, `Holie`, `Gods`, `Chriſt`, `vvith`), spelled out the print's macrons (`contrarie` for `cōtrarie`), kept OCR garbage (`mauy`, `charitu`, `rhen`), and in Genesis inserted labels (`(Liturgical note)`) and rewrote notes (`St. Gregory in Ps.`). Most of it is in Genesis and Exodus.

| Pages     | Book            | Verses | XML: text | XML: long s | XML: macron | XML: note digits | XML: note text | XML: note one side | OCR: word findings (both attested) | Checked | Fixes | Posted   |
| --------- | --------------- | -----: | --------: | ----------: | ----------: | ---------------: | -------------: | -----------------: | ---------------------------------: | ------- | ----: | -------- |
| 21–173    | Genesis         |   1530 |        58 |         263 |           4 |                1 |             15 |                 17 |                          543 (136) | yes     |   219 | 86 pages |
| 174–280   | Exodus          |   1211 |        44 |         201 |           2 |                1 |              7 |                  9 |                           458 (97) | yes     |   176 | 50 pages |
| 281–339   | Leviticus       |    858 |        29 |          91 |           3 |                4 |              7 |                  7 |                           190 (35) | yes     |    39 | 27 pages |
| 340–417   | Numbers         |   1288 |        37 |          94 |           0 |                2 |              3 |                  8 |                           220 (37) | yes     |    39 | 24 pages |
| 418–488   | Deuteronomy     |    959 |        32 |          89 |           1 |                1 |              3 |                  5 |                           211 (32) | yes     |    57 | 35 pages |
| 489–535   | Josue           |    658 |        25 |          48 |           0 |                1 |              2 |                  5 |                           140 (24) | yes     |    32 | 19 pages |
| 536–584   | Judges          |    618 |        26 |          62 |           0 |                0 |              1 |                  2 |                           143 (37) | yes     |    19 | 13 pages |
| 585–591   | Ruth            |     85 |         4 |          17 |           0 |                0 |              0 |                  0 |                             17 (3) | yes     |     2 | 2 pages  |
| 592–656   | 1 Kings         |    811 |        31 |         118 |           0 |                2 |              4 |                  8 |                           240 (57) | yes     |    31 | 20 pages |
| 657–706   | 2 Kings         |    695 |        21 |          85 |           1 |                0 |              2 |                  0 |                           134 (18) | yes     |    20 | 13 pages |
| 707–779   | 3 Kings         |    817 |        22 |          57 |           0 |                0 |              4 |                  4 |                           206 (36) | yes     |    23 | 18 pages |
| 780–837   | 4 Kings         |    719 |        25 |          65 |           0 |                1 |             14 |                  4 |                           184 (39) | yes     |    12 | 11 pages |
| 838–889   | 1 Paralipomenon |    940 |       112 |          53 |           1 |                1 |             19 |                  5 |                           130 (22) | yes     |    19 | 17 pages |
| 890–953   | 2 Paralipomenon |    822 |       203 |         114 |           1 |                1 |             20 |                  3 |                           206 (35) | yes     |    13 | 11 pages |
| 954–982   | 1 Esdras        |    280 |        28 |          33 |           1 |                0 |              7 |                  2 |                            63 (11) | yes     |     4 | 3 pages  |
| 983–1008  | 2 Esdras        |    404 |        23 |          49 |           1 |                0 |              3 |                  5 |                            80 (12) | yes     |     7 | 4 pages  |
| 1009–1030 | Tobias          |    298 |        22 |          38 |           0 |                1 |              4 |                 12 |                            81 (21) | yes     |     9 | 8 pages  |
| 1031–1055 | Judith          |    346 |        33 |          48 |           3 |                0 |              9 |                  4 |                           104 (26) | yes     |    12 | 9 pages  |
| 1056–1079 | Esther          |    275 |        36 |          40 |           1 |                1 |             16 |                 13 |                           110 (31) | yes     |    10 | 7 pages  |
| 1080–1134 | Job             |   1070 |        99 |          86 |           0 |                0 |             28 |                  1 |                           225 (56) | yes     |    29 | 28 pages |

## Known before the review

- Pages 1117–1118, 1122–1123 and 1125–1128 (Job) differ from live only by the verse-number merge of `FORCE_MERGE` (`notext=`); they go up with Job's fixes. Page 1009 equals live (its manifest sha1 is stale).
- Pages 982 and 1008 are shared between books. A single-book `reconcile write` drops the other book's part, and running the books in stream order does not fix that (`NEXT_IN_STREAM` has no OT Esdras/Tobias links, and adding them does not help). Restore both pages to HEAD after a write.

## Results (2026-12-05)

Every book was checked against A11777.xml and the two OCRs (Apple Vision, Tesseract) word by word. Each fix is a ledger entry in `fixes/<book>.jsonl`, dated 2026-12-05. Scan evidence comes only from word-targeted crop collages and one-line strips read twice by agy (gemini-4-neon); no whole page was opened. The fixes count below excludes superseded entries, and the scan figure in brackets is the part that rests on crops.

- **Genesis** (21–173): 219 fixes (10 scan), plus the lectionary kind on 28:10/note1. Posted twice: the first pass, then scan round 1.
- **Exodus** (174–280): 176 fixes (14 scan). Kind: 14:24/note1 is lectionary. 12:3 annotation reads `onles`, as printed.
- **Leviticus** (281–339): 39 fixes (2 scan).
- **Numbers** (340–417): 39 fixes (3 scan). 24:17/noteb reads `Act. 1.`, as printed.
- **Deuteronomy** (418–488): 57 fixes (5 scan). The 30:6 verse start is now at the print's †. 17:17/notec reads `q. 27.`, as printed. Kinds: 11:22/note1 and 31:22/note1 are lectionary.
- **Josue** (489–535): 32 fixes (5 scan). Verse starts moved to the print's † at 11:9 and 13:18.
- **Judges** (536–584): 19 fixes (5 scan). The 2:17 verse start is now at the print's †.
- **Ruth** (585–591): 2 fixes.
- **1 Kings** (592–656): 31 fixes (8 scan). The 4:5 verse start is now at the print's †.
- **2 Kings** (657–706): 20 fixes (8 scan). Verse starts are now at the print's † at 17:3, 18:31, 20:4 and 21:10. At 18:31 the print departs from the Vulgate and odr follows the print (RULES §1). At 20:4 the print agrees with the Vulgate, so odr is corrected too. Kind: 24:15/note1 is lectionary.
- **3 Kings** (707–779): 23 fixes.
- **4 Kings** (780–837): 12 fixes.
- **1 Paralipomenon** (838–889): 19 fixes (6 scan). The 9:9 verse start is now at the print's †.
- **2 Paralipomenon** (890–953): 13 fixes.
- **1 Esdras** (954–982): 4 fixes (1 scan).
- **2 Esdras** (983–1008): 7 fixes (1 scan). The Argument's `cōming` is in the data but not on page 982, which cannot be regenerated (see above).
- **Tobias** (1009–1030): 9 fixes (2 scan). 1:sum `cateth` is the print's misprint, kept.
- **Judith** (1031–1055): 12 fixes (1 scan).
- **Esther** (1056–1079): 10 fixes (1 scan).
- **Job** (1080–1134): 29 fixes (9 scan). The 1:1 annotation reads `patientie`, as printed. The FORCE_MERGE pages went up with Job's fixes.

Ledger hygiene: earlier whole-text entries that today's word fixes edit inside are marked `superseded_by` with the later entry. Each one was checked first to make sure its own change is still in the data.

## Open after the review

- **Verse numbering that differs from the Vulgate count.** The print has a † and a margin number here that the data lacks, so following the print would add a verse: Exod 27:21 (the print's 22 at "It shal be a perpetual obſeruance") and Lev 11:45–47 (the print's 46 at "You shal be holie"). Owner's decision.
- **A † without its own number, data kept:** Lev 6:18 ("† It shal be"). 2 Kings 14:12–13 has two †s on the line numbered 13; the data follows the Vulgate.
- **Verse starts the print does not mark, data kept (Vulgate):** Lev 17:4, Judith 4:6.
- **Note citations not settled** (the note runs past the crop): 1 Kings 15:22/noted (15 or 25), 23:9/notea (28 or 18), 4 Kings 18:4/notea (14 or 4), Josue 9:14/notea (17 or 27).
- **Page 982:** `cōming` in the 2 Esdras Argument waits for the shared-page generation.
- **Dataset only, no page:** the Genesis intros 1–3 are modernised in the data (the frozen front pages 1–20 are right), and the Tobias 0:1 note never reaches a page.
- **Not checked specifically:** catchwords and running heads (beyond what lint checks), and annotation titles beyond the word alignment. About 235 open candidates in essays and notes have no OCR boxes.
