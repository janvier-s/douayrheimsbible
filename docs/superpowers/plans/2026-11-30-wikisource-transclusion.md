# Wikisource Transclusion Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Transclude every book, front-matter and back-matter item of the 1582 NT and 1609 OT (Tome 1) into `Bible (Douay-Rheims Original)/<Subpage>` pages that follow Wikisource:WikiProject Bible, with `{{Chapter}}` anchors and a chapter list in each book's header.

**Architecture:** The Page-namespace generator gains chapter anchors and section labels (markup only); a new module `rhemes/mainspace.py` generates every main-namespace page from `books.json`, the data and one hand-written config, into `wikisource/mainspace/`, and posts them with the same diff-and-approval discipline as `rh.py post`.

**Tech Stack:** Python 3 (`python3 -I`), pytest, MediaWiki API (existing `rhemes/wikipost.Wiki`), WS Export for the EPUB check.

**Spec:** `docs/superpowers/specs/2026-11-30-wikisource-transclusion-design.md`

## Global Constraints

- The print wins: no change to text, spelling or typography; `E-loss`/`E-shift` stay clean with no new overrides (AGENTS.md rule 1, 3).
- Never edit a generated page: change the generator and regenerate (AGENTS.md rule 2).
- Nothing is posted (Page or main namespace, Index fields) without the owner's approval of that batch (AGENTS.md rule 4).
- Before each commit: `python3 -m pytest -q scripts/wikisource/tests` passes and `python3 -I scripts/wikisource/rh.py lint wikisource/1582-rhemes-nt/pages --quiet` and the same with `RHEMES_VOLUME=wikisource/1609-douai-ot-vol1` on its pages show 0 errors.
- Scripts run as `python3 -I`; text NFC; data JSON only through `jsonfmt.write_like()` under the odr-data lock (no data JSON changes are planned).
- Root page: `Bible (Douay-Rheims Original)`. Book subpages use the Douay names in modern spelling, as `Bible (Douay-Rheims, Challoner)` does.
- Owner decisions: `Bible (Douay-Rheims Original)/Preface` is overwritten with the 1582 preface (pp. 3–24); `The New Testament of Iesus Christ (1582)` becomes `#REDIRECT [[Bible (Douay-Rheims Original)]]`.
- Refinement of the spec (builder's call): shared pages are found from the generated pages' section labels rather than new `books.json` fields, and all main-namespace files live in one directory `wikisource/mainspace/` because the root spans both volumes.

## Review Focus

1. **Annotation headings** (`{{c|{{sc|Chap. II.}}}}` under "A N N O T A T I O N S") must not get `{{Chapter}}`: a second `chapter_2` id would make the header links jump to the notes. Test in Task 1.
2. **Single-chapter books** (Philemon, 2 John, 3 John, Jude): the header gets no chapter list; Philemon's print has no chapter heading, so no anchor is invented. Test in Task 3.
3. **A page that ends one book and starts the next, where the next book is itself only 1–2 pages** (716 → 2 John 717–718 → 3 John on 718–719): both `fromsection` and `tosection` resolve, and no text is transcluded twice or dropped. Test in Task 3, checked live in Task 5.
4. **A main-namespace page changed by someone else after we fetched it** (or an existing page other than the approved `/Preface` and the 1582 redirect): posting refuses. Test in Task 4.
5. **Header text with templates** (`{{ls}}`, `{{sc}}`) leaking into `section`/`previous`/`next`: those fields are plain modern-spelling names. Test in Task 3.

---

### Task 1: Chapter anchors in the Page-namespace generator

**Files:**
- Modify: `scripts/wikisource/rhemes/generate.py` (the chapter heading at the `kind='chap'` emit, ~line 696; the 2 Peter / 2 John / 3 John heads written in the 1 Peter, 1 John and 2 John branches, ~lines 870–940)
- Modify: `scripts/wikisource/rhemes/lint.py` (new code `E-chapter`)
- Test: `scripts/wikisource/tests/test_generate_units.py`, `scripts/wikisource/tests/test_lint_conformance.py`

**Interfaces:**
- Produces: `chapter_head(ch: int) -> str` in `generate.py`, returning `'{{c|{{larger|{{sc|{{Chapter|' + str(ch) + '|Chap. ' + to_roman(ch) + '.}}}}}}}}'`. Every body chapter heading is written through it. The annotation heading (`kind='annhead'`) is unchanged.
- Produces: lint `E-chapter` when a page has a body heading `{{c|{{larger|{{sc|Chap. …}}}}}}` without `{{Chapter|`, or a `{{Chapter|N|…}}` whose N differs from the chapter of the next `{{verse|chapter=…}}` on the page (skip the check when no verse follows on the page).

- [x] **Step 1: Write the failing tests**

```python
# test_generate_units.py
def test_chapter_head_has_anchor():
    assert generate.chapter_head(2) == '{{c|{{larger|{{sc|{{Chapter|2|Chap. II.}}}}}}}}'

def test_annotation_head_has_no_anchor():
    # build_stream for a small book (use the existing fixture/book used by other unit tests, e.g. philemon or jude data)
    # assert no '{{Chapter|' inside any token of kind 'annhead'
    ...

# test_lint_conformance.py
def test_lint_chapter_without_anchor():
    errs = lint_text('{{c|{{larger|{{sc|Chap. II.}}}}}}\n{{verse|chapter=2|verse=1|align=float}}X')
    assert ('E-chapter') in codes(errs)

def test_lint_chapter_number_mismatch():
    errs = lint_text('{{c|{{larger|{{sc|{{Chapter|3|Chap. II.}}}}}}}}\n{{verse|chapter=2|verse=1|align=float}}X')
    assert 'E-chapter' in codes(errs)
```

Use the helpers the existing tests in each file already use to lint a string and build a stream; do not add new fixtures.

- [x] **Step 2: Run them to see them fail**

Run: `python3 -m pytest -q scripts/wikisource/tests/test_generate_units.py scripts/wikisource/tests/test_lint_conformance.py -k "chapter"`
Expected: FAIL (`chapter_head` missing; no `E-chapter`).

- [x] **Step 3: Implement `chapter_head` and route every body chapter heading through it; add `E-chapter` to `lint.py` and its header list of codes**

- [x] **Step 4: Regenerate every book of both volumes** with the commands in `wikisource/1582-rhemes-nt/PLAYBOOK.md` (generate per book, `RHEMES_VOLUME=wikisource/1609-douai-ot-vol1` for the OT), then check that the only change is the anchor:

Run: `git diff --word-diff=porcelain -- wikisource/*/pages | grep '^[-+][^-+]' | sed 's/{{Chapter|[0-9]*|//' | sort | uniq -c | sort -rn | head`
Expected: only `{{Chapter|N|` insertions (and their closing `}}`); about 428 NT and 617 OT pages changed; no frozen page changed.

- [x] **Step 5: Run tests and lint for both volumes** (Global Constraints). Expected: all pass, 0 errors, golden tests match the regenerated pages.

- [x] **Step 6: Commit**

```bash
git add scripts/wikisource wikisource/1582-rhemes-nt/pages wikisource/1609-douai-ot-vol1/pages
git commit -m "Wikisource: {{Chapter}} anchors on every chapter heading (WS:BIBLE); pages regenerated, not posted"
```

---

### Task 2: Section labels on shared pages

**Files:**
- Modify: `scripts/wikisource/rhemes/generate.py` (the `TRAILING_ARGUMENTS` branch ~line 862, the `1-peter`, `1-john`, `2-john` branches ~870–940, and the place in `main()` that assembles a page's body between header and footer)
- Modify: `scripts/wikisource/rhemes/lint.py` (new code `E-section`)
- Test: `scripts/wikisource/tests/test_generate_units.py`, `scripts/wikisource/tests/test_lint_conformance.py`

**Interfaces:**
- Produces: `section_split(prev: str, nxt: str) -> str` returning `'<section end="' + prev + '" /><section begin="' + nxt + '" />'`; emitted as a block token (`kind='section'`) at the point where the next book's content starts in the previous book's stream. Labels are `books.json` keys (`2-corinthians`, `ruth`, …).
- Produces: `wrap_sections(body: str) -> str`: if the body contains `<section end="P" /><section begin="N" />`, returns `'<section begin="P" />' + body + '<section end="N" />'`; otherwise returns the body unchanged. Applied to every generated page body before header/footer are added.
- Produces (for Task 3): `shared_pages(pages_dir: Path) -> dict[str, tuple[int, str]]` in `mainspace.py` is built on this markup: `{next_book: (page, prev_book)}` from every `<section begin="X" />` that is not at the very start of a body.
- Lint `E-section`: every `<section begin="X" />` on a page has a matching `<section end="X" />` on the same page, in order, and labels are `books.json` keys.

- [x] **Step 1: Write the failing tests**

```python
def test_wrap_sections_shared_page():
    body = 'tail of 1 Cor<section end="1-corinthians" /><section begin="2-corinthians" />Argument'
    assert generate.wrap_sections(body) == ('<section begin="1-corinthians" />tail of 1 Cor'
        '<section end="1-corinthians" /><section begin="2-corinthians" />Argument<section end="2-corinthians" />')

def test_wrap_sections_plain_page_unchanged():
    assert generate.wrap_sections('just text') == 'just text'

def test_lint_section_unbalanced():
    assert 'E-section' in codes(lint_text('<section begin="ruth" />text'))
```

- [x] **Step 2: Run them to see them fail.** Run: `python3 -m pytest -q scripts/wikisource/tests -k "section"`. Expected: FAIL.

- [x] **Step 3: Implement `section_split`, `wrap_sections`, the token emits and `E-section`**

- [x] **Step 4: Regenerate the books whose stream writes the next book's start** (every `TRAILING_ARGUMENTS` key, `1-peter`, `1-john`, `2-john`, in both volumes) and list the shared pages:

Run: `grep -l '<section begin=' wikisource/*/pages/*.wiki`
Expected: NT 496, 580, 613, 622, 629, 694, 716, 718; OT 584, 591, 656, 706, 837, 889, 982, 1030, 1055, 1079 — or a difference you can explain from the page's text (a page found in Recon that holds no next-book start, or one that was missed). Each listed page has exactly one split.

- [x] **Step 5: Tests and lint for both volumes; commit**

```bash
git commit -am "Wikisource: section labels where a book starts mid-page (for transclusion); pages regenerated, not posted"
```

---

### Task 3: Main-namespace pages generated from the data

**Files:**
- Create: `scripts/wikisource/rhemes/mainspace.py`
- Create: `wikisource/mainspace/mainspace.json` (the hand-written config below)
- Create: `wikisource/mainspace/pages/*.wiki` (generated; one per main-namespace title, filename = subpage name with spaces, root = `_root.wiki`, redirect = `_nt1582.wiki`)
- Modify: `scripts/wikisource/rh.py` (`'transclude': ('mainspace', [])`)
- Test: `scripts/wikisource/tests/test_mainspace.py`

**Interfaces:**
- Consumes: `shared_pages` markup from Task 2; `{{Chapter|N|` anchors from Task 1.
- Produces: `load_config() -> list[Entry]` where `Entry` is a dataclass `(title: str, volume: str, first: int, last: int, fromsection: str|None, tosection: str|None, year: int, other_versions: str|None, chapters: list[int])` in print order across the whole Bible (Tome 1, then the NT).
- Produces: `render_entry(e: Entry, prev: Entry|str|None, nxt: Entry|str|None) -> str`, `render_root(entries) -> str`, `render_redirect() -> str`, and `main(argv)` with subcommand `build` (writes `wikisource/mainspace/pages/`), used as `python3 -I scripts/wikisource/rh.py transclude build`.

`mainspace.json` holds what the data cannot give, in print order. Books are listed by `books.json` key only; their pages, chapters and section labels are derived. Front and back matter:

| Subpage | Volume | Pages (check the ends against the pages) |
|---|---|---|
| `Preface to the Old Testament` ("To the right welbeloved English reader") | 1609 | 3–14 |
| `Sum and Partition of the Holy Bible` | 1609 | 15–16 |
| `Sum of the Old Testament` | 1609 | 17 |
| `Of Moses the Author of the Five Books` | 1609 | 18 |
| books Genesis … Job (Genesis from p. 19, its Argument; Job to 1134 including the Recapitulation) | 1609 | books.json |
| `To the Courteous Reader` | 1609 | 1135 |
| `Censure and Approbation` | 1582 | 2 |
| `Preface` (owner's decision) | 1582 | 3–24 |
| `Signification of the Numbers and Marks` | 1582 | 25 |
| `Books of the New Testament` | 1582 | 26–28 |
| `Sum of the New Testament` | 1582 | 29–30 |
| books Matthew … John | 1582 | books.json |
| `Sum and Order of the Evangelical History` | 1582 | 309–313 |
| Acts | 1582 | books.json |
| `Tables after the Acts` | 1582 | 402–404 |
| books Romans … Apocalypse | 1582 | books.json |
| `Table of the Epistles and Gospels` | 1582 | 774–776 |
| `Table of Controversies` | 1582 | 777–798 |
| `Explication of Certain Words` | 1582 | 799 |
| `Errata (1582)` | 1582 | 800 |

Book subpage names (Douay, modern spelling): Genesis, Exodus, Leviticus, Numbers, Deuteronomy, Josue, Judges, Ruth, 1 Kings, 2 Kings, 3 Kings, 4 Kings, 1 Paralipomenon, 2 Paralipomenon, 1 Esdras, 2 Esdras, Tobias, Judith, Esther, Job; Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude, Apocalypse. `other_versions` maps to the modern `X (Bible)` page: 1 Kings→`1 Samuel (Bible)`, 2 Kings→`2 Samuel (Bible)`, 3 Kings→`1 Kings (Bible)`, 4 Kings→`2 Kings (Bible)`, 1–2 Paralipomenon→`1/2 Chronicles (Bible)`, Josue→`Joshua (Bible)`, 1 Esdras→`Ezra (Bible)`, 2 Esdras→`Nehemiah (Bible)`, Tobias→`Tobit (Bible)`, Apocalypse→`Revelation (Bible)`; others `<Name> (Bible)`. Front/back matter has none.

Rendered book page (exact shape):

```
{{other versions|Matthew (Bible)}}
{{header
 | title    = [[Bible (Douay-Rheims Original)|The Holie Bible (Douay-Rheims)]]
 | section  = Matthew
 | previous = [[../Sum of the New Testament|Sum of the New Testament]]
 | next     = [[../Mark|Mark]]
 | year     = 1582
 | notes    = {{c|{{sc|Chapters}}<br>[[#chapter_1|1]] · [[#chapter_2|2]] · … · [[#chapter_28|28]]}}
}}
__NOTOC__
{{sidenotes begin}}
<pages index="1582 Rhemes New Testament.pdf" from=31 to=113 tosection="matthew" />
{{sidenotes end}}
```

`fromsection`/`tosection` appear only when the first/last page is shared. Job's `next` is `[[Index:1610 Douai Old Testament.pdf|The Second Tome (1610)]]`; `Censure and Approbation`'s `previous` is the same link. The root page keeps its live header and license block (fetch it once into `mainspace.json` as `root_header` and `root_footer`) and gets a generated contents list in print order under "Tome 1 (1609)", "Tome 2 (1610)" (the Index link) and "The New Testament (1582)".

- [x] **Step 1: Write the failing tests**

```python
def test_book_entry_shared_first_page():
    e = by_title(load_config(), '3 John')
    assert (e.first, e.fromsection, e.last, e.tosection) == (718, '3-john', 719, None)

def test_book_entry_shared_last_page():
    e = by_title(load_config(), '2 John')
    assert (e.first, e.fromsection, e.last, e.tosection) == (716, '2-john', 718, '2-john')

def test_single_chapter_book_has_no_chapter_list():
    assert 'chapter_1' not in render_entry(by_title(load_config(), 'Jude'), None, None)

def test_matthew_page_exact():
    cfg = load_config(); i = index_of(cfg, 'Matthew')
    assert render_entry(cfg[i], cfg[i-1], cfg[i+1]) == EXPECTED_MATTHEW  # the block above, chapters 1–28 written out

def test_header_fields_are_plain():
    for e in load_config():
        page = render_entry(e, None, None)
        header = page.split('| notes')[0]
        assert '{{ls}}' not in header and '{{sc|' not in header

def test_print_order_and_coverage():
    cfg = load_config()
    # every page of both volumes is transcluded exactly once, except 1609 p. 1–2 and 1582 p. 1 (title pages, shown on the root)
    ...

def test_redirect():
    assert render_redirect() == '#REDIRECT [[Bible (Douay-Rheims Original)]]\n'
```

- [x] **Step 2: Run them to see them fail.** Run: `python3 -m pytest -q scripts/wikisource/tests/test_mainspace.py`. Expected: FAIL (module missing).

- [x] **Step 3: Write `mainspace.json` and implement `mainspace.py` and the `transclude build` command**

- [x] **Step 4: Run tests; then build.** Run: `python3 -I scripts/wikisource/rh.py transclude build && ls wikisource/mainspace/pages | wc -l`. Expected: tests pass; 20 OT books + 27 NT books + 15 front/back items + root + redirect = 64 files.

- [x] **Step 5: Check the `other versions` targets exist** with one API query for all of them (`action=query&titles=…`, 50 per call). Expected: none missing; fix the map for any that are.

- [x] **Step 6: Commit**

```bash
git add scripts/wikisource/rhemes/mainspace.py scripts/wikisource/rh.py scripts/wikisource/tests/test_mainspace.py wikisource/mainspace
git commit -m "Wikisource: rh.py transclude build: main-namespace pages for the 1582 NT and 1609 OT (WS:BIBLE)"
```

---

### Task 4: Posting main-namespace pages

**Files:**
- Modify: `scripts/wikisource/rhemes/wikipost.py` (title-based `live_title(title)`, `edit_title(title, text, summary, baserevid)`, `create_title(title, text, summary)`; the existing Page methods call these)
- Modify: `scripts/wikisource/rhemes/mainspace.py` (subcommands `diff` and `post`)
- Create: `wikisource/mainspace/manifest.json` (written by `post`: `{title: {sha1, revid, status}}`)
- Test: `scripts/wikisource/tests/test_mainspace.py` (fake `Wiki`, as `test_wikipost_guard.py` does)

**Interfaces:**
- Consumes: the files from Task 3.
- Produces: `rh.py transclude diff [TITLE…]` (live vs local, read-only) and `rh.py transclude post TITLE… --post --summary "…"`. Without `--post` it is a dry run.
- Guard: a title is posted only if (a) it does not exist (create, `createonly`), or (b) its latest revision is ours (`Sokonok`) and its revid equals the manifest's, or (c) it is in `OVERWRITE_OK = {'Bible (Douay-Rheims Original)/Preface', 'The New Testament of Iesus Christ (1582)', 'Bible (Douay-Rheims Original)'}` (owner's decisions and the owner's own root page). Every edit passes `baserevid`, so a change made after the fetch fails the edit.

- [x] **Step 1: Write the failing tests**

```python
def test_refuses_page_last_edited_by_someone_else():
    w = FakeWiki({'Bible (Douay-Rheims Original)/Genesis': live('Someone', 5)})
    with pytest.raises(SystemExit): mainspace.post(w, ['Genesis'], summary='x', really=True)

def test_overwrite_ok_preface():
    w = FakeWiki({'Bible (Douay-Rheims Original)/Preface': live('MasterOfHighground', 7)})
    mainspace.post(w, ['Preface'], summary='x', really=True)
    assert w.edits[0][:2] == ('Bible (Douay-Rheims Original)/Preface', 7)  # (title, baserevid)

def test_dry_run_posts_nothing():
    w = FakeWiki({}); mainspace.post(w, ['Jude'], summary='x', really=False); assert w.edits == []
```

- [x] **Step 2: Run to fail; Step 3: implement; Step 4: run to pass** (`python3 -m pytest -q scripts/wikisource/tests/test_mainspace.py scripts/wikisource/tests/test_wikipost_guard.py`).

- [x] **Step 5: Commit** `"Wikisource: rh.py transclude diff/post for main-namespace pages"`.

---

### Task 5: Pilot — 2 John, 3 John, Jude (live; owner approval first)

- [x] **Step 1: Ask the owner to approve** reposting Page 716–723 and creating `/2 John`, `/3 John`, `/Jude`. Stop until they answer.
- [x] **Step 2: Repost the pages.** Run: `python3 -I scripts/wikisource/rh.py post 716-723 --post --summary "Chapter anchors ({{Chapter}}) and section labels for transclusion (WS:BIBLE)"`. Expected: 8 edits; manifest updated.
- [x] **Step 3: Post the three book pages.** Run: `python3 -I scripts/wikisource/rh.py transclude post "2 John" "3 John" Jude --post --summary "Transclude from Index:1582 Rhemes New Testament.pdf"`.
- [x] **Step 4: Check in the browser** (Orca browser): each page shows the full text once, side notes in the margins, 2 John ends and 3 John begins at the right words on p. 718; header previous/next work.
- [x] **Step 5: EPUB.** Download `https://ws-export.wmcloud.org/?lang=en&title=Bible_(Douay-Rheims_Original)/2_John&format=epub-3` into the scratchpad; unzip; check the text is complete, where the side notes land relative to their `*`, and that `{{ls}}` came out as `s`. Repeat for a multi-chapter book after Task 6's first batch to check the chapter list links.
- [x] **Step 6: Report to the owner** (screens/EPUB findings, whether marker→note links are worth doing). Commit the manifests. Stop for their go-ahead.

---

### Task 6: The NT (live; owner approval per batch)

- [x] **Step 1:** Ask approval for the NT batch: repost every NT page changed in Tasks 1–2 (`git diff --name-only <task-0 commit> -- wikisource/1582-rhemes-nt/pages`), in runs of about 100 pages, with the summary from Task 5.
- [x] **Step 2:** Post the NT book pages and the NT front/back matter subpages, the `/Preface` overwrite, and the redirect `The New Testament of Iesus Christ (1582)`.
- [x] **Step 3:** `rh.py live-check 1-800` shows no differences; `rh.py transclude diff` shows none. Commit manifests.

### Task 7: The 1609 OT, root page, Index pages, docs (live; owner approval per batch)

- [x] **Step 1:** As Task 6 for the OT (`RHEMES_VOLUME=wikisource/1609-douai-ot-vol1`), including the OT front matter and `To the Courteous Reader`.
- [x] **Step 2:** Post the root page `Bible (Douay-Rheims Original)`.
- [x] **Step 3:** (1609 done 2026-12-01, rev 16506124; 1582 after Task 6) With approval, set `Transclusion=yes` on Index:1582 Rhemes New Testament.pdf and Index:1609 Doway Old Testament.pdf.
- [x] **Step 4:** Docs: RULES.md (chapter headings carry `{{Chapter}}`; shared pages carry section labels; main-namespace pages are generated by `rh.py transclude`), PLAYBOOK.md (the transclude/post steps), BOOKS.md (a "Transcluded" column). Run `test_docs.py`. Commit.
