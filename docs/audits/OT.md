# 1609–1610 Douay Old Testament: open work

The one living queue for the Old Testament: everything still open, by volume. Close an item by deleting it in the commit that settles it (put the commit or ledger id in the message). Finished reports are in [`docs/archive/audits/`](../archive/audits); the NT has its own queue, [NT.md](NT.md).

Reviewed against the print on 2026-12-18. Page links go to the Wikisource page. Working files named `~/facsimiles/...` are outside the repo.

## Owner questions

| Where | Question |
|---|---|
| 1 Paralipomenon 6:28 | The print looks like "Vaſleni" (ſ + l) at low resolution; the data has "Vaſſeni" (Vulgate), A11777 "Vaſteni". Keep or change? Crop: `~/facsimiles/push-2026-12-18/e1.jpg`. |
| Esther 10–16, pages [1072](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/1072)–[1079](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/1079) | The print has lettered references A–M in the outer margin; the data has none of the letters, and lacks the B, D and M references ("chap. 1. v. 1.", "ch. 3. v. 1.", "chap. 9. v. 1."). Add them to the pages, and how? Evidence below. |
| Baruch 6:53 | The print has "can not do nothing"; `odr` reads "can do nothing". Does that stand? |
| 2 Machabees 3:1, 3:5, 6:10, 6:11, 6:18, 7:1 | The print's inline numbers are left out of the modern text. Keep it so? |
| Prayer of Manasses | The print runs it as one paragraph; the data's 15 verses are kept. Right? |

Esther, what the print has in the outer margin (wiki page: notes; crops `~/facsimiles/push-2026-12-18/margins-1.jpg`, `margins-2.jpg`; report `report.txt` beside them):

- 1072: "A"; "The Greke of the 72. Interpreters."; "Except the 72."
- 1073: "* B chap. 1. v. 1.", "C", "* D ch. 3. v. 1.", "* ch. 3. v. 3."
- 1074: "E", "* F ch. 3. v. 14.", "ch. 4. v. 17.", "* Except the 72.", "G"
- 1075: no letters
- 1076: "G" (again), "* H ch. 13. v. 8."
- 1077: "I", "* K ch. 5. v. 2."
- 1078: "L" (no "* L ch. 16" seen), "∷ ch. 13. v. 3.", "∷ Ch. 13. v. 6."
- 1079: "* M chap. 9. v. 1."

## Vol. 1 (1609): Genesis to Job

Book status: [BOOKS.md](../../wikisource/1609-douai-ot-vol1/BOOKS.md).

- **Not posted:** 137 of the 1,135 pages differ from the last posted text (`status: changed`). Posting stays with the owner. `rh.py status` over-counts (1,066) because `live_base` in `volume.json` is stale.
- **ſh:** 165 words are still unreadable and 6 readings conflict, mostly boxes that miss the word. A re-box pilot on Vol. 2 found about no changes, so low value.
- **Article and argument notes, left after the rebuild from A11777** (`fa710523`): 1 Esdras arg:0/n1 final stop; 3 Kings n57 ſcriptures/Scriptures; Esther Melito/Melite; Genesis 12:art0/n1 "years"; Genesis arg:0/n10 ":" or "."; Job arg:0/n1; Josue arg:0/n4 books/booke; Tobias arg:0/n2 chap. 13 or 12.
- **Argument italics:** the Genesis Arguments are on frozen front pages and were not checked for the inversion seen in Tobias and Judith. Exodus to 2 Esdras were checked (`20c7f435`).
- **Not checked:** catchwords and running heads beyond what lint checks; annotation titles beyond the word alignment.

## Vol. 2 (1610): Psalms to 4 Esdras

No page is posted yet. Book status: [BOOKS.md](../../wikisource/1610-douai-ot-vol2/BOOKS.md); method: [PLAYBOOK.md](../../wikisource/1610-douai-ot-vol2/PLAYBOOK.md).

### XML gaps

`rh.py xml-gaps status` (2026-12-18): 145 gap tokens open, 125 unexplained.

- **101 unexplained outside Psalms** (Proverbs has none). The usual cause is a crop tile that misses or clips the gap, mostly margin notes and single words; these are not marked unreadable. Proposed patch: place the tiles from the wiki-keyed Kraken ALTO line that holds the gap's neighbouring words (report: `~/facsimiles/push-2026-12-18/report.md`). Whole-word rows not applied: Ecclesiasticus 397, Isaias 460, Jeremie 572, Osee 816, Micheas 851.
- **Psalms: 33 open (24 unexplained).** They need margin strips at 1.4x placed by hand.
- 4 Esdras: the 4 left are EEBO duplicate page images, not lost text.

### ſh

The sweep is applied (`d53e3f55`, `6cb8d799`). The words read as "?" (cut or misaligned crops) were left unchanged; a re-box pilot found no change, so low value.

### Psalms

