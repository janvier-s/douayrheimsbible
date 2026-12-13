# 1582 Rhemes New Testament: open work

The one living queue for the New Testament: everything still open. Close an item by deleting it in the commit that settles it (put the commit or ledger id in the message). Book status is in [BOOKS.md](../../wikisource/1582-rhemes-nt/BOOKS.md); finished reports are in [`docs/archive/audits/`](../archive/audits); the OT has its own queue, [OT.md](OT.md).

Consolidated on 2026-12-13 from the NT scan queue (2026-12-05, with the 2026-12-12 additions in §3.6) and the older NT logs (2026-11-17 to 22) and ODR audits (2026-11-12 to 16). Items already settled in the data were dropped (among them 2 Thess 3:10a1 "cæli" and Romans 3:5a1 "turne il", applied by the Kraken passes of 2026-12-09/10). Items that could not be checked without the scan are marked *(not re-checked)*. Working files named `~/facsimiles/...` are outside the repo.

How A16049.xml marks a star: `<note n="*">` means the margin note itself starts with `*`. Mark 2:25 shows this (scan spot-check, Sancta `mark/3/1`): the text has "and ſo \* the very chalices", the margin has "Amb. li. 2 off. c. 28." with no star, and the XML sets that note with no `n`. Transkribus reads "\*Beza" in the margin of pdf341, where the XML has `n="*"`.

## 1. For the owner to inspect

| Page | What to check |
|---|---|
| [32](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/32), [49](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/49), [120](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/120), [502](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/502) | **The margin `*` added in c2c3046f.** On 41 notes (`star: true`) the star was added to the margin as well as the text, on 28 pages: 32 34 35 36 44 45 49 55 58 65 68 74 75 78 99 106 120 122 125 137 144 152 158 160 502 509 516 562. A16049.xml sets 40 of these margin notes with no `n="*"`. On page 120 (Mark 2:25, "Amb. li. 2 off. c. 28.") the print has the `*` in the text and **no** `*` in the margin. If the other pages are the same, the NT should print the star in the text only (a change to `generate.star_text` for the NT). Nothing has been reverted. |
| [222](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/222), [282](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/282), [356](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/356) | **Margin headings printed as ∷ glosses.** The pages print 31 margin headings with `∷` in the text and the margin (Luke 19:30 "∷ PALME SVNDAY.", John 12:12, Acts 13:17 "∷ Exod."). The XML sets them with no mark, and Matthew and Mark print the same Holy Week headings without one. If these three pages show no ∷, all 31 become `kind: head`. The full list is in section 3.3. |
| [698](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/698) | 2 Peter 2:11 "from our Lord": the data has a ∷ gloss and the XML has `n="*"`. Is it a `*` note, as in the OT (`star: true`)? |
| [4](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/4), [8](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/8), [9](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/9), [14](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/14), [17](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/17), [20](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/20), [27](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/27) | **The Preface (frozen pages): margin notes that the XML sets `n="*"` and the page prints without the star.** They are "Mat. 24, 45, 1 Cor. 4, 1." (4), "Ho. 2 in Mat. …" (8), "Apoc. 5, 1." (9), "The nevv Teſt. printed the yere 1580. in the title." and "Ambroſe. Hierom." (14), "See annot." (17), "Againſt D. Sand. Rocke pag. 147. …" (20), and "Their ſcholers & folovvers." (27). Frozen pages are edited by hand, so they were left alone. |
| [161](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/161), [242](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/242) | **Arguments.** "Hier. in Catal." and "Io. 20, 31." have `n="*"` in the XML, and these pages print them without the star. |
| Preface, not found on any page | The XML sets these `n="*"` notes, and the generated pages don't have them: "Luca 24.", "Act. 8. Confeſs. lib. 12. cap. 14.", "Cochla. c. 11 de Cano. Script. authoritate.", "Na. Teſt. 1580.", "Mar. 14. v. 42.", "Othervviſe Wicleſſe Luther, Caluin, Puritanes.", "Epiph. Haer. 42. Marcionis. …", "See the Annotation vpon S. Iames epiſtle c. 2. v. 21.", "Higinus ep. 2. …". They are probably there in another spelling. Search the frozen pages before adding anything. |

