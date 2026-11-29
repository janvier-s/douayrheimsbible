# 1609 OT Vol. 1, Tobias (pages 1009-1030): open items

Tobias was set up and generated on 2026-11-29 (7c36f331). Its 19 ledger entries are in `wikisource/1609-douai-ot-vol1/fixes/tobias.jsonl`. Every difference between the data and A11777.xml was read on the scan, apart from the items below.

## Not yet seen on a crop

- **10:3 note a:** the XML has "ſorovv", "vviſhing" and the data has "ſorow", "wiſhing". The note runs past the cropped column.
- **13:22 note e:** the XML has "in" and the data has "is". The note sits beside the foot of the page and wasn't in the crop.

## Unreadable on the scan

- **Argument, margin note 2 (p. 990):** it reads "chap. 1?", and the second digit is overprinted. The data keeps 13, because the note marks Chrysostom's "denouncing curse to contemners", which is Tob. 13:16. The note is also recorded in `xml-gaps-explained.tsv`.

## For the owner

- **The Argument's italics (p. 990):** the print sets the running text in italic and the quotations and titles in roman, which is the reverse of how the data had it. The pages now follow the print. Other Arguments may have the same inversion; the earlier books weren't checked for it.
- **Chapter 0 in `tobias.json`:** both the modern and the original data carry a stray modern copy of the Argument as chapter 0. The generator and `diff xml` skip it, but the data still holds it, and the website reads that data.

## Method notes

- The front pages (essay p. 989, Argument p. 990) are on separate scans in `~/facsimiles/transkribus-ot/pages/tobias-front/` (`tobias-000a`, `-000b`, `-000c`), each with Tesseract and Vision TSVs.
- Where the intro data was modernised, rebuild it from A11777.xml and proof the result on the scan. The XML's own slips here were "beiore" for "before", "ae" for the print's "æ", "permisſion", and "Praedeſt" for "Prædeſt".
