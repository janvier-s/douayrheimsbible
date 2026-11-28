# Open XML gaps, Genesis to 3 Kings

Logged 2026-11-28 after the gap-fill pass. XML file: `original-douay-rheims-ot/A11777.xml`. "pb" is the printed page (add 20 for the PDF page).

Of 990 gap tokens (1,059 `<gap>` elements), 707 tokens (757 elements) are filled: 390 from the JSON word that fits the gap where Transkribus or Vision OCR reads the same word beside a JSON neighbour, and 317 read on word-targeted scan crops. 80 are read on the scan but cannot be filled letter for letter because the XML around the gap is mistranscribed (they need a word-level XML edit), and 203 are not yet read.

## Read on the scan, XML word to correct

| Book | pb | XML token | Context | Print |
|---|---|---|---|---|
| 1-kings | 576 | `ta●th:` | endes of the … but ●●●●ts enheritance | earth. (XML ta●th: misread; print "earth.") |
| 1-kings | 576 | `●●●●ts` | the ta●th: but … enheritance reacheth to | Chriſts (XML ●●●●ts; print "Chriſts") |
| 1-kings | 585 | `l●ng` | to demand a … to iudge their | king (XML l●ng, JSON long; print "king") |
| 1-kings | 594 | `●●ures.` | ⁂ … S. ●reg. thunder. | yeares. (XML ●●ures.; print "yeares.") |
| 1-kings | 609 | `Go●ath` | the victorie againſt … but when Dauid | Goliath (XML Go●ath; print "Goliath") |
| 1-kings | 635 | `●●o` | ſinne. S. Greg. … 10 | ho. (XML ●●o; print "ho.") |
| 2-kings | 651 | `inhere●●●●` | The parti●● lar … that per●●ined to | inheritance. (XML inhere●●●●; print "inheritance.") |
| 2-kings | 654 | `●` | was an adulter … and a manſlaver, | er (XML "adulter ●"; print "adulterer") |
| 2-kings | 654 | `E●●rerour` | do ſius the … preten●ing to be | Emperour (XML E●●rerour; print "Emperour") |
| 2-kings | 671 | `●●t` | ſonnes being ●ea●, … he had once | for (XML ●●t; print "for") |
| 2-kings | 677 | `●amil●●iti●.` | or great in …  | familiaritie. (XML ●amil●●iti●.; print "fami-\|liaritie.") |
| 3-kings | 690 | `●a●` | adoreth his prince▪ … adored God, geuing | but (XML ●a●; print "but") |
| 3-kings | 690 | `ſucced●●` | bene●●●e of a … ▪ as it | ſucceſſor. (XML ſucced●●; print "ſucceſſor.") |
| 3-kings | 693 | `⁂` | ſecular princes do● … ●●inate ſpiritual ſuperiours, | doe nominate (XML "do● ⁂ ●●inate"; print "doe nominate") |
| 3-kings | 700 | `●●●ng` | and bones in … bodies repreſent the | liuing (XML ●●●ng; print "liuing") |
| 3-kings | 709 | `ſcip●●` | Holie … res expo⁂ myſtically, | Scriptu- (XML "ſcip●● res"; print "Scriptu-\|res") |
| 3-kings | 711 | `patt●.` | Limbus …  | patrū. (XML patt●.; print "Limbus patrū.") |
| 3-kings | 719 | `⁂.` | ●atus contayned …  | conteyneth about (XML "contayned ⁂."; print ":: Batus conteyneth about …" — XML note text differs from the print) |
| 3-kings | 728 | `no●` | Kiges, Quenes & … potent Princes alſo | moſt (XML no●; print "moſt") |
| 3-kings | 756 | `ſ●●●e` | ſuſpecting the ſchiſmatical … prophetes, aduiſed the | falſe (XML ſ●●●e; print "falſe") |
| deuteronomy | 416 | `●●cate.` | ſuſtaine men without …  | meate. (XML ●●cate.; print "meate.") |
| deuteronomy | 461 | `cart●` | heauen and in … teſtifie, that God | earth (XML cart●; print "earth") |
| exodus | 156 | `Apor●les` | And ſo his … indued with the | Apoſtles (XML Apor●les; print "Apoſtles") |
| exodus | 156 | `proſelt●` | c. 20.) Q●●a … ab ⁂ diſcrep | profecto (XML proſelt●; print "Quia profecto ab equitate diſcrepans") |
| exodus | 157 | `quitquid●` | ⁂ diſcrep it, … ●eritate diſcord●t: Becauſe | quicquid a (XML quitquid●; print "quicquid a") |
| exodus | 158 | `ſierc●●es` | but not the … of the king. | fiercenes (XML ſierc●●es; print "fiercenes") |
| exodus | 160 | `●pist.` | Hierom writeth largely. … 17. 18. & | Epiſt. (XML ●pist.; print "Epiſt.") |
| exodus | 179 | `●an●●bad` | In Hebr. … ●●b Parhaoh Phara●es | In the Hebrew: Pharao hardned his (XML "In Hebr. ●an●●bad ●●b Parhaoh Phara●es" garbled; print reads this) |
| exodus | 186 | `●yſlop` | of bloud with … here & ●euit. | hyſſop (XML ●yſlop; print "hyſſop") |
| exodus | 193 | `●●p.` | deſtroyed. S ●yp. … 76. in fine | Ep. (XML ●●p.; print "Ep.") |
| exodus | 209 | `fleſh●●` | inferior to the … anie glorified Sainct. | fleſh of (XML fleſh●●; print "fleſh of") |
| exodus | 209 | `T●●` | 37. ●o 45 … ●26. Ioan. 6. | Tract. 26. (XML "T●● ●26."; print "Tract. 26.") |
| exodus | 209 | `Occol●m●.` | c 12 cont … ●. ⁂. li. | Oecolamp. (XML Occol●m●.; print "Oe-\|colamp.") |
| exodus | 213 | `reprehenſio●●b●.` | ●o. de fer●nd●s … ●. | reprehenſionibus. (XML "reprehenſio●●b●. ●."; print one word) |
| exodus | 214 | `●o,` | which was the … the law was | 50, (XML ●o,; print "was the 50,") |
| exodus | 215 | `rep●●tion` | people. 23. with … that they ●●al | repetition (XML rep●●tion, 2-letter gap; print "repetition") |
| exodus | 215 | `vnbe●ved` | of earth, or … ſtone, and without | vnhewed (XML vnbe●ved; print "vnhewed") |
| exodus | 219 | `eru●e` | called Latria, a … property due to | eruice (XML eru●e; print "eruice") |
| exodus | 229 | `●●n` | 1. S Damna … de oxtho. li. | Damaſcen (XML "Damna ●●n"; print "Dam-\|aſcen") |
| exodus | 236 | `cl●●●●ng` | b●●●●●e ●●a●●d is … from ⁂ ▪ | cleanſing (XML cl●●●●ng; print "cleanſing") |
| exodus | 236 | `b●●●●●e` | the p⁂ to … ●●a●●d is cl●●●●ng | be conſecrate- (XML "b●●●●●e ●●a●●d"; print "be conſecrate[d]", margin p. 236) |
| exodus | 239 | `co●` | 1. c▪ 18. … aduerſ. leg. & | cont (XML co●; print "cont aduerſ. leg.") |
| exodus | 245 | `Hicr●.` | pardoned them. S. … E●. 12 ad | Hiero. (XML Hicr●.; print "Hiero.") |
| genesis | 3 | `●●●.` |  … Epiſt. ●und. c. | cont. (XML ●●●.; print "cont.") |
| genesis | 15 | `Hadre●tect` | 4. … to Abel [Both | Had reſpect (XML Hadre●tect; print "Had reſpect") |
| genesis | 15 | `●b.` |  … 15. c. 7. | Lib. (XML ●b.; print "Lib") |
| genesis | 25 | `aliu●in` | examination vvas ſaued … the vncleane vvorld. | aliue in (XML aliu●in; print "aliue in") |
| genesis | 37 | `●●al.` | 1. Amos. 5. … 1. Iuſt. Mar. | Mal. (XML ●●al.; print "Mal.") |
| genesis | 39 | `b●.` | floud. S. Chriſoſt. … 29. in Gen. | ho. (XML b●.; print "ho.") |
| genesis | 40 | `Dru●e]` | 21. … Noe ſinned not, | Drunke] (XML Dru●e]; print "Drunke]") |
| genesis | 65 | `●d` | time to the … of the world, | end (XML ●d; print "end") |
| genesis | 69 | `met●ted` | Lot by hoſpitalitie … to receiue Angels | merited (XML met●ted; print "merited") |
| genesis | 96 | `●●●` | VVithout … ges? | wages (XML "●●● ges?"; print "wages?") |
| genesis | 99 | `ſ●ō` | which Laban withheld … him being du● | frō (XML ſ●ō; print "frō") |
| genesis | 153 | `●●opeitie` | of God. VVhoſe … is, out of | propertie (XML ●●opeitie; print "propertie") |
| josue | 472 | `M●udac.` | S. Aug. cont. … ●. 17. See | Mendac. (XML M●udac.; print "Mendac.") |
| judges | 543 | `●●y●` | Gods helpe & … owne handes, when | myn (XML ●●y●; print "myn owne handes") |
| judges | 553 | `A●ton,` | deſcended not of … but of Moyſes, | Aaron, (XML A●ton,; print "Aaron,") |
| leviticus | 264 | `●aleſt▪` | Dionyſe (c. 1. … Hi●rer.) vnles mans | cæleſt. (XML ●aleſt▪; print "cæleſt.") |
| leviticus | 293 | `Sancl●` | other, entred into … ⁂ v. 34. | Sancta (XML Sancl●; print "Sancta Sanctorum") |
| leviticus | 300 | `i●ſi●●els.` | in yoke vvith … Theodoret. q. 27. | infidels. (XML i●ſi●●els.; print "infidels.") |
| leviticus | 317 | `●dun` | father of the … e●●s, and Abrah● | Idumeans, (XML "●dun e●●s,"; print "Idumeans,") |
| leviticus | 317 | `Mad●●●tes,` | the Iſmaelites and … and becauſe the | Madianites, (XML Mad●●●tes,; print "Madianites,") |
| numbers | 328 | `●hy` |  … 300 are ⁂ | VVhy (XML ●hy, 1-letter gap; print "VVhy") |
| numbers | 342 | `●●.` | the dead. ●. … q. 15. in | Aug. (XML ●●.; print "Aug.") |
| numbers | 346 | `1●.` | S. Aug. q. … in Num. | 20. (XML 1●.; print "q. 20. in Num.") |
| numbers | 350 | `Superior●` | to haue one … fal, that verie | Superior of al, (XML "Superior● fal,"; print "Superior of al,") |
| numbers | 350 | `●●e●s` | that verie ●u … themſelues do euer | mutiners (XML "●u ●●e●s"; print "mu-\|tiners") |
| numbers | 358 | `●others` | This hiſtorie … others were writtē | & others (XML "●others others"; print "& others") |
| numbers | 358 | `●pre` | God by … ⁂hmēt pre●●nted hereſ●●, | ſpeedie puniſhmēt (XML "●pre ⁂hmēt"; print "ſpee-\|die puniſhmēt") |
| numbers | 359 | `deſormat●` |  … fully formed. | deformati (XML deſormat●; print "defor-\|mati") |
| numbers | 359 | `●nt,` | al that con … much more that | ſent, (XML ●nt,; print "con-\|ſent,") |
| numbers | 365 | `●●b` | miracles for ſo … borne a people, | ſtub (XML ●●b; print "ſtub-\|borne") |
| numbers | 365 | `P●ut.` | were puniſhed. ⁂. … 1, v ⁂ | Deut. (XML P●ut.; print "Deut.") |
| numbers | 373 | `●o●` | In ſome … this prophecie was | ſort (XML ●o●; print "In ſome ſort") |
| numbers | 385 | `ſoule●` | afflicting of the … here vnderſtood, reſtraining | ſoule it, (XML ſoule●; print "ſoule it,") |

