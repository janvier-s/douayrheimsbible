# 1609 OT Vol. 1, Genesis to 3 Kings: margin notes, open items

Two rounds on 2026-11-29 compared every margin note in `odr-original` with A11777.xml word by word and read the disagreements on the scan.

- Round 1: 44 ledger entries (`*-to-print`), 85 XML fixes (A11777 c8b471b), 45 pages posted (44d28cce, ba616d9d).
- Round 2: 46 ledger entries (`*-to-print-r2`), 50 XML fixes (A11777 5b40821), 44 pages posted (9e47d20a, 74e6c203).

38 differences remain. None is a missing note.

## No action needed

- **The XML joins two notes that the data keeps apart.** The second gloss is already its own note on a neighbouring verse, or a side note of the ANNOTATIONS (`<book>/annotations/NNN.json`). Cases: Gen 15:16/15:6 "To beleue Gods word…", Gen 46:1 "The eight and laſt part…", Exod 9:16 "The 7. plague…", Deut 13:9 "Such as wil not indure diſcipline…", Josue 15:17 "Becauſe ordinarily the ſouth part…", 1 Kgs 12:15 "thunder.", 1 Kgs 12:20 "They feared God…", 3 Kgs 22:22 "VVhen this falſe prophet…".
- **Encoding only:** the XML writes æ as `ae` (Lev 25:9 præfigured, 1 Kgs 11:10 æquiuocation, 3 Kgs 21:25 Iſaiæ). Gen 3:15 "tētations": the XML now has the macron too.
- **Cross-references split differently:** Gen 22:1 "Iudith. 8." and Gen 22:2 "Heb. 11"; Gen 4:9 "1. Io. 3." (the XML reads "10").

## Unreadable at the scan's resolution (data left as it is)

| Place | Data | XML | Note |
|---|---|---|---|
| 3 Kgs 14:9 | leſt | left | ſt or ft ligature, can't tell |
| Judg 17:3 | conflatile | conſtatile | italic fl or ſt, can't tell |
| Exod 24:4 | Iſraelites | Iſraentes | damaged letters |
| Lev 6:27 | fleſh | ſleſh | f or ſ, can't tell |
| Exod 25:30 | in | it | blotted |
| Deut 1:37 | final | ſmal (XML now has final) | f or ſ unclear; the print has the misprint "final/ſinal" for ſmal |

## Not yet seen on a crop

Gen 20:14 li/il; Exod 33:19 glorie/gloric; Lev 4:21 a./2.; Lev 17:3 Elias/Hlias; Lev 19:19 Leuit/Leutt; Lev 23:36 "the" (the data has "memorie of the peace"); Num 19:10 clenſing/cloanſing; Num 33:1 Fabiol/Fahiol; Deut 23:3 neuer/nouer; Josue 5:2 (the XML repeats "annotations."); Josue 6:18 "q."; Josue 24:32 finem/ſinem; 1 Kgs 2:32 "S. Beda qq. in" (missing from the XML); 1 Kgs 18:8 vertues/vetrues; 2 Kgs 23:5 "the bad" (the XML has "Dauid"); 3 Kgs 21:2 Ambros/Ambroſe; Num 10:7 (the note continues past "wiſer ſorte" on the next page; the XML stops there).

## For the owner

- **Exod 24:8:** the lectionary line "The leſſon in Maſſe on Imber weneſday in Lent." is joined onto gloss b with " · ". The print sets it apart, so it should probably be its own note with `kind: lectionary`.
- **Lev 14:5 and other `*` glosses:** the pages put `∷` where the print has `*` before the word (e.g. "* of vvel or riuer"). Exod 2:3 is now in `STAR_NOTES`. A general rule is still to be decided.
- **ſh in the data:** `odr-original` mixes "ſh" and "sh" (shal, should, shew). The print always sets ſh.

## Method (for the next books)

Place each note through the generator's `tokens.json`: the note's template sits in the verse token, and that token has a scan box. Crop both margins at that height. Scale the 1–3 Kings page images (3519 px wide) to 1603 px first. For notes still unread, take a 1000 px tall crop of the darker margin strip at 1.3×. Matching the Vision OCR of margin words fails: it is too fragmentary. Read the OCR only as a hint.
