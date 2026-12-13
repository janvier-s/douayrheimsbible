# 1610 Douai OT, Tome 2: do it before the first post

Vol. 1 (1609, Genesis–Job) was posted first and corrected afterwards: well over 2,000 page reposts over five review rounds. This checklist moves every one of those corrections in front of the first post. The rules are still [RULES.md](../1582-rhemes-nt/RULES.md) and the method is [PLAYBOOK.md](../1582-rhemes-nt/PLAYBOOK.md); this file only orders the work and names the traps.

Every command runs as `RHEMES_VOLUME=wikisource/1610-douai-ot-vol2 python3 -I scripts/wikisource/rh.py …`. Without the variable, `generate` and `fix` use another volume's `books.json` and `fixes/`.

Order of books (owner): Proverbs first, Psalms last.

## 0. Decided by the owner (2026-12-06)

- **Book keys:** the data and the site use `isaie`, `jeremie`, `malachie`, and the Wikisource tools now follow them (`xmlspan.py`, `mainspace.json`); renaming the data would have broken the site's URLs and 23 datasets. The Wikisource titles stay Isaias, Jeremias, Malachias.
- **The 14 pages other editors made** (1, 2, 15, 331, 333–342; table in [README.md](README.md)) are **not frozen**: they are generated like any page. `rh.py post` still skips each one until it is named in `--adopt-others`, so before the post, diff our page against theirs, report the difference, and pass `--adopt-others` only with the owner's OK. Several are Validated; our post resets them to level 1.
- **The Psalms preface** (printed pp. 3–14, in A11777's `front-2`, the data's `psalms` intro 0) is generated, not frozen. `xml-gaps --books psalms` does not see it, so check it against the XML `front-2` span by hand.
- **The 1610 Index CSS:** the owner allows adding the 1609 rules (2-line drop initial, side notes). The file is `styles.css` here; post it with the first Vol. 2 pages, not before, because it also restyles the other editors' pages.

Housekeeping that needs no decision:

- Done 2026-12-11: the tome-2 ledgers are in `fixes/` here. `~/facsimiles/transkribus-ot/pages/{isaie,jeremie,malachie}` are symlinks to the OCR folders under the Latin names.
- `live_base` in `volume.json` is empty, and after the mixed posts no single commit equals live. Until `rh.py status` compares each page with its manifest sha1, never run `status --write`.

## 1. Page ranges

1. Take `first`/`last` from `rh.py page-breaks <book> --sheet DIR`, never from the README's proposed table. Check each out-of-sequence XML number listed there on the scan; a real misprint becomes a `running_overrides` entry in `volume.json`.
2. The offset is 0 up to wiki 1004 and 4 from 1006 (`page_offset_from`). Printed numbers repeat across the two tomes, so every lookup by printed page must go through `xmlspan.spans` (`tests/test_tomes.py`).
3. Count the scans against the range. The page guard in `generate` exits 2 when they differ; never post through it or with `RHEMES_GUARD=warn`. (2 Paralipomenon 899–952 went live one page off before the guard existed.)
4. Most tome-2 books start mid-page: give the previous book a `TRAILING_ARGUMENTS` entry and post a shared page only when both books are done.
5. Set `chapter_pages: true` from the start (Psalms with `chapters_label`). Vol. 1 retrofitted it and reposted every book (c04ac2d4, 216 pages).

## 2. Fix the text before generating

1. **XML gaps:** `xml-gaps extract|align|vote|infer|crops --books <book>`, applying each stage and committing the XML repo after it, until `xml-gaps status` exits 0 or each leftover is in `xml-gaps-explained.tsv`. Review `a-align-whole.tsv` first: votes can pick the Vulgate word or a misread name. The 16 gaps of the tome-2 front (pp. 5–13) sit inside the Job div. Every place where the JSON differs from the print becomes a ledger entry now, not after posting (Vol. 1: e97f23a0, a24b4b94, ecbc1ade).
2. **Modern spelling left by the LLM transcription** (Vol. 1 reposted 375 pages for this: 2786933e, e18f939f). Known in tome 2: `1-machabees` intro 1, `2-machabees` endMatters, `psalms` articles and endMatters, `isaie` and `proverbs` intro 1, `ezechiel` articles, `prayer-of-manasses`. Rebuild them from A11777. `prayer-of-manasses`, `3-esdras` and `4-esdras` look like another, modernised source (no italics, macrons or notes): diff them in full against the XML.
3. **Verse numbers follow the scan**, at every chapter start and every †. Check Psalms titles: the data makes the title verse 1. A boundary move is a `#text` value entry.
4. `pytest -q scripts/wikisource/tests/test_data_encoding.py` (NFC, macron not tilde).

## 3. Generate and check

