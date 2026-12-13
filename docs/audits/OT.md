# 1609–1610 Douay Old Testament: open work

The one living queue for the Old Testament: everything still open, by volume and then by book. Close an item by deleting it in the commit that settles it (put the commit or ledger id in the message). Finished reports are in [`docs/archive/audits/`](../archive/audits); the NT has its own queue, [NT.md](NT.md).

Page links go to the Wikisource page. Working files named `~/facsimiles/...` are outside the repo.

Consolidated on 2026-12-13 from the Vol. 1 scan queue (2026-12-05), the 17 Vol. 2 queues (2026-12-12), the Vol. 1 open-item lists (2026-11-29), the XML-gap logs (2026-11-28) and the ODR audits (2026-11-12 to 16). Items already settled in the data were dropped; items that could not be checked without the scan are marked *(not re-checked)*.

## Vol. 1 (1609): Genesis to Job

All 1,135 pages are posted. Book status: [BOOKS.md](../../wikisource/1609-douai-ot-vol1/BOOKS.md).

### For the owner to inspect

| Page | What to check |
|---|---|
| [191](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/191) | Exodus essay, "in function a \* Prieſt": the margin note "Pſal. 98. v. 6." (A11777.xml, `n="*"`) is missing from the data. Is the `*` printed, and where does the note sit? |
| [734](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/734) | 3 Kings 7 article, "Sauiours" with the margin note "Iudic. 3.": is the word starred, and does the note read "Iudic. 3."? |
| [1072](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/1072) | Esther 10–11: "I found written in \* the common edition": the note "\* The Greke of the 72. Interpreters." is missing; the "Except the 72." note here is ∷. |
| [1073](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/1073)–[1078](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/1078) | Esther 11–16, the Greek additions: the lettered references A–M in the margin and the starred ones ("\* B chap. 1. v. 1.", "\* D ch. 3. v. 1.", "\* ch. 3. v. 3.", "\* F ch. 3. v. 14.", "ch. 4. v. 17.", "\* Except the 72." on 1074, "\* H ch 13. v. 8.", "\* K ch. 5. v. 2.", "\* Lch. 16. v. 1.", "Ch. 13. v. 6."). The data has none of the letters. What should the pages show? |
| [747](https://en.wikisource.org/wiki/Page:1609_Doway_Old_Testament.pdf/747) | 3 Kings 10:1 "\* A wonderful thing…": the XML keys this note at 10:12 ("ſuch thyine trees"); the data's anchor (now starred) is at 10:1 "BVT the Queene". Where is the `*` in the text? |

### Across the volume

- **ſh sweep:** part 2 is done (852 words, `a4d3090a`, posted `f263e41d`). About 385 words that agy read as `?` are still open, mostly boxes that miss the word. Sheets and scripts: `~/facsimiles/ot-review-2026-12/sh`; `rh.py sh-sweep` (`dd6a3673`) now does this for any volume.
- **Kraken print fixes held back (`ce4d0f46`):** 22 entries that would drop a ſ, æ or vv (no override taken); about 385 located findings that A11777.xml does not back; 105 findings not placed in the data. **Exodus, Numbers and 3 Kings were not done.**
- **Argument italics (owner):** in Tobias and Judith the print sets the Argument's running text in italic and quotations and names in roman, the reverse of the data. Both are fixed. The Arguments of the earlier books were not checked for the same inversion.

### Other scan checks not done

- Catchwords and running heads beyond what lint checks; annotation titles beyond the word alignment.
- The XML edition: 27 rows were ambiguous and 39 skipped by the guards in the round-4 XML sync; the XML-side typos in `2026-11-29-ot-vol1-margin-notes-open.md` (gloric, Hlias, Leutt, …) are not carried over.

### By book

The round-4 leftovers that agy could not settle: either the crop boxed another word, or the two runs disagree, or no box was found. Boxes: `~/facsimiles/ot-review-2026-12/u/loc4.tsv`; agy readings: `u/cmp.tsv`.

#### Genesis

| Book | Place | Data | XML | agy read | Scan image |
|---|---|---|---|---|---|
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
| genesis | `1:1a2/mn2` | li. | lib. | &li. | genesis-153 |
| genesis | `8:art0/n54` | l. | li. | (not located) | — |
| genesis | `8:art0/n63` | 4. | 6. | (not located) | — |
| genesis | `8:art0/n82` | l. | li. | (not located) | — |
| genesis | `12:art0/n22` | 8. | 9. | (not located) | — |

- 12:art0/n33 (p. 48), "39." against "30,": "39." occurs twice in the note; read but not applied. The article notes are the known modern-spelling text and should be redone as a whole (also Exodus p. 202 "civit.").
- p. 10, annotation 6:15 [3]: the print may read "ēdeuoreth"; the data has "ſuppoſeth". *(not re-checked)*
- 20:14 li/il: not seen on a crop. *(not re-checked)*

#### Exodus

| Book | Place | Data | XML | agy read | Scan image |
|---|---|---|---|---|---|
| exodus | `arg:0` | veſſels, | veſelles, | Only | preface-to-reader-11 |
| exodus | `7:1a1` | leſt | left | his | exodus-082 |
| exodus | `16:art0/n2` | wisdom | vviſdome | Viſited | exodus-042 |
| exodus | `16:art0/n2` | spirit | Spirite | firſt as | exodus-045 |
| exodus | `16:art0/n109` | seed. | 28. | 28. | exodus-042 |
| exodus | `16:art0/n115` | foreshew | forſhew | foure | exodus-074 |
| exodus | `16:art0/n123` | chief | chiefe | his | exodus-051 |
| exodus | `25:30/notec` | in | it, | litie | exodus-040 |
| exodus | `16:art0/n18` | Altars. | Altares. | (not located) | — |
| exodus | `20:3a1/mn17` | 22. | 20. | (not located) | — |

- **24:8 (owner):** the lectionary line "The leſſon in Maſſe on Imber weneſday in Lent." is joined onto gloss b with " · ". The print sets it apart, so it should probably be its own note with `kind: lectionary`.
- p. 229, 25:18 note b: the print may read "co. Nic."; the data has "com. Nic.". *(not re-checked)*

#### Leviticus

- 23:36 "the" (the data has "memorie of the peace"): not seen on a crop. *(not re-checked)*

#### Numbers

| Book | Place | Data | XML | agy read | Scan image |
|---|---|---|---|---|---|
| numbers | `24:17/noteb` | 2. | 1. | 14 | numbers-052 |

- 10:7: the note continues past "wiſer ſorte" on the next page, where the XML stops. *(not re-checked)*

#### Deuteronomy

| Book | Place | Data | XML | agy read | Scan image |
|---|---|---|---|---|---|
| deuteronomy | `arg:0` | called | calleth | dwelleth | deuteronomy-026 |
| deuteronomy | `arg:0/n6` | Containeth | Conteineth | (not located) | — |

#### Josue

| Book | Place | Data | XML | agy read | Scan image |
|---|---|---|---|---|---|
| josue | `arg:0` | afterward, | afterwardes, | after | preface-to-reader-19 |
| josue | `3:8a1` | feſter | ſofter | foſter | josue-006 |
| josue | `arg:0/n3` | arguments, | argumentes, | margent | preface-to-reader-22 |
| josue | `arg:0/n3` | participate | participat | principal | josue-021 |
| josue | `9:14/notea` | 17. | 27. | 17.v.21. / 17. v. 21. | josue-018 |

- 3:8a1/mn14 "faith": the word is not in the note as written; read but not applied.
- 6:18 "q.": not seen on a crop. *(not re-checked)*

#### Judges

| Book | Place | Data | XML | agy read | Scan image |
|---|---|---|---|---|---|
| judges | `arg:0` | Patriarchs | Patriarces | trees | judges-019 |
| judges | `arg:0/n4` | Eccl. | Eccli. | (not located) | — |

#### 1 Kings

- 2:32 "S. Beda qq. in" (missing from the XML): not seen on a crop. *(not re-checked)*

#### 2 Kings

| Book | Place | Data | XML | agy read | Scan image |
|---|---|---|---|---|---|
| 2-kings | `5:sum` | Philiſtyms | Philiflym: | Phili- | 2-kings-008 |
| 2-kings | `14:sum` | 19. | 29. | 16 | 2-kings-015 |
| 2-kings | `22:44/noteb` | conuerſion | uerſion | ſion, / ſion | ot-historical-table-21 |

- 23:5 "the bad" (the XML has "Dauid"): not seen on a crop. *(not re-checked)*

#### 3 Kings

| Book | Place | Data | XML | agy read | Scan image |
|---|---|---|---|---|---|
| 3-kings | `7:art0` | Ioſue. | Ieſue. | Iewes | 3-kings-017 |
| 3-kings | `7:art0/n31` | de | le | rutabor | title-page-1 |
| 3-kings | `7:art0/n45` | ſeedes | ſeede | ſed | 3-kings-058 |
| 3-kings | `7:art0/n80` | Catechiſ. | Cathechiſ. | (not located) | — |

#### 4 Kings

| Book | Place | Data | XML | agy read | Scan image |
|---|---|---|---|---|---|
| 4-kings | `18:4/notea` | 14 | 4 | (not located) | — |

#### 1 Paralipomenon

| Book | Place | Data | XML | agy read | Scan image |
|---|---|---|---|---|---|
| 1-paralipomenon | `20:sum` | monſtruous | monfiruous | ſtruous | 1-paralipomenon-035 |
| 1-paralipomenon | `23:17` | exceedingly. | excedingly. | dingly. | 1-paralipomenon-040 |

- 6:28 Vaſſeni: ſſ or ſl.

#### 2 Paralipomenon

| Book | Place | Data | XML | agy read | Scan image |
|---|---|---|---|---|---|
| 2-paralipomenon | `arg:0` | Soe | See | for | 2-paralipomenon-040 |
| 2-paralipomenon | `22:sum` | 13. | 3. | 31 | 2-paralipomenon-016 |

#### 2 Esdras

| Book | Place | Data | XML | agy read | Scan image |
|---|---|---|---|---|---|
| 2-esdras | `9:3` | foure | four | our | 2-esdras-014 |
| 2-esdras | `12:14` | of | o | Of | 2-esdras-022 |
| 2-esdras | `11:2/noteb` | hole | holie | holy | preface-to-reader-11 |

#### Tobias

- 13:22 note e: the XML has "in" and the data "is". The note sits at the foot of the page and wasn't cropped. *(not re-checked)*

#### Judith

| Book | Place | Data | XML | agy read | Scan image |
|---|---|---|---|---|---|
| judith | `16:26a1/mn2` | incitamentes | incitementes | Teſtaments | preface-to-reader-12 |

#### Esther

| Book | Place | Data | XML | agy read | Scan image |
|---|---|---|---|---|---|
| esther | `arg:0` | defineth | defiueth | deceiue | preface-to-reader-20 |

#### Job

| Book | Place | Data | XML | agy read | Scan image |
|---|---|---|---|---|---|
| job | `9:5` | furie, | ſurie, | urie,knew | job-012 |
| job | `41:1` | countenance? | contenance? | tenance? | job-047 |
| job | `7:16/noteb` | behalfe | behalf | Becauſe | job-007 |
| job | `24:13/noteb` | knowlege, | knowledge, | knowen | job-028 |

- 8:9 inferre/inſerre.
- 3:23 "darknes" (data) against "darkenes" (XML); the scan's letter is broken.
- The XML diff still has rows not looked at: notes-count (15) and note-anchor (6), for example the right-margin "* or reſt from motion." on 1124.

## Vol. 2 (1610): Psalms to 4 Esdras

No page is posted yet. Book status: [BOOKS.md](../../wikisource/1610-douai-ot-vol2/BOOKS.md); method: [PLAYBOOK.md](../../wikisource/1610-douai-ot-vol2/PLAYBOOK.md).

### Across the volume

- **Not yet run:** `rh.py sh-sweep` and `rh.py xml-gaps` for every book except 4 Esdras, where both ran and wait on agy's quota (see below). For Psalms, `xml-gaps` has 150 gaps open, and the starred notes are still to check.

### `*` notes

Done 2026-12-12, without scans: the `A11777.xml` `<note n="*">` notes of tome 2 are set `star: true` in `odr-original`. Kraken reads show `n="*"` is a `*` in the text, often repeated at the head of the margin note, as in Vol. 1. The stars at 88:36 (note moved from 88:37) and 89:8 (marker moved) were placed mid-verse. Psalm 118:172 had a stray copy of a margin note where the print has `* eloquium`; fixed in both texts.

#### Still open

- No `*` in the text on the generated page, only in the margin: the Canticle of Canticles argument "Forma dramatis" (wiki 334), the 1 Machabees argument "li. 1. c. 1. v. 1. …", and Psalm 118 annotation "God in himself" (wiki 216). The data flag does not put a star in these texts.
- 1 Machabees 1:21 (wiki 893): `A11777.xml` has a starred citation "li. 2. c. 4. v. 21." that the data does not have.
- 1 Machabees citations where the data and `A11777.xml` give different numbers at neighbouring chapters: check the "li. 2. c. … v. …" notes at 6:16, 6:17, 7:25, 7:50, 16:24 and 1:20.
- Spot-check 2–3 of the added stars on the scans (PLAYBOOK §4).

#### `*` in `odr` only (2026-12-12)

`odr` writes a `*` on these notes; `odr-original` has no `star` flag, and `A11777.xml` has no `n="*"` (or the note was not found there). A scan read should decide each:
Psalm 13:3, Baruch 1:19, Ezechiel 1:5, Daniel 9:25, 1 Machabees 3:55, 2 Machabees 15:37.

### Joined (` · `) notes

Done 2026-12-12, without scans, from `A11777.xml`: copies of a cross reference dropped from the note (`odr-original`), citations moved to their own cross reference, separate margin notes split off, and dots inside one XML note removed.

#### Left joined

- Psalm 21:18 note l: "Ioan. 19." could not be placed from the XML.
- Proverbs 30:15 note e: a split moves the later letters; read the mark position first (see the Proverbs queue).
- Isaias 29:1 note a: the citation has "Luc. 19.", which the cross reference lacks.
- Isaias 36:1 note a and 37:1 note b: "4.Reg. 2.Par.32." differs from the cross reference's numbers.

#### To spot-check

- Placements taken from the XML position that are far from the old note: the split notes at Psalm 104:39, Ezechiel 33:6 and 47:2, Daniel 4:19.
- `scripts/export.corpus.test.ts` has 10 failures that predate this pass (same at the previous commit), so its note and cross reference counts were not updated.

### By book

#### Psalms

The text pass used the Kraken read and A11777.xml only. A word was changed where both disagreed with the data.

##### Still to check

- The words in the table below: A11777.xml differs from the data and Kraken does not settle it.
- 43:4 margin note: `See Iosue 23.` is in odr and, with one digit unreadable, in A11777.xml; odr-original lacks it.
- 25:5a1 margin note: odr has a first sentence (`A singular great affliction …`) that neither odr-original nor the XML margin notes have.
- Psalm 118 articles and notes: odr and odr-original arrange them differently (`rh.py sync-odr psalms`).
- The Psalms preface (A11777 `front-2`, data intro 0) was not compared.
- Titles of annotation sections (`:title` locs) were not compared.

##### Unsettled words

| loc | data | A11777.xml |
| --- | --- | --- |
| 2:1/notea | gentiles. | gētiles. |
| 2:9/notep | inflexible wil | in exwi |
| 2:10a5/mn1 | Catholics | Catholiques |
| 3:4/noteg | confirming | cōfirming |
| 3:8/noten | ſtrength | ſtrēgth |
| 3:9/noteo | cometh | cōmeth |
| 4:3/cr1 | Eph. | Ephoſ. |
| 4:5/notem | againſt | agaīſt |
| 4:9/notey | confidence | confidēce |
| 5:5/notee | Dominicæ. | Dominicae. |
| 5:11/noteq | repent, | repēt, |
| 6:sum/n1 | prayer | praier |
| 6:1/cr1 | Pſa. 37. condemne me | condemneme |
| 6:7/noten | lamented. | lamēted. |
| 7:13/noteo | amend. | an d |
| 9:2/noteb | thanks. | thank |
| 9:10/notek | profite. | profitie. |
| 10:6/noteh | Continuance | Continuāce |
| 13:1a1 | ſomtimes | ſometimes |
| 13:1a1 | led here, | ledde, |
| 13:1a1 | ſo endleſſe | ſomeleſſe |
| 14:1/notea | heauē, | heaue, |
| 15:5a1 | Eccleſiaſtical function, | Ecclefiaſtical ſunct. on, |
| 15:10a2 | always pervert | alwayes pernert |
| 15:10a2 | Lymbus patrum | Limbus patr |
| 15:10a2 | chiefly | chieſly |
| 15:5a1/mn2 | inheritance | inheritāce |
| 15:10a2/mn1 | Proteſtants denying | Proteſtantes denving |
| 16:2/notec | that | thats |
| 16:3/noted | intention | intētion |
| 17:11/noter | repēt | repē. |
| 18:6 | a giant | againt |
| 18:8a1 | iuſtice, | iuſ e, |
| 18:8a1 | perſeuereth | perſeuireth |
| 18:3/notec | conſtant | cōſtant |
| 21:3a2 | reverence | reuerence: |
| 21:sum/n1 | effects thereof. | effectes therof. |
| 21:13/notea | yongmen, | yougmen, |
| 22:sum/n1 | Thanks-giving | Thākſgeuing |
| 24:14 | & | &c. |
| 24:1/notea | beginning | beginnīg |
| 24:1/noteb | attentiue. | attētiue. |
| 24:10/notem | preuenteth | p euenteth |
| 25:8/notei | adminiſtration | adminiſtratiō |
| 26:6/notei | when | whē |
| 26:6/notei | perſecutors. | perſe ntors. |
| 27:sum/n1 | delivery | deliuerie |
| 30:10 | eie | ei |
| 31:sum/n1 | penitential Pſalm. | poe tential Pſalme. |
| 31:1a1/mn1 | giveth | geueth |
| 31:2a2/mn2 | Proteſtants | Proteſtantes |
| 31:2a2/mn8 | Saints. | S inctes. |
| 32:2/notec | mortificacion | mortification |
| 32:17/noter | maiſter | maſter |
| 33:1/notea | Ægypt, Nabuchodonoſor | Aegypt, N huchodonoſor |
| 33:1a1/mn2 | Luc. | Iuc. |
| 34:1 | bô | ô |
| 34:25 | neither | neitheir |
| 40:sum | Reſurrection. | Reſurrect. on. |
| 40:10/cr1 | 13. | 11. |
| 44:5 | proſperouſly, | proſperouſely, |
| 44:7a1/mn◦ | contrarie | contratie |
| 49:14a1 | repentance | repentāce |
| 50:7/notel | borne | burne |
| 50:17/noteb | ſtirring | ſ rring |
| 50:21/notel | calues, | ca es, |
| 50:7a2/mn◦ | Concupiſcence | Cōcupiſcence |
| 50:19a3/mn◦ | preferred | prefe red |
| 51:sum/n1 | David's invective | Dauids inuectiue |
| 52:1 | Maeleth; | Ma leth; |
| 53:5 | ſtrangers | ſtrāgers |
| 54:18/note1 | or | r |
| 54:23/noteo | vvanering | vvaue ing |
| 55:sum | foresheweth | foretheweth |
| 55:10 | backward. | backeward. |
| 55:sum/n1 | David's prayer | Dauids prayes |
| 57:sum/n1 | evil. | euil. |
| 62:sum/n1 | David's devotion | Dauids deuotion |
| 64:8/notek | workes. | workc |
| 64:14/notez | vniforme | vn. forme |
| 65:sum/n1 | Gentiles ſucceed | Gentils ſuccede |
| 65:7/notei | ſaboued, | ſubdued, |
| 67:34/notef | Saints. Marks | Sainctes. Markes |
| 68:sum/n1 | victory. | victorie, |
| 68:3/notee | water. | vva |
| 69:1/notea | new | nevvv |
| 71:sum/n1 | Judge. | Iudge. |
| 71:10/noten | Engliſe | Engliſc |
| 72:1/cr1 | Pſa. | Pſal. |
| 73:2 | inheritance: | inheritan e: |
| 73:17 | coaſtes | coaſts |
| 73:1/notea | rewardes | towardes |
| 73:7/cr1 | 25. | 5 |
| 73:23/notex | Omitte | Omite |
| 74:9/noten | exceeding | exceding |
| 75:11/noter | ſweete | ſvvere |
| 77:sum | Ægyptians: | Aegyptians: |
| 77:38/noteh | preſerueth | preferueth |
| 77:44/noteo | Ægypt. | Aegypt. |
| 77:52/notec | Ægypt | Aegypt |
| 79:6/notel | ruines. | ruine. |
| 79:12/notev | Deut. | Beut, |
| 80:sum/n1 | feſtival days devoutly. | feſtiual dayes deuoutly. |
| 85:17/notet | præfigured | praefigured |
| 87:1/notea | 33. | 53. |
| 87:1/noteb | côſolation. | cōſolation. |
| 87:1/notec | vouchſaſſeth | voutchſaffeth |
| 88:46 | confuſion. | conſuſion. |
| 88:34a1 | childrê | childrē |
| 88:sum/n1 | never | neuer |
| 88:11/notef | enimes. | enimies. |
| 88:47/note1 | manie natiôs, | mante natiōs, |
| 89:sum/n1 | ſin | ſinne |
| 89:1/notea | ſeuentie | ſenentie |
| 89:8/note1 | Sæculum. ſpider. | Seculum. |
| 90:5a1 | Somtimes | Sometimes |
| 94:10/notem | s | as |
| 95:sum/n1 | divine power. | diuine powre. |
| 95:10/noteg | Iudæos. | Iudaeos. |
| 98:5a1 | conceiue | cōce ue |
| 98:6/note1 | Levit. | Leuit. |
| 99:sum/n1 | all things. | al thinges. |
| 101:9 | praiſed | prayſed |
| 101:sum/n1 | fifth | fift |
| 102:5a1 | bodes | bodies |
| 103:9/notel | wate… | waters. |
| 104:sum | Ægypt | Aegypt |
| 104:31 | ciniſes | cinifes |
| 104:sum/n1 | benefits | benefites |
| 104:1/notea | inuiteth | inuiterh |
| 104:26/notek | Prieſthood | Prieſt good |
| 104:28/notel | ninth | ointh |
| 105:16/cr1 | Nu. | Num. |
| 105:20/noteq | honoured | honored |
| 105:24/cr1 | Nu. | Num. |
| 105:38/notex | 23. | 2, |
| 106:sum/n1 | providence | prouidence |
| 106:31/notei | 31. | 1. |
| 107:sum/n1 | praiſes | prayſes |
| 107:sum/n1 | benefits received. | benefites receiued. |
| 108:3/notec | Cæſar. | Caeſar. |
| 108:13/noteh | heretikes | herit kes |
| 108:13/noteh | followers | folowers |
| 110:1/note1 | midle | middle |
| 111:1/note2 | Alphabet, | Alphaber, |
| 113:12a1 | ſortes | ſo t s |
| 113:12a1 | perſuaſion, | perſvvaſion, |
| 113:5/noteg | Proſopopœia: | Proſopopoeia: |
| 113:9/note1 | contrariwiſe, | contratiwiſe, |
| 113:9/note1 | Gentils | Gētils |
| 113:16/notem | conuerſion. | cenuerſion. |
| 115:2/noted | defectiue, | defeſtiue. |
| 116:2/noted | Ievves, | levves. |
| 117:24/notet | Luc. 10. | Lu. 20. |
| 118:art0 | Hæc | Haec |
| 118:art0 | Iuſtitiæ. | Iuſt tiae. |
| 118:124 | teache | teacher |
| 118:148 | Mine eies | Minecies |
| 118:38/note1 | eloquium | eloquiū |
| 118:41/note1 | eloquium | eloquiū |
| 118:42/note1 | ſermonibus | ſermo ibus. |
| 118:48/noten | obſeruers | obie uers |
| 118:58/note1 | eloquium | loquiū |
| 118:67/note1 | eloquium | eloquiū. |
| 118:76/note1 | eloquium | eloquiū. |
| 118:92/noted | if | f |
| 118:123/note1 | eloquium | eloquiū |
| 118:133/note1 | eloquium | eloquiū |
| 118:145/notea | precious | ſerious |
| 118:145/notea | feruent | ſeruent |
| 118:165/notef | offend | of ſend |
| 121:2/noteb | conſider | cōſider |
| 123:7/noteg | ſubtelue | ſubteltie |
| 125:2/noteb | vttereth | vt e e h |
| 128:sum/n1 | ſtill firm | ſtil firme |
| 129:1/notea | either | her |
| 138:sum | exceeding | exceding |
| 138:17 | exceedingly | excedingly |
| 138:6/notee | experiece | experiēce |
| 138:6/notee | exceedeth | excedeth |
| 138:16/notem | Mac. | Mae. |
| 138:16/notem | 21, | 22, |
| 138:17/note1 | Newe | Nevv |
| 138:22/notey | enmitie | emnitie |
| 139:10 | compaſſe: | compaſe: |
| 139:8/noted | temptations, | tentations, |
| 139:10/notei | ſubtle | ſuttle |
| 139:11/notel | lotes | lote, |
| 139:13/noteo | glutton. | glat on. |
| 140:sum | flatterers | ſlatterers: |
| 140:sum/n1 | prevaileth. | preuaileth. |
| 140:2/noteb | ſacrifice | acrifice |
| 140:2/noteb | frequent, | frequeut, |
| 140:2/noteb | before | befofe |
| 140:5/noteg | flatterers | flatteters |
| 140:6/notem | iuſtificatiô | iuſtificatiō |
| 140:6/notem | ſeditious, | ſedicious, |
| 140:7/notep | places | planes |
| 140:9/noter | Therefore | Therfore |
| 141:2/noteb | feruour | feruoure |
| 141:4/noted | demeanour, | demaneur, |
| 141:6/notei | left | leift |
| 144:sum/n1 | Majeſty | Maieſtie |
| 144:sum/n1 | all things. | al thinges. |
| 144:1/notea | Eldras | Eſdras |
| 144:9/notef | recalling | recallidg |
| 144:13/noteh | ſignfical, | magnifical, |
| 144:1a1/mn◦ | Pſalms pertain | Pſalmes perteyne |
| 144:1a1/mn◦ | certain than | certa ne then |
| 144:1a1/mn◦ | Greek | Greke |
| 145:1 | Aggæus, | Aggaeus, |
| 145:sum/n1 | The 3. | they |
| 145:1/notea | two | tuo |
| 145:1/notea | Ieremie, | Ieromie, |
| 145:1/notea | Aggæus | Aggaeus |
| 146:sum/n1 | excellency | excellencie |
| 146:4/noted | Ptolomæy and | P olomaey |
| 146:8/noteg | incomparable | imcomparable |
| 147:2/notec | ſure | fure |
| 147:2/notec | fruition | fruit on |
| 148:11/noted | ſtates | ſtares |
| 148:14/notei | concleding | concluding |
| 149:1 | praiſe | prayſe |
| 149:3 | quire: | quite: |
| 150:2/noted | exeedeth | excedeth |

#### Proverbs

This list is what remains after the text-only pass of 2026-12-12. That pass applied the Kraken findings that A11777.xml confirms, the chapter-level XML diff and sync-odr. Each item below needs a scan read (agy, per the [Vol. 2 PLAYBOOK](../../wikisource/1610-douai-ot-vol2/PLAYBOOK.md) §4) or an owner decision. Nothing in Proverbs has been posted. The corrected Commons PDF has been live since 2026-12-12, so scan = printed page throughout.

Applied in this pass (`fixes/proverbs.jsonl`, all dated 2026-12-12):

- 26 Kraken findings where A11777.xml agrees with Kraken against the data (`-krN`): 14 w → vv on the annotation pages 281, 314 and 315, 7 sh → ſh, "ſpeale" (a print misprint), "youngmen", "ofſprings", "ſhevv" and "Gods".
- 13:12 "coning" (a print misprint: both the XML and Kraken have it).
- 24:13 "honie combe" (a line-end compound; mid-line the print has the spaced form).
- 21:7 note "Equitie." (the data had Æ).
- 12:12 note 2: the joined copy "defence · " was dropped.
- 13 odr entries where the modern text had lost the print's reading (4:3 "how", 30:1 "Ucal", missing words at 5:21, 18:19, 24:12, 31:8, and notes 14:6, 24:24, 25:1, 14:30a2).

Of the 184 Kraken findings, 84 were Kraken misreads that the XML rejects; they are not listed here.

##### 1. Scan reads

| Where (wiki) | What to read |
|---|---|
| 5:6 (275), 7:19 (278), 11:12 (284), 19:24 (297), 30:14 (313) | **Round s against ſ.** The XML and Kraken both read a round s where the data has ſ: "steppes", "husband", "deſpiseth", "slothful", "swordes". A change here loses a ſ (`ls:loss`), so the scan decides. |
| 2:13 annotation (272) | "shevveth": the XML and Kraken have "ſheweth" (ſ and w). Changing it loses a vv. |
| 1:10 (269) | The XML sets a margin letter `g` (`<hi>g</hi>`) where the data has a ∷ gloss mark. Check which one the print uses. |
| 11:14 (284), 26:25 (308) | Case after †: the data has "Where" and "When", but Kraken and the XML disagree with each other. |
| 18:17 note (296) | The data has "offaultes", the XML "of faultes", and Kraken joins the words. Is there a space? |
| 20:16 note (298) | The data has "ſuertiship.", Kraken "ſuertiſhipe.", and the XML has no reading. |
| 24:11 note (302) | "habilitie.": neither the XML nor Kraken has the word. |
| 25:6 note (306) | The data (both datasets) has "Modeſtie, and Humilitie.", while A11777 has "Modeſtie and diſcretion at the table of great perſons." Find which note the print sets here. |
| 64 Kraken rows with no XML match | `~/facsimiles/kraken-spike/ot2/proverbs/triage.tsv` (classified in the session scratch as `nomatch`). They are mostly OCR noise around margins and spacing. Box only the plausible ones. |

##### 2. `*` notes

A11777 sets eight `<note n="*">` in Proverbs. Two match data notes that already carry a literal `*` (12:12 "* defence.", 12:27 "* a iuſt man."). There are four open cases:

- 24:16 "Oftentimes. S. Aug. li. 11. c. 31. ciuit.", 25:10 "From feare." and 25:20 "A conſuming ſaltish hard earth.": the XML has `n="*"` and the data has no star. odr already has "* " at 25:20, which `sync-odr` reports as a structure difference.
- "a vviſeman.": an `n="*"` note that is not in the data at all.

First check on 2–3 scans what `n="*"` means in tome 2 (PLAYBOOK §4), then add the stars.

##### 3. Joined note at 30:15–16 (page 314)

The data's 30:15 note `e` reads "Concupiſcence of the flesh, & of the eyes. · Enuie, Luxurie, Auarice, & Ambition." Kraken reads two separate margin notes ("Cocupiſcence…" beside verse 15, and "Enuie, Luxu-|rie… & Ambition." lower down). A11777 sets the second at the start of verse 16 with `n="::"`. A split adds a lettered gloss to 16 and moves f–l to g–m in both datasets, lemmas included. A scan read should place the second mark first.

##### 4. Not scan work, still open

- **Generator warnings:** a long foot margin note on 278 and 314 (`SPLIT_NOTES`), and a word-count ratio of 0.77 on 313.
- **ſh sweep:** not run yet (`rh.py sh-sweep`, agy).
- **XML gaps:** 27 gap tokens are left for agy crops (`~/facsimiles/xml-gaps-ot/proverbs/crops`).

#### Ecclesiastes

The text pass used the Kraken read and A11777.xml only.

##### Words

- 7:sum `pænance` (p. 325): Kraken reads `pœenance`; the XML was not matched.
- 7:9 note b `hatful`: the XML reads `hartful`; Kraken unread.
- 2:1 note a `wordlie`, `cofuteth`-type macrons: the XML's `cōfuteth` is in note b only; check note a.
- 11:3 note c: the XML has a gap (`〈…〉 either`).
- Kraken's other findings (`triage.tsv`) are noise or spacing that the XML decides for the data.

##### Stars

XML `n="*"` to check against data `star` (odr has `*`, odr-original has none): 4:9a1 mn5, 7:28 note1, 7:30 note1, 8:16 note1, 12:8 note1, 12:14 note1.

##### Structure (`diff xml`)

- Margin-note counts differ at 4:3, 4:6, 5:3, 7:2, 7:3, 7:4.
- Note anchors differ at 1:14, 2:1, 4:18, 7:1, 7:21, 8:1, 8:14.
- 10:16 notes were rebuilt from the XML: check their markers in the text.

#### Canticle of Canticles

The text pass used the Kraken read and A11777.xml only.

##### Structure

- 5:2 "I ſleepe": neither the XML nor Kraken has a † before it; check how the print marks the verse.
- Margin-note counts differ at 2:16, 5:1-5:9, 5:16, 7:1, 7:4, 8:5, 8:8, 8:14 (`diff xml`); one anchor at 8:1.
- 7:11 `goe forth`: the XML reads `goeforth` (as at 1:7).

##### Before posting

#### Wisdom

The text pass used the Kraken read and A11777.xml only. The XML's verse marks run out of step with the data in chapter 1
(and elsewhere), so words were compared as whole streams (`my_tools/xmlstream_ot.py`).

##### Words (XML differs, Kraken unread)

- 3:1 note a `Where` (XML `vvhere`); 3:12 note d, 9:13 note d, 17:2 note a, 17:3 note 1: `w` where the XML has `vv`.
- 4:19 note c `without`; 14:15 annotation `English` (XML `Engliſh`).
- 11:15 note f `deliuer of the whole people` (read `deliuerer`?).
- 14:7 note d `whoſe death` (XML `whole`).

##### Structure

- 3:14 note 1: odr has `*`, odr-original none (check XML `n="*"`).
- 10:10 note 1 (`Iacob.`): odr has none.
- Verse marks in chapter 1; margin-note counts and anchors (`diff xml`).

#### Ecclesiasticus

The text pass used the Kraken read and A11777.xml only.

##### Odd readings that XML and Kraken share, or seem to (print misprint or a shared misread?)

`ather` (4:33 note g, for rather), `hmbled` (13:11), `acccept` (15:1 note a), `thar` (20:24), `karken` (33:19),
`getre` (31:1 note a), `neighhour` (27:18), `Iſralites` (50:27 note b), `ground al al` (26:16 note c), `her of from` (25:36),
`he ſcandalized` (23:8), `odout` (24:20), `countenace` (25:24), `laugther` (27:14), `ſucceded` (46:1 note a),
`auctoritie` for `ſenſe` (arg:1 note 2).

##### Other

- 39:33 note g: odr has `were`, odr-original `are`.
- 26:16 note c: odr has `ground of al`.
- Page break 432|433 ("O death" with a large initial).
- `diff xml` margin-note counts and anchors, stars (`n="*"`), joined notes.

#### Isaias

The text pass used the Kraken read and A11777.xml only. K=XML findings that looked like garble were not applied
(`iſles` for `ashes` at 1:31, `lewes`, `hingdom`, `thal`, `ſpitit`, `yineyard`, `inhatiter`, `obl on`, `mighreſt`);
æ kept where the XML writes `ae`.

- 24:19 `the earth the broken` (misprint, XML agrees).
- arg:1 notes 10 and 11 are in the other order in odr.
- 13:1 note 1: odr starts `The 1. against Babylon.`, odr-original does not.
- `diff xml` margin-note counts and anchors, stars (`n="*"`), joined notes. Page break 523|524.

#### Ieremie

The text pass used the Kraken read and A11777.xml only. Not applied as likely garble or unclear:
`ſlaughter` at 7:32 and 46:21 (XML/data differ), `Gods grace` (XML `God`), `Neregel` at 39:13 (XML `Negerel`),
`eielids runne` at 9:18 (XML `eieliddes rune`), `diſtreſſe` at 13:12 note b (XML `diſſtreſſe`),
`Aëlam` at 49:36 (XML `Aelam`).

- `diff xml` margin-note counts and anchors, stars (`n="*"`), joined notes.

#### Lamentations

The text pass used the Kraken read and A11777.xml only. Not applied as likely garble or a shared misread:
`pong` for `yong` (1:18), `ber` for `her` (2:9), `diſſtreſſe` (4:3 note b).

- `diff xml` margin-note counts and anchors, stars, joined notes.

#### Baruch

The text pass used the Kraken read and A11777.xml only.

- 1:2 note a `Ieruſalem` (XML `Ieru alem`); 2:15 `invocated` (XML `inuocated`); 3:36 `eſteemed` (XML `eſtemed`).
- 6:53 `can not do nothing`: odr reads `can do nothing`; decide whether that stands.
- 1:19 note 1: odr has `*`, odr-original none (check XML `n="*"`).
- `diff xml` margin-note counts and anchors, joined notes.

#### Ezechiel

The text pass used the Kraken read and A11777.xml only. Not applied as likely garble or a shared misread:
`paniſheth`, `calaminitie`, `pulluted`, `halitation`, `Sanit`, `nerer`, `dſſipate`, `youngmen`, `neitheir`,
`ſcotned`, `tevvitte`, `excelſe` (16:31), `Excelleſes`, `ſenne` (8:15), `propher`, `diſcargeth`.

- 22:3/4 verse mark moved on the XML's † alone (Kraken not matched).
- `diff xml` margin-note counts and anchors, stars, joined notes. Page break 748|749.

#### Daniel

The text pass used the Kraken read and A11777.xml only. Not applied as likely garble or a shared misread:
`enuches` (1:7), `earsh` (2:43), `Nobuchodonoſor` (2:46), `ſetteh` (3:sum), `chatiſment` (4:34), `begotten;` (7:9 note).

- 10:10 "the ioynts of any handes": the XML has "my handes", the Kraken read "any". Left as "any".
- 4:22 "as an oze": both sources; kept in both texts (owner: keep the print's mistakes).
- `diff xml` margin-note counts and anchors, stars, joined notes.

#### Lesser prophets (Osee to Malachie)

The text pass used the Kraken read and A11777.xml only. Not applied as likely garble or a shared misread:
`hatueſt` (Osee 6:11), `puſtures` (Osee 13:6), `kindom` (Osee 7:sum), `ſancrifications` (Amos 7:9),
`vered` (Sophonias 1:8 note), `reductio` (Aggeus 1:2 note), `deſtructio` (Zacharias 1:12 note),
`preferrig` (Malachie 1:2 note), `vndeſerued` (Malachie 1:4 note), `vvare` (Osee 5:8 note),
`af` (Amos 1:1), `tô` (Habacuc 1:17), `thon` (Osee 9:1), `hane` (Sophonias 2:8).

- Osee argument: the modern text's margin notes are ordered and anchored differently from the original. Not changed.
- `diff xml` margin-note counts and anchors, stars, joined notes.

#### 1 and 2 Machabees

The text pass used the Kraken read and A11777.xml only. Not applied as likely garble or a shared misread:
`accordidg`, `ſate` (14:9), `ſpate` (13:5), `wriring` (14:27), `eare` (2 Mac 7:7), `fathets` (7:37),
`cotaminated` (8:2), `holdnes`, `inſtitueth` (10:sum), `bad` (11:1 note), `vvare` (15:15 note),
`omite`, `vvo`, `Likervviſe` (15:12a1).

- The modern text leaves out the print's inline numbers (2 Mac 3:1, 3:5, 6:10, 6:11, 6:18, 7:1). Not changed.
- The modern text orders the margin notes of the Argument differently from the original. Not changed.
- `diff xml` margin-note counts and anchors, stars, joined notes.

#### Prayer of Manasses

The data had a modern-spelling transcription; rebuilt from A11777.xml, checked against the Kraken read of pp. 1005-1006.

- Verse divisions: the print runs the prayer as one paragraph; the data's 15 verses are kept.
- Margin note "2. Paral. 33. v. 12." added as a cross reference after "Iſaac" in verse 1: check its place.
- sh/ſh: taken as in the XML (`shut`, `shalt`, `shew`).

#### 3 Esdras

The text pass used the Kraken read and A11777.xml only.

- 4:56: the XML and Kraken have no † before "And to al that kepe the citie"; the data's verse division is kept.
- 4:8: the print has a † before "ſay he build"; the data keeps it inside verse 8 (as the Vulgate).
- 6:24 `comanded`, 5:32 `Careé`: XML and Kraken against the data.
- sh/ſh: the data's `sh` kept.

#### 4 Esdras

The text pass used the Kraken read and A11777.xml only.

- 12:1/12:2 and 13:31/13:32: verse breaks moved to where the XML and Kraken have the †.
- 2:23, 16:32: the XML and Kraken have no † where the data starts the verse; the data's division is kept.
- 2:33: the XML lacks "the" before "commandement"; Kraken has it, the data keeps it.
- 13:23 `fayth`: the XML and Kraken read `ſayth` (f/ſ); the data's reading is kept.
- 2:17 `ſayth`, 16:60 `heaue`, `fouded`, 16:44 `teape`, 15:59 `receuie`, 8:29 `the`: XML and Kraken against the data, applied.
- The modern text keeps the print's oddities (`kloud`, `teap`, `receuie`, `inquities`, `chilrden` and the like).
- sh/ſh: the data's `sh` kept.

##### XML gaps (run 2026-12-12)

36 gaps, 21 filled (A11777 4b0a783, d30331f), 15 left. Waiting on agy quota:

- `~/facsimiles/xml-gaps-ot/4-esdras/crops/` (2 sheets, todo.tsv: 13 rows);
- 2:17 `t●ee`: not placed on a scan.

##### ſh sweep

626 words boxed, 21 sheets in `~/facsimiles/sh-sweep/4-esdras-ot2/ask/`, none read yet (agy quota).
Calibrate, then `rh.py sh-sweep read 1`, `read 2`, `propose --write`. The first scan (4-esdras-001)
was dropped from the boxing, so 1:8 and 1:9 are not on a sheet.

## ODR site data: older questions (2026-11, not re-checked)

From the ODR audits of 2026-11-12 to 16, before the XML and Kraken passes. Several may be settled; check before working on them.

- **Which edition the `odr-original` notes follow:** many notes follow a different version than the page scans. Decide before more word-level work.
- **Psalms whole-note divergences:** 61:5 i, 83:4 g, 89:1 a, 107:4 c, 118:8 q, 118:62 g. The print has a different, often shorter, note (Ps 89:1 cites Genebrard, S. Hieronymus ep. 139 and S. Remigius; ours is a long gloss about Esdras). They need a full re-read from the page.
- **Daniel 3:90:** `vvordes` is a best reading of the batch's `vvrordes` (medium confidence).
- **Tobias 10:1 (modern):** the readers disagree between "(as then it is was not)" and "(as then it was not)".
- **Genesis 36 note 6 (modern):** ends "Esau's last parting from Jacob. (c)": a margin-letter leak.
- **Glued words** of the "thatare"/"to cometh" kind may remain in the modern annotations (a sweep was not run).
- **Annotation titles:** about 35 W titles not read for VV (none box for Eccles 10:16, Ecclus 48:10, Ps 3:1, Ps 50:2); Gen 17:14 `shal be` and Gen 47:31 `To the beds head.` not read from a lemma strip; hyphenated compounds not checked beyond the scrape.
- **Margin notes:** the 144 notes absent from the Sancta scrape have not had the three-way vote.
