# Transcluding the 1582 NT and 1609 OT on Wikisource: design

Date: 2026-11-30. Status: approved by the owner on 2026-11-30.

## Intent

The `Page:` pages of [Index:1582 Rhemes New Testament.pdf](https://en.wikisource.org/wiki/Index:1582_Rhemes_New_Testament.pdf) (800 pages) and [Index:1609 Doway Old Testament.pdf](https://en.wikisource.org/wiki/Index:1609_Doway_Old_Testament.pdf) (1,135 pages) are all live and in sync with the repo. No main-namespace page shows them yet, so readers cannot read a book straight through and Wikisource's export tool (WS Export) cannot make an EPUB or PDF of them. The goal is to transclude every book into reading pages that follow Wikisource's own Bible conventions, so the edition can be read and downloaded as books.

## Goals

- One main-namespace page per book, as [Wikisource:WikiProject Bible](https://en.wikisource.org/wiki/Wikisource:WikiProject_Bible) asks ("each book of the Bible is put on a single subpage").
- Chapter headings marked with `{{Chapter}}` (the same style guide), so every chapter has a `#chapter_N` anchor; a chapter list in each book's header links to them, as on [Bible (King James)/Genesis](https://en.wikisource.org/wiki/Bible_(King_James)/Genesis). The anchors also give EPUB readers something to navigate by.
- Front matter, tables and back matter on their own subpages, so a whole volume can be read in order.
- A working EPUB from WS Export for at least one book, checked before the rest is posted.

## Non-goals

- One page per chapter (the KJV 1769 tried it in 2025 and partly reverted it over broken links; the style guide says books).
- Proofread levels: unchanged by this work.
- The 1610 tome (Index:1610 Douai Old Testament.pdf): not in our pipeline yet; the root page keeps linking its Index.
- Links from note markers (`*`, `∷`, raised letters) to their notes: the notes sit beside their markers; revisit only if the EPUB test shows them displaced.

## Anti-goals (failure even if it works)

- Any change to the printed text or its typography (RULES §1): the Page-namespace changes are markup only (anchors and section labels), and `E-loss`/`E-shift` must stay clean.
- Breaking incoming links to `Bible (Douay-Rheims Original)` or `The New Testament of Iesus Christ (1582)`.
- Overwriting another editor's main-namespace work without the owner's decision (RULES §7).
- Posting anything without the owner's approval of that batch.

## What exists

- [Bible (Douay-Rheims Original)](https://en.wikisource.org/wiki/Bible_(Douay-Rheims_Original)): root page made by the owner's account (Sokonok) on 2026-11-19; an auxiliary table of contents with red links to `The New Testament of Iesus Christ (1582)/Matthew` etc.
- [The New Testament of Iesus Christ (1582)](https://en.wikisource.org/wiki/The_New_Testament_of_Iesus_Christ_(1582)): the owner's page of 2026-11-19, with a contents list linking `Page:` scans.
- [Bible (Douay-Rheims Original)/Preface](https://en.wikisource.org/wiki/Bible_(Douay-Rheims_Original)/Preface): typed by MasterOfHighground on 2025-12-27 in near-modern spelling, not scan-backed.
- All three Index pages have `Transclusion=no`.
- Chapter headings in the pages are `{{c|{{larger|{{sc|Chap. II.}}}}}}` (428 NT pages, 617 OT pages carry one).
- A book's Argument often starts on the last page of the book before it (NT pp. 496, 580, 613, 622, 629, 694, 716, 718; OT pp. 584, 591, 656, 706, 837, 889, 982, 1030, 1055, 1079), so those pages are shared between two books. `books.json` `first`/`last` do not record this.
- `{{sidenotes begin}}` and `{{sidenotes end}}` sit in each page's `<noinclude>` header and footer, so they are not transcluded.

## Approaches

1. **Per printed volume** (`The New Testament of Iesus Christ (1582)/Matthew`, `The Holie Bible (1609)/Genesis`): follows the printing; one EPUB per volume; does not follow the Bible project's naming.
2. **One Bible, KJV style** (`Bible (Douay-Rheims Original)/Matthew`): the naming used by the KJV 1611, KJV 1769 and Challoner Douay-Rheims on Wikisource; one root for the whole Bible. **Chosen by the owner on 2026-11-30** ("follow the Wikisource Bible guidelines").
3. Per chapter: ruled out by the style guide (non-goals).

## Design

### Page namespace (generator, then regenerate and repost)

- **Chapter anchors.** The generator writes every chapter heading as `{{c|{{larger|{{sc|{{Chapter|2|Chap. II.}}}}}}}}`: `{{Chapter}}` is `{{anchor+|chapter_N|title}}`, so the page looks the same and gains the anchor `chapter_2`. The chapter number comes from the data, not from the Roman numeral, so a misprinted numeral stays as printed. Lint gains a check that every chapter heading carries `{{Chapter|N|…}}` with N matching the next `{{verse|chapter=N|…}}`.
- **Section labels on shared pages.** Where a page holds the end of one book and the start of the next, the generator writes `<section begin="<book>" />…<section end="<book>" />` for both parts, with the book key from `books.json` as the label. `books.json` gains `"start_page"` and `"end_page"` only where they differ from `first`/`last` (a book whose Argument begins on the page before). Lint checks every shared page has both labels.
- Frozen pages are edited by hand where they need a label (front matter and tables that share a page with something else; none found yet).
- About 1,045 pages change (chapter anchors) plus the shared pages; reposted in batches with the owner's approval. Golden tests are updated with the regeneration.

### Main namespace (new, generated into the repo)

A new command `rh.py transclude` writes one file per main-namespace page into `wikisource/<volume>/mainspace/<subpage>.wiki`, from `books.json`, `volume.json` and the data (chapter counts). Nothing is hand-written except the root page. `rh.py post` gains main-namespace support with its own manifest section, the same diff-before-post checks, and the same approval rule.

Each book page:

```
{{other versions|Matthew (Bible)}}
{{header
 | title    = [[Bible (Douay-Rheims Original)|The Holie Bible (Douay-Rheims, 1582–1610)]]
 | section  = The Gospel according to S. Matthew
 | previous = [[../Summe of the New Testament|The Summe of the New Testament]]
 | next     = [[../Mark|Mark]]
 | year     = 1582
 | notes    = {{c|{{sc|Chapters}}<br>[[#chapter_1|1]] · [[#chapter_2|2]] · …}}
}}
__NOTOC__
{{sidenotes begin}}
<pages index="1582 Rhemes New Testament.pdf" from=31 to=113 tosection="matthew" />
{{sidenotes end}}
```

- Subpage names: the Douay names in modern spelling, as `Bible (Douay-Rheims, Challoner)` uses (Josue, 1–4 Kings, 1–2 Paralipomenon, 1–2 Esdras, Tobias, Apocalypse); `section` is the print's title, modernised only in spelling. *(Claude's call.)*
- `{{other versions|X (Bible)}}` uses the existing version pages (e.g. `1 Samuel (Bible)` for 1 Kings). *(Claude's call.)*
- `previous`/`next` run through the whole Bible in print order: 1609 front matter, Genesis … Job, closing address; then the NT. The 1610 gap between Job and the NT is shown by linking the 1610 Index from Job's `next` until that tome is done. *(Claude's call.)*
- `{{sidenotes begin}}`/`{{sidenotes end}}` wrap the `<pages>` tag because the pages' own copies are in `<noinclude>`. To be confirmed in the pilot.
- Front and back matter subpages, named after their printed titles in modern spelling (e.g. `/Preface` (the 1582 preface, replacing the hand-typed page), `/Tables of the Epistles and Gospels`, `/Errata (1582)`), one per item in the 1582 and 1609 contents. *(Claude's call; full list in the plan.)*
- Mid-book essays (OT p. 721 "The Continuance of the Church", the fifth-age essay before 1 Esdras) stay in the book page where the print puts them.

### Root page

`Bible (Douay-Rheims Original)` keeps its title and header and gets a full contents list: Tome 1 (1609) front matter, Genesis … Job; Tome 2 (1610) linking its Index; the NT (1582) front matter, Matthew … Apocalypse, back matter. Regenerated by `rh.py transclude` like the rest, so the contents list never drifts from the subpages.

### Index pages

After the books are posted, each Index's `Transclusion` field goes to `yes`. Done by the owner or with their approval.

## Rollout

1. Pilot, local: chapter anchors and section labels in the generator; regenerate 2 John, 3 John and Jude (pp. 716–723, two shared pages); write their main-namespace pages.
2. Pilot, live (owner approval): repost those pages, post the three book pages, export an EPUB with WS Export, check sidenotes, anchors and chapter list in the browser and the EPUB. Report to the owner.
3. Rest of the NT, then the 1609 OT, in batches (owner approval per batch).
4. Root page and Index `Transclusion=yes`.

## Decisions by the owner (2026-11-30)

1. `Bible (Douay-Rheims Original)/Preface` is overwritten with the scan-backed transclusion of the 1582 preface (pp. 3–24); MasterOfHighground's text stays in the page history.
2. `The New Testament of Iesus Christ (1582)` becomes a redirect to `Bible (Douay-Rheims Original)`.

## Left to the builder

The exact front- and back-matter subpage list; the lint wording; how `post` stores main-namespace pages in the manifest; batch sizes.
