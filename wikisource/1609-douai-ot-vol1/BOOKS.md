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

## Round 3 (owner's answers, 2026-12-05)

- **Verse numbering follows the scan, not the Vulgate.** Exod 27 gets the print's verse 22 ("It shal be a perpetual obſeruance"), through a new value entry `exodus 27#verses`. In Lev 11, 46 now begins at "You shal be holie"; the † before "This is the lawe" has no number, like Lev 6:18. Both datasets.
- **The print's `*` notes.** A11777.xml sets 225 margin notes `n="*"`, apart from its 2,655 `∷` notes. 56 of those in Tome 1 were placed on their data note and given `star: true`, so the page prints the `*` in the text and the note in the inner margin (4 Kings 18:4 `therof * Noheſtan.`, `* a peece of braſſe.`). Left out: the Esther letters (C, D, …), Tobias 12:3 (one note numbered 1–7), and 4 placements whose note text disagreed. About 10 more in Tome 1 could not be placed, mostly where the XML has an inline Latin or Hebrew gloss after the starred word; they are listed below for hand work.
- **`*` notes placed by hand.** Since 2026-12-05 a starred note repeats its `*` at the head of the margin note, in the OT and the NT (`generate.star_text`; owner). From the owner's readings of the scans: Exodus 21:2 `* Paying nothing.`, Judith 10:3 `* Sandalia.`, Job 17:13 `* Seol Ἀδὴς Infernus.` (all were ∷ notes); 3 Kings 10:1 `* A wonderful thing…` (`gouernment, but`, `ſhould`, the misprint `Kiges` kept; the XML keys it at 10:12, the data's 10:1 anchor is kept); Tobias 12:3, seven `*` in the text and the margin numbers grouped by line, `1` / `2. 3` / `4. 5` / `6` / `7`. The "Vvorthie, or comparable in dignitie." note is on frozen page 12 already.
- **`*` notes still to check on the scan:**
  - Page 191 ([scan](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/191)), Exodus essay: "in function a \* Prieſt": the margin note "Pſal. 98. v. 6." is missing.
  - Page 734 ([scan](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/734)), 3 Kings 7 article: "\* Sauiours" with the note "Iudic. 3.": is it starred?
  - Esther, pages 1072–1078 ([1072](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/1072), [1073](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/1073), [1074](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/1074), [1075](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/1075), [1076](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/1076), [1078](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/1078)): the lettered references to the Greek additions (A–M, e.g. "\* B chap. 1. v. 1.", "\* D ch. 3. v. 1.", "\* F ch. 3. v. 14.", "\* H ch 13. v. 8.", "\* K ch. 5. v. 2.", "\* Lch. 16. v. 1."), "\* The Greke of the 72. Interpreters." (page 1072, missing), and "Except the 72." (1072 as ∷, 1074 as \*).
