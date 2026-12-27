# 1609–1610 Douay Old Testament: open work

The one living queue for the Old Testament: everything still open, by volume. Close an item by deleting it in the commit that settles it (put the commit or ledger id in the message). Finished reports are archived under `~/Data/11.01-douayrheimsbible/archive/audits/`; the NT has its own queue, [NT.md](NT.md).

Reviewed against the print on 2026-12-18 (owner questions and Vol. 2 tail items closed 2026-12-25). Page links go to the Wikisource page. Working files named `~/facsimiles/...` are outside the repo.

## Vol. 1 (1609): Genesis to Job

Book status: [BOOKS.md](../../wikisource/1609-douai-ot-vol1/BOOKS.md).

- **All 1,135 pages posted on Wikisource** (2026-12-26).
- **ſh:** 165 words are still unreadable and 6 readings conflict, mostly boxes that miss the word. A re-box pilot on Vol. 2 found about no changes, so low value.
- **Argument italics:** the Genesis Arguments are on frozen front pages and were not checked for the inversion seen in Tobias and Judith. Exodus to 2 Esdras were checked (`20c7f435`).
- **Not checked:** catchwords and running heads beyond what lint checks; annotation titles beyond the word alignment.

## Vol. 2 (1610): Psalms to 4 Esdras

All pages 3–1129 are posted and transcluded on Wikisource (587 updated pages reposted 2026-12-26; 0 local pages pending). Book status: [BOOKS.md](../../wikisource/1610-douai-ot-vol2/BOOKS.md); method: [PLAYBOOK.md](../../wikisource/1610-douai-ot-vol2/PLAYBOOK.md).

### XML gaps

`rh.py xml-gaps status` (2026-12-25): 12 gap tokens open, 0 unexplained. All 16 front-matter (pp. 5–13) and 56 back-matter (pp. 1078–1124) XML gaps are filled from the 1610 scans (`ff2a36c`).

- **Explained:** Psalms 4 and 4 Esdras 4 (EEBO duplicate page images, no lost text), Ecclesiasticus 2 (pp. 416 and 418, cut off at the scan edge), Jeremie 1 (p. 581, blurred), Ezechiel 1 (p. 709 "See ●. 39.": absent from the margin in both Wikisource `709.jpg` and IA copy `holiebiblefaithf00mart`, `cffc8f62d`).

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

### Website (`odr`) only

- The margin notes of the Arguments of Osee and of 1 and 2 Machabees, and Isaias arg:1 notes 10 and 11, are ordered or anchored differently from the print.
- Isaias 13:1 note 1: `odr` starts "The 1. against Babylon.", `odr-original` does not.

## Settled by the owner

Read on enlarged crops beside clean letters from the page and confirmed by the owner on 2026-12-27, against cyberdevm's collation (original-douay-rheims#2). Do not reopen without a better copy.

- **Exodus 29, summary:** `burnt`, not `burne` (Vol. 1 p. 256; blotted last letter).
- **4 Kings 5, annotations:** `refrayned`, not `retrayned` (Vol. 1 p. 792; broken f).
- **Psalm 77, annotations:** `Nu. 14`, not `Nr. 14` (Vol. 2 p. 149; half-inked u).
- **Amos 3:4:** `whelpe`, not `whelp` (Vol. 2 p. 832; broken e).

## ODR site data: older questions (2026-11, not re-checked)

From the ODR audits of 2026-11-12 to 16, before the XML and Kraken passes. Several may be settled; check before working on them.

- **Which edition the `odr-original` notes follow:** many notes follow a different version than the page scans. Decide before more word-level work.
- **Daniel 3:90:** `vvordes` is a best reading of the batch's `vvrordes` (medium confidence).
- **Tobias 10:1 (modern):** the readers disagree between "(as then it is was not)" and "(as then it was not)".
- **Genesis 36 note 6 (modern):** ends "Esau's last parting from Jacob. (c)": a margin-letter leak.
- **Glued words** of the "thatare"/"to cometh" kind may remain in the modern annotations (a sweep was not run).
- **Annotation titles:** about 35 W titles not read for VV (none box for Eccles 10:16, Ecclus 48:10, Ps 3:1, Ps 50:2); Gen 17:14 `shal be` and Gen 47:31 `To the beds head.` not read from a lemma strip; hyphenated compounds not checked beyond the scrape.
- **Margin notes:** the 144 notes absent from the Sancta scrape have not had the three-way vote.