## 2. The agy queue: ſh against sh (not run yet)

In the data, every s before h in the NT is a long ſ (5,011 words with a word box). The print mixes ſh and sh, so each word is read on its own crop.

- **Pixel test** (`sh/feat3.py`, the OT's method: the s glyph's ink top against the h's top, as a share of the h's height). 3,438 words have |r| < 0.12, which the test settles as ſ, so the data is right. The OT's round-s rule (r ≥ 0.22) **does not hold in the NT**: five r ≥ 0.22 crops, italic and roman, were all long ſ (Claude spot-check, `sh/val/s-sheet-1.jpg`). Only the ſ side of the test is used.
- **For agy:** 1,573 crops (1,230 with r outside ±0.12 and 343 whose measurement failed) on 53 sheets of 30, in `~/facsimiles/nt-review-2026-12/sh/ask/s-sheet-*.jpg`. `ask/index.tsv` gives the number, book, loc, word, letter position, page and box for each crop. By book: Matthew 243, Luke 160, John 159, Acts 153, Romans 116, Mark 109, Apocalypse 88, Hebrews 82, 1 Cor 78, and fewer than 50 for each of the others.
- Page images: the Transkribus pages (`~/facsimiles/transkribus/pages/<book>[ -argument]/<page>.jpg`, 1897 wide) and, for Matthew, the Sancta hi-res scans (`~/facsimiles/sancta/matthew/<ch>/hires/<n>.jpg`, 1833 wide). The word boxes (`sh/wb/<book>.json`, from `ocrdiff.word_boxes`) are in the 1897 frame, so they are scaled by each image's width. The crops line up (checked on 8).
- **To resume** (from the repo):
  1. Run each sheet twice: `for s in ~/facsimiles/nt-review-2026-12/sh/ask/s-sheet-*.jpg; do ~/facsimiles/nt-review-2026-12/sh/one.sh $s 1; ~/facsimiles/nt-review-2026-12/sh/one.sh $s 2; done`. The prompt asks L (long ſ), S (round s) or ?. One run writes `ask/run<R>-<sheet>.tsv`. Delete empty ones before a rerun.
  2. Spot-check about 20 S answers yourself, because a round s is a change to the data.
  3. `python3 -I ~/facsimiles/nt-review-2026-12/sh/mkfix.py ~/facsimiles/nt-review-2026-12/sh/ask ~/facsimiles/nt-review-2026-12/sh/wb` (dry run), then add `--write`. It writes ſ→s entries only where both runs say S, each with `allow: ["ls:shift"]`, and skips entries already in the ledger.
  4. Run `rh.py fix apply <book> --write` and `reconcile write <book>`, then check the page diff, lint and the tests.
  5. Post with `--allow-shift ls:<pages> --reason "the print's round s before h (two agy runs)"`, and put the reason in the commit message.

## 3. Open candidates

### 3.1 `*` notes that couldn't be tied to one data note

