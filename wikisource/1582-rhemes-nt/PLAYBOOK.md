# Playbook: working on the 1582 Rhemes NT pages

How to do the work. What is allowed is in [RULES.md](RULES.md), which wins wherever the two disagree. Book status is in [BOOKS.md](BOOKS.md). Every command is `python3 -I scripts/wikisource/rh.py <command>`; run it with no command for the list. The code is in `scripts/wikisource/rhemes/`, and the old script names still work for now but print the new command.

## Ground rules

- The print wins (RULES §1). Fix the data or the generator, never a generated page (RULES §6.1).
- Hold `$(git rev-parse --git-common-dir)/odr-data.lock` (mkdir/rmdir; from a worktree it is in the main checkout's `.git`) around every data write, page write and commit. Write data JSON only with `jsonfmt.write_like()` (RULES §6.2). Don't hold the lock while reading scans.
- Run scripts as `python3 -I`. The isolated Python has PIL but no numpy.
- Nothing is posted without the owner's approval (RULES §7).
- Scans are the last resort: read the XML and the OCR first (below).

## Sources

- **Scans:** `~/facsimiles/sancta/<book>/<ch>/hires/<n>.jpg` (1897×2710). Chapter folders overlap: when a chapter starts mid-page, its first page is the previous chapter's last. Some hires images are missing or thresholded (luke/9 pp. 5–6, 15/3, 19/3, 23/4, 10/3); run Tesseract on those.
- **Tesseract OCR:** `~/facsimiles/ocr-2026-11-12/sancta-scan/<book>/<ch>/<n>.tsv` (column 12 the word, 7–10 x/y/w/h in hires coordinates). It reads ſ as f, ſſ as ff/fl/ii/il/ei, ſs as `fs`, ∷ and † as `*`, ‖ as a quote mark, macrons as é or not at all, and the ct ligature as é. It does vote on s against ſ.
- **Transkribus OCR** (Mark onward; about 90 % page match against Tesseract's 65 %): `rh.py ocr-split <strip_dir> <xml_dir>` splits the stitched-strip PAGE XML into `~/facsimiles/transkribus/pages/<role>/<id>.{tsv,txt,jpg}` and a `manifest.json` (Tesseract TSV layout; margin words in blocks 90/91). It prints every ſ as round s, so it **doesn't vote on s against ſ**. It reads vv as vv/vy/vu, I as l, and glues † to the word as f or t. The generator uses it for the books whose `books.json` entry sets `"ocr": "transkribus"` (`WS_OCR=tesseract|transkribus` overrides). Pages with broken line segmentation are flagged `fragments`; use Tesseract or a `PAGE_STARTS` entry there.
- **Apple Vision OCR:** `<page>.vision.tsv` beside each cut page in `~/facsimiles/transkribus/pages/` (Tesseract TSV layout). `rh.py ocr-split` writes it for the pages it cuts; `rh.py ocr-vision [--force] <path>…` fills in any that lack one (macOS, needs `swiftc`). It is the second OCR in `rh.py diff ocr` (Tesseract only where a page has no `.vision.tsv`): on the agy answer key it reads 89 of 238 words exactly against Tesseract's 74 (w/vv 83 against 72). Language correction is off. Like Tesseract it reads ſ as f, so it gives no ſ evidence; it keeps some macrons (`mã`, `recõmended`). Use it, not Tesseract, for any new OCR. Matthew has no Transkribus, so its Vision reading sits beside the hires scans (`~/facsimiles/sancta/matthew/<ch>/hires/<n>.vision.tsv`, from `rh.py ocr-vision ~/facsimiles/sancta/matthew/*/hires`), and there Vision takes Transkribus's place: `diff ocr` votes it against Tesseract (its `tk` column is Vision) and `reconcile ladder` reads it as the Transkribus rung.
- **TEI:** `A16049.xml` in the `original-douay-rheims-nt` repo (the `RHEMES_XML` environment variable overrides the path). It keeps the literal ſ. Its faults are dropped lines and misread contractions (RULES §1.3).
- **Generator output:** `rh.py generate` also writes `tokens.json` (each data word with its scan box) and `report.txt` (wiki page → scan page, alignment, mark differences, macron candidates). Use the boxes to place crops; positions read off a thumbnail are about 10 % off.

## The evidence ladder

Conflicts of letter shape or spelling between two readings (ſs/ſſ, ſ/s, macrons, vv/w) are settled cheapest first, and the first rung that settles one wins (`rhemes/ladder.py`):

1. `A16049.xml` equals one side, and the Transkribus reading shows the same form.
2. The XML alone, when it equals the committed page.
3. Otherwise, the first of these that applies: OCR readings (Tesseract and Transkribus) that all point to one side; the book's majority form in the XML, at least 2:1, not counting the XML at this place (a form seen only once elsewhere never overrules the XML here); in a macron conflict, the side with the macron; in a stem-rule ſs/ſſ conflict, the XML when it equals the generated side (owner 2026-11-21).
4. The scans, only for what is still unsettled, and only after the owner has seen the count. Batch them into one crop collage per round.

The XML counts only when it gives one form at the place, and not when the two sides fold to the same word but the XML word differs (a mislocation). In a macron conflict an XML form without the macron is no evidence, since EEBO expands contractions, and only forms with a macron count toward the book's majority. Transkribus doesn't count for s against ſ, and a reading with sſ, which the print never sets, never counts.

Scan readings go in `reconcile/scan-readings.jsonl`, one per line: `{"book", "page", "committed", "generated", "reading", "evidence"}`. A scan reading takes precedence at any rung. A reading that matches neither side stays open unless it carries `"replace": true`, so mark that only after reading the crop. Each book's decisions are in `reconcile/<book>.jsonl`; an empty `winner` means the word is still open.

## Record a fix

Every data fix is a ledger entry (RULES §6.5):

1. **Write the entry:** append one line to `wikisource/1582-rhemes-nt/fixes/<book>.jsonl`. Its `evidence` names what you read.
2. **Check:** `python3 -I scripts/wikisource/rh.py fix check <book>` validates the file and shows each entry as pending, applied or in conflict.
3. **Dry run:** `rh.py fix apply <book>` shows each change and any fidelity problem. Add `allow` and a `note` only for a decided change.
4. **Write:** `rh.py fix apply <book> --write`, then regenerate (Change a generated book, step 2 on). Commit the ledger line together with the data.

`rh.py detect stars|wvv|longs`, `rh.py sync-odr` and `rh.py fix propose-live` write proposals with `--out <file>`, never under `fixes/` or `static/data`. Check each proposal, then append it.

## Change a generated book

The loop Phase 1 ran for each book (`books.json` lists them: Matthew to Romans, with golden tests).

1. **Fix the data** with ledger entries (Record a fix, above) for `odr-original`, and also for `odr` when the fix is to content (RULES §1.2). `fix apply --write` and `reconcile adopt --write` shift each verse's lemma spans (the offsets ‖ is placed from) with the edit, so don't rebuild them for a text fix: a rebuild undoes spans placed by hand. A span that has drifted gets a `#lemmas` value entry; `tests/test_lemmas.py` fails on any span that starts inside a word. Rebuild (`npx tsx scripts/build-odr-lemmas.ts --write`, then `--dir=odr-original --write`) only after changing annotation titles or moving markers, and check its diff span by span. A ‖ the lemmas get wrong goes in `BARS` in `rhemes/overrides.py` (wiki only). If you remove a note or split a cross_ref, update the counts in `scripts/export.corpus.test.ts` with a dated comment.
2. **See the difference:** `python3 -I scripts/wikisource/rh.py reconcile diff <book> [--jsonl <out>]` counts the word differences between a fresh generation and `pages/`, by class (`ls:ss`, `ls:other`, `sc`, `foot`, `text`, …).
3. **Letter-shape conflicts:** `rh.py reconcile ladder <book>` decides each one by the ladder above, writes `reconcile/<book>.jsonl` and prints the count per rung, then the rung-4 words. It refuses to replace a file that already holds decisions; pass `--overwrite` to rerun it anyway. Stop there and report the rung-4 count to the owner before reading any scan.
4. **Adopt the committed readings that won:** `rh.py reconcile adopt <book>` is a dry run. Then run `rh.py reconcile adopt <book> --write`, adding `--allow-shift ls:<first>-<last> --reason "…"` where the ladder turns ſs into ſſ or back. It writes `odr-original` under the lock and the fidelity guard.
5. **Write the pages:** `rh.py reconcile write <book>` copies each regenerated page that differs into `pages/`. It never touches a frozen page.
6. **Verify:** `rh.py reconcile verify <book>` must report `0 decisions not shown on the pages`.
7. **Lint and test:** `python3 -I scripts/wikisource/rh.py lint wikisource/1582-rhemes-nt/pages --quiet` must give 0 errors; overrides are allowed only as RULES §1.1 says. Then run `python3 -m pytest -q scripts/wikisource/tests -m "slow or not slow"`, golden tests included.
8. **Mark the manifest:** `rh.py status --write` sets `status: changed` on each page that now differs from the live pages (`LIVE_BASE` in `rhemes/reconcile.py`).
9. **Commit**, with each override and its reason in the message, and honest counts (seen / already right / changed).

## Start a new book (1 Corinthians onward)

1. Add the book to `books.json`: `first`, `last`, `"ornaments": false`, and `"golden": true` once its pages are committed. Add its other keys there: `running` (check the glyphs; MATTHEW is printed with a single W), `title_end`, `argument_page` (if the book has an Argument), `ocr`, and `holy_week`, `scripture_pages`, `argument_intros`, `argument_roman`, `first_head_cha` where they apply. `rhemes/config.py` lists every key; an unknown key is an error.
2. Add entries to `rhemes/overrides.py` (`PAGE_STARTS`, `CATCHWORDS`, `SPLIT_WORDS`, `PAREN_TITLES`, `BARS`, `SIDE_SC`, `MANUAL_PARAS`, `NO_PARAS`, …) only where the print needs them.
   A prose section printed before a book, such as the 1609 "Continuance of the Church" essays, is an intro of that book and goes out as its Argument pages. 1 Esdras (pp. 954–963) shows the pattern: `argument_page` set to the section's first page; `argument_intros: [1, 0]` (the essay, then the book's Argument); `argument_roman: [1]` (only the essay is set in roman); `ARGUMENT_TITLES` for its heading lines (a line with an empty size is set at text size); one `ARGUMENT_BREAKS` snippet per page break, or `(snippet, word, n)` when the print breaks inside a word; `CATCHWORDS` where the next page's first word isn't the catchword; and the running heads in `running_overrides` in `volume.json`. Take the section's text from the XML, fill its `<gap>`s from the scans, and record it in the ledger.
   **OT books: fill the XML's `<gap>`s first.** Run `RHEMES_VOLUME=wikisource/1609-douai-ot-vol1 python3 -I scripts/wikisource/rh.py xml-gaps STAGE --books <book>` for each stage in order: `align`, `vote`, `infer`, then `crops`. After each stage, apply its rows with `rh.py xml-gaps apply <file> --books <book> [--show] --write`, and commit the XML in `original-douay-rheims-ot` with that pass's evidence. Review `a-align-whole.tsv` (whole-word replacements) before you apply it. For `crops`, read the sheets and fill in column 4 of `crops/todo.tsv`. `rh.py xml-gaps status --books <book>` must then show 0 open gaps, or explain each one that is left in `xml-gaps-explained.tsv`; `rh.py status` warns about the rest. Every place the pass finds the JSON differing from the print becomes a ledger entry (`fixes/<book>.jsonl`). `scripts/wikisource/rhemes/xmlgaps/README.md` has the details.
3. Generate to a scratch folder: `python3 -I scripts/wikisource/rh.py generate "$PWD" <book> <first-page> <out> [max-pages]`, and read `<out>/report.txt`. Without a page count, generation stops at the book's `last`.
   The **page guard** then exits 2 (writing the pages and the report first) if a body is not its own page's text: fewer scans than the `books.json` range, a body that matches a neighbouring scan better than its own, or two running heads in a row reading the printed number of the next or previous page. Each of these means the bodies have shifted against the headers (2 Paralipomenon 899–952 were posted one page off this way). Fix the cause, which is the scan order in `sources._order_ot_tsvs` or a `PAGE_STARTS` entry, and never post through a guard error. A page checked on the scan and found right goes in `SHIFT_OK` in `rhemes/overrides.py` with its reason. `RHEMES_GUARD=warn` only reports, for diagnosis.
4. **Check the page breaks against the print.** `rh.py page-breaks <book> --pages <out> --sheet <dir>` reads each page image's foot line and catchword (Vision OCR, beside the cut page images) and lists every break where the next page does not open with the catchword, or where the foot ends with a hyphen and the page has no `{{hws}}`. Look at the numbered crops in `<dir>` (the page foot and catchword only, two columns), and add `PAGE_STARTS`, `SPLIT_WORDS` (with the rest of the word as the `CATCHWORDS` entry), `SPLIT_SUMMARIES` (a chapter summary broken over the page; a tuple when it breaks inside a word) or `CATCHWORDS` for each one that is real. A heading the catchword names (`CHAP.`, `ANNO-`) means the next page opens with it (`@chap`, `@annhead`). The OCR misleads on merged catchwords, signatures and margin text, so read the crop before you add anything. With `"vision_breaks": true` in `volume.json` (the 1609 OT), the generator already moves a break to the catchword and splits the word when the catchword, the foot line and the next page's first line all agree; `report.txt` lists those moves. `--strict` lists only what that test would act on.
5. Check the book against the scans (next section) and fix the data, then follow "Change a generated book" from step 2. After any generator change, the earlier books must still pass their golden tests.

## Check a book against the scans

Start with the cheap passes. `python3 -I scripts/wikisource/rh.py triage` prints one short report (page, manifest and lint state; per-book counts of w/vv, long s, macron, wording, verse-boundary and margin-note findings). Drill down with `rh.py triage <book> --detail <kind> --limit N`, and hide findings you have reviewed with `rh.py triage --accept <book> <kind>`. `rh.py diff xml <book> [out.tsv]` lists the XML against the data in full, and `rh.py diff ocr <book> <out>` is the two-OCR vote (Transkribus and Apple Vision) against `odr-original`: a finding means both OCRs agree with each other and differ from the data. Its `xml` column is the XML's word at the same place (found by context as the ladder finds it; empty when the context isn't unique): where it agrees with both OCRs, the finding is settled. `rh.py detect wvv <book> <findings.tsv> w_for_vv|vv_for_w` turns the w/vv findings into ledger proposals and holds back a verse word the XML contradicts. Treat every finding as a candidate and check it on the Transkribus text before reaching for a scan.

