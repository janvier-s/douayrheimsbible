// scripts/export.corpus.test.ts
// Whole-corpus invariants for the export, mirroring odr-lemmas.corpus.test.ts.
// Lives here rather than in tests/unit because it walks static/data and
// tsconfig excludes scripts/** where the node builtins it needs are typed.
//
// The numbers below were measured, not guessed. They are asserted exactly so
// that a corpus edit which changes the shape of the apparatus fails here
// rather than silently producing a different bundle.

import { describe, it, expect } from 'vitest';
import { readdirSync, existsSync } from 'fs';
import { join, dirname } from 'path';
import { fileURLToPath } from 'url';
import { readJson } from './odr-corpus-json';
import {
	bindMarkers,
	tokenize,
	stripMarkup,
	renderUsfm,
	TAGS_BY_BLOCK,
	BOOK_CODES,
	KNOWN_UNBALANCED,
	KNOWN_UNBOUND,
	KNOWN_UNREFERENCED,
	KNOWN_DUPLICATE_VERSE,
	PREFACE_CHAPTER,
	foldSummaryOverflow,
	introRef,
	endMatterRef,
	articleRef,
	summaryRef,
	verseRef,
	annotationRef,
	type BlockKind,
	type NoteLike,
	noteBody
} from './export-lib';
import { ALL_BOOKS } from '../src/lib/data/books';

const ODR_DIR = join(dirname(dirname(fileURLToPath(import.meta.url))), 'static', 'data', 'odr');

interface Block {
	ref: string;
	text: string;
	notes: NoteLike[];
	block: BlockKind;
}

/** Every piece of marked-up text in the corpus, with the notes it resolves against.
 *
 *  Titles and cross-reference bodies carry no markup today, but nothing keeps
 *  them that way, and they are the same field set the literal-newline defect
 *  hid in. They are visited so the invariants below cover them; each is a block
 *  in its own right, with no notes of its own to resolve against. */
function readBlocks(): Block[] {
	const blocks: Block[] = [];
	/** A title or cross-reference body: text with no apparatus behind it. */
	const bare = (ref: string, text: string | null | undefined, block: BlockKind) => {
		if (text) blocks.push({ ref, text, notes: [], block });
	};

	for (const meta of ALL_BOOKS) {
		const slug = meta.slug;
		const { data: book } = readJson<any>(join(ODR_DIR, `${slug}.json`));

		(book.intros ?? []).forEach((i: any, n: number) => {
			blocks.push({ ref: introRef(slug, n), text: i.text, notes: i.notes ?? [], block: 'prose' });
			bare(`${introRef(slug, n)} title`, i.title, 'prose');
		});
		(book.endMatters ?? []).forEach((e: any, n: number) => {
			blocks.push({
				ref: endMatterRef(slug, n),
				text: e.text,
				notes: e.notes ?? [],
				block: 'prose'
			});
			bare(`${endMatterRef(slug, n)} title`, e.title, 'prose');
		});

		for (const c of book.chapters) {
			if (c.summary)
				blocks.push({
					ref: summaryRef(slug, c.chapter),
					text: c.summary,
					notes: c.summary_notes ?? [],
					block: 'summary'
				});
			(c.articles ?? []).forEach((a: any, n: number) => {
				blocks.push({
					ref: articleRef(slug, c.chapter, n),
					text: a.text,
					notes: a.notes ?? [],
					block: 'prose'
				});
				bare(`${articleRef(slug, c.chapter, n)} title`, a.title, 'prose');
			});
			for (const v of c.verses) {
				blocks.push({
					ref: verseRef(slug, c.chapter, v.verse),
					text: v.text,
					notes: v.notes ?? [],
					block: 'verse'
				});
				(v.cross_refs ?? []).forEach((x: any, n: number) =>
					bare(`${verseRef(slug, c.chapter, v.verse)} cross_ref[${n}]`, x.text, 'verse')
				);
			}
		}

		const annDir = join(ODR_DIR, slug, 'annotations');
		if (!existsSync(annDir)) continue;
		for (const f of readdirSync(annDir).filter((x) => x.endsWith('.json'))) {
			const { data: sidecar } = readJson<any>(join(annDir, f));
			for (const a of sidecar.annotations) {
				blocks.push({
					ref: annotationRef(slug, sidecar.chapter, a),
					text: a.text,
					notes: a.notes ?? [],
					block: 'prose'
				});
				bare(`${annotationRef(slug, sidecar.chapter, a)} title`, a.title, 'prose');
			}
		}
	}
	return blocks;
}