## Not yet read

Mostly margin notes the OCR does not place on the page (garbled or missing in both Transkribus and Vision). Candidates are JSON words that fit the gap pattern; none is confirmed.

| Book | pb | Token | Context | JSON candidates |
|---|---|---|---|---|
| 1-kings | 571 | `Prolog●` |  … in 1. Reg. | Prologo |
| 1-kings | 575 | `cini●.` | 17. c. 4. …  | - |
| 1-kings | 586 | `●●od.` |  … 19. Deut. 17. | Exod. |
| 1-kings | 594 | `⁂` |  … immediatly by God, | Entring into the citie, This happened not |
| 1-kings | 594 | `⁂` |  … ●●ures. S. ●reg. | gouernoures. |
| 1-kings | 630 | `●iadag●` |  … cognouit Luevv. | - |
| 1-kings | 632 | `●` |  …  | 2, 3, 4, 5 |
| 1-kings | 632 | `●.` | to. … pag. 210. | 2. |
| 1-kings | 632 | `⁂` | loco … tat●. | citato. |
| 1-kings | 632 | `tat●.` | loco ⁂ …  | citato. |
| 2-kings | 639 | `ar●●` | ſmal and great … lane, that is, | arke, aray |
| 2-kings | 646 | `●c●lp▪` |  … ●●lia, | ſculptilia. |
| 2-kings | 647 | `⁂` |  … there ⁂ & | And, And there were, Therefore when, And they leift |
| 2-kings | 647 | `⁂` | ⁂ there … & ⁂ that | was no probable danger, |
| 2-kings | 647 | `⁂` | there ⁂ & … that ⁂, as | al the men, ſayd: O |
| 2-kings | 647 | `⁂,` | & ⁂ that … as he ⁂ | thou mayſt be |
| 2-kings | 647 | `⁂.` | he ⁂ to … S. ⁂ S. | - |
| 2-kings | 647 | `⁂` | to ⁂. S. … S. ⁂. | Scrip. apud |
| 2-kings | 647 | `⁂.` | S. ⁂ S. …  | Aug. tom. 3., Auguſtin. ibidem., Epiphanius. Hereſi. 29. |
| 2-kings | 651 | `●rcha●` |  … ●●l●r. | - |
| 2-kings | 651 | `●●l●r.` | ●rcha● …  | ruler |
| 2-kings | 651 | `Phara●●raſis` | of the guard. … ●h●ll. | Pharaphraſis |
| 2-kings | 651 | `●h●ll.` | the guard. Phara●●raſis …  | - |
| 2-kings | 651 | `ſi●●e` | Not … ⁂ table with | ſitte |
| 2-kings | 651 | `⁂` | Not ſi●●e … table with the | at |
| 2-kings | 677 | `●.` | Ioſue. …  | 9. |
| 2-kings | 679 | `●●ſecut●●●●●,` | of ●. m●● … and ⁂ here | - |
| 3-kings | 604 | `●or` | Obiection of Gods … ●novvledge anſwered. | for, For, nor, (or |
| 3-kings | 604 | `●novvledge` | of Gods ●or … anſwered. | - |
| 3-kings | 604 | `●.` | 2. Cor. …  | 3. |
| 3-kings | 688 | `●●lo` | vpon ſuſpition or … ●●●. | ieloſie. |
| 3-kings | 688 | `●●●.` | ſuſpition or ●●lo …  | ieloſie. |
| 3-kings | 692 | `co●●e` | In al … ⁂ ſuires●● ⁂ | corde, corſe |
| 3-kings | 692 | `⁂` | In al co●●e … ſuires●● ⁂ the | - |
| 3-kings | 692 | `ſuires●●` | al co●●e ⁂ … ⁂ the ⁂ | - |
| 3-kings | 692 | `⁂` | co●●e ⁂ ſuires●● … the ⁂ to | - |
| 3-kings | 693 | `⁂` | them in, ther … yet thei● i●●●ſd●ction | - |
| 3-kings | 699 | `⁂` |  …  | - |
| 3-kings | 702 | `⁂` | The …  | First of Malachim. מלכים, THIRD BOOKE OF KINGES., other eleuen chapters., king. |
| 3-kings | 703 | `⁂` |  … Chriſt. | Incarnation of, The Church of |
| 3-kings | 705 | `●●●` |  … ſinne. | For |
| 3-kings | 705 | `●ne` | de vera Religi … c. 17. | Religione |
| 3-kings | 707 | `Q●eſt.` |  … 56. in Leuit. | Queſt. |
| 3-kings | 707 | `Figh●ſortes` |  … of feaſtes, beſides | - |
| 3-kings | 707 | `⁂.` | Beda de Emboliſmo. … 1. | to. |
| 3-kings | 709 | `ſo●●●` | Three … of Chri⁂ prefigured. | ſonne, ſound, ſoule |
| 3-kings | 709 | `Chri⁂` | Three ſo●●● of … prefigured. | Christ, were alſo, Chriſtians |
| 3-kings | 710 | `⁂.` | Andrea. S. Beda … 4. S. Aug. | to. |
| 3-kings | 710 | `ad●` | Angels … ●ed. | adored. |
| 3-kings | 710 | `●ed.` | Angels ad● …  | adored. |
| 3-kings | 712 | `●.` | 1. Co●. …  | 2. |
| 3-kings | 712 | `⁂.` | 1 Cor. …  | 2., 15. |
| 3-kings | 712 | `Cath●.` |  … c●●ſ. Rom p. | - |
| 3-kings | 714 | `M⁂` |  … Church. | - |
| 3-kings | 714 | `⁂e.` |  …  | - |
| 3-kings | 714 | `⁂.` |  …  | - |
| 3-kings | 714 | `⁂` |  …  | - |
| 3-kings | 715 | `⁂.` | One Altar ⁂ …  | ſacrifice. |
| 3-kings | 715 | `●.` | 16. Eph. 4. … T●m. 3. | 1. |
| 3-kings | 715 | `T●m.` | Eph. 4. ●. … 3. | Tim. |
| 3-kings | 716 | `●` | Aug. li. 17. … ●. de ●● | c. |
| 3-kings | 716 | `●.` | li. 17. ● … de ●● uit | 8. |
| 3-kings | 716 | `●●` | ● ●. de … uit S. ●●pip●● | S. |
| 3-kings | 716 | `●●pip●●` | ●● uit S. … hereſ. 2●. | - |
| 3-kings | 716 | `2●.` | S. ●●pip●● hereſ. …  | 29. |
| 3-kings | 725 | `d●●odon.` | internal ſinceritie and … VVherfore S. Auguſtin | - |
| 3-kings | 725 | `●.` | charitie. Enchirid. c. …  | 3. |
| 3-kings | 726 | `●el` | Salomon did not … theſe cities, for | ſel |
| 3-kings | 728 | `pa●●ten.` | in Pſal 7. … to 2. | - |
| 3-kings | 730 | `●.` | 2. Reg. …  | 8. |
| 3-kings | 731 | `●●.` |  … Reg. 10. | (1. |
| 3-kings | 733 | `●.` | As chap. 14. … ●. | v. |
| 3-kings | 733 | `●.` | chap. 14. ●. …  | 9. |
| 3-kings | 735 | `2●.` | See. 4. Reg. …  | 22. |
| 3-kings | 743 | `●.` | yeare of Aſa. … 15. & 16. | v. |
| 3-kings | 744 | `●.` | Ioſue. …  | 6. |
| 3-kings | 748 | `⁂.` | ſig ●●● folovving. … vlt. | Marc. |
| 3-kings | 753 | `beſi●wed` | other benefites were … vpon Achab, to | - |
| 3-kings | 754 | `offenſi●●e` | common enimie is … to God, & | offenſiffe |
| 3-kings | 754 | `co●●●mned.` | and Achabs extortion … S. Ambroſe li. | condemned. |
| 3-kings | 756 | `⁂.` | teſt S. Greg. … 10. in Ezech. | ho. |
| deuteronomy | 398 | `Deutero●.` | q. 49. in …  | - |
| deuteronomy | 428 | `●.` | 2. q. 102. … 6. ad 4. | a. |
| deuteronomy | 448 | `●●` | euerie yeare two … thes: firſt to | tithes: |
| deuteronomy | 459 | `●8.` | Deut. rheod q. … in Deut. S. | 38. |
| deuteronomy | 459 | `Freew●●.` |  …  | - |
| exodus | 154 | `●.` | Exod. 2. Num. …  | 1. |
| exodus | 157 | `⁂l●vv,` | kind of … ſo ⁂lled. | - |
| exodus | 159 | `de●iuit.` | 16. c. 19. …  | - |
| exodus | 162 | `⁂` | of God is, … WHICH IS. | HE |
| exodus | 167 | `⁂.` | the reſt▪ Chronolog. …  | - |
| exodus | 168 | `latin●` | pr● patrua, quae … non d⁂r. | - |
| exodus | 168 | `d⁂r.` | quae latin● non …  | dicitur. |
| exodus | 168 | `Damaſ●●●.` | S. Hierom. Theodoret. …  | Damaſcen. |
| exodus | 172 | `⁂.` | Ezech▪ …  | - |
| exodus | 174 | `E●o.` |  … 4● ▪ | Exo. |
| exodus | 174 | `4●` | E●o. … ▪ | 4. |
| exodus | 184 | `●●` |  … As before c | 3., 5., 7., In |
| exodus | 184 | `●.` | As before c … v. 3. c. | 7. |
| exodus | 188 | `●.` | Ioan …  | 1., 3., 5. |
| exodus | 188 | `⁂.` | Hiere. … v. 19. | 11. |
| exodus | 189 | `fle●pes,` | muſt strengthen their … to flie from | - |
| exodus | 190 | `●` |  … The firſt leſſon | A, &, I, * |
| exodus | 190 | `l●p.` | rewardes. S Hierom▪ … ad Dardanum. | - |
| exodus | 193 | `●.` |  … Reg. 6. | 2., 1., 3. |
| exodus | 200 | `1●.` | Heb. …  | 11., 13., 12. |
| exodus | 202 | `●.` | 2. Reg. …  | 1. |
| exodus | 205 | `⁂.` | Gen. 13. … 17. &. 22. | 15. |
| exodus | 209 | `●●` | to Chriſts fleſh … 6 yea inferior | Io. |
| exodus | 209 | `●26.` | ●o 45 T●● … Ioan. 6. v. | - |
| exodus | 209 | `●.` | 12 cont Occol●m●. … ⁂. li. ● | S., D. |
| exodus | 209 | `⁂.` | cont Occol●m●. ●. … li. ● c | Damaſcen., 25 Roffen. |
| exodus | 213 | `●.` | de fer●nd●s reprehenſio●●b●. …  | reprehenſionibus. |
| exodus | 216 | `⁂` | Engliſh a ⁂ … This com ⁂ | and for, in, withal, and a lilie., diſcourſe of |
| exodus | 216 | `⁂e` | com ⁂ and … one of the | ſeing him a goodlie, euerie, ſerued the ſame, the |
| exodus | 217 | `comm●●●` | Melancton (in locis … ) poſtilling the | command, commeth, commend |
| exodus | 229 | `●ur` | holie Euchariſt S. … in T●●. 1. | our, Our, Hur |
| genesis | 3 | `●` |  …  | 1, 2, 3, 4 |
| genesis | 4 | `●.` | 8, 25. Rom. …  | 8. |
| genesis | 4 | `●` |  …  | 1, 2, 3, 4 |
| genesis | 7 | `●●` |  … Pſal. 6. & | in |
| genesis | 8 | `Martyr●s.` | ▪ in 40. …  | Martyres. |
| genesis | 8 | `●.` |  … reaſon. | 2. |
| genesis | 13 | `●.` |  … 10. 3. | c. |
| genesis | 15 | `●.` |  … 5. Leuit. 1 | L. |
| genesis | 15 | `●tl` | 2 Meta hiſ. … i●. 9. Polit. | - |
| genesis | 15 | `i●.` | Meta hiſ. ●tl … 9. Polit. 7. | it., is., in. |
| genesis | 16 | `v●` | Auguſtin. li. de … ra Rel. ca. | vera |
| genesis | 19 | `⁂.` |  … Eccli. 44 Heb. | Deut. 34. |
| genesis | 26 | `●.` | Deu. …  | 3. |
| genesis | 30 | `●.` | Gen. …  | 1., 9., 3., 4. |
| genesis | 34 | `11●.` | Pſal. …  | 115. |
| genesis | 38 | `●8.` | chap. ●. v. …  | 28. |
| genesis | 40 | `●.` | li: 32. … 13. | c. |
| genesis | 40 | `l●` | q. 57. … Geu. | l., li |
| genesis | 42 | `●i.` | l. Antiq. Chalda. … 1. c. 2. | Li. |
| genesis | 42 | `⁂.` | 1. 3. Reg. …  | 16. |
| genesis | 45 | `t●` | Li de … fuſ. ling. ho. | to, te, tu |
| genesis | 47 | `●.` |  … 9. v. 25. | c. |
| genesis | 47 | `●.` |  … 9. v. 4. | c. |
| genesis | 47 | `●.` | 9. v. 4. … 9. v. 20 | c. |
| genesis | 47 | `●.` |  … 10, 10. ●. | c. |
| genesis | 47 | `●.` | ●. 10, 10. … 11. 2. Pet. | c. |
| genesis | 47 | `●.` |  … 9. 5. ●. | c. |
| genesis | 47 | `●.` | ●. 9. 5. … 11. | c. |
| genesis | 52 | `●.` | li. 16. … 19. ciuit. & | c. |
| genesis | 53 | `●.` | are innumerable. Apoc. … ●. 9. | 7. |
| genesis | 53 | `●.` | innumerable. Apoc. ●. … 9. | v. |
| genesis | 59 | `tith●s]` | 20. Gaue … This is an | tithes., tithes |
| genesis | 69 | `1●.` | of mē. Heb. …  | 11., 13., 12. |
| genesis | 74 | `⁂.` | Tract. …  | de gradib. humilitatis., de Zelo & liuore., 4. in Ioa., 11. in Ioan. |
| genesis | 77 | `6●.` | S. Aug. q. … in Gen. | 61., 69. |
| genesis | 97 | `⁂` | Not properly … ▪ but griefe | enuie, but griefe |
| genesis | 97 | `●●●` | but griefe & … ●ul ⁂ ▪ | the, and, was |
| genesis | 97 | `●ul` | griefe & ●●● … ⁂ ▪ S. | ful, pul |
| genesis | 97 | `⁂` | & ●●● ●ul … ▪ S. Aug. | multiplie,, multum addatur, |
| genesis | 101 | `Ter⁂` |  …  | - |
| genesis | 102 | `⁂` |  … ſinned ⁂. Pſal. | Thamar, Eue firſt, Noe |
| genesis | 103 | `⁂.` |  … 3. | Tomo., Gal., Col., 1. Io. |
| genesis | 121 | `●.` | de Ioſeph. c …  | 1., 5. |
| genesis | 136 | `●.` | familie chap. 50. … ●0. | v. |
| genesis | 149 | `●.` | Iudith. …  | 8., 9. |
| josue | 475 | `●etiturus` | Veniam …  | petiturus |
| josue | 475 | `●n.` |  … Do. 1521. | An. |
| josue | 478 | `men●ie.` | Fu● …  | Furmentie. |
| josue | 511 | `●●o.` | de ●iuit. S. … Se●. ●. ⁂ | Leo. |
| josue | 511 | `●.` | S. ●●o. Se●. … ⁂ P●ſsione. | 8. |
| josue | 511 | `⁂` | ●●o. Se●. ●. … P●ſsione. | de |
| josue | 511 | `P●ſsione.` | Se●. ●. ⁂ …  | - |
| josue | 512 | `ma●` | the Iſiachtes three … of wayes: ſometimes | man |
| josue | 515 | `5●.` | Gen. … ●xo. 13. | 50. |
| josue | 515 | `●xo.` | Gen. 5●. … 13. | Exo. |
| judges | 516 | `E●●li.` |  … 4●. | - |
| judges | 524 | `●.` | Aug. li. 12. … 32. cont. Iauſt. | c. |
| judges | 535 | `●rthiſtle.` | brierre bramble …  | - |
| judges | 557 | `●.` | ſo called. v. … ● 9.) et | 5., 1. |
| judges | 557 | `●` | called. v. ●. … 9.) et alſo | & |
| judges | 559 | `⁂` | to make w●●●● … ▪ | kneeling are dimiſſed,, he tooke,, is yonger, by |
| leviticus | 264 | `5●.` | Pſal. …  | 50. |
| leviticus | 268 | `Le●●` | q▪ 1. in … verſus finem. | Leui, Leo. |
| leviticus | 278 | `●.` | Num. …  | 3. |
| leviticus | 288 | `l●` | al other ſacrifices. … ▪ 1. ca. | li. |
| leviticus | 288 | `●eg.` | 20. cont. aduerſar. … et. prophet. | leg. |
| leviticus | 316 | `●●●●●.` | dc b●llo lu …  | Levit., booke., parts., Leuit. |
| leviticus | 319 | `The●` | by anie man, … ●●t. q. vlt. | Then, They |
| leviticus | 319 | `●●t.` | anie man, The● … q. vlt. ●n | put, let, Let, out |
| numbers | 320 | `●.` |  … 4. 18. 2. | 3. |
| numbers | 320 | `1●.` | 4. 18. 2. …  | 10. |
| numbers | 321 | `●●●` | thoſe which are … bred of the | the, ſix, not, due |
| numbers | 328 | `⁂` | number exceedeth the … the ⁂ the | eaſt ſide of, curtines of, rite of, arke, and table and |
| numbers | 328 | `⁂` | the ⁂ the … the ⁂. | cordes of, altars, and, cordes, and veſſel of, princes of |
| numbers | 328 | `⁂.` | the ⁂ the …  | Manna alſo fel withal., inhabiter of Heſebon., inhabiter therof., poſſeſſion shal be diuided. |
| numbers | 335 | `●.` |  … Aug. q. 52. | S. |
| numbers | 354 | `●7.` | Luc. 12. v. …  | 47. |
| numbers | 356 | `●a` | li. de la●●●s. … ag. ●. | - |
| numbers | 356 | `●.` | la●●●s. ●a ag. …  | 1., 4., 9., 6. |
| numbers | 357 | `●●kes,` | wordes fauour ſchiſma … what iudgemēt then | ſchiſmatikes, |
| numbers | 364 | `⁂.` | wood. s. Aug. …  | ibidem. |
| numbers | 365 | `Xu●.` | q 38, in …  | - |
| numbers | 397 | `●●●.` |  … ●. ●. ⁂. | Luc. |
| numbers | 397 | `●.` | ●●●. … ●. ⁂. | 1. |
| numbers | 397 | `●.` | ●●●. ●. … ⁂. | v. |
| numbers | 397 | `⁂.` | ●●●. ●. ●. …  | 36. |