| Page | Where | XML note (`n="*"`) | Best data match | Why open |
|---|---|---|---|---|
| [31](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/31) | matthew 1 (chapter) | "Gen. 12. 22." | matthew 1:2/cr1 | no 1:1 data note (best matthew 1:2/cr1 0.67, matched 2x) |
| [31](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/31) | matthew 1 (chapter) | "Gen. 21. 29. 38." | matthew 1:2/cr1 | no 1:1 data note (best matthew 1:2/cr1 0.89, matched 2x) |
| [31](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/31) | matthew 1 (chapter) | "1 Par. 2, 5." | matthew 1:12/cr1 | no 1:1 data note (best matthew 1:12/cr1 0.75, matched 3x) |
| [31](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/31) | matthew 1 (chapter) | "2. Par. 36." | matthew 1:12/cr1 | no 1:1 data note (best matthew 1:12/cr1 0.80, matched 3x) |
| [31](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/31) | matthew 1 (chapter) | "1 Par. 3." | matthew 1:12/cr1 | no 1:1 data note (best matthew 1:12/cr1 1.00, matched 3x) |
| [35](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/35) | matthew 3 (chapter) | "Mr. 1, 8." | matthew 3:1/cr1 | no 1:1 data note (best matthew 3:1/cr1 0.50, matched 1x) |
| [300](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/300) | john 19 (chapter) | "Mt. 27, 57. Mr. 15, 42." | john 19:1/cr1 | citation at the verse end (printed with no * in the text): check the margin |
| [358](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/358) | acts 13 (annotations) | "Leo ep. 81 c. 1." | acts 13:25/cr1 | no 1:1 data note (best acts 13:25/cr1 0.40, matched 1x) |
| [365](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/365) | acts 15 (annotations) | "Gen. 48, 15. 16." | acts 15:art1/n4 | no 1:1 data note (best acts 15:art1/n4 0.48, matched 1x) |
| [487](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/487) | 1-corinthians 14 (section) | "Greg. li. 27. Moral. c. 6." | 1-corinthians 14:34/cr2 | no 1:1 data note (best 1-corinthians 14:34/cr2 0.36, matched 1x) |
| [631](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/631) | hebrews None (-) | "In the Engliſh Bible of the yere 1579." | hebrews 13:art1/n7 | no 1:1 data note (best hebrews 13:art1/n7 0.57, matched 2x) |
| [641](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/641) | hebrews 7 (annotations) | "ἱερεῖς ▪" | hebrews 7:art7/n1 | no 1:1 data note (best hebrews 7:art7/n1 1.00, matched 2x) |
| [641](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/641) | hebrews 7 (annotations) | "λειτουργοὶ." | hebrews 7:art7/n1 | no 1:1 data note (best hebrews 7:art7/n1 1.00, matched 2x) |
| [698](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/698) | 2-peter 2 (chapter) | "from our Lord" | 2-peter 2:11/note1 | a ∷ gloss in the data, * in the XML: star: true (∷ to *) needs the scan or the owner |

### 3.2 Joined notes (` · `) left as they are

| Page | Verse | Note | Why open |
|---|---|---|---|
| [385](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/385) | Acts 22:20 note 2 | "Act. 7, 38. · μάρτυρος. · Not only the Principals …" | Note 1 (a word note) already holds "c μάρτυρος. Act. 7, 38." The XML sets "Act. 7, 38." twice, at "Steuen thy" and at "killed him". Which of the two is a margin citation? |
| [421](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/421) | Romans 5:6 note 1 | "ἀσθενῶν · The Heretikes falſely tranſlate …" | Note 2 is "c ἀσθενεῖς". Is "ἀσθενῶν" a margin word of its own, and is it the same word? |
| [471](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/471) | 1 Cor 9:13 note 2 | "c Deu. 18, 1. · τῷ θυσιαστηρίῳ, · the Engliſh bible (1562) …" | The citation is the cross reference and the Greek is note 3. The `c` belongs to either the Greek or the gloss. |
| [496](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/496) | 1 Cor 16:22 note 1 | "c That is, our Lord is come. … · Therfore anathema … · מרן אתה" | Three margin items in one note. Note 2 already holds the Hebrew. |

### 3.3 Margin headings printed as ∷ glosses (kind)

The XML sets each of these as a margin note with no mark, and the data has `kind: gloss`, so the page prints a `∷` in the text and at the head of the note. The owner decides on the three pages in section 1. If they show no ∷, all of them become `kind: head`, in odr-original.