1. `rh.py generate`, then `rh.py page-breaks <book> --pages <out> --sheet DIR --strict` (`vision_breaks` is on). Read each flagged crop; a short right-aligned line under the foot is the catchword. Vol. 1 reposted 385 pages for page breaks (003ca508).
2. **Paragraphs:** `align.line_start` handles prose. Canticles indent every verse and defeat the ink test, so hand-mark them in `MANUAL_PARAS` before posting: the Canticle of Canticles, Isaias 12, 26, 38, Habacuc 3, Daniel 3, the Prayer of Manasses, and check Psalms (Vol. 1: 2600f244, 82 pages).
3. `rh.py triage`, `rh.py diff xml`, `rh.py diff ocr` (Vision and Kraken: there is no Transkribus for tome 2, and `kraken_alto` in `volume.json` puts Kraken in place of Tesseract). Apply words where the XML and both OCRs agree against the data. `xml-gaps vote` takes Kraken too: on Proverbs it confirmed 18 fills where Vision, blind to most margin notes, confirmed none.
4. `rh.py detect wvv` (never w → vv by rule) and `rh.py sync-odr <book>`.
   Then the Kraken read (all 1129 scans, `~/facsimiles/kraken-spike/ot2/alto`): `~/facsimiles/kraken-spike/my_tools/compare_book_ot2.sh BOOK FIRST LAST PAGES_DIR` writes `ot2/BOOK/triage.tsv`. Apply a finding only where A11777.xml has the print's reading too: agy confirmations of Kraken findings proved unreliable on Vol. 1.
5. `fix apply --write`, regenerate, `pytest -q scripts/wikisource/tests`, `rh.py lint wikisource/1610-douai-ot-vol2/pages --quiet` with 0 errors.

## 4. Scan sweeps (agy reads, Claude spot-checks)

agy reads each crop twice and only agreeing reads count. Claude reads no scan beyond a spot-check sheet. The cheapest model that passed calibration is `gemini-4-hydrogen-low` (83/85 against earlier agreed reads; `gemini-4-neon-low` 85/85). Calibrate any new model on a keyed sheet first.

| Sweep              | What Vol. 1 cost after posting             | How                                                                                                                                                                                                                                                                                                                                                                                       |
| ------------------ | ------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `*` notes          | 41 pages (1e6cb35a)                        | Map every A11777 `<note n="*">` in tome 2 to a data note, set `star: true` (none set yet). Check on 2–3 scans that `n="*"` means a text star here: in the NT's A16049 it marked a margin star.                                                                                                                                                                                            |
| Joined notes (`·`) | 13 notes; NT 46 (2a2c2c45)                 | Tome 2 has about 60 (21 in Psalms, 10 in Ecclesiasticus). Drop a copy of the verse's own cross reference, split a separate margin item, make a lectionary line `kind: lectionary`.                                                                                                                                                                                                        |
| ſh against sh      | 367 pages (efa46f64) and 318 more (part 2) | The print mixes them by page and compositor, not by word, so every round s before h is read. The 1609 pixel threshold (r ≥ 0.22 = round) failed on the 1582 NT: calibrate it on about 20 tome-2 crops first. The 1582 NT turned out to be ſh throughout. Run it with `rh.py sh-sweep boxes BOOK…`, `measure`, `sheets`, `read 1`, `read 2`, `propose --write` (see the module docstring). |
| Macrons            | —                                          | Tome 2 has almost none outside Psalms (Proverbs 1, Genesis 45). Flag OCR é/ë/~ against vowel+m/n and confirm each on a crop; agy is not trusted on macrons.                                                                                                                                                                                                                               |
| Margin notes       | 89 pages (44d28cce, 9e47d20a)              | Crop each note at its token height from the generator's `tokens.json`; OCR alignment of margin words fails.                                                                                                                                                                                                                                                                               |
| Note kinds         | —                                          | Side headings and lectionary lines print without ∷: `kind: head` / `lectionary`.                                                                                                                                                                                                                                                                                                          |
| Word candidates    | about 170 pages (rounds 2–5)               | Box the word by its sentence in the page's Vision/Tesseract TSV, scale boxes by each image's width (tome 2 ranges from 1334 to 4931 px), never show agy the data's word.                                                                                                                                                                                                                  |

The ſh sweep is `rh.py sh-sweep`. The working scripts for the others live outside the repo (`~/facsimiles/ot-review-2026-12/sh/`, `u/`; `~/facsimiles/nt-review-2026-12/joined*.py`, `star/`). They are hard-coded to Vol. 1 or the NT (image paths, frame width, the `fixes/` folder).

## 5. Gate and post

Before asking the owner to post a book:

- `xml-gaps status` exits 0, `page-breaks --strict` is silent, `triage` counts are reviewed.
- The sweep queues in §4 are empty, or each open item is in a scan-queue doc like `docs/audits/2026-12-05-ot-vol1-scan-queue.md`.
- Tests and lint are clean, and the book has a row in a `BOOKS.md` here.
- Diff our generation against any foreign page in the range and report it.

Then, with the owner's OK: `rh.py post A-B` (dry run), `--post --summary`, one poster at a time with 12 s between pages; `rh.py transclude build|post`; `rh.py index-chapters --write` (an Index lists a page only once). Commit the manifest with the posted pages only.

## Ledger habits learned on Vol. 1

- Ids are lowercase `<book>-<slug>`.
- When a later word fix lands inside an earlier whole-text entry, check the earlier change is still in the data and mark it `superseded_by`.
- Two entries on neighbouring words: write the second against the text after the first (`ſhe shal` → `ſhe ſhal`, not `she shal`).
- Check the `odr` dataset before fixing both: it often already has the right boundary or digit.
