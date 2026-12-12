# Book status: 1610 Douai Old Testament, Vol. 2, on Wikisource

[Index:1610 Douai Old Testament.pdf](https://en.wikisource.org/wiki/Index:1610_Douai_Old_Testament.pdf), wiki pages 1–1129 (Psalms to 4 Esdras, with front and back matter). The rules and the evidence ladder are the NT's ([RULES.md](../1582-rhemes-nt/RULES.md), [PLAYBOOK.md](../1582-rhemes-nt/PLAYBOOK.md)); read this volume's [PLAYBOOK.md](PLAYBOOK.md) before starting a book. Fixes go in `fixes/<book>.jsonl`. A book gets a row here once it is in `books.json`; the proposed ranges for the rest are in [README.md](README.md).

Columns:

- **Text pass:** the no-scan pass: Kraken findings the XML (A11777.xml) confirms, the chapter-level `diff xml`, and `sync-odr`.
- **Scan queue:** the items that pass left for agy scan reads.
- **ſh sweep / XML gaps:** `rh.py sh-sweep` and `rh.py xml-gaps`, both read by agy.
- **Fixes:** entries in `fixes/<book>.jsonl` (`odr-original` and `odr` together).

| Pages     | Book                  | Chapters | Verses | Text pass   | Scan queue                                                          | ſh sweep | XML gaps | Fixes | Posted |
| --------- | --------------------- | -------: | -----: | ----------- | ------------------------------------------------------------------- | -------- | -------- | ----: | ------ |
| 267–316   | Proverbs              |       31 |    917 | 2026-12-12  | [open](../../docs/audits/2026-12-12-ot-vol2-proverbs-scan-queue.md) | not run  | 27 left  |   117 | no     |
| 317–333   | Ecclesiastes          |       12 |    223 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 334–342   | Canticle of Canticles |        8 |    116 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 343–372   | Wisdom                |       19 |    439 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 373–448   | Ecclesiasticus        |       51 |   1589 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 547–649   | Ieremie               |       52 |   1363 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 650–660   | Lamentations          |        5 |    154 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 661–674   | Baruch                |        6 |    213 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 675–768   | Ezechiel              |       48 |   1272 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 769–809   | Daniel                |       14 |    531 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 824–829   | Ioel                  |        3 |     73 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 830–839   | Amos                  |        9 |    147 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 840–841   | Abdias                |        1 |     21 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 842–845   | Ionas                 |        4 |     48 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 846–853   | Micheas               |        7 |    104 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 854–857   | Nahum                 |        3 |     47 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 858–861   | Habacuc               |        3 |     56 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 862–865   | Sophonias             |        3 |     53 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 866–868   | Aggeus                |        2 |     38 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 869–883   | Zacharias             |       14 |    211 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 884–888   | Malachie              |        4 |     55 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 1005–1006 | Prayer of Manasses    |        1 |     15 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 1007–1032 | 3 Esdras              |        9 |    451 | set up only | —                                                                   | not run  | not run  |     0 | no     |
| 1033–1075 | 4 Esdras              |       16 |    873 | set up only | —                                                                   | not run  | not run  |     0 | no     |

## Proverbs

- Range 267–316 confirmed and in `books.json`; it starts mid-page on 267, after the end of Psalms (Psalms is not in `books.json` yet).
- 2026-12-11: pipeline set up, 74 print fixes (`748f7973`).
- 2026-12-12: text-only pass, 26 Kraken+XML fixes, 2 from the chapter diff, 13 odr restorations (`1be152d6`).
- Open before posting: everything in the scan queue doc above; the odr `arg:1` margin notes (no scan needed); ~~the two `page-breaks --strict` flags at 280–282~~ (fixed in the checker, 2026-12-12).

### Proverbs: next steps, in order (2026-12-12)

1. Rebuild the odr `arg:1` margin notes from odr-original (no scans).
2. agy: the scan queue doc's reads (§1), the `n="*"` check and the stars at 24:16, 25:10, 25:20 (§2), `rh.py sh-sweep`, and the 27 XML-gap crops.
3. Split the joined note at 30:15–16 once a scan places the second mark (relettering in both datasets).
4. ~~Teach `pagebreaks.py` a heading catchword~~: done 2026-12-12 (a `<section>` label before the heading); `page-breaks --strict` is silent on Proverbs.
5. Gate (PLAYBOOK §5) and post with the owner's OK. Page 267 is shared with the end of Psalms and waits for it; 268–316 can go first.

## Setup of the other books (2026-12-12)

Every book but Psalms, Isaias, Osee and 1–2 Machabees has a `books.json` entry and generates with the page guard passing (pages not committed). "Set up only" means: the range is checked against the XML `<pb>` and the cut scans, the running heads and title lines come from the Kraken read (sizes provisional, to check on a scan), and no text fix is applied yet. What the generator needed:

- **Shared pages.** Most books start on the previous book's last page. An Argument that starts there is a `TRAILING_ARGUMENTS` entry (Ecclesiastes → Canticle 333, Canticle → Wisdom 342, Wisdom → Ecclesiasticus 372, Baruch → Ezechiel 674, where the whole Argument fits). A title that starts there is a `TRAILING_OPENINGS` entry, new: the next book's own stream up to the last words of the page, from the XML `<pb>` (the lesser prophets from Ioel → Amos, Manasses → 3 Esdras → 4 Esdras). Each shared page is generated with the earlier book.
- **Ecclesiastes 317:** Argument, title and chapter 1 on one page (`ARGUMENT_ON_TITLE_PAGE`).
- **Intros under a title** (the lesser prophets, 3 Esdras): `TITLE_INTROS`.
- **Scans:** Ezechiel lacked p. 749 (added from the Commons scan, OCR'd); the Prayer of Manasses had no folder (1005 from Commons, 1006 = the 3 Esdras scan 001); `SCAN_KEEP` keeps three scans the ordering dropped.
- **Page breaks:** the strict check no longer flags a chapter heading after a `<section>` label (this cleared Proverbs' 280–282 flags too). Left: 432|433 (Ecclesiasticus, "O death" with a large initial) and 748|749 (catchword "chapters." read as a heading); two catchword page starts (421, 856) are in `PAGE_STARTS`, unchecked on a crop.

Not set up yet, because their data text is not the print's: **Isaias** (the "fourth part" essay, pp. 449–451, matches the XML at 13%), **Osee** (the Argument of the twelve lesser prophets, pp. 809–810, modernised; Daniel's last page waits for it), **1 Machabees** (the Machabees essay, pp. 889–891, 17%) and **2 Machabees** (the "sixth age" Continuance essay printed after it, pp. 988–1004, which the data keeps as 1 Machabees intro 1). **Psalms** is last, as planned.

Every set-up book still needs the text pass (Kraken + XML vote, chapter diff, sync-odr, the intros' modern spellings), its scan queue, the ſh sweep and the XML gaps. Lint errors now are data (final ſ, modern J), for that pass.