- **Notes across pages** (4 Kings 18:4, Josue 9:14): the first page holds the whole note in `<includeonly>`, so the transclusion is joined. The next page shows the rest between `<noinclude>` tags.
- **Josue 9:14/notea:** `tabernacle.` (owner's reading). 1 Kings 15:22 and 23:9 are kept as they are (owner).
- **Page 982:** `cōming` applied by hand (shared page, not regenerable).
- **Index:** every chapter link now points at the page with the chapter's heading. From Judges on they were one page early, and 2 Paralipomenon 27–28 and Iob 17–18, 25–26 were missing. A second chapter on the same page links its chapter subpage, because an Index may list a page only once. The script is `scripts/wikisource/index_chapters_1609.py`; the text is in `index.wiki`.

## Round 4 (2026-12-05)

- **Candidates scanned:** 294 open words in essays, annotations and margin notes, plus the items the agy sessions had logged in `docs/archive/audits/2026-11-29-ot-vol1-*-open.md`. 219 were boxed or anchored on the scans and read twice by agy (gemini-4-neon-medium). Uncertain readings got a second pair of runs with -high.
- **Result:** 60 readings changed in `odr-original` (51141d41), mostly abbreviations and spellings the data had modernised (li., lib., Theod., Eccli., geue, ſaieth, maſter, Auguſtin.). Citation digits that are wrong in the data were also fixed in `odr` (Gen 6:3 mn3 22., Gen 37:35 mn3 17., 4 Kgs 5:19 Tit.). In 72 notes and 13 words the print agrees with the data and the XML is wrong.
- **Joined notes:** 13 notes in Tome 1 joined two margin items with `·`. As the print sets them apart: Exod 24:12 now has its own lectionary note, Job 30:11 and 1 Par 1:24 have their own ∷ notes, and 2 Esd 9:17 has the cross reference `Num 14.` (both datasets). Duplicate citations were dropped from Josue 24:32, 2 Par 35:1, 2 Esd 8:9 and Judith 5:22. The rest are one note across a line or page and stay as they are.
- **Logged open items closed:** Job 3:7 `not`, Judith 5:27 `vvho`, Tobias 13:22 `is` (data right), the 2 Paralipomenon Argument italics (page 889), Job 38:37 (already starred), and Gen 20:14 `il.` (the print's slip). Job 21:13 and the Job Argument's `cauſes` already matched.
- **Genesis intros:** rebuilt in `odr-original` from the frozen pages (dd2602a8). The front-matter crops read ſ in Teſtament, laſt, leſt, Chriſtian, so 11 round-s words were set back to ſ in the data and by hand on frozen pages 16–18.
- **XML edition:** 91 corrections are in `original-douay-rheims-ot` (8a40da4, not pushed).
- **main:** `static/data/odr-original` is synced from this branch (83b850f9, data only).

## Round 5 (2026-12-05)

- **Leviticus 23** (pages 327–329): each feast number 1.–7. stands centred over its ∷ note, as printed; they are `kind: head` notes now. 23:3's "1." was a citation mark and its note was lost: "The Sabbath in memorie that God created al things in ſix daies & reſted the ſeuenth." is back (both datasets). 23:36 reads "memorie of peace" as printed.
- **Tobias 10:3 note a:** `ſorovv`, `vvishing`, roman `S.`.
- **Open candidates:** the ~110 left after round 4 were boxed again on the scans (each item's own sentence as OCR context, both OCRs; essay notes through the essay words at their marker) and read twice by agy: 26 readings changed (9158b693), 19 confirm the data, about 50 still open (wrong box or no box).
- **ſh sweep, part 1** (efa46f64, owner's go-ahead): a pixel test (the s glyph's top against the h's top) settles 3,594 round s; 4,665 other sh/ſh words went to agy, two runs each. 921 round s are the print's ſ and are changed (`odr-original`). agy's calls were checked on 35 random crops, 35 agree. 367 pages reposted.

## Open after the review

Everything that needs the scans, with page links for the owner, is in [docs/audits/OT.md](../../docs/audits/OT.md) (Vol. 1).

- **ſh sweep, part 2** (2026-12-06, not posted): the second agy read of the last 69 sheets used `gemini-4-hydrogen-low` (calibrated: 83/85 against earlier agreed reads). Where both reads say long, 852 round s became ſ (Genesis 333, Exodus 183, 1 Kings 85, Deuteronomy 73, 3 Kings 67, 2 Paralipomenon 52, 4 Kings 41, Esther 15, Job 3), plus Job 17:1 from the owner's reading: 318 pages. Six older whole-text entries are now `superseded_by` ſh entries. Still open: about 385 words agy read as `?` (mostly crop boxes that miss or overrun the word): re-box them from the page TSV before another read. Two data ſ that both runs read as round (found by `rh.py sh-sweep propose`, which also checks that direction): 3 Kings 1:27 "ſhould" and Deut 10:20 "thou ſhalt"; not changed, check on the scan.
- **Not settled on the crops:** about 50 of the round-4 candidates (list and boxes in `~/facsimiles/ot-review-2026-12/u/verdict2.tsv`, `OPEN` rows); from the logs, 1 Par 6:28 Vaſſeni (ſſ or ſl) and Job 8:9 inferre/inſerre.
- **Joined notes left as they are:** 2 Par 36:22 note b ends "· The end of the fifth age." (probably a trailer line, not the note). Judith 8:5 note a joins its ∷-separated parts with " · " where the print has ∷.
- **The XML edition:** 27 rows were ambiguous and 39 were skipped by the guards (crop readings that were not single words). The XML-side typos in `2026-11-29-ot-vol1-margin-notes-open.md` (gloric, Hlias, Leutt, Fahiol, nouer, vetrues, …) are not carried over.
- **Not checked specifically:** catchwords and running heads (beyond what lint checks), and annotation titles beyond the word alignment.

## Review against the print (2026-12-18)

Commits `b5212a15`..`3696f750` (19 touching this folder; 328 ledger lines added or updated; 136 pages regenerated). Nothing posted: 137 pages are `changed`.

- Modernised article and argument notes rebuilt from A11777, Genesis to 3 Kings (95 leftover rows settled from Kraken and scans).
- ſh sweep: 52 entries (50 s→ſ, 2 round-s); 16 Arguments checked for italic/roman inversion (none; 5 word fixes).
- Starred article and marginal notes set as printed (pp. 191, 734, 748); pp. 982 and 1008 now come from the generator.
- The book-by-book queue is closed; still open: [OT.md](../../docs/audits/OT.md).