Then work through these, about five chapters per round:

1. **Marks.** Read `report.txt`'s mark differences. The OCR can't show these, so check each one by eye:
   - a citation `*` at word 0 (the OCR reads the verse-start † as `*`);
   - a drop-cap verse 1, which usually has no `*` (the citation goes to the verse end, the lectionary note to the start);
   - a citation before an italic OT quotation, which is usually margin-only (at the verse end, after a closing `⊣`);
   - two citations under one `*`, which are one cross_ref entry holding both, never two.
2. **Note kinds.** List every `gloss` note whose text is a lectionary note ("The Goſpel vpō…"), a part heading or a side heading. The print sets those without a ∷, so they get `lectionary` or `head` in both datasets. Not every heading lacks it: "THE firſt worke of iuſtice" (Matt 6:2) has its ∷.
3. **Paragraphs.** Full and half indents both start a paragraph. Exceptions go in `MANUAL_PARAS`, `NO_PARAS` or `PAGE_STARTS`; write `paragraphs.json` only for chapters you have checked.
4. **Verse numbering and chapter breaks.** Compare the print's numbers with the data at every chapter start. When the print opens a chapter earlier (Mark IX at Vulgate 8:39), move the verse, renumber, shift the annotation `verse` numbers and `odr-clarifications`, and add the chapter to `static/data/odr/versification.json`.
5. **Annotation titles** close with `]` or `)` as the compositor chose: check every chapter's closers (`PAREN_TITLES`).
6. **Margin notes.** Citations in print form (`2 Re. 12, 24.`); a margin `*` before a citation stays in the note text and is not `star: true`. Lectionary notes often carry later-edition text (saints' days, apostrophe possessives): replace it with the 1582 text in both datasets. A note that the margin lacks but the Table of Epistles and Gospels has (`static/data/reference/odr/nt/table-epistles-gospels.json`) is kept. `vpon` against `vpō` varies, so follow each note. Modern spelling in a gloss (Saviour) means a later edition. **Margin letters:** compare the XML's `<note n="…">` letters with the data's (RULES §5.3). Where they disagree, the scan decides, not the XML alone: read the verse's line and margin once with agy flash (two runs, accept where they agree and the XML agrees) and confirm any citation digit or misprint yourself, because agy "corrects" misprints. Lectionary letters (`a`, `b`, `d`) sit apart from the word and are checked separately.
7. **Annotations:** titles, stars (`star: true` is a `*` in the annotation text), bodies.
8. **Spelling (odr-original only):** macrons, w/vv (`rh.py detect wvv`), and long s by the rules of `rh.py detect longs` (an abbreviation ends in ſ: `Pſ.`, `Chryſ.`). For verse-text macrons, align each chapter's data words with the TSV words and flag OCR é/ë/~ against data vowel+m/n; about 80 % are real, so confirm each on a crop. ſs against ſſ goes through the ladder.
9. **Modern-spelling leftovers:** word-align `odr-original` with `odr` across the NT annotations (fold ſ→s, vv→w). Words this book keeps in modern form where the rest of the NT differs are suspects. If the OCR reads the same as the data, that is the print form.
10. **Sync odr:** `rh.py sync-odr <book>`. The book's `odr` and `odr-original` must match in structure (locs, markers, `*`, notes, lemmas). The command lists every difference in structure, and every content difference left once spelling is folded. A word pair seen 3 or more times in the corpus counts as spelling. Each content difference needs the print's form in `odr` as well (RULES §1.2). With `--out`, it proposes one `odr` entry per difference; modernise its `new` before you append it.

## Cheap eye checks

- **Word crops:** about 600×80 px windows around the TSV box at 0.85 scale, two columns, about 30 to an image, labelled `ch:v word [ocr]`. For letter shapes (ſs/ſſ) use 340 px at 1.4×; 0.5–0.85× misleads.
- **Whole-page sheets:** two hires pages side by side at 0.36 scale are legible for marks, indents and note wording (about 1k tokens a page). For margins, use outer-margin strips (blank rows squeezed out, 0.55 scale, six columns).
- Never read a whole hires page, and never read the same crop twice. One collage per round.
- Gemini Flash (`agy`) on 3× crops is good for wording and vpō (two runs, accept where they agree), but not for w/vv, macrons or misprints, because it "corrects" them.

## Post (owner only)

1. The owner approves the page range.
2. Dry run: `python3 -I scripts/wikisource/rh.py post <first>-<last>`. It needs lint to be clean, fetches each live page, and prints what would change. It refuses a fidelity loss against live, and skips pages that are already equal. Add `--diff` to see the exact diff.
3. **A page someone else edited** is skipped (`SKIP newest live revision is by …`). Run `rh.py live-sync scan --out <dir>` to scan all 800 pages for non-`Sokonok` edits (with incremental state in `live-edits-state.json`), then `rh.py live-sync propose <dir>` (or for a legacy `rh.py fetch` folder, `rh.py fix propose-live <out>`) to generate multi-target (`odr-original`, `odr`, `xml`) proposals and reviewable diffs. Check each substantive change against the scan, then ingest verified entries atomically with `rh.py live-sync apply <queue> --write [--regen] [--update-frozen]` (or mark layout-only/rejected edits with `rh.py live-sync mark`), and only then post with `--adopt-others <n>[,<n>…]`. If an edit is wrong, report it to the owner; never overwrite it silently (RULES §7.2).
4. Post: `rh.py post <first>-<last> --post --summary "…"`, adding scoped `--allow-loss`/`--allow-shift FEATURE:SCOPE --reason "…"` only for a planned change. The default `--delay` is 12 s; keep it at 12 or more. `--create` also creates pages that don't exist yet. The credentials come from the macOS keychain.
5. `rh.py post` writes each page's `sha1`, `status: posted` and `revid` into `manifest.json`. Set `LIVE_BASE` in `rhemes/reconcile.py` to the commit whose pages now equal live, and commit the manifest with it.

## Transclude a book into the main namespace (owner only)

`rh.py transclude` builds the main-namespace pages under `Bible (Douay-Rheims Original)` (WS:BIBLE) from `wikisource/mainspace/mainspace.json`, each volume's `books.json` and the generated pages. The pages in `wikisource/mainspace/pages` are generated: never edit them by hand. A book with `"chapter_pages": true` gets one subpage per chapter (`…/Genesis/Chapter 3`), because a whole book can pass the 2 MB post-expand include limit. Its book page keeps what comes before chapter 1 and links the chapters. Every book of both volumes uses it.

1. **Baseline:** regenerate the book. The pages must equal the committed ones.
2. Set `chapter_pages` in `books.json` and regenerate. The only change allowed is the chapter section labels and margin notes moving next to their word: with `<section …/>` stripped, the characters on each page are the same.
3. `rh.py transclude build`, then check that the `<pages>` tags cover every verse of the book exactly once. A chapter that ends at a page end has no `tosection`.
4. Tests and lint (below).
5. Post the changed Page: pages (`rh.py post`, as above). Then do a dry run of `rh.py transclude post "<Book>" "<Book>/Chapter 1" … --summary "…"`, then run it again with `--post`. It refuses a page whose newest revision isn't ours or isn't the revid in `wikisource/mainspace/manifest.json`, unless the title is in `OVERWRITE_OK`.
6. `rh.py transclude diff [NAME…]` checks live against local, read-only. It makes one request per page, and Wikisource answers 429 after about 150, so check a long list in batches of 50 titles per API query.
7. Commit the book's pages, `books.json`, `wikisource/mainspace` and the manifests. Update the Transcluded column in [BOOKS.md](BOOKS.md).

When every page of a volume is transcluded, set `Transclusion=yes` on its Index page (owner's approval).

## Before each commit

- `python3 -m pytest -q scripts/wikisource/tests` (add `-m "slow or not slow"` after any generator or data change)
- `python3 -I scripts/wikisource/rh.py lint wikisource/1582-rhemes-nt/pages --quiet`: 0 errors
- `npx vitest run` and `npm run check` when the data changed. This worktree has no `node_modules`, so run them and `npx prettier --check <absolute paths>` from the main checkout.
