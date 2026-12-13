# 1609 OT Vol. 1: work that needs the scans (2026-12-05)

Everything in Tome 1 that can't be settled without reading the print. Nothing here is posted or changed yet. The review so far is in [BOOKS.md](../../../wikisource/1609-douai-ot-vol1/BOOKS.md).

## 1. For the owner to inspect

| Page | What to check |
|---|---|
| [191](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/191) | Exodus essay, "in function a \* Prieſt": the margin note "Pſal. 98. v. 6." (A11777.xml, `n="*"`) is missing from the data. Is the `*` printed, and where does the note sit? |
| [734](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/734) | 3 Kings 7 article, "Sauiours" with the margin note "Iudic. 3.": is the word starred, and does the note read "Iudic. 3."? |
| [1072](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/1072) | Esther 10–11: "I found written in \* the common edition": the note "\* The Greke of the 72. Interpreters." is missing; the "Except the 72." note here is ∷. |
| [1073](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/1073)–[1078](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/1078) | Esther 11–16, the Greek additions: the lettered references A–M in the margin and the starred ones ("\* B chap. 1. v. 1.", "\* D ch. 3. v. 1.", "\* ch. 3. v. 3.", "\* F ch. 3. v. 14.", "ch. 4. v. 17.", "\* Except the 72." on 1074, "\* H ch 13. v. 8.", "\* K ch. 5. v. 2.", "\* Lch. 16. v. 1.", "Ch. 13. v. 6."). The data has none of the letters. What should the pages show? |
| [747](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/747) | 3 Kings 10:1 "\* A wonderful thing…": the XML keys this note at 10:12 ("ſuch thyine trees"); the data's anchor (now starred) is at 10:1 "BVT the Queene". Where is the `*` in the text? |

## 2. ſh sweep, part 2 (agy, after its quota resets about 2026-12-10)

- About 2,070 words with s/ſ before h are not read yet: all of Genesis and 3 Kings, and the rest of the books whose sheets came after the quota ran out. Also 236 crops agy answered `?` and 7 where its two runs disagree.
- Sheets, index and scripts: `~/facsimiles/ot-review-2026-12/sh`. To resume: delete the empty `ask/run*.tsv`, rerun `one.sh` for each sheet (two runs), then from the repo `python3 -I ~/facsimiles/ot-review-2026-12/sh/mkfix.py ~/facsimiles/ot-review-2026-12/sh/ask ~/facsimiles/ot-review-2026-12/wb --write` (it skips the 921 already done), `rh.py fix apply <book> --write`, `reconcile write`, restore pages 982/1008, post.
- The ſ already present in the data (about 750) were not all re-checked: the ones the pixel test called round (52) and the crops that failed are in the queue above.

## 3. Candidates still open after round 5

The round-4 leftovers that agy could not settle: either the crop boxed another word, or the two runs disagree, or no box was found. Boxes: `~/facsimiles/ot-review-2026-12/u/loc4.tsv`; agy readings: `u/cmp.tsv`.

