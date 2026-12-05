# Book status: 1609 Doway Old Testament, Vol. 1, on Wikisource

[Index:1609 Doway Old Testament.pdf](https://en.wikisource.org/wiki/Index:1609_Doway_Old_Testament.pdf), wiki pages 1–1135 (Genesis to Job, with front and back matter). Every page is posted at quality level 1. The rules and the evidence ladder are the NT's ([RULES.md](../1582-rhemes-nt/RULES.md), [PLAYBOOK.md](../1582-rhemes-nt/PLAYBOOK.md)); fixes go in `fixes/<book>.jsonl`.

## Review against the print (started 2026-12-05)

Counts before any fix, from `RHEMES_VOLUME=wikisource/1609-douai-ot-vol1 rh.py triage` (A11777.xml against `odr-original`; verses split at the verse-start †, because the XML's milestones sit mid-verse) and `rh.py diff ocr` (Apple Vision and Tesseract on the cut pages; a finding is a word both OCRs read alike and differently from the data).

- **XML: long s** is mostly the XML's ſh against the body's round s before h, which the 1609 body text prints (Genesis mixes them): expected, not a fault.
- **OCR: word findings** are mostly OCR misreadings of ſ (f, th) and of worn letters; "both attested" counts those where both readings are real words. The essays (articles) are not in `diff ocr`'s data stream, so their pages show as missing text there (Genesis 11–12).
- What the first pass found: the LLM transcription modernised some sections (annotations, Arguments, essays, margin notes: `heart`, `give`, `Holy`, `God's`, `Christ`, `with` for `hart`, `geue`, `Holie`, `Gods`, `Chriſt`, `vvith`), spelled out the print's macrons (`contrarie` for `cōtrarie`), kept OCR garbage (`mauy`, `charitu`, `rhen`), and in Genesis inserted labels (`(Liturgical note)`) and rewrote notes (`St. Gregory in Ps.`). Most of it is in Genesis and Exodus.

| Pages     | Book            | Verses | XML: text | XML: long s | XML: macron | XML: note digits | XML: note text | XML: note one side | OCR: word findings (both attested) | Checked | Fixes | Posted |
| --------- | --------------- | -----: | --------: | ----------: | ----------: | ---------------: | -------------: | -----------------: | ---------------------------------: | ------- | ----: | ------ |
| 21–173    | Genesis         |   1530 |        58 |         263 |           4 |                1 |             15 |                 17 |                          543 (136) | no      |       |        |
| 174–280   | Exodus          |   1211 |        44 |         201 |           2 |                1 |              7 |                  9 |                           458 (97) | no      |       |        |
| 281–339   | Leviticus       |    858 |        29 |          91 |           3 |                4 |              7 |                  7 |                           190 (35) | no      |       |        |
| 340–417   | Numbers         |   1288 |        37 |          94 |           0 |                2 |              3 |                  8 |                           220 (37) | no      |       |        |
| 418–488   | Deuteronomy     |    959 |        32 |          89 |           1 |                1 |              3 |                  5 |                           211 (32) | no      |       |        |
| 489–535   | Josue           |    658 |        25 |          48 |           0 |                1 |              2 |                  5 |                           140 (24) | no      |       |        |
| 536–584   | Judges          |    618 |        26 |          62 |           0 |                0 |              1 |                  2 |                           143 (37) | no      |       |        |
| 585–591   | Ruth            |     85 |         4 |          17 |           0 |                0 |              0 |                  0 |                             17 (3) | no      |       |        |
| 592–656   | 1 Kings         |    811 |        31 |         118 |           0 |                2 |              4 |                  8 |                           240 (57) | no      |       |        |
| 657–706   | 2 Kings         |    695 |        21 |          85 |           1 |                0 |              2 |                  0 |                           134 (18) | no      |       |        |
| 707–779   | 3 Kings         |    817 |        22 |          57 |           0 |                0 |              4 |                  4 |                           206 (36) | no      |       |        |
| 780–837   | 4 Kings         |    719 |        25 |          65 |           0 |                1 |             14 |                  4 |                           184 (39) | no      |       |        |
| 838–889   | 1 Paralipomenon |    940 |       112 |          53 |           1 |                1 |             19 |                  5 |                           130 (22) | no      |       |        |
| 890–953   | 2 Paralipomenon |    822 |       203 |         114 |           1 |                1 |             20 |                  3 |                           206 (35) | no      |       |        |
| 954–982   | 1 Esdras        |    280 |        28 |          33 |           1 |                0 |              7 |                  2 |                            63 (11) | no      |       |        |
| 983–1008  | 2 Esdras        |    404 |        23 |          49 |           1 |                0 |              3 |                  5 |                            80 (12) | no      |       |        |
| 1009–1030 | Tobias          |    298 |        22 |          38 |           0 |                1 |              4 |                 12 |                            81 (21) | no      |       |        |
| 1031–1055 | Judith          |    346 |        33 |          48 |           3 |                0 |              9 |                  4 |                           104 (26) | no      |       |        |
| 1056–1079 | Esther          |    275 |        36 |          40 |           1 |                1 |             16 |                 13 |                           110 (31) | no      |       |        |
| 1080–1134 | Job             |   1070 |        99 |          86 |           0 |                0 |             28 |                  1 |                           225 (56) | no      |       |        |

## Known before the review

- Pages 1117–1118, 1122–1123 and 1125–1128 (Job) differ from live only by the verse-number merge of `FORCE_MERGE` (`notext=`); they go up with Job's fixes. Page 1009 equals live (its manifest sha1 is stale).
- Pages 982 and 1008 are shared between books: regenerate 1 Esdras, 2 Esdras and Tobias in stream order and check them before posting.
