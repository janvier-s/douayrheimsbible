# Open XML gaps, Genesis to 3 Kings

XML file: `original-douay-rheims-ot/A11777.xml`. "pb" is the printed page; add 20 for the PDF page and the Wikisource page number. The scripts are in `scripts/wikisource/rhemes/xmlgaps/` (see its README). Working files, scan collages and edit lists are in `~/facsimiles/xml-gaps-ot/round1-gen-3k/`.

## Where things stand (2026-11-28)

| Pass | Gap elements filled | Commit (original-douay-rheims-ot) |
|---|---|---|
| JSON word + Transkribus/Vision vote (390 words) and word crops (317 words) | 757 | 828de64 |
| Word-level edits where the XML around the gap was misread (75 edits; `wordfix-edits.tsv`) | 93 | ac5504c |
| Whole-note margin crops (`notecrops.py`; `wordfix-edits-2.tsv`) | 110 | c0920bd |

That leaves **99 gap elements (95 words) of the original 1,059**. The gap count outside Genesis to 3 Kings is unchanged (2,361).

c0920bd also corrects a misreading in ac5504c. In 1 Kings p. 594, the margin reads "gouer-|noures. S. Greg.", not "yeares.".

## XML note text that differs from the print

These notes are more than a gap: the XML transcribed a different text. They are left as they are.

- **Exodus p. 167.** The XML has "Ioſeph died firſt of the twelue bre-theren … Chronolog. ⁂." The print reads "The yeares of Ioſeph dying firſt of Iacobs ſonnes, Gen. 50. and of Leui liuing longeſt … Chronol. Hebr.", and the JSON has the print text.
- **Exodus p. 174.** "E●o. 4● ▪" is printed "Exo. 4. 8.". Only "Exo." is filled.

## Still open

Most of these are margin notes where the crop showed a neighbouring note, or where both OCR engines missed the note. Notes that are a lone "●" or "⁂" have no words to search for. A wider crop of the margin, or a reading of the whole page, is the next step. The JSON candidates fit the gap pattern but are not confirmed.