| Page | Note | Text |
|---|---|---|
| [164](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/164) | luke 1:46/note1 | MAGNIFICAT at Euenſong. |
| [165](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/165) | luke 1:68/note1 | BENEDICTVS at Laudes. |
| [169](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/169) | luke 2:29/note1 | NVNC DIMITTIS at Complin. |
| [192](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/192) | luke 9:28/note2 | The TRANSFIGVRATION. |
| [222](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/222) | luke 19:30/note1 | PALME SVNDAY. |
| [223](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/223) | luke 19:45/note2 | MVNDAY |
| [224](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/224) | luke 20:1/note2 | TVESDAY. |
| [227](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/227) | luke 21:7/note1 | TVESDAY night. |
| [229](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/229) | luke 22:7/note2 | MAVNDY Thurſday. |
| [230](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/230) | luke 22:40/note1 | THVRSDAY night. |
| [235](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/235) | luke 23:1/note2 | GOOD FRIDAY. |
| [238](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/238) | luke 24:1/note2 | EASTER DAY. |
| [240](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/240) | luke 24:50/note1 | ASCENSION DAY. |
| [245](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/245) | john 1:29/note3 | AGNVS DEI at Maſſe. |
| [281](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/281) | john 12:2/note1 | PALME SVNDAY eue. |
| [282](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/282) | john 12:12/note1 | PALME SVNDAY. |
| [297](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/297) | john 18:28/note2 | GOOD FRIDAY. |
| [303](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/303) | john 20:26/note1 | LOW SVNDAY. |
| [322](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/322) | acts 2:37/note1 | Contrition. |
| [330](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/330) | acts 5:15/note1 | Peters ſhadovv. |
| [331](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/331) | acts 5:36/note1 | <i>Theudas</i>. |
| [350](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/350) | acts 11:26/note1 | The name of CHRISTIANS. |
| [356](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/356) | acts 13:17/note1 | <i>Exod</i>. |
| [356](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/356) | acts 13:18/note1 | <i>Ioſue.</i> |
| [371](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/371) | acts 17:28/note1 | <i>Aratus.</i> |
| [372](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/372) | acts 17:34/note1 | Dyonyſius Areopagita. |
| [375](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/375) | acts 18:24/note1 | Apollo. |
| [493](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/493) | 1-corinthians 15:33/note1 | <i>Menander</i> |
| [624](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/624) | titus 1:12/note1 | Epimenides. |
| [741](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/741) | apocalypse 7:15/note1 | The glorie of Martyrs. |
| [762](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/762) | apocalypse 19:1/note2 | ALLELVIA |

### 3.4 Word candidates

