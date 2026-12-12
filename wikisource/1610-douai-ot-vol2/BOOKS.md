# Book status: 1610 Douai Old Testament, Vol. 2, on Wikisource

[Index:1610 Douai Old Testament.pdf](https://en.wikisource.org/wiki/Index:1610_Douai_Old_Testament.pdf), wiki pages 1–1129 (Psalms to 4 Esdras, with front and back matter). The rules and the evidence ladder are the NT's ([RULES.md](../1582-rhemes-nt/RULES.md), [PLAYBOOK.md](../1582-rhemes-nt/PLAYBOOK.md)); read this volume's [PLAYBOOK.md](PLAYBOOK.md) before starting a book. Fixes go in `fixes/<book>.jsonl`. A book gets a row here once it is in `books.json`; the proposed ranges for the rest are in [README.md](README.md).

Columns:

- **Text pass:** the no-scan pass: Kraken findings the XML (A11777.xml) confirms, the chapter-level `diff xml`, and `sync-odr`.
- **Scan queue:** the items that pass left for agy scan reads.
- **ſh sweep / XML gaps:** `rh.py sh-sweep` and `rh.py xml-gaps`, both read by agy.
- **Fixes:** entries in `fixes/<book>.jsonl` (`odr-original` and `odr` together).

| Pages   | Book     | Chapters | Verses | Text pass  | Scan queue                                                          | ſh sweep | XML gaps | Fixes | Posted |
| ------- | -------- | -------: | -----: | ---------- | ------------------------------------------------------------------- | -------- | -------- | ----: | ------ |
| 267–316 | Proverbs |       31 |    917 | 2026-12-12 | [open](../../docs/audits/2026-12-12-ot-vol2-proverbs-scan-queue.md) | not run  | 27 left  |   117 | no     |

## Proverbs

- Range 267–316 confirmed and in `books.json`; it starts mid-page on 267, after the end of Psalms (Psalms is not in `books.json` yet).
- 2026-12-11: pipeline set up, 74 print fixes (`748f7973`).
- 2026-12-12: text-only pass, 26 Kraken+XML fixes, 2 from the chapter diff, 13 odr restorations (`1be152d6`).
- Open before posting: everything in the scan queue doc above; the odr `arg:1` margin notes (no scan needed); the two `page-breaks --strict` flags at 280–282 (judged false positives on 2026-12-11; the checker cannot record that).

### Proverbs: next steps, in order (2026-12-12)

1. Rebuild the odr `arg:1` margin notes from odr-original (no scans).
2. agy: the scan queue doc's reads (§1), the `n="*"` check and the stars at 24:16, 25:10, 25:20 (§2), `rh.py sh-sweep`, and the 27 XML-gap crops.
3. Split the joined note at 30:15–16 once a scan places the second mark (relettering in both datasets).
4. Optional: teach `pagebreaks.py` a heading catchword, so `page-breaks --strict` is silent at 280–282.
5. Gate (PLAYBOOK §5) and post with the owner's OK. Page 267 is shared with the end of Psalms and waits for it; 268–316 can go first.