| Book | pb | Token | Context | JSON candidates |
|---|---|---|---|---|
| genesis | 3 | `●` |  …  | 1, 2, 3, 4, 5 |
| genesis | 4 | `●` |  …  | 1, 2, 3, 4, 5 |
| genesis | 8 | `Martyr●s.` | in 40. …  | Martyres. |
| genesis | 19 | `⁂.` |  … Eccli. 44 | Deut. 34. |
| genesis | 30 | `●.` | Gen. …  | 1., 3., 4., 5., 6., 9. |
| genesis | 34 | `11●.` | Pſal. …  | 115. |
| genesis | 40 | `●.` | li: 32. … 13. | c. |
| genesis | 40 | `l●` | q. 57. … Geu. | l., li |
| genesis | 59 | `tith●s]` | 20. Gaue … This is | tithes, tithes. |
| genesis | 97 | `⁂` | Not properly … ▪ but | multiplie,, multum addatur, |
| genesis | 97 | `●●●` | griefe & … ●ul ⁂ | and, the, was |
| genesis | 97 | `●ul` | & ●●● … ⁂ ▪ | ful, pul |
| genesis | 97 | `⁂` | ●●● ●ul … ▪ S. | multiplie,, multum addatur, |
| genesis | 101 | `Ter⁂` |  …  | - |
| genesis | 103 | `⁂.` |  … 3. | 1. Io., 1. Pet., Col., Gal., Gen., Tomo. |
| genesis | 149 | `●.` | Iudith. …  | 8., 9. |
| exodus | 154 | `●.` | 2. Num. …  | 1. |
| exodus | 157 | `⁂l●vv,` | kind of … ſo called. | - |
| exodus | 159 | `de●iuit.` | c. 19. …  | - |
| exodus | 167 | `⁂.` | reſt▪ Chronolog. …  | - |
| exodus | 168 | `latin●` | patrua, quae … non d⁂r. | - |
| exodus | 168 | `d⁂r.` | latin● non …  | dicitur. |
| exodus | 174 | `4●` | Exo. … ▪ | 4. |
| exodus | 184 | `●●` |  … As before | 3., 5., 7., He, In, To |
| exodus | 189 | `fle●pes,` | strengthen their … to flie | - |
| exodus | 190 | `●` |  … The firſt | &, *, 1, A, I, · |
| exodus | 190 | `l●p.` | S Hierom▪ … ad Dardanum. | - |
| exodus | 200 | `1●.` | Heb. …  | 11., 12., 13. |
| exodus | 205 | `⁂.` | Gen. 13. … 17. &. | 15. |
| exodus | 209 | `●●` | Chriſts fleſh … 6 yea | Io. |
| exodus | 217 | `comm●●●` | (in locis … ) poſtilling | command, commend, commeth |
| leviticus | 264 | `5●.` | Pſal. …  | 50. |
| leviticus | 268 | `Le●●` | 1. in … verſus finem. | Leo., Leui |
| leviticus | 288 | `l●` | other ſacrifices. … ▪ 1. | li. |
| leviticus | 288 | `●eg.` | cont. aduerſar. … et. prophet. | leg. |
| numbers | 320 | `●.` |  … 4. 18. | 3. |
| numbers | 320 | `1●.` | 18. 2. …  | 10. |
| numbers | 321 | `●●●` | which are … bred of | (a), due, not, the, thy, ſix |
| numbers | 397 | `●●●.` |  … ●. ●. | Luc. |
| numbers | 397 | `●.` | ●●●. … ●. ⁂. | v. |
| numbers | 397 | `●.` | ●●●. ●. … ⁂. | v. |
| numbers | 397 | `⁂.` | ●. ●. …  | 36. |
| deuteronomy | 398 | `Deutero●.` | 49. in …  | - |
| deuteronomy | 428 | `●.` | q. 102. … 6. ad | a. |
| deuteronomy | 459 | `Freew●●.` |  …  | - |
| josue | 511 | `●●o.` | ciuit. S. … Ser. ●. | Leo. |
| josue | 511 | `●.` | ●●o. Ser. … ⁂ P●ſsione. | 8. |
| josue | 511 | `⁂` | Ser. ●. … P●ſsione. | de |
| josue | 511 | `P●ſsione.` | ●. ⁂ …  | - |
| josue | 515 | `5●.` | Gen. … ●xo. 13. | 50. |
| josue | 515 | `●xo.` | Gen. 5●. … 13. | Exo. |
| judges | 516 | `E●●li.` |  … 46. | - |
| judges | 557 | `●.` | called. v. … ● 9.) | 1., 5. |
| judges | 557 | `●` | v. ●. … 9.) et | & |
| 1-kings | 571 | `Prolog●` |  … in 1. | Prologo |
| 1-kings | 575 | `cini●.` | c. 4. …  | - |
| 1-kings | 632 | `●` |  …  | 2, 3, 4, 5 |
| 1-kings | 632 | `●.` | to. … pag. 210. | 2. |
| 2-kings | 639 | `ar●●` | and great … lane, that | aray, arke |
| 2-kings | 646 | `●c●lp▪` |  … tilia, | ſculptilia. |
| 2-kings | 647 | `⁂` |  … there ⁂ | Scrip. apud |
| 2-kings | 647 | `⁂` | ⁂ there … & ⁂ | Scrip. apud |
| 2-kings | 647 | `⁂` | ⁂ & … that ⁂, | Scrip. apud |
| 2-kings | 647 | `⁂,` | ⁂ that … as he | thou mayſt be |
| 2-kings | 647 | `⁂.` | ought to … S. ⁂ | Aug. tom. 3., Auguſtin. ibidem., Epiphanius. Hereſi. 29. |
| 2-kings | 647 | `⁂` | ⁂. S. … S. ⁂. | Scrip. apud |
| 2-kings | 647 | `⁂.` | ⁂ S. …  | Aug. tom. 3., Auguſtin. ibidem., Epiphanius. Hereſi. 29. |
| 2-kings | 651 | `Phara●●raſis` | the guard. … ●h●ll. | Pharaphraſis |
| 2-kings | 651 | `●h●ll.` | guard. Phara●●raſis …  | - |
| 2-kings | 651 | `ſi●●e` | Not … ⁂ table | ſitte |
| 2-kings | 651 | `⁂` | Not ſi●●e … table with | at |
| 2-kings | 677 | `●.` | Ioſue. …  | 9. |
| 2-kings | 679 | `●●ſecut●●●●●,` | a. man … and therfore | - |
| 3-kings | 604 | `●or` | of Gods … ●novvledge anſwered. | (or, For, for, nor |
| 3-kings | 604 | `●novvledge` | Gods ●or … anſwered. | - |
| 3-kings | 604 | `●.` | 2. Cor. …  | 3. |
| 3-kings | 692 | `co●●e` | In al … ⁂ ſuires●● | corde, corſe |
| 3-kings | 692 | `⁂` | al co●●e … ſuires●● ⁂ | ioyning |
| 3-kings | 692 | `ſuires●●` | co●●e ⁂ … ⁂ the | - |
| 3-kings | 692 | `⁂` | ⁂ ſuires●● … the ſonne | ioyning |
| 3-kings | 699 | `⁂` |  …  | - |
| 3-kings | 705 | `●●●` |  … ſinne. | For |
| 3-kings | 705 | `●ne` | vera Religi … c. 17. | Religione |
| 3-kings | 709 | `ſo●●●` | Three … of Chri⁂ | ſonne, ſoule, ſound |
| 3-kings | 709 | `Chri⁂` | ſo●●● of … prefigured. | Christ, were alſo, Chriſtians |
| 3-kings | 710 | `⁂.` | S. Beda … 4. S. | to. |
| 3-kings | 715 | `●.` | Eph. 4. … T●m. 3. | 1. |
| 3-kings | 715 | `T●m.` | 4. ●. … 3. | Tim. |
| 3-kings | 725 | `●.` | Enchirid. c. …  | 3. |
| 3-kings | 728 | `pa●●ten.` | Pſal 7. … to 2. | - |
| 3-kings | 730 | `●.` | 2. Reg. …  | 8. |
| 3-kings | 731 | `●●.` |  … Reg. 10. | (1. |
| 3-kings | 735 | `2●.` | 4. Reg. …  | 22. |
| 3-kings | 743 | `●.` | of Aſa. … 15. & | v. |
| 3-kings | 756 | `⁂.` | S. Greg. … 10. in | ho. |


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

- **Exodus p. 208, 16:22 note c.** Print "wōdering"? The JSON has "wondering".
- **Exodus p. 229, 25:18 note b.** Print "co. Nic."? The JSON has "com. Nic.".
- **Genesis p. 10, annotation 6:15 [3].** Print "ēdeuoreth"? The JSON has "ſuppoſeth".
- **Genesis p. 48 (12:art0 n33, "39." vs "30,") and Exodus p. 202 ("civit.").** These are in the article notes, which are the known modern-spelling text and should be redone as a whole.