`rh.py diff ocr` was run on every NT book (`~/facsimiles/nt-review-2026-12/ocr/<book>/`). Where the XML and both OCRs agreed against the data, the reading was applied: 108 words (e2e3f35a) and 1,022 w → vv (aaabc87e). These were not applied (the page is the chapter's first page; an annotation may be a page or two later):

| Page | Place | Data | XML = both OCRs | Why not applied |
|---|---|---|---|---|
| [710](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/710) | 1-john 4:18a7 | anxietie | auxietie | misprint or OCR n/u? |
| [370](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/370) | acts 17:11a1 | hearers | heaters | misprint or OCR r/t? |
| [724](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/724) | apocalypse arg:0 | one, he partly | one, be partly | b/h |
| [726](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/726) | apocalypse 1:13a6 | <i>lámina. | <i>lamina. | accent removed |
| [736](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/736) | apocalypse 5:sum | 9 | 8 | a verse number in the summary |
| [752](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/752) | apocalypse 14:13a1 | <i>a | <i>á | accent added in an italic word |
| [755](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/755) | apocalypse 16:12 | Euphrâtes: | Euphrates: | accent removed |
| [523](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/523) | galatians 1:8a2 | ſay anáthema to | ſay anathema to | accent removed |
| [554](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/554) | philippians 1:1a1 | Grecians | Gracians | æ (Græcians?) |
| [410](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/410) | romans 1:18a7 | deadly | dealdy | misprint? |
| [563](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/563) | colossians arg:0 | al | all | An earlier scan read (`colossians-arg-0-al`, 2026-11-23) has "al" |
| [39](https://en.wikisource.org/wiki/Page:1582_Rhemes_New_Testament.pdf/39) | matthew 4:10a4 | "God onely … Him only" | "God only … Him onely" | An earlier scan read (`matthew-4-10a4-a`, 2026-11-21) has "God onely" |

Also not applied: the summary alignment noise ("He" against "CHAP"); the margin letter `c` that the OCR does not see (1 Thes 5:17, Heb 12:16); the æ words (Zachæus, Cæn., Cæcil., Babylæ, hær.); and John's Argument "Hierome"/"Herome".

The rest of `diff ocr`'s findings are in `~/facsimiles/nt-review-2026-12/ocr-open.tsv` (1,366 rows, with page and box): 459 word findings where both OCRs agree with each other but not with the XML, 693 where neither reading is attested elsewhere, 105 w → vv findings with no XML vote, and 109 vv → w findings. They are mostly OCR misreadings. Pick by book with the PLAYBOOK ladder, and box the real ones for agy as in the OT's `u/sheets.py`.

### 3.5 Other open items

- **Matthew 1 citations:** A16049.xml sets "Gen. 12. 22.", "Gen. 21. 29. 38.", "1 Par. 2, 5.", "2. Par. 36." and "1 Par. 3." as margin notes of their own (several with `n="*"`), while the data's cross references merge them ("Gen. 21. 25. 29. 38.", "1 Par. 3."). Check page 31.
- **1 Peter 1:16–17 and Hebrews 10:16:** the XML sets "Deu. 10. Ro. 2. Gal. 2." (at 1 Pet 1:17) and "Heb. 8, 8." (at Heb 10:16) as notes of their own, while the data's cross references end with them ("Lev. 11, 19. 20, 7. Deu. 10. Ro. 2. Gal. 2.", "Hier. 31, 33, 34. Heb. 8, 8."). The duplicate in the joined note is gone. Whether the print sets two citations is open (pages 684, 654).
- **Apocalypse 19:13** cross reference "Eſ. 63. 1.": is it a stop or a comma after 63? The XML and Vision have a comma, Transkribus a stop (page 763).
- **Apocalypse 10:9** note 2 reads "ſtudy". The note that repeated it read "ſtudie", and so does the XML (page 745).
- **Luke 11:15** note 2 is now "The Goſpel vpō the 3 Sunday in Lent." It is a lectionary note but is stored as a gloss, so the page prints ∷ (page 198).
- **Hebrews 7, annotation 7, note 1:** the XML sets "ἱερεῖς ▪" and "λειτουργοὶ." as two `*` margin notes, and the data has them in one note (page 641).

### 3.6 Left open by the citation/gloss mark fix (2026-12-12, `3dfdca24`)

The commit put 17 swapped citation `*` and gloss marks back in print order (ledger entries `<book>-<c>-<v>-crna`). These were not settled:

- **1 Corinthians 15:3:** held back, not applied. Two notes are both lettered c, and two citations are merged into one entry. Needs a scan read (page 492). The old `janvier-s/odr-wikisource` fix (`758345f9`, merged into `main` as superseded) proposed `<na>[2]</na><cr>[1]</cr>`, citing A16049.xml; `main` keeps `<cr>[1]</cr><na>[2]</na>`.
- **1 Thessalonians 5:17:** applied, but check it against the scan. The XML puts the gloss, and so the letter c, before "Pray"; the Nov 22 fix had the c after it (page 579). See also the margin letter c in section 3.4.
- **Acts 7:16:** the XML has three citations (Gen. 50, Gen. 23, Iosue 24) and the data only the last two, so "Gen. 50" is missing (page 335).
- **Notes with no marker in the verse text:** the generator's new warning (`report.txt`) lists six notes that never reach the page: Matthew 16:28 (page 73), John 1:51 (246), John 21:25 (307), Romans 9:33 (433), 1 Peter 5:14 (692) and 1 John 4:21 (711). Find where the print marks each one before adding a marker.

## 4. Carried over from the older logs (re-checked against the data 2026-12-13)

### 4.1 `c` margin notes the XML has and the data lacks or places differently

From the margin-letter hand review of 2026-11-22 (the bulk letter edits rested on A16049.xml, not the scans). Still so in the data:

- **1 Corinthians 3:8:** XML c note "a maruelous dignitie of spiritual pastors…" at "ovvne labour"; the data has no note.
- **1 Corinthians 16:20:** XML c note "See Ro. 16, 16" at "in a"; the data has only cross reference [1].
- **2 Corinthians 13:11:** XML c note (Greek, empty in the XML) at "be perfect"; the data has only the lectionary note.
- **1 Thessalonians 2:16:** XML c note (Greek) at "vve brethren"; the data has none.
- **Romans 1:2:** XML c note at "holy Scriptures"; the data has none.
- **Apocalypse 1:13:** the text has the letter c before "prieſtly", but the XML's c note (Greek ποδήρη + Sap. 18, 24) is missing.
- **Apocalypse 2:17:** the XML places the c note (ψῆφον calculum) after "vvhite"; the data anchors it before.
- **Lectionary notes with no match between XML and data:** Mark 11:22, Luke 12:32, Luke 21:9, John 19:27, Acts 26:7, Colossians 2:18, 2 Peter 2:13. *(not re-checked)*

### 4.2 `sync-odr`: odr against odr-original (Mark and John, 2026-11-21)

Nothing on this list was fixed, and the differences are still in the data. Check against the scan, then fix `odr` (or the original, if it fails to reproduce the print) as a ledger entry. Regenerate the full list with `rh.py sync-odr mark john --out FILE` (not under `fixes/` or `static/data`). Each item is `loc | odr-original | odr`.

- **Structure (John):** `*` in an annotation margin note only in odr-original: 6:64a14/mn2, 8:34a1/mn2; only in odr: 14:12a1/mn3, 14:12a1/mn4, 20:23a4/mn3, 20:23a4/mn4. The heading *The good Paſtor giueth his life for his ſheepe.* is at 10:11 in odr-original and 10:12 in odr.
- **Words only in odr:** mark 1:8a4/mn2 `li.`; john 5:1/note1 `Imber` · 6:32a2/mn4 `Lu.` · 9:2 `Jesus answered:` · 9:22a2/mn3 `The Church's Excommunication.` · 10:22a4/mn1 `Judas Machabæus.` · 11:21/note1 `also the and day.` · 15:18/note1 `Octob.` · 20:19/note2 `And for peace.` · 20:19a1/mn4 `Mat.` · 21:1 `to the Disciples`.
- **Words only in odr-original:** john 1:16 `al` · 8:21/note1 `in` · 12:6a2/mn◦ `the` · 17:10 `my` · 19:23/note2 `Mt. Mr. Luc.` · 19:39 `the` · 21:17a1 `S.` · 21:19/note1 `Decembris`.
- **Reference letters (owner, decide once):** the print's a, b, c are kept in odr-original and dropped in odr at john arg:0 (9 letters), 4:10, 5:6, 8:12, 9:7, 10:16, 10:30, 11:13, 12:24, 14:16, 20:11. At 5:6/note1, 11:13/note1 and 14:16/note1, odr has a `c` in the note instead.
- **Different words:** mark 2:5/note1 parties / party's · 4:16 thy / they · 5:38 Archſynagogs / Archsynagogue's · 5:41 vvenches / wench's · 6:9a4 vvare / wear · 7:22 vvickedneſſe, / wickednesses, · 11:32 feared / fear · 12:31 they / thy; john 15:26/note2 after / within the Octave, of · 18:sum theeues / thief's · 19:15a1 neere / need · 20:19a1 flightes / slights · 20:19a1 od / of · 21:17a1 cure / care.

### 4.3 Matthew and Mark margin notes (agy candidates, 2026-11-22)

None confirmed; most are citation strings the flash reads got slightly wrong. *(not re-checked)*

- **Matthew 54 (10:26):** the lectionary note "The Gospel for ſome Martyrs, not Biſhops." is in neither the XML nor the margin. Keep it only if the Table of Epistles and Gospels has it (PLAYBOOK step 6).
- **On the scan, not on the page:** matthew 45 `Iac. 1.` · 49 `Mt. 19, 29.`, `Epiph. hæ. 59.` · 71 `Luc. 10, 16` · 78 `Luc. 1, 17.`, `Mal. 4, 5.`, `Niceph. li. 6, c. 17.`, `Greg. Niſſ. de vit. Gregori.` · 93 `Nu. 15, 38.` · 95 `1. Tim. 2.` · mark 123 `Mt. 13, 1.` · 145 `Eſa. 56, 7.` · 159 `Io. 16, 13.` (Matthew 31 `Gen. 12. 22.` is in §3.1.)
- **Not looked at on the scan:** Matthew 31, 34, 36, 41, 43, 45, 49, 52, 59, 68, 71, 74, 78, 83, 86, 88, 90, 93, 95, 98, 107; Mark 118, 123, 140, 145–150, 153, 156, 159.

### 4.4 Mark (Transkribus round, 2026-11-17)

- Shared misreadings worth a look: 11:sum Paſſion (both OCRs: Paſion), 9:12a2 profeſſors/profeſſours, 15:40 Salóme (both OCRs lack the accent; odr has Salome), 14:72 tvviſe. *(not re-checked)*
- 15:29 `<i>\`buildeſt</i>`: a stray backtick is still in the data.

### 4.5 Phase 1 questions for the owner (2026-11-21)

- **19 ornament files** for Commons (initials, a headpiece and a tailpiece; prepared in `~/facsimiles/ornaments-1582-nt/commons`). Only Hebrews has `ornaments: true` in `books.json`. Upload them, or leave ornaments off.
- **Words without print evidence:** Matthew p55 Confeſsing, p58 poſsible., p81 Paſsion., p82 poſsible.; Mark p156 Paſſ./Paſs.; Luke p203 Confeſsors, p219 Quĩquagesme., p221 Confeſsors; Acts p336 Iosuè,, p367 neceſsary, p392 Iesvs,. Several have since changed in the data; one scan collage would settle the rest. *(not re-checked)*

## 5. Not posted

278 of the 800 pages in `wikisource/1582-rhemes-nt/manifest.json` are `changed` (the generated page differs from live). Posting stays with the owner (`rh.py post`).

## 6. ODR site data: older questions (2026-11, not re-checked)

From the ODR audits of 2026-11-12 to 16, before the Kraken passes. Several may be settled; check first.

- **Acts 28:8 and Mark 16:18 glosses:** not located in the print.
- **14 lectionary notes** whose saints or dates are not in the print margin at that verse: perhaps another edition's lectionary, or a page not read. The list is in [`odr-scan-apply-audit.md`](../archive/audits/odr-scan-apply-audit.md).
- **1 John 5:3** (`Mat. 11, v. 30.`) and **Galatians 2:7** (`Calu. li. 4…`): citations in the print's annotation text that modern keeps in `cross_refs`.
- **Annotation titles:** Mark 2:25 `In neceſſity.` and Mark 5:28 `If I ſhal touch.` not read from a lemma strip; case not followed at Matt 17:19 `Why could not We.`, Matt 19:27 `What ſhal We haue.`, John 1:1 `Was the Word,`.
- **37 possessives** in original-spelling notes whose print form needs the scan (saints' days such as `S. Matthew's eue`, and `enemy's`, `fool's`).
