# XML gaps, 1 Paralipomenon to 2 Esdras (round 2)

XML file: `original-douay-rheims-ot/A11777.xml`. "pb" is the printed page; add 20 for the wiki page. This round was the first run of `rh.py xml-gaps` (see `scripts/wikisource/rhemes/xmlgaps/README.md`). Working files are in `~/facsimiles/xml-gaps-ot/1-paralipomenon-2-esdras/`.

4 Kings needed no pass: its 83 original gaps were filled when its pages were made (original-douay-rheims-ot d209337 … d13b73b). The next books of volume 1 with gaps were 1 Paralipomenon (4), 2 Paralipomenon (36) and 2 Esdras (3): 41 gap tokens, 43 gap elements.

## Passes (2026-11-28)

| Stage | Gap elements | Commit (original-douay-rheims-ot) |
|---|---|---|
| a. Note alignment with the JSON: 13 gap-only rows, 1 lone mark, 7 whole-word replacements of misread letters (`a-align.tsv`, `a-align-whole.tsv`) | 21 | d07e83d |
| b. JSON word + Vision vote: "began ro reigne" (p. 913). The scan shows the misprint "ro", which the XML keeps | 1 | 51216ce |
| c. Single-reading inference: no gap qualified | 0 | |
| d. Scan crops: 8 gap-only rows, 7 whole-word rows; also p. 908 `<hi>Maſters.</hi>` → `<hi>Mat.</hi>` (`d-scan.tsv`) | 17 | 51216ce |

Stage a placed the notes on pp. 936–943 because the XML keeps the Continuance essay printed before 1 Esdras inside the 2 Paralipomenon div, while the JSON has it as 1-esdras `arg:0`/`arg:1`. The tool now searches the next book's `arg:` texts too.

## JSON differs from the print

Applied as ledger entries in `wikisource/1609-douai-ot-vol1/fixes/2-paralipomenon.jsonl` (target odr-original). Pages 925 and 940 were regenerated. **Both were already posted and need a repost.**

| Ledger id | Print |
|---|---|
| 2-paralipomenon-23-5-note1-vvekelie | *the vvekelie vvatch.* (p. 905; JSON "the weekelie watch") |
| 2-paralipomenon-30-19-notea-necesitie | nece-\|ſitie (p. 920; JSON neceſſitie; `allow ls:loss`) |

## Left open (explained in `wikisource/1609-douai-ot-vol1/xml-gaps-explained.tsv`)

- **2 Paralipomenon pp. 920–921.** These two gaps are `reason="duplicate" extent="1 page"`: EEBO's duplicated page images, not lost text. `status` treats them as explained.
- **2 Esdras p. 989, "no●" and "●acobus."** This page holds the Annotations on Tobias, Judith and the other disputed books, printed after Nehemiah. There is no scan or OCR of it in `~/facsimiles` (the Tobias OCR starts at p. 992), and the tobias JSON argument is in modern spelling ("Jews' Canon"). Read it when Tobias is prepared.

## Noticed, not changed

- **p. 930 margin.** The XML reads "fanious"; the print has "famous". This is an XML misread away from any gap.
- **Page 925.** The print marks the "vvekelie vvatch" note with `*` in the left margin. The page renders it as `∷` on the right.

## Follow-up (2026-11-28): the open items closed

- **2 Esdras p. 989.** Printed p. 989 lies past the vol. 1 PDF (wiki 1008 = printed 988), so there is still no scan. Filled from the Peters reprint (`~/facsimiles/ocr-2026-11-12/peters-columns/v1/p-980.txt`), checked for letter identity only: "no●" → "nor" (Peters "nor"; the same Annotations, earlier, read "lewes Canon, nor at firſt"), and the margin "●acobus." → "Iacobus." (Peters "Jacobus."; the print sets J as I). Rows in `~/facsimiles/xml-gaps-ot/1-paralipomenon-2-esdras/e-peters.tsv`. Volume 1 now has no open gaps except the two EEBO duplicate pages.
- **p. 930 (printed).** XML "fa-|nious" → "fa-|mous"; Transkribus and Vision both read "mous,".
- **Page 925.** New override `STAR_NOTES` (overrides.py): a verse gloss the print marks with `*` and sets in the inner margin renders like a starred citation. 2 Par 23:5 now reads `* {{outside L|''the vvekelie vvatch''.}}`; checked on scan 2-paralipomenon-036. Lint needs `--allow-loss quad:925` (two ∷ fewer, decided). Page 925 needs a repost (it already did, for the round-2 text fix).
