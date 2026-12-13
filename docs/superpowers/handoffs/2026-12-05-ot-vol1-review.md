# Handoff 2026-12-05: review the posted 1609 OT Vol. 1 against the print

Owner: Sokonok. Worktree: `douayrheimsbible-ws-phase0`, branch `wikisource-refactor-phase0`, work in place (no new branch).
Read `AGENTS.md`, `wikisource/1582-rhemes-nt/RULES.md` and `wikisource/1582-rhemes-nt/PLAYBOOK.md` first: the
rules and the evidence ladder are the NT's, and apply to the OT unchanged except where noted here.

## Why

All of [[Index:1609 Doway Old Testament.pdf]] (wiki pp. 1–1135, Genesis to Job, plus front and back matter) is
posted at quality level 1. Most of it was transcribed by weaker LLMs, less carefully than the NT (Matthew–John were
checked round by round against the scans). Find and fix what they got wrong, with the least tokens.

## Token budget: the owner's top priority

- Cheapest evidence first (PLAYBOOK "evidence ladder"): `A11777.xml` (the OT's EEBO text, `volume.json` xml_path),
  the Transkribus and Apple Vision OCR, the book's own majority forms. Scans last.
- Scans: never open a whole page. Word-targeted crop collages only (`rh.py crops`, `cropsheet.py`), read by
  **agy with Gemini 4 Neon** (`~/.local/bin/agy -p "<prompt>" --model gemini-4-neon-medium --add-dir <dir>
  --dangerously-skip-permissions`; `-high` for letter shapes). Read back only agy's short TSV. agy "corrects"
  misprints, w/vv and macrons: two runs, accept where they agree and the XML agrees; confirm the rest yourself on
  the one crop.
- Batch: one collage per round, about one book (or five chapters of a long book) per round.
- Don't print whole pages, data files or logs; grep/jq/head only.

## Plan

1. **Make the tools volume-aware.** `rh.py triage` still loops over the NT books (`Book matthew not found` under
   `RHEMES_VOLUME=wikisource/1609-douai-ot-vol1`). Make it, `diff xml`, `diff ocr` and `detect` take the volume's
   `books.json`. Commit that alone, tests green.
2. **Triage the whole volume** once; write the per-book counts into a new `wikisource/1609-douai-ot-vol1/BOOKS.md`
   (same table as the NT's), so the owner sees the scale before any scan reading.
3. **Per book, in print order** (Genesis first), the PLAYBOOK "Check a book against the scans" list, adapted:
   wording, w/vv, long s, macrons, verse numbers and chapter breaks, margin notes (citations, ∷ glosses, part
   heads), annotations (titles, bodies), chapter summaries, catchwords and running heads. Every data fix goes in
   `wikisource/1609-douai-ot-vol1/fixes/<book>.jsonl` and `rh.py fix apply` (RULES §6.5); regenerate; never edit a
   generated page.
4. **Before posting each book:** pytest and lint (0 errors) under `RHEMES_VOLUME`, then `rh.py post FIRST-LAST`
   as a dry run. Post with `--post --summary "…"` (12 s spacing). The owner has approved posting the fixes from
   this review. `post` refuses a page whose newest revision is not ours: stop there and ask, never overwrite another
   editor (RULES §7). A live edit by Sokonok is the owner's: adopt it into the data, as was done for Gen 1:1
   (ledger `genesis-1-1-the-sc-owner`).
5. Commit per book (data, ledger, pages, manifest), with the attribution line the session gives you.

## Already known

- Local pages differ from posted: 1009, 1117–1118, 1122–1123, 1125–1128 (`rh.py triage` PAGES). Find out why before
  touching them.
- Pages 982 and 1008 change when every book is regenerated in `books.json` order (shared-page write order between
  1/2 Esdras and 2 Esdras/Tobias); regenerate those books in stream order and check before posting.
- Fixed and posted today (don't redo): essays on the Church in each age have their own sections/subpages; left
  notes beside a drop initial merged into one float; overlapping verse numbers (`FORCE_MERGE`, `CROSS_PAGE_MERGE`).
- `rh.py transclude build` after any change to section labels; post changed main-namespace pages with
  `rh.py transclude post`.

## Report

At the end of each book, one line per book in `BOOKS.md` (what was checked, fixes count, posted revisions). Stop and
ask the owner only for: a scan count above ~200 words in one round, another editor's live edit, or a rule change.