/** The annotation sidecars for one book, keyed by chapter, as the build loads them. */
function readAnnotations(slug: string): Map<number, any[]> {
	const byChapter = new Map<number, any[]>();
	const dir = join(ODR_DIR, slug, 'annotations');
	if (!existsSync(dir)) return byChapter;
	for (const f of readdirSync(dir).filter((x) => x.endsWith('.json'))) {
		const { data } = readJson<any>(join(dir, f));
		byChapter.set(data.chapter, data.annotations);
	}
	return byChapter;
}

const blocks = readBlocks();

describe('the corpus markup', () => {
	// Every defect inventory is keyed by a ref, so a ref two blocks share lets a
	// pin written for one excuse the other. 210 refs were shared before array
	// position entered them: `matthew intro` alone covered three blocks.
	// None remain: 3-esdras 2:1, the last, was a duplicate verse and was removed
	// from the corpus on 2026-11-12.
	// Without this the invariants below could quietly stop covering a field and
	// still pass: they only ever assert that nothing is wrong.
	it('visits every title and cross-reference body', () => {
		const titles = blocks.filter((b) => b.ref.endsWith(' title'));
		const crossRefs = blocks.filter((b) => / cross_ref\[\d+\]$/.test(b.ref));
		// 1,619 before the 4 Esdras epistle table moved out of 16:78 into endMatters.
		// 1620 before the Ps 141 'prophetical sense' article was split out of gloss q.
		// 1,621 before the split Deut 30 annotation (verses 15 and 19) was merged back (-2 titles).
		// 1,619 before John 15:2 lost its two invented annotation parts (-2 titles; the print has only margin notes there).
		// 1,617 before the 1 Paralipomenon 1 ANNOTATIONS essay (an article) was added (2026-11-28).
		expect(titles).toHaveLength(1618);
		// 1,989 before b2e0381c added 220 Sancta cross_refs (source: sancta).
		// 2,209 before the duplicate 3-esdras 2:1 entry (and its one cross_ref) was removed.
		// 2,208 before the Sancta margin-citation pass: Ps 121:6, +54 missing 1609
		// citations, less 37 Sancta entries that only repeated a printed one or a note.
		// 2,226 before Matt 16:18's 'Io. 21, 15.' moved to 16:19, where the 1582 print has its *.
		// 2,227 before Matt 8:17's 'Lu. 9, 57.' moved to 8:19, where the 1582 print has its *.
		// 2,228 before Jude 1:11 gained the print's 'Nu. 22.' and 'Nu. 16.' (2026-11-17).
		// 2,230 before Matt 4:12's 'Mr. 1, 14.' and 'Luc. 4, 14.' became one entry: the 1582
		// print has one * for both (2026-11-17).
		// 2,229 before Mark 14:25's 'See Annot. in Mat. c. 26, 29.' became a gloss note (the print has
		// a ∷ and a margin gloss there, not a citation; 2026-11-18).
		// 2,228 before 1 Cor–Apocalypse 1582 scan audit restored 4 missing cross_refs (2026-11-24).
		// 2,232 before the print-margin passes: +16 citations restored with their markers, -4 that
		// the ledger shows were not citations or not in the print (3 Kings 6:38, Lev 23:3, Acts 15:41,
		// Apoc 20:15), -5 on the Tobias chapter 0 removed in 045053b2 (2026-12).
		// 2,239 before the Psalms margin pass 5776c9f4 restored a citation (2026-12-18).
		// 2,240 before 1 Cor 16:20 and 2 Cor 13:11 c notes left cross_refs in odr, as in odr-original (2026-12-18).
		// 2,238 before Matt 22:23's merged citation was split in two, as in the 1582 print pp. 90-91 (2026-12-18).
		// 2,239 before Luke 9:49's Sancta-only "Mark 9, 39" was removed (not in the 1582 print p.193; 2026-12-18).
		// 2,238 before Psalm 98:6's margin citation "q. 23. in leuit." moved from an unmarked gloss
		// note to a cross_ref, as in the print p.181 (f8d6bd35, 2026-12-18).
		expect(crossRefs).toHaveLength(2239);
		// 43,797 before b2e0381c: +220 Sancta cross_refs and +1 title, less the 156
		// annotation continuation parts it joined (1,677 to 1,521 annotations) and 3 notes.
		// 43,877 before 13 chapters were re-divided to the 1609/1582 printing (net +6 verses;
		// see static/data/odr/versification.json).
		// 43,883 before the 4 Esdras epistle table became an end matter (+1 title, +1 text).
		// 43,885 before the summary-shift repair (+89 chapter summaries put back on the
		// chapters they belong to) and the Ps 141 article (+1 title, +1 text).
		// 43,976 before the Sancta margin-citation pass (+18 cross_refs).
		// 43,994 before 4 Esdras 9:1 and 14:1 were restored (+2 verses); the
		// Ecclesiasticus 16 fragment became that chapter's summary (-1 verse 0, +1 summary).
		// 43,996 before Job 26's chapter summary (the print has it) was added: +1 block.
		// 43,997 before the 47 verse-0 summary fragments were folded into their summaries.
		// 43,950 before the split Deut 30 annotation was merged back (-2 titles, -2 texts).
		// 43,946 before John 15:2 lost its two invented annotation parts (-2 titles, -2 texts).
		// 43,942 before Matt 16:19 got its own cross_ref (Io. 21, 15.): +1 block.
		// 43,943 before Matt 8:19 got its own cross_ref (Lu. 9, 57.): +1 block.
		// 43,944 before Jude 1:11 got the print's Nu. 22. and Nu. 16. cross_refs (+2 blocks; 2026-11-17).
		// 43,946 before Matt 4:12's two cross_refs became one, as printed (-1 block; 2026-11-17).
		// 43,945 before Mark 14:25's cross_ref became a gloss note (-1 block; 2026-11-18).
		// 43,944 before 1 Cor–Apocalypse 1582 scan audit restored 4 missing cross_refs + 1 block (+5 blocks; 2026-11-24).
		// 43,949 before the 1 Paralipomenon 1 ANNOTATIONS essay was added (+1 title, +1 text; 2026-11-28).
		// 43,951 before those passes (+7 net cross_refs) and Tobias chapter 0 left (-1 verse).
		// 43,957 before the Dec 2026 margin passes (net +1 block, measured at 444a767a, 2026-12-18).
		// 43,958 before the 1 Cor 16:20 and 2 Cor 13:11 odr cross_refs became c notes (-2 blocks; 2026-12-18).
		// 43,956 before Matt 22:23's citation was split in two as in the 1582 print (+1 block; 2026-12-18).
		// 43,957 before Luke 9:49's Sancta-only "Mark 9, 39" was removed (-1 block; 2026-12-18).
		// 43,956 before Psalm 98:6's margin citation became a cross_ref (+1 block; f8d6bd35, 2026-12-18).
		expect(blocks).toHaveLength(43957);
	});

	it('names exactly one block per ref', () => {
		const seen = new Map<string, number>();
		for (const b of blocks) seen.set(b.ref, (seen.get(b.ref) ?? 0) + 1);
		const shared = [...seen].filter(([, n]) => n > 1).map(([ref]) => ref);
		// A known duplicate verse repeats its cross_ref blocks too once both
		// copies carry the Sancta-added reference (3-esdras 2:1 does).
		const expected = [...seen.keys()].filter((ref) =>
			[...KNOWN_DUPLICATE_VERSE].some((dup) => ref === dup || ref.startsWith(`${dup} cross_ref[`))
		);
		expect(shared.filter((ref) => !expected.includes(ref))).toEqual([]);
		expect(shared.filter((ref) => KNOWN_DUPLICATE_VERSE.has(ref)).sort()).toEqual(
			[...KNOWN_DUPLICATE_VERSE].sort()
		);
	});

	// Every pinned ref must still match a block. A pin that stops matching is a
	// repaired defect the export is still excusing, which is how the list rots.
	// Re-derives the defects instead of checking that each pin's ref exists
	// somewhere. Anchoring on the ref alone let a pin outlive the note it
	// named: repair the note, keep the verse, and the stale pin sits there
	// silently excusing a defect that is gone. Set equality catches a dead pin
	// and an unpinned defect in one assertion.
	it('pins exactly the defects the corpus still has', () => {
		const unbound: string[] = [];
		const unreferenced: string[] = [];
		for (const b of blocks) {
			const r = bindMarkers(b.text, b.notes, b.block, b.ref);
			for (const token of r.unbound) unbound.push(`${b.ref} marker ${token}`);
			for (const i of r.unreferenced) {
				const n = b.notes[i];
				unreferenced.push(`${b.ref} note ${String(n.marker ?? n.label)}`);
			}
		}
		expect(unbound.sort()).toEqual([...KNOWN_UNBOUND].sort());
		expect(unreferenced.sort()).toEqual([...KNOWN_UNREFERENCED].sort());
	});

	it('reads every block without an illegal or unbalanced tag', () => {
		const bad: string[] = [];
		for (const b of blocks) {
			try {
				tokenize(b.text, b.block, b.ref);
			} catch (e) {
				bad.push(`${b.ref}: ${(e as Error).message}`);
			}
		}
		expect(bad).toEqual([]);
	});

	// The block text above balances everywhere; the one irregularity the export
	// pins lives in note bodies instead, where an italic run opens in one note
	// and closes in the next. Asserting the failing set exactly, rather than
	// "no errors outside the list", is what makes a thirtieth defect fail here.
	it('leaves exactly the pinned refs unbalanced in their note bodies', () => {
		const unbalanced = new Set<string>();
		for (const b of blocks) {
			for (const n of b.notes) {
				try {
					tokenize(noteBody(n), b.block, b.ref);
				} catch {
					unbalanced.add(b.ref);
				}
			}
		}
		expect([...unbalanced].sort()).toEqual([...KNOWN_UNBALANCED].sort());
	});

	// Scans real text rather than comparing TAGS_BY_BLOCK against a hardcoded
	// list, which would be a tautology over a constant in the library under
	// test: it would pass unchanged if the corpus vanished. Reading the corpus
	// is also what makes it say something test 1 cannot, which only reports
	// that a tag was illegal *for its block*, never which tags exist at all.
	it('uses only the nine known tags, counted over real text', () => {
		const tagRe = /<\/?([a-zA-Z][a-zA-Z0-9-]*)>/g;
		const found = new Set<string>();
		for (const b of blocks) {
			for (const m of b.text.matchAll(tagRe)) found.add(m[1]);
			for (const n of b.notes) for (const m of n.text.matchAll(tagRe)) found.add(m[1]);
		}
		expect([...found].sort()).toEqual(
			['alt', 'br', 'col-left', 'col-right', 'cr', 'i', 'mn', 'na', 'sc'].sort()
		);

		// and the library's vocabulary is exactly what the corpus uses
		const declared = new Set([...Object.values(TAGS_BY_BLOCK)].flatMap((s) => [...s]));
		expect([...declared].sort()).toEqual([...found].sort());
	});

	it('binds 13,796 of 13,812 markers', () => {
		let bound = 0;
		let unbound = 0;
		for (const b of blocks) {
			const r = bindMarkers(b.text, b.notes, b.block, b.ref);
			bound += r.hits.length;
			unbound += r.unbound.length;
		}
		// 13,606 before the annotation review (b2e0381c). It added 117 <mn>
		// markers (4,875 to 4,992 across odr), and every one of them binds.
		// 13,723 before the psalm summary-shift repair restored 29 head-note markers.
		// 13,752 before 15 missing 1609 margin notes were added, each with its marker.
		// 13,767 before the Ps 43:26 (t) marker was restored.
		// 13,768 before the Acts 28:8 [1] note (no print, Peters, scrape or Haydock source) was removed.
		// 13,767 before the later-edition Matt 1:19 gloss (not in the 1582 print) was removed.
		// 13,766 before the later-edition Matt 20:34 gloss (not in the 1582 print) was removed.
		// 13,765 before the Matt 22:15 margin note (none in the 1582 print; a later-edition
		// lectionary note in odr) was removed (2026-11-16).
		// 13,764 before four variant-reading notes the 1582 print does not have were
		// removed with their <alt> spans (Acts 9:20, Luke 3:31, Rom 7:1, 1 Tim 2:6;
		// 2026-11-17). 1 Tim 2:6 also lost its second, unbound <na>[1].
		// 13,760 before the later-edition Jude 1:11 lectionary note (S. Silverius; not in
		// the 1582 print, whose * there is the Nu. 22. citation) was removed (2026-11-17).
		// 13,759 before Mark 14:25's former cross_ref became a bound gloss note (2026-11-18).
		// 13,760 before the later-edition Mark 16:18 gloss (not in the 1582 print) was removed (2026-11-18).
		// 13,759 before 1 Cor–Apocalypse audit & John 21:25 <na>[2] bound 4 more markers (2026-11-24).
		// 13,763 before the 1 Paralipomenon 1 ANNOTATIONS essay added 16 bound margin notes (2026-11-28).
		// 13,779 before the print-margin passes of Dec 2026 bound 18 more (net).
		// 13,797 before 2026-12-18: +2 from the OT/Psalms margin passes, -1 for the later-edition
		// Matt 10:26 lectionary note (not in the 1582 print) removed with its marker in 0bca50d8.
		// 13,798 before John 6:32 gained its own "Lu. 24, 35." margin note (A16049.xml; 2026-12-18).
		// 13,799 before the 1 Cor 16:20 and 2 Cor 13:11 c notes were bound in odr (+2; 2026-12-18).
		// 13,801 before the Matt 20:28 "Puritanes." margin note (not in the 1582 print nor the XML) was removed (2026-12-18).
		// 13,800 before Matt 24:2's "Mat. 16." and "Li. adu. Gentes" margin notes were merged into one as printed (2026-12-18).
		// 13,799 before the 1 Cor 1:1 lectionary note (not in the 1582 print; it stands at 12:1) was removed (2026-12-26).
		// 13,798 before removing the two duplicated annotation markers at 1 Cor 8:4 (2026-12-26).
		expect(bound).toBe(13796);
		// 15 more unbound: the (†) editorial markers added for print corrections (2 Cor 5 summary resolved).
		expect(unbound).toBe(16);
		// 13,776 before 1 Cor–Apocalypse audit & John 21:25 <na>[2] (+4 bound, -1 unbound; 2026-11-24).
		// 13,779 before the 1 Paralipomenon 1 ANNOTATIONS essay (+16 bound; 2026-11-28).
		// 13,813 before the Dec 2026 margin passes (net +1, measured at 444a767a, 2026-12-18).
		// 13,815 before the 1 Cor 16:20 and 2 Cor 13:11 odr c notes (+2 bound; 2026-12-18).
		expect(bound + unbound).toBe(13812);
	});

	// BindResult cannot report a double-bind on its own: two markers claiming
	// one note would show up as two ordinary hits and one fewer unreferenced
	// note. The hit list is the only place the collision is visible.
	it('binds no note twice', () => {
		const doubled: string[] = [];
		for (const b of blocks) {
			const seen = new Set<number>();
			for (const hit of bindMarkers(b.text, b.notes, b.block, b.ref).hits) {
				if (seen.has(hit.noteIndex)) doubled.push(`${b.ref} note index ${hit.noteIndex}`);
				seen.add(hit.noteIndex);
			}
		}
		expect(doubled).toEqual([]);
	});

	it('leaves exactly 10 notes unreferenced', () => {
		let unreferenced = 0;
		for (const b of blocks)
			unreferenced += bindMarkers(b.text, b.notes, b.block, b.ref).unreferenced.length;
		// 26 before b2e0381c, which gave acts ann 8:38 and romans ann 8:38 their markers.
		// 23 before James intro[0] note ◦ and John 21:25 note 2 were bound (2026-11-24).
		// 21 before 3 Kings 6:38, Acts 15:41, Apoc 20:15 and Rom 10:16 got their markers (2026-12).
		// 17 before the stray verse notes Rom 9:33, 1 Pet 5:14 and 1 John 4:21 (copies of annotation text) were removed (2026-12-18).
		// 14 before the stray verse notes Matt 16:28, John 1:51 and John 21:25 (copies of annotation margin notes) were removed in d57918a9 (2026-12-18).
		// 11 before Psalm 98:6's unmarked gloss became a cross_ref (f8d6bd35, 2026-12-18).
		expect(unreferenced).toBe(10);
	});

	it('strips to prose with no angle bracket surviving', () => {
		const leaked = blocks.filter((b) => /[<>]/.test(stripMarkup(b.text, b.block, b.ref)));
		expect(leaked.map((b) => b.ref)).toEqual([]);
	});

	// The invariant that USFM is a line-oriented format: every line is either a
	// marker line or a continuation, and this export emits no continuations, so
	// a line not starting with a backslash is unparseable. Its absence is what
	// let 187 such lines ship, from literal newlines inside \\h/\\toc/\\mt1/\\cd/\\v
	// values that the corpus stores unescaped.
	it.each([false, true])(
		'renders no line without a leading backslash (annotations: %s)',
		(includeAnnotations) => {
			const offenders: string[] = [];
			for (const meta of ALL_BOOKS) {
				const { data: book } = readJson<any>(join(ODR_DIR, `${meta.slug}.json`));
				const usfm = renderUsfm(
					meta.slug,
					book,
					readAnnotations(meta.slug),
					{ includeAnnotations },
					meta.odrName
				);
				usfm.split('\n').forEach((line, i) => {
					if (line !== '' && !line.startsWith('\\')) {
						offenders.push(`${meta.slug}:${i + 1}: ${line.slice(0, 60)}`);
					}
				});
			}
			expect(offenders).toEqual([]);
		}
	);

	// The corpus numbers a summary that overran its field as verse 0. USFM
	// verse numbers start at 1, so those fragments must reach the reader as
	// \cd text and never as scripture. Counting the chapters that carry one and
	// checking each fragment's words landed in its \cd is what distinguishes
	// "folded in" from "dropped".
	it.each([false, true])(
		'emits no \\v 0 and finds no fragment left to fold (annotations: %s)',
		(includeAnnotations) => {
			let carriers = 0;
			const missing: string[] = [];
			for (const meta of ALL_BOOKS) {
				const { data: book } = readJson<any>(join(ODR_DIR, `${meta.slug}.json`));
				const usfm = renderUsfm(
					meta.slug,
					book,
					readAnnotations(meta.slug),
					{ includeAnnotations },
					meta.odrName
				);
				expect(usfm).not.toMatch(/^\\v 0\b/m);

				const lines = usfm.split('\n');
				for (const chapter of book.chapters) {
					const zero = chapter.verses.find((v: any) => v.verse === 0);
					if (!zero) continue;
					carriers++;
					const ref = `${meta.slug} ${chapter.chapter}:0`;
					const words = stripMarkup(zero.text, 'verse', ref).replace(/\s+/g, ' ');
					// The fold keeps <i>/<sc> as \it/\sc, so the words are no longer a
					// contiguous substring of the raw line. Drop the markers from the
					// emitted \cd before looking for them; the words themselves still
					// have to be there, in order.
					// Closing markers first, and without eating a following space: only an
					// opening marker consumes one, so `\sc*` before ` come` must leave it
					// or the words run together as "Jesuscome".
					const plain = (l: string) =>
						l
							.replace(/\\\+?[a-z0-9]+\*/g, '')
							.replace(/\\\+?[a-z0-9]+ ?/g, '')
							.replace(/\s+/g, ' ');
					// The preface chapter is introduction material, not a chapter
					// description, so its fragment lands in an \ip. Every other one
					// belongs in a \cd, and asserting the right marker per chapter
					// keeps this from passing on a fragment that went astray.
					const marker = chapter.chapter === PREFACE_CHAPTER ? '\\ip ' : '\\cd ';
					const carrier = lines.find((l) => l.startsWith(marker) && plain(l).includes(words));
					if (!carrier) missing.push(ref);
				}
			}
			expect(missing).toEqual([]);
			// 48 before 47 fragments were folded into their chapters' summaries and the last,
			// the Tobias preface (chapter 0), was removed as a duplicate (045053b2).
			expect(carriers).toBe(0);
		}
	);

	// renderUsfm throws on an unpinned repeat, so the whole-corpus render above
	// already proves the set is no larger than the pin. This asserts it is no
	// smaller either: a pin that stops matching anything is itself a defect.
	it('repeats a verse number at exactly the pinned refs', () => {
		const repeated = new Set<string>();
		for (const meta of ALL_BOOKS) {
			const { data: book } = readJson<any>(join(ODR_DIR, `${meta.slug}.json`));
			for (const c of book.chapters) {
				const seen = new Set<number>();
				for (const v of c.verses) {
					if (seen.has(v.verse)) repeated.add(`${meta.slug} ${c.chapter}:${v.verse}`);
					seen.add(v.verse);
				}
			}
		}
		expect([...repeated].sort()).toEqual([...KNOWN_DUPLICATE_VERSE].sort());
	});

	// Every <alt> span anchors to its variant-reading <na> and reaches the reader
	// as \fq inside the footnote; none anchors to a <cr> (which would render as
	// \xq in a cross-reference note). The last three, Mark 1:2, Acts 13:33 and
	// Jude 1:11, had the variant <na> on the next words and the <cr> on the span;
	// on 2026-11-17 the 1582 scans put the variant (`…, inner margin) on the span
	// and the citation at the verse end or at its own * (Jude 1:11 "* Cain").
	// Matt 19:4 was the same defect, fixed earlier the same day.
	it('anchors no <alt> span to a <cr>', () => {
		let total = 0;
		for (const meta of ALL_BOOKS) {
			const { data: book } = readJson<any>(join(ODR_DIR, `${meta.slug}.json`));
			const usfm = renderUsfm(
				meta.slug,
				book,
				readAnnotations(meta.slug),
				{ includeAnnotations: false },
				meta.odrName
			);
			total += usfm.split('\\xq ').length - 1;
		}
		expect(total).toBe(0);
	});

	// A character marker opened while another is already open takes the nested
	// form, the same rule that governs markers inside a note. 14 body lines put
	// <sc> inside <i>, mostly the divine name inside an italic quotation, and
	// the reference grammar rejects the unnested form.
	it.each([false, true])(
		'nests a character marker opened inside another (annotations: %s)',
		(ann) => {
			const offenders: string[] = [];
			for (const meta of ALL_BOOKS) {
				const { data: book } = readJson<any>(join(ODR_DIR, `${meta.slug}.json`));
				const usfm = renderUsfm(
					meta.slug,
					book,
					readAnnotations(meta.slug),
					{ includeAnnotations: ann },
					meta.odrName
				);
				for (const line of usfm.split('\n')) {
					let inNote = 0;
					let charOpen = 0;
					for (const tok of line.match(/\\\+?[a-z0-9]+\*?/g) ?? []) {
						if (/^\\(f|ef|x)$/.test(tok)) inNote++;
						else if (/^\\(f|ef|x)\*$/.test(tok)) inNote = Math.max(0, inNote - 1);
						else if (inNote === 0 && /^\\(it|sc)$/.test(tok)) {
							if (charOpen > 0) offenders.push(`${meta.slug}: ${tok} opened inside another`);
							charOpen++;
						} else if (inNote === 0 && /^\\\+(it|sc)$/.test(tok)) charOpen++;
						else if (inNote === 0 && /^\\\+?(it|sc)\*$/.test(tok))
							charOpen = Math.max(0, charOpen - 1);
					}
				}
			}
			expect(offenders).toEqual([]);
		}
	);

	it('covers every book with a unique code', () => {
		expect(ALL_BOOKS).toHaveLength(76);
		expect(ALL_BOOKS.every((b) => BOOK_CODES[b.slug])).toBe(true);
	});
});