- 13:1a1 "ſomtimes" and "ſo endleſſe": the print is damaged.
- **Annotation titles:** 14:1a1 The/the, 50:19a3 ſacrifice/Sacrifice, 77:40a1 final stop or "?" (lemma line not found); 49:14a1, the print has "23." before the lemma and the ledger refuses the edit.
- **Preface:** about 40 rows with mislocated crops, and its margin notes (rows "LEFT" in `~/facsimiles/push-2026-12-18/rb-log.tsv`).
- 98:6 note 1 "q. 23. in leuit." has no marker in the verse, so it never reaches the page.
- **Kraken candidates worth a crop** (the rest of the 184 rows are OCR noise): 160 keper/Care (p. 301), 163 that/Heare not (p. 307), 178 and/Salomon (p. 315), 118/177 not/nor, 117 eſpecially/eſpecialy, 116 yongmen/youngmen, 153 offſprings/ofſprings, 171 things/thinges.

### Proverbs

- 64 Kraken rows with no XML match (`~/facsimiles/kraken-spike/ot2/proverbs/triage.tsv`), mostly OCR noise.
- Generator warnings: a long foot margin note on 278 and 314 (`SPLIT_NOTES`), and a word-count ratio of 0.77 on 313.

### Other books

- **Isaias 32:1:** the second printed mark of the note falls across a page break.
- **Ecclesiastes 11:3 note c:** the XML has a gap; the note is in the margin of p. 332, not read.
- **Words not applied as likely garble or a shared misread, not read on the scan:**
  - Isaias: `iſles` for `ashes` (1:31), `lewes`, `hingdom`, `thal`, `ſpitit`, `yineyard`, `inhatiter`, `obl on`, `mighreſt`.
  - Jeremie: `ſlaughter` (7:32, 46:21), `Gods grace` (XML `God`), `Neregel` (39:13), `eielids runne` (9:18), `diſtreſſe` (13:12 note b), `Aëlam` (49:36).
  - Lamentations: `pong` (1:18), `ber` (2:9), `diſſtreſſe` (4:3 note b).
  - Ezechiel: `paniſheth`, `calaminitie`, `pulluted`, `halitation`, `Sanit`, `nerer`, `dſſipate`, `youngmen`, `neitheir`, `ſcotned`, `tevvitte`, `excelſe` (16:31), `Excelleſes`, `ſenne` (8:15), `propher`, `diſcargeth`.
  - Daniel: `enuches` (1:7), `earsh` (2:43), `Nobuchodonoſor` (2:46), `ſetteh` (3:sum), `chatiſment` (4:34), `begotten;` (7:9 note).
  - Lesser prophets: `hatueſt`, `puſtures` (Osee 6:11, 13:6), `kindom` (Osee 7:sum), `ſancrifications` (Amos 7:9), `vered` (Sophonias 1:8 note), `reductio` (Aggeus 1:2 note), `deſtructio` (Zacharias 1:12 note), `preferrig`, `vndeſerued` (Malachie 1:2, 1:4 notes), `vvare` (Osee 5:8 note), `af` (Amos 1:1), `tô` (Habacuc 1:17), `thon` (Osee 9:1), `hane` (Sophonias 2:8).
  - Machabees: `accordidg`, `ſate` (14:9), `ſpate` (13:5), `wriring` (14:27), `eare` (2 Mac 7:7), `fathets` (7:37), `cotaminated` (8:2), `holdnes`, `inſtitueth` (10:sum), `bad` (11:1 note), `vvare` (15:15 note), `omite`, `vvo`, `Likervviſe` (15:12a1).
  - 3 Esdras: `comanded` (6:24), `Careé` (5:32).

### Website (`odr`) only

- The margin notes of the Arguments of Osee and of 1 and 2 Machabees, and Isaias arg:1 notes 10 and 11, are ordered or anchored differently from the print.
- Isaias 13:1 note 1: `odr` starts "The 1. against Babylon.", `odr-original` does not.

## ODR site data: older questions (2026-11, not re-checked)

From the ODR audits of 2026-11-12 to 16, before the XML and Kraken passes. Several may be settled; check before working on them.

- **Which edition the `odr-original` notes follow:** many notes follow a different version than the page scans. Decide before more word-level work.
- **Daniel 3:90:** `vvordes` is a best reading of the batch's `vvrordes` (medium confidence).
- **Tobias 10:1 (modern):** the readers disagree between "(as then it is was not)" and "(as then it was not)".
- **Genesis 36 note 6 (modern):** ends "Esau's last parting from Jacob. (c)": a margin-letter leak.
- **Glued words** of the "thatare"/"to cometh" kind may remain in the modern annotations (a sweep was not run).
- **Annotation titles:** about 35 W titles not read for VV (none box for Eccles 10:16, Ecclus 48:10, Ps 3:1, Ps 50:2); Gen 17:14 `shal be` and Gen 47:31 `To the beds head.` not read from a lemma strip; hyphenated compounds not checked beyond the scrape.
- **Margin notes:** the 144 notes absent from the Sancta scrape have not had the three-way vote.
