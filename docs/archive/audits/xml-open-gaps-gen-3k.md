# Open XML gaps, Genesis to 3 Kings

XML file: `original-douay-rheims-ot/A11777.xml`. "pb" is the printed page; add 20 for the PDF page and the Wikisource page number. The scripts are in `scripts/wikisource/rhemes/xmlgaps/` (see its README). Working files, scan collages and edit lists are in `~/facsimiles/xml-gaps-ot/round1-gen-3k/`.

## Where things stand (2026-11-28)

| Pass | Gap elements filled | Commit (original-douay-rheims-ot) |
|---|---|---|
| JSON word + Transkribus/Vision vote (390 words) and word crops (317 words) | 757 | 828de64 |
| Word-level edits where the XML around the gap was misread (75 edits; `wordfix-edits.tsv`) | 93 | ac5504c |
| Whole-note margin crops (`notecrops.py`; `wordfix-edits-2.tsv`) | 110 | c0920bd |
| Inferred: only one reading fits the gap and its context, and the JSON agrees where it has the word; not read on the scan (`wordfix-edits-3-inferred.tsv`) | 28 | 75a667e |
| Note aligned with its own JSON note (`notealign.py`): diff of the token lists, ties settled by the neighbouring notes or the note length; 11 of these replace misread XML letters around the gap (`wordfix-edits-4-notealign.tsv`) | 37 | fb244a5 |
| Short notes placed by the body words before the note mark (`notealign.py --by-anchor`); the JSON note or cross reference of that verse gives the reading (`wordfix-edits-5-anchor.tsv`) | 13 | ac1fe5b |
| Last scan pass: crops anchored at the note's place in the body; two lone marks were the note's :: (n="::" now) | 17 | 6af4a49 |
| Owner's decision: Greek (foreign) gap filled from the JSON, Exodus p. 167 note replaced with the print text, two empty notes (Genesis p. 4, 1 Kings p. 632) removed; Job p. 1081's Greek done too | 4 (+2 in Job) | 60f59b0 |

**Genesis to 3 Kings has no gaps left.** The JSON-based passes (75a667e, fb244a5 and ac1fe5b) were not read on the scan: the odr-original JSON, which is a separate transcription of the print, is the evidence. Outside Genesis to 3 Kings, 2,359 gaps remain. That is 2,361 less the two in the Job p. 1081 note, and those two were the file's only foreign gaps.

c0920bd also corrects a misreading in ac5504c. In 1 Kings p. 594, the margin reads "gouer-|noures. S. Greg.", not "yeares.".

## XML note text that differed from the print

- **Exodus p. 167.** The XML had a different text ("Ioſeph died firſt of the twelue bretheren … Chronolog. ⁂."). It was replaced with the print's text in 60f59b0.
- **Exodus p. 174.** "E●o. 4● ▪" is now the print's "Exo. 4. 8." (6af4a49).

## Still open

Nothing in Genesis to 3 Kings.

## JSON differs from the print

Applied as ledger entries in `wikisource/1609-douai-ot-vol1/fixes/` (target odr-original). The affected pages are regenerated: 66, 117, 199, 231 and 605. All five were already posted, so they need a repost, as page 790 does.

| Ledger id | Print |
|---|---|
| 1-kings-7-14-noteb-comonly | cōmonly called (p. 585) |
| exodus-9-7-notec-vaychbad | Vaÿchbad (p. 179) |
| exodus-17-11-notea-extention | extention (p. 211; allow ls:loss) |
| genesis-11-12a3-mn9-euan | in Euan. (p. 46) |
| genesis-30-1-notea-c56 | c. 56. (p. 97; A11777 also reads c 56) |

Checked and closed without a change:

- **3 Kings p. 741.** The print reads "anthour" (a turned u), which is what the JSON has.
- **Numbers p. 346.** The print reads "q. 20.", and the JSON's 12:1 note already has 20.
- **Genesis p. 43.** "Nations" is capitalised in the JSON already.
- **1 Kings "long" (p. 585), Exodus "ult." (p. 208), Genesis "(qq. 72." (p. 84) and Numbers "D. Tim." (p. 374).** None of these strings is in the JSON any more.

Still to check on the scan:

- **Exodus p. 189, annotation 12:3 [1].** The print reads "ſteppes" (scan crop 2026-11-28), but the JSON has "ſteps". Not yet ledgered.

- **Exodus p. 208, 16:22 note c.** Print "wōdering"? The JSON has "wondering".
- **Exodus p. 229, 25:18 note b.** Print "co. Nic."? The JSON has "com. Nic.".
- **Genesis p. 10, annotation 6:15 [3].** Print "ēdeuoreth"? The JSON has "ſuppoſeth".
- **Genesis p. 48 (12:art0 n33, "39." vs "30,") and Exodus p. 202 ("civit.").** These are in the article notes, which are the known modern-spelling text and should be redone as a whole.