// The JSON counterpart of the \cd fold above. The previously published bundle
// merged these fragments into the summary and dropped their apparatus with
// them, losing 15 notes and cross-references; these numbers are what catches
// that regression if the fold is ever rewritten.
describe('the verse-0 fold in the JSON trees', () => {
	const folded = () =>
		ALL_BOOKS.map((meta) => ({
			slug: meta.slug,
			book: foldSummaryOverflow(readJson<any>(join(ODR_DIR, `${meta.slug}.json`)).data)
		}));

	it('leaves no verse 0 anywhere in verses[]', () => {
		const offenders: string[] = [];
		for (const { slug, book } of folded()) {
			for (const chapter of book.chapters) {
				if (chapter.verses.some((v: any) => v.verse === 0))
					offenders.push(`${slug} ${chapter.chapter}`);
			}
		}
		expect(offenders).toEqual([]);
	});

	// 48 fragments before 47 were folded into `summary` in the data and the Tobias preface
	// was removed (045053b2). A new one would need pins for its notes and cross-references.
	it('has no summary continuation left to carry', () => {
		const carriers = folded().flatMap(({ book }) =>
			book.chapters.filter((c: any) => c.summary_continuation)
		);
		expect(carriers).toEqual([]);
	});

	it('holds the former overflow in the summary itself, with its notes as summary notes', () => {
		const odr = (slug: string, ch: number) =>
			readJson<any>(join(ODR_DIR, `${slug}.json`)).data.chapters.find((c: any) => c.chapter === ch);
		const numbers = odr('numbers', 25);
		expect(numbers.summary).toMatch(/is commended by God, and rewarded\.$/);
		expect(numbers.verses.some((v: any) => v.verse === 0)).toBe(false);
		// Psalm 97's head note was on verse 0; it is now summary note 1.
		const psalm = odr('psalms', 97);
		expect(psalm.summary).toMatch(/his coming to judge the world\. <na>\[1\]<\/na>$/);
		expect(psalm.summary_notes).toEqual([
			{ marker: 1, text: 'The Church in all nations.\nThe 6. key.', kind: 'head' }
		]);
	});
});