## JSON differs from the print (found while reading the gaps)

Not fixed here; each needs a ledger entry after a scan check (RULES §6.5). Article/intro notes in Genesis and Exodus are the known modern-spelling text.

| Book | pb | JSON location | Print | JSON |
|---|---|---|---|---|
| 1-kings | 585 | 1-kings.chapters[6].verses[13].notes[0] | cōmonly called | commonly called |
| 1-kings | 585 | note "to demand a … to iudge" | king | long |
| deuteronomy | 416 | note "ſuſtaine men without …" | meate. | (XML ●●cate.) |
| exodus | 208 | exodus.chapters[15].verses[21].notes[0] | wōdering | wondering |
| exodus | 208 | exodus.chapters[15].verses[31].notes[0] | vlt. | ult. |
| exodus | 211 | exodus.chapters[16].verses[10].notes[0] | extention | extenſion |
| exodus | 229 | exodus.chapters[24].verses[17].notes[0] | co. | com. |
| exodus | 202 | exodus.chapters[15].articles[0].notes[72] | ciuit. | civit. |
| genesis | 10 | genesis/annotations/006.json annotations[5].text | ēdeuoreth | ſuppoſeth |
| genesis | 43 | genesis/annotations/010.json annotations[2].text | Nations. | nations. |
| genesis | 46 | genesis/annotations/011.json annotations[2].notes[8] | Euan. | Evan. |
| genesis | 48 | genesis.chapters[11].articles[0].notes[32] | 30, | 39. |
| genesis | 84 | genesis/annotations/048.json annotations[2].text | (q. 72. | (qq. 72. |
| genesis | 97 | genesis.chapters[29].verses[0].notes[0] | c. 56. | c 54. |
| numbers | 346 | note "S. Aug. q. … in Num." | 20. | 15. |
| numbers | 374 | numbers.chapters[31].verses[4].notes[0] | D. Tho. | D. Tim. |
| 3-kings | 741 | 3-kings.chapters[14].verses[28].notes[0] | authour (crop; recheck, could be a turned u) | anthour |
