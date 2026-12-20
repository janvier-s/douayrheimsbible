# Book status: 1610 Douai Old Testament, Vol. 2, on Wikisource

[Index:1610 Douai Old Testament.pdf](https://en.wikisource.org/wiki/Index:1610_Douai_Old_Testament.pdf), wiki pages 1–1129 (Psalms to 4 Esdras, with front and back matter). The rules and the evidence ladder are the NT's ([RULES.md](../1582-rhemes-nt/RULES.md), [PLAYBOOK.md](../1582-rhemes-nt/PLAYBOOK.md)); read this volume's [PLAYBOOK.md](PLAYBOOK.md) before starting a book. Fixes go in `fixes/<book>.jsonl`. A book gets a row here once it is in `books.json`; the proposed ranges for the rest are in [README.md](README.md).

Status (2026-12-20): all pages 3–1129 are posted and the main namespace is transcluded (1,465 pages). The dated notes below are the pre-post setup record.

Columns:

- **Text pass:** the no-scan pass: Kraken findings the XML (A11777.xml) confirms, the chapter-level `diff xml`, and `sync-odr`.
- **Scan queue:** the items that pass left for agy scan reads.
- **ſh sweep / XML gaps:** `rh.py sh-sweep` and `rh.py xml-gaps`, both read by agy.
- **Fixes:** entries in `fixes/<book>.jsonl` (`odr-original` and `odr` together).

| Pages     | Book                  | Chapters | Verses | Text pass  | Scan queue                                                       | ſh sweep | XML gaps | Fixes | Posted |
| --------- | --------------------- | -------: | -----: | ---------- | ---------------------------------------------------------------- | -------- | -------- | ----: | ------ |
| 3–266     | Psalms                |      150 |        | 2026-12-12 | [open](../../docs/audits/OT.md#psalms)                           | 12-18    | 4 left   |   941 | yes    |
| 267–316   | Proverbs              |       31 |    917 | 2026-12-12 | [open](../../docs/audits/OT.md#proverbs)                         | 12-18    | none     |   198 | yes    |
| 317–333   | Ecclesiastes          |       12 |    223 | 2026-12-12 | [open](../../docs/audits/OT.md#ecclesiastes)                     | 12-18    | none     |    63 | yes    |
| 334–342   | Canticle of Canticles |        8 |    116 | 2026-12-12 | [open](../../docs/audits/OT.md#canticle-of-canticles)            | 12-18    | none     |    39 | yes    |
| 343–372   | Wisdom                |       19 |    439 | 2026-12-12 | [open](../../docs/audits/OT.md#wisdom)                           | 12-18    | none     |    63 | yes    |
| 373–448   | Ecclesiasticus        |       51 |   1589 | 2026-12-12 | [open](../../docs/audits/OT.md#ecclesiasticus)                   | 12-18    | 2 left   |   123 | yes    |
| 449–546   | Isaias                |       66 |   1292 | 2026-12-12 | [open](../../docs/audits/OT.md#isaias)                           | 12-18    | none     |   207 | yes    |
| 547–649   | Ieremie               |       52 |   1363 | 2026-12-12 | [open](../../docs/audits/OT.md#ieremie)                          | 12-18    | 1 left   |   138 | yes    |
| 650–660   | Lamentations          |        5 |    154 | 2026-12-12 | [open](../../docs/audits/OT.md#lamentations)                     | 12-18    | none     |    15 | yes    |
| 661–674   | Baruch                |        6 |    213 | 2026-12-12 | [open](../../docs/audits/OT.md#baruch)                           | 12-18    | none     |    16 | yes    |
| 675–768   | Ezechiel              |       48 |   1272 | 2026-12-12 | [open](../../docs/audits/OT.md#ezechiel)                         | 12-18    | 1 left   |   243 | yes    |
| 769–809   | Daniel                |       14 |    531 | 2026-12-12 | [open](../../docs/audits/OT.md#daniel)                           | 12-18    | none     |   141 | yes    |
| 810–823   | Osee                  |       14 |    198 | 2026-12-12 | [open](../../docs/audits/OT.md#lesser-prophets-osee-to-malachie) | 12-18    | none     |    45 | yes    |
| 824–829   | Ioel                  |        3 |     73 | 2026-12-12 | [open](../../docs/audits/OT.md#lesser-prophets-osee-to-malachie) | 12-18    | none     |    19 | yes    |
| 830–839   | Amos                  |        9 |    147 | 2026-12-12 | [open](../../docs/audits/OT.md#lesser-prophets-osee-to-malachie) | 12-18    | none     |    45 | yes    |
| 840–841   | Abdias                |        1 |     21 | 2026-12-12 | [open](../../docs/audits/OT.md#lesser-prophets-osee-to-malachie) | 12-18    | none     |     7 | yes    |
| 842–845   | Ionas                 |        4 |     48 | 2026-12-12 | [open](../../docs/audits/OT.md#lesser-prophets-osee-to-malachie) | 12-18    | none     |    16 | yes    |
| 846–853   | Micheas               |        7 |    104 | 2026-12-12 | [open](../../docs/audits/OT.md#lesser-prophets-osee-to-malachie) | 12-18    | none     |    28 | yes    |
| 854–857   | Nahum                 |        3 |     47 | 2026-12-12 | [open](../../docs/audits/OT.md#lesser-prophets-osee-to-malachie) | 12-18    | none     |    12 | yes    |
| 858–861   | Habacuc               |        3 |     56 | 2026-12-12 | [open](../../docs/audits/OT.md#lesser-prophets-osee-to-malachie) | 12-18    | none     |    20 | yes    |
| 862–865   | Sophonias             |        3 |     53 | 2026-12-12 | [open](../../docs/audits/OT.md#lesser-prophets-osee-to-malachie) | 12-18    | none     |    13 | yes    |
| 866–868   | Aggeus                |        2 |     38 | 2026-12-12 | [open](../../docs/audits/OT.md#lesser-prophets-osee-to-malachie) | 12-18    | none     |    20 | yes    |
| 869–883   | Zacharias             |       14 |    211 | 2026-12-12 | [open](../../docs/audits/OT.md#lesser-prophets-osee-to-malachie) | 12-18    | none     |    43 | yes    |
| 884–888   | Malachie              |        4 |     55 | 2026-12-12 | [open](../../docs/audits/OT.md#lesser-prophets-osee-to-malachie) | 12-18    | none     |    26 | yes    |
| 889–946   | 1 Machabees           |       16 |    929 | 2026-12-12 | [open](../../docs/audits/OT.md#1-and-2-machabees)                | 12-18    | none     |   122 | yes    |
| 947–1004  | 2 Machabees           |       15 |    558 | 2026-12-12 | [open](../../docs/audits/OT.md#1-and-2-machabees)                | 12-18    | none     |   104 | yes    |
| 1005–1006 | Prayer of Manasses    |        1 |     15 | 2026-12-12 | [open](../../docs/audits/OT.md#prayer-of-manasses)               | 12-18    | none     |    22 | yes    |
| 1007–1032 | 3 Esdras              |        9 |    451 | 2026-12-12 | [open](../../docs/audits/OT.md#3-esdras)                         | 12-18    | none     |    18 | yes    |
| 1033–1075 | 4 Esdras              |       16 |    873 | 2026-12-12 | [open](../../docs/audits/OT.md#4-esdras)                         | 12-18    | 4 left   |    59 | yes    |

## Volume-wide XML gap and sync-odr passes (2026-12-12)

- **XML gaps, no scans:** `xml-gaps` `align`, `vote` and `infer` on every book took the open gaps from 498 to 385 (`12811e6` in original-douay-rheims-ot). The fills are not scan-checked. The rest need `crops` (agy).
- **sync-odr review:** the differences that change a word were checked against A11777.xml (and the Kraken read for `odr-original` typos), and 44 fixes were ledgered (`*-sync-m` in `odr`, `*-sync-o` in `odr-original`). Read: the structure, unlike-word, rare-word, missing-word and word-count differences. Not read: about 1,200 near-spelling and 470 spelling lines. `isaie 44:9/notec` is left open.
- **Lint:** 2 Machabees generated alone no longer reports `E-verse` on p. 947 (`OPENS_AT_VERSE`).

## Proverbs

- Range 267–316 confirmed and in `books.json`; it starts mid-page on 267, after the end of Psalms.
- 2026-12-11: pipeline set up, 74 print fixes (`748f7973`).
- 2026-12-12: text-only pass, 26 Kraken+XML fixes, 2 from the chapter diff, 13 odr restorations (`1be152d6`).
- Open before posting: everything in the scan queue doc above; ~~the two `page-breaks --strict` flags at 280–282~~ (fixed in the checker, 2026-12-12).

### Proverbs: next steps, in order (2026-12-12)

1. ~~Rebuild the odr `arg:1` margin notes from odr-original~~: done 2026-12-12.
2. agy: the scan queue doc's reads (§1), the `n="*"` check and the stars at 24:16, 25:10, 25:20 (§2), `rh.py sh-sweep`, and the 27 XML-gap crops.
3. Split the joined note at 30:15–16 once a scan places the second mark (relettering in both datasets).
4. ~~Teach `pagebreaks.py` a heading catchword~~: done 2026-12-12 (a `<section>` label before the heading); `page-breaks --strict` is silent on Proverbs.
5. Gate (PLAYBOOK §5) and post with the owner's OK. Page 267 is shared with the end of Psalms and waits for it; 268–316 can go first.

## Setup of the other books (2026-12-12)

Every book has a `books.json` entry; all but Psalms generate with the page guard passing (pages not committed). "Set up only" means: the range is checked against the XML `<pb>` and the cut scans, the running heads and title lines come from the Kraken read (sizes provisional, to check on a scan), and no text fix is applied yet. What the generator needed:

- **Shared pages.** Most books start on the previous book's last page. An Argument that starts there is a `TRAILING_ARGUMENTS` entry (Ecclesiastes → Canticle 333, Canticle → Wisdom 342, Wisdom → Ecclesiasticus 372, Baruch → Ezechiel 674, where the whole Argument fits). A title that starts there is a `TRAILING_OPENINGS` entry, new: the next book's own stream up to the last words of the page, from the XML `<pb>` (the lesser prophets from Ioel → Amos, Manasses → 3 Esdras → 4 Esdras). Each shared page is generated with the earlier book.
- **Ecclesiastes 317:** Argument, title and chapter 1 on one page (`ARGUMENT_ON_TITLE_PAGE`).
- **Intros under a title** (the lesser prophets, 3 Esdras): `TITLE_INTROS`.
- **Scans:** Ezechiel lacked p. 749 (added from the Commons scan, OCR'd); the Prayer of Manasses had no folder (1005 from Commons, 1006 = the 3 Esdras scan 001); `SCAN_KEEP` keeps three scans the ordering dropped.
- **Page breaks:** the strict check no longer flags a chapter heading after a `<section>` label (this cleared Proverbs' 280–282 flags too). Left: 432|433 (Ecclesiasticus, "O death" with a large initial) and 748|749 (catchword "chapters." read as a heading); two catchword page starts (421, 856) are in `PAGE_STARTS`, unchecked on a crop.

### Isaias, Osee, 1–2 Machabees: essays rebuilt from the XML (2026-12-12)

Their data essays were not the print's text (a modernised transcription, 13–17% match with the XML), so they were rebuilt without scans: the XML text, with the Kraken read deciding where the XML and the old data differ by a word or the XML has a gap; margin notes paired with the old data's by similarity, the ones the XML lacks kept in the print's spelling; æ/œ restored where the XML (TCP) expands them and Kraken shows the ligature. One ledger entry per field (`<book>-arg-N-{title,text,notes}-xml`), with `allow` for the expected fidelity shifts (long s now the print's; the old notes carried lemma text; italics follow the XML `<hi>`). The rebuilt essays: Isaias intro 1 (the fourth part, pp. 449–451), Osee intro 1 (the twelve lesser Prophets, pp. 809–810), 1 Machabees intro 0 (pp. 889–891) and intro 1 (the sixth-age Continuance, pp. 988–1004, which the data also keeps as 2 Machabees `endMatters[0]`, the copy that is printed).

- **Isaias 449–546:** the fourth-part essay and Isaias's own Argument on 449–452 (`ARGUMENT_TITLES`, `ARGUMENT_BREAKS`), title on 453.
- **Osee 810–823:** the Argument of the lesser prophets starts on Daniel's last page (`TRAILING_ARGUMENTS` daniel → osee, intro 1) and ends on 810 with Osee's title and summary; chapter 1 opens 811 (`PAGE_STARTS` `@chap`; the generator now carries the chapter label to the next page's heading, `carry_chapter_sentinels`). The cut scans lacked 810: added from the Commons scan and OCR'd (`osee-000a`).
- **1 Machabees 889–946:** the essay on 889–891, with its subheading set with the title lines; title on 892 (`SCAN_KEEP` keeps the 892 scan the ordering dropped).
- **2 Machabees 947–1004:** opened on 1 Machabees' last page (946, `TRAILING_OPENINGS`). The Continuance essay follows the last annotation on 988–1004: data `endMatters[0]`, given the rebuilt text (`2-machabees-end-0-*-xml`); `END_MATTERS` with `essay=True` gives it the label `2-machabees-essay16`, and `mainspace.py` now takes an essay after the last chapter (title in `mainspace.json`; not exercised until Vol. 2 has pages in mainspace). Its running heads are `running_overrides` in `volume.json`. Scans 989–1004 added from Commons and OCR'd (`2-machabees-044`…`059`). The 987/988 break splits _En-gliſh_ (`SPLIT_WORDS`, `CATCHWORDS`; the data had English).
- **Scan queue for these:** the braced name lists on Osee 810 ("Iuda, Beniamin…" / "Ephraim, Ioſeph…"), in neither the XML nor the data; italics the old data had on names the XML leaves roman (1 Machabees: _S. Ieroms_, _S. Iames_, _S. Peter_…; Isaias: _leſt_); the 1 Machabees note "figures of the B virgin" (XML, no point; the old data had "B."); the Osee Argument title, set as "PROPHECIES." with Kraken (the XML has "PROPHECLES."); the data's Isaias p. 452 "yeares, and", where Kraken reads "yeares and".
- **Done 2026-12-12:** the odr intros were rebuilt from odr-original, and the Argument pages have their running heads (`volume.json` `running_overrides`, read from Kraken).
- **Open:** page break 523|524 (Isaias: the data's "he are me" for the print's catchword _HEARE_, a text-pass fix).

### Psalms (2026-12-12): verses, commentary and page cuts as the print has them

- **Set up:** the Proemial Annotations on 3–14, PSALME headings, Psalm 118's general annotations before its verse 1 (`after_verse: 0`), Psalm 28's annotation inside verse 1 (`ANNOT_IN_VERSE`, p. 59).
- **Modern-spelling pieces rebuilt** from the XML and Kraken: the articles of Psalms 118, 119 and 141 and the Psalm 150 end matter (`fixes/psalms.jsonl`, scan check pending).
- **Layout comes from Kraken** (`"ocr": "kraken"`): the Tesseract split loses much of many pages. Write it first: `python3 -I scripts/wikisource/rhemes/kraken_tsv.py psalms 15 252`. The other Vol. 2 books still use the split; some of their pages have the same loss.
- **Verses and titles (owner 2026-12-12: as the print has it):** every psalm verse starts a new line. A title that shares its data verse with the psalm's first line is set on its own, and the drop initial goes on that line, not on the title (`rhemes/psalter.py`). The initial's place comes from the data's capitals and the Kraken indent; agy was out of quota, so not checked on a scan.
- **Commentary:** a lettered gloss starts in the margin beside its verse and, when long, runs on in the column. A verse with any such gloss gets its lettered glosses in the column, each with ∷, **where the print has them**: under the verse, under the title, before the psalm, or after later verses (Psalm 28 sets them all after verse 11). `commentary.json` records that place from the Kraken word positions: `python3 -I scripts/wikisource/rhemes/commentary.py psalms 15 266`. Not checked on a scan. The print's smaller type is not reproduced.
- **Page cuts:** checked against Kraken's foot and head lines; the wrong ones are fixed (PSALME catchwords, `PAGE_STARTS`). Word-count warnings remain on 18 pages; the ones sampled cut right.
- **Open, data:** verses 21:28 and 41:9 each hold two verses of the print, so their commentary sits after the second (pp. 48, 84-85). Others may too. Splitting them is a data fix that needs a scan check.
- **Also open:** what every set-up book needs (below). The 4 `E-longs` lint errors are gone.

Every set-up book still needs the text pass (Kraken + XML vote, chapter diff, sync-odr, the intros' modern spellings), its scan queue, the ſh sweep and the XML gaps. Lint errors now are data (final ſ, modern J), for that pass.

**`*` notes (2026-12-12).** Set for all books from `A11777.xml` `n="*"`, checked against the Kraken reads; open items in `docs/audits/OT.md` (Vol. 2, `*` notes).

**Joined notes (2026-12-12).** Separated from `A11777.xml`; open items in `docs/audits/OT.md` (Vol. 2, joined notes).

## Review against the print (2026-12-18)

Commits `bdde9259`..`e5415a25` (31 touching this folder; 558 ledger lines added or updated). At that review no page was posted; all were posted 2026-12-19/20.

- Psalms: 214 of 225 word-table rows and the preface read; Psalm 21:18, 25:5a1 and 43:4 notes; annotation titles.
- Proverbs: letter marks, the 30:15–16 split, second printed marks; `*` notes confirmed across the volume; anchors moved to the printed marks.
- ſh sweep: 24 entries over 16 books, Psalms 33, Proverbs 2 (`d53e3f55`, `6cb8d799`).
- XML gaps (filled in `original-douay-rheims-ot`): 12 open, 1 unexplained (2026-12-18).
- Still open: [OT.md](../../docs/audits/OT.md).
