# 1609 OT Vol. 1, Esther (pages 1056-1079; Argument from 1055): open items

Esther was set up and generated on 2026-11-29. Its ledger is `wikisource/1609-douai-ot-vol1/fixes/esther.jsonl` (23 applied, 1 superseded). Every difference between the data and A11777.xml was read on the scan, apart from the items below. The page numbers here are the Index's; the print's own numbers are 20 lower (Index 1061 is print 1041).

## Layout decisions

- **The Argument begins at the foot of Judith's last page (1055) and runs onto 1056.** It is `TRAILING_ARGUMENTS['judith']` in `overrides.py`. Its third paragraph follows a rule and has its own drop initial (`rule_paras`). That paragraph is not in the XML, so it was read from the scan alone.
- **S. Jerome's notes on the Greek parts (10:3, 11:1, 12:6, 13:7, 15:1, 15:3)** are set as paragraphs of their own after (or, for 15:1, before) their verse, with the verse's other notes anchored inside them. This is driven by `NOTE_PARAGRAPHS` in `overrides.py`.
- **7:9/7:10:** the print sets "To whom the king ſaid: Hang him vpon it." at the end of 7:9. Both `odr-original` and `odr` now divide the verses there.
- **The long margin notes on 1063, 1065 and 1066 run on to the next page.** They are split where the print breaks them ("peti-|tion", "the Iewes|with prayers", "due to|kinges").

## The margin-note diff against the XML

The print itself has these misprints, so the data keeps them: "paraſite" (1:16 c), "fnrie" (3:7 b), "inſtice" (9:1 a) and "fauouter" (12:6 a). These were set back to the print: "VVhere" (13:3 a), "vvorld" (14:11 a), "wemen" (15:8 b) and "excelled" (15:16 c).

## Known report noise

- **`page-breaks` reports 1061|1062** ("CHAP." against "of which this"). This is a false alarm: the catchword is "CHAP.", and the check read the margin note beside it.
- **The generator's mark-difference list (13 rows)** comes from OCR noise: "‖" is a misread †, and our ∷ anchors show as "*". 3:7 was checked on the scan: its (b) anchor is in place before "in what day".

## Waiting

- **1079:** Job's Argument fills its lower half ("THE ARGVMENT OF THE BOOKE OF IOB"), so its word-count warning is expected. It needs a `TRAILING_ARGUMENTS['esther']` entry when Job is done, and should be posted then.
