# 1609 OT Vol. 1, Judith (pages 1031-1055; Argument from 1030): open items

Judith was set up and generated on 2026-11-29. Its ledger is `wikisource/1609-douai-ot-vol1/fixes/judith.jsonl`. Every difference between the data and A11777.xml was read on the scan, apart from the items below.

## Layout decisions

- **The Argument begins at the foot of Tobias's last page (1030) and runs onto 1031.** `TRAILING_ARGUMENTS` in `overrides.py` drives this. Margin note 3 ("Others Do-|ctors…") crosses the page break as a `{{hws}}`/`{{hwe}}` pair, split at "be-|fore".
- **4:6 has no † and no margin number in the print** (p. 1014: the margin goes 5, then 7). It is in `UNMARKED_VERSES`: the page keeps the `{{verse}}` anchor, without the †. The data keeps the Vulgate verse division.
- **3:1/3:2:** the print sets "Holofernes, ſaid: † Let thy…". `odr-original` now ends 3:1 with "Holofernes, ſaid:", which matches `odr`.

## Not settled

- **5:27 note c:** the data has "who" and the XML has "vvho". The word is italic, and on the crop the glyph could be either.
- **14:6 note a and others:** the XML-diff rows that only differ in spacing or a missing stop ("Gen.''34." for the print's "Gen. 34.") were not changed.

## For the owner

- **The Argument's italics:** the print sets the running text in italic and the quotations and names in roman. The data had this inverted here as in Tobias, so it is now a pattern. The Arguments of the earlier books may need the same check.
- **Esther:** its Argument begins at the foot of 1055 and runs onto 1056, the same layout. That needs a `TRAILING_ARGUMENTS` entry for Judith when Esther is done. Until then 1055 ends with Judith's text, and the QA word-count warning on 1055 is expected.