| Book | Place | Data | XML | agy read | Scan image |
|---|---|---|---|---|---|
| 1-paralipomenon | `20:sum` | monſtruous | monfiruous | ſtruous | 1-paralipomenon-035 |
| 2-esdras | `9:3` | foure | four | our | 2-esdras-014 |
| 2-esdras | `12:14` | of | o | Of | 2-esdras-022 |
| 2-kings | `5:sum` | Philiſtyms | Philiflym: | Phili- | 2-kings-008 |
| 2-kings | `14:sum` | 19. | 29. | 16 | 2-kings-015 |
| 2-paralipomenon | `arg:0` | Soe | See | for | 2-paralipomenon-040 |
| 2-paralipomenon | `22:sum` | 13. | 3. | 31 | 2-paralipomenon-016 |
| 3-kings | `7:art0` | Ioſue. | Ieſue. | Iewes | 3-kings-017 |
| 3-kings | `7:art0/n31` | de | le | rutabor | title-page-1 |
| 3-kings | `7:art0/n45` | ſeedes | ſeede | ſed | 3-kings-058 |
| deuteronomy | `arg:0` | called | calleth | dwelleth | deuteronomy-026 |
| esther | `arg:0` | defineth | defiueth | deceiue | preface-to-reader-20 |
| exodus | `arg:0` | veſſels, | veſelles, | Only | preface-to-reader-11 |
| exodus | `7:1a1` | leſt | left | his | exodus-082 |
| exodus | `16:art0/n2` | wisdom | vviſdome | Viſited | exodus-042 |
| exodus | `16:art0/n2` | spirit | Spirite | firſt as | exodus-045 |
| exodus | `16:art0/n109` | seed. | 28. | 28. | exodus-042 |
| exodus | `16:art0/n115` | foreshew | forſhew | foure | exodus-074 |
| genesis | `arg:0` | deſtiny | deſtenie | lib. 12. | preface-to-reader-7 |
| genesis | `4:3a1` | ei, | et, | Ethic. | genesis-015 |
| genesis | `14:18a2` | filij, | ſilij, | illi | genesis-057 |
| genesis | `8:art0/n50` | Saints. | Saincts. | Mat.5. | genesis-035 |
| genesis | `8:art0/n73` | endless | eadles | ſelues | preface-to-reader-9 |
| genesis | `12:art0/n23` | inflicted. | vncleane. | iuſtice, | genesis-047 |
| genesis | `12:art0/n42` | Barbarism | Barbariſme | bable. | ot-historical-table-3 |
| genesis | `12:art0/n45` | Dynastae | Dinaſtae | Dinaſtæ | genesis-049 |
| genesis | `12:art0/n45` | reigned | raigned | vaine | genesis-045 |
| genesis | `12:art0/n45` | Aegypt | Ægipt | Ægypt, | genesis-139 |
| genesis | `12:art0/n46` | begin | beginne | in | genesis-021 |
| genesis | `12:art0/n47` | Paynims | Painimes | ἡλίκον | preface-to-reader-14 |
| genesis | `12:art0/n49` | each | eech | endeuoreth | genesis-050 |
| genesis | `12:art0/n51` | learned. | lerned. | ſelfe | genesis-050 |
| job | `9:5` | furie, | ſurie, | urie,knew | job-012 |
| job | `41:1` | countenance? | contenance? | tenance? | job-047 |
| josue | `arg:0` | afterward, | afterwardes, | after | preface-to-reader-19 |
| josue | `3:8a1` | feſter | ſofter | foſter | josue-006 |
| judges | `arg:0` | Patriarchs | Patriarces | trees | judges-019 |
| 1-paralipomenon | `23:17` | exceedingly. | excedingly. | dingly. | 1-paralipomenon-040 |
| 2-esdras | `11:2/noteb` | hole | holie | holy | preface-to-reader-11 |
| 2-kings | `22:44/noteb` | conuerſion | uerſion | ſion, / ſion | ot-historical-table-21 |
| exodus | `16:art0/n123` | chief | chiefe | his | exodus-051 |
| exodus | `25:30/notec` | in | it, | litie | exodus-040 |
| genesis | `1:1a2/mn2` | li. | lib. | &li. | genesis-153 |
| job | `7:16/noteb` | behalfe | behalf | Becauſe | job-007 |
| job | `24:13/noteb` | knowlege, | knowledge, | knowen | job-028 |
| josue | `arg:0/n3` | arguments, | argumentes, | margent | preface-to-reader-22 |
| josue | `arg:0/n3` | participate | participat | principal | josue-021 |
| josue | `9:14/notea` | 17. | 27. | 17.v.21. / 17. v. 21. | josue-018 |
| judith | `16:26a1/mn2` | incitamentes | incitementes | Teſtaments | preface-to-reader-12 |
| numbers | `24:17/noteb` | 2. | 1. | 14 | numbers-052 |
| 3-kings | `7:art0/n80` | Catechiſ. | Cathechiſ. | (not located) | — |
| genesis | `8:art0/n54` | l. | li. | (not located) | — |
| genesis | `8:art0/n63` | 4. | 6. | (not located) | — |
| genesis | `8:art0/n82` | l. | li. | (not located) | — |
| genesis | `12:art0/n22` | 8. | 9. | (not located) | — |
| 4-kings | `18:4/notea` | 14 | 4 | (not located) | — |
| deuteronomy | `arg:0/n6` | Containeth | Conteineth | (not located) | — |
| exodus | `16:art0/n18` | Altars. | Altares. | (not located) | — |
| exodus | `20:3a1/mn17` | 22. | 20. | (not located) | — |
| judges | `arg:0/n4` | Eccl. | Eccli. | (not located) | — |

Also: Genesis 12:art0/n33 "39." (occurs twice in the note) and Josue 3:8a1/mn14 "faith" (the word is not in the note as written) were read but not applied; 1 Par 6:28 Vaſſeni (ſſ or ſl) and Job 8:9 inferre/inſerre from the earlier logs.

## 4. Other scan checks not done

- Catchwords and running heads beyond what lint checks; annotation titles beyond the word alignment.
- The XML edition: 27 rows were ambiguous and 39 skipped by the guards in the round-4 XML sync; the XML-side typos in `2026-11-29-ot-vol1-margin-notes-open.md` (gloric, Hlias, Leutt, …) are not carried over.
