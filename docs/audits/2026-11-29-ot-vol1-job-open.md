# 1609 OT Vol. 1, Job (pages 1080-1134; Argument from 1079): open items

Job was set up and generated on 2026-11-29. Its ledger is `wikisource/1609-douai-ot-vol1/fixes/job.jsonl` (24 entries). It is the last book of Vol. 1. Page numbers here are the Index's; the print's own numbers are 20 lower (Index 1133 is print "2113", a misnumbering kept in the running head).

## Scans

The Transkribus split for Job covered only Index 1081-1130. These were added from the Commons PDF at 3840 px, resized to the split's 3519 x 4848, with Tesseract and Vision OCR alongside:
- 1080 (the Argument's second page): `~/facsimiles/transkribus-ot/pages/job-argument-1080.*`. It is kept out of `job/`, because the scan ordering only knows body pages.
- 1131-1134 (the Recapitulation): `job/job-051`…`job-054`.

1135 ("To the Curteous Reader", the volume's last page) is not generated.

## Layout decisions

- **The Argument starts at the foot of Esther's last page (1079) and fills 1080.** `TRAILING_ARGUMENTS['esther']` sets the first part, and `argument_page: 1080` with the new `trailing_rest_paras()` writes the rest as its own page. Its running head is "The argument of Iob." (`volume.json`).
- **The Brief Recapitulation (end matter) follows chapter 42 and its annotations, on 1130-1134.** It is driven by `END_MATTERS` in `overrides.py`, including the closing "THE END OF THE FIRST TOME." under a rule. The ledger can address it now: `loc` gains `end:N` and `end:N:title`.
- **Margin notes that run onto the next page:** 1086, 1106, 1108, 1121 (`SPLIT_NOTES`), and the Recapitulation's note "Much more by loſſe…" on 1130/1131.
- **Words split across pages:** "ex-|cedingly" (1120/1121) and "ac-|knowlege" (1131/1132). On 1130 the print's catchword is "preſeuering" while the next page opens "perſeuering".

## What was rebuilt

- **The Argument and the Recapitulation** were modernised in the data, with their italics inverted and one Recapitulation margin note merged into another. They were rebuilt from A11777.xml, read against the scans span by span. In the Recapitulation the XML's `<hi>` marks the roman spans. The scans corrected the XML in a few places: "three ſpecial freindes", "conflictes, and", "replied", "poſſeſions", "confflictes" (all as printed).
- **Verse text:** "together" (2:11), "inuocating" (9:16) and "iniquitie" (11:11) were modern or misread in the data. The print's misprints "faynred" (4:5) and "of he whole earth" (37:12) were restored. The data's other odd forms ("wirh", "befote", "wotdes", "thc", "multitnde", "roward", "yon", "inferte", "band") are kept as the print's misprints.
- **Margin notes:** part heads 4:sum and 38:1, the September lectionary note, "Iobs" (1:1), vv in italic runs (1:21, 5:7, 18:2, 34:5, 35:2, 36:22), "is" for "iſ" (13:23, 21:13), and a stray "(d)" (31:40).

## Not settled

- **3:7** "ſolitarie, nor" (data) against "not" (XML), **3:23** "darknes" (data) against "darkenes" (XML; the scan's letter is broken), and **21:13** "welth" against "wealth". The crops missed these lines.
- **1080 "cawſes"** (data and scan) against the XML's "cauſes": the italic glyph reads as w.
- **The XML diff still has rows not looked at:** notes-count (15) and note-anchor (6), for example the right-margin "* or reſt from motion." on 1124.

## Report noise

`page-breaks` still lists 1085/1086, 1093/1094, 1107/1108 and 1114/1115. All four were checked on the scans and are correct: the report misreads the margin notes and the drop initial "I".
