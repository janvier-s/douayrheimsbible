# 1610 OT Vol. 2, Proverbs (wiki 267–316): what is left before posting (2026-12-12)

This list is what remains after the text-only pass of 2026-12-12. That pass applied the Kraken findings that A11777.xml confirms, the chapter-level XML diff and sync-odr. Each item below needs a scan read (agy, per the [Vol. 2 PLAYBOOK](../../wikisource/1610-douai-ot-vol2/PLAYBOOK.md) §4) or an owner decision. Nothing in Proverbs has been posted. The corrected Commons PDF has been live since 2026-12-12, so scan = printed page throughout.

Applied in this pass (`fixes/proverbs.jsonl`, all dated 2026-12-12):

- 26 Kraken findings where A11777.xml agrees with Kraken against the data (`-krN`): 14 w → vv on the annotation pages 281, 314 and 315, 7 sh → ſh, "ſpeale" (a print misprint), "youngmen", "ofſprings", "ſhevv" and "Gods".
- 13:12 "coning" (a print misprint: both the XML and Kraken have it).
- 24:13 "honie combe" (a line-end compound; mid-line the print has the spaced form).
- 21:7 note "Equitie." (the data had Æ).
- 12:12 note 2: the joined copy "defence · " was dropped.
- 13 odr entries where the modern text had lost the print's reading (4:3 "how", 30:1 "Ucal", missing words at 5:21, 18:19, 24:12, 31:8, and notes 14:6, 24:24, 25:1, 14:30a2).

Of the 184 Kraken findings, 84 were Kraken misreads that the XML rejects; they are not listed here.

## 1. Scan reads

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

## 2. `*` notes

A11777 sets eight `<note n="*">` in Proverbs. Two match data notes that already carry a literal `*` (12:12 "* defence.", 12:27 "* a iuſt man."). There are four open cases:

- 24:16 "Oftentimes. S. Aug. li. 11. c. 31. ciuit.", 25:10 "From feare." and 25:20 "A conſuming ſaltish hard earth.": the XML has `n="*"` and the data has no star. odr already has "* " at 25:20, which `sync-odr` reports as a structure difference.
- "a vviſeman.": an `n="*"` note that is not in the data at all.

First check on 2–3 scans what `n="*"` means in tome 2 (PLAYBOOK §4), then add the stars.

## 3. Joined note at 30:15–16 (page 314)

The data's 30:15 note `e` reads "Concupiſcence of the flesh, & of the eyes. · Enuie, Luxurie, Auarice, & Ambition." Kraken reads two separate margin notes ("Cocupiſcence…" beside verse 15, and "Enuie, Luxu-|rie… & Ambition." lower down). A11777 sets the second at the start of verse 16 with `n="::"`. A split adds a lettered gloss to 16 and moves f–l to g–m in both datasets, lemmas included. A scan read should place the second mark first.

## 4. Not scan work, still open

- **odr `arg:1` margin notes** (the Argument before Proverbs): the order is off against odr-original. n2 and n3 are swapped, "Why they are so called." has the marker `◦`, n7 and n8 are swapped, and the numbering stops at 13. Rebuild them from odr-original (modernised) and recheck `sync-odr`. The arg:0 and arg:1 text in odr also differs in content ("thirtieth chapter", the letters a–c).
- **`page-breaks --strict`:** the two flags at 280|281 (catch "ANNO-") and 281|282 (catch "CHAP.") were judged checker false positives on 2026-12-11, but the strict gate stays red. Either teach `pagebreaks.py` about a heading catchword or confirm and record them.
- **Generator warnings:** a long foot margin note on 278 and 314 (`SPLIT_NOTES`), and a word-count ratio of 0.77 on 313.
- **ſh sweep:** not run yet (`rh.py sh-sweep`, agy).
- **XML gaps:** 27 gap tokens are left for agy crops (`~/facsimiles/xml-gaps-ot/proverbs/crops`).
- ~~**BOOKS.md:**~~ done: Proverbs has a row in [Vol. 2 BOOKS.md](../../wikisource/1610-douai-ot-vol2/BOOKS.md).
