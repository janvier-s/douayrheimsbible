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

All pages 3–1129 are posted and transcluded on Wikisource (2026-12-20); 582 pages are regenerated locally (`status: changed`, including 24 back-matter pages with `[…]` gaps filled) and ready to repost. Book status: [BOOKS.md](../../wikisource/1610-douai-ot-vol2/BOOKS.md); method: [PLAYBOOK.md](../../wikisource/1610-douai-ot-vol2/PLAYBOOK.md).

### XML gaps

`rh.py xml-gaps status` (2026-12-25): 12 gap tokens open, 0 unexplained. All 16 front-matter (pp. 5–13) and 56 back-matter (pp. 1078–1124) XML gaps are filled from the 1610 scans (`ff2a36c`).

- **Explained:** Psalms 4 and 4 Esdras 4 (EEBO duplicate page images, no lost text), Ecclesiasticus 2 (pp. 416 and 418, cut off at the scan edge), Jeremie 1 (p. 581, blurred), Ezechiel 1 (p. 709 "See ●. 39.": absent from the margin in both Wikisource `709.jpg` and IA copy `holiebiblefaithf00mart`, `cffc8f62d`).
- **Lower-confidence reads, for a later look:** "ſo cerly" (p. 816), "1 contended" (p. 951), "Patriarc." (c or e), "Gods" (faint s), "1. Not leaue" (p. 36; the print has "1.").

### ſh & note-digits

- **ſh:** Complete across all 4 passes (`d5c59191c`, `4139c6ca4`, `6403bf463`, `41698094a`).
- **note-digits:** All 66 citation-digit mismatches settled from the scans (20 XML fixes `ff2a36c`, 46 `odr-original` ledger fixes `cffc8f62d`; `triage --detail note-digits` = 0).

### Psalms

- 13:1a1 "ſomtimes" and "ſo endleſſe": the print is damaged.

### Proverbs

- 64 Kraken rows with no XML match (`~/facsimiles/kraken-spike/ot2/proverbs/triage.tsv`), mostly OCR noise.
- The 26 Kraken findings the XML confirms are applied (`1be152d6`).
- Generator warnings: a long foot margin note on 278 and 314 (`SPLIT_NOTES`), and a word-count ratio of 0.77 on 313.

### Other books

- **Isaias 32:1:** the second printed mark of the note falls across a page break.
- **Adopted foreign page `331.wiki`:** retains 1 `W-modern-j` (`''Jerc.'' 1.`) to avoid overwriting another editor's Wikisource page; the underlying data fix (`Iere. 1.`) is in `ecclesiastes.jsonl`.
- **Remaining minor unchecked items:** 5 margin-note garble rows (`lam 4:3` `diſ-ſtreſſe`, `ezech 23` `halitation`, `ezech 29` `nerer`, `osee 5:8` `vvare`, `2-mac 15:15` `vvare`). The other 60+ scan-checked garble words are settled in `A11777.xml` and `odr-original`.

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
