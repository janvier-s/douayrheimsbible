// scripts/export-lib.ts
// Pure helpers for turning the committed ODR corpus into the distribution
// bundle. No fs, no side effects, so tests import this without running a build
// (the same reason odr-lemma-lib.ts lives apart from its script).
//
// The corpus markup is a closed nine-tag vocabulary that does not recurse: no
// marker tag ever appears inside a note body, so the apparatus is exactly two
// levels deep and every pass here is flat.

import { ORIGINAL_SPELLING } from './export-spelling.js';

export type TagName =
	| 'i'
	| 'na'
	| 'mn'
	| 'cr'
	| 'sc'
	| 'alt'
	| 'br'
	| 'col-left'
	| 'col-right'
	| 'sup';

/** Which kind of text is being read. Decides both the legal tags and the array
 *  a marker resolves against, so it is always passed explicitly. */
export type BlockKind = 'verse' | 'summary' | 'prose';

export type Node =
	| { kind: 'text'; value: string; start: number }
	| { kind: 'tag'; name: TagName; close: boolean; content: string; start: number; length: number };

/** Raised for any condition that should stop the export rather than emit
 *  damaged output. Always carries the ref of the offending text. */
export class ExportError extends Error {
	constructor(ref: string, message: string) {
		super(`${ref}: ${message}`);
		this.name = 'ExportError';
	}
}

/** <br> is the one tag the corpus never closes. */
const VOID_TAGS: ReadonlySet<TagName> = new Set<TagName>(['br']);

/** Measured against the whole corpus: each tag appears only where listed.
 *  Enforcing this is what catches an <na>/<mn> mix-up, which would otherwise
 *  resolve every note against the wrong array and still produce output. */
export const TAGS_BY_BLOCK: Record<BlockKind, ReadonlySet<TagName>> = {
	verse: new Set<TagName>(['i', 'na', 'cr', 'sc', 'alt']),
	summary: new Set<TagName>(['i', 'na', 'sc']),
	prose: new Set<TagName>(
		ORIGINAL_SPELLING
			? ['i', 'mn', 'sc', 'br', 'col-left', 'col-right', 'sup']
			: ['i', 'mn', 'sc', 'br', 'col-left', 'col-right']
	)
};

const TAG_RE = /<(\/?)([a-zA-Z][a-zA-Z0-9-]*)>/g;

export function tokenize(text: string, block: BlockKind, ref: string): Node[] {
	const legal = TAGS_BY_BLOCK[block];
	const nodes: Node[] = [];
	const open: TagName[] = [];
	let cursor = 0;

	for (const m of text.matchAll(TAG_RE)) {
		const [raw, slash, rawName] = m;
		const name = rawName as TagName;
		const at = m.index!;

		if (!legal.has(name)) {
			throw new ExportError(
				ref,
				`<${rawName}> is not legal in a ${block} block (legal: ${[...legal].join(', ')})`
			);
		}

		if (at > cursor) nodes.push({ kind: 'text', value: text.slice(cursor, at), start: cursor });

		const close = slash === '/';
		if (VOID_TAGS.has(name)) {
			if (close) throw new ExportError(ref, `<${name}> is void and must not be closed`);
		} else if (close) {
			if (open.pop() !== name) throw new ExportError(ref, `</${name}> does not match the open tag`);
		} else {
			open.push(name);
		}

		// A marker's content is the text up to its closing tag.
		let content = '';
		if (!close && (name === 'na' || name === 'mn' || name === 'cr')) {
			const end = text.indexOf(`</${name}>`, at);
			if (end === -1) throw new ExportError(ref, `unclosed <${name}>`);
			content = text.slice(at + raw.length, end);
		}

		nodes.push({ kind: 'tag', name, close, content, start: at, length: raw.length });
		cursor = at + raw.length;
	}

	if (open.length) throw new ExportError(ref, `unclosed <${open[open.length - 1]}>`);
	if (cursor < text.length) nodes.push({ kind: 'text', value: text.slice(cursor), start: cursor });
	return nodes;
}

/** Markers come in three forms, and one tag may carry several: `(c)[1]` is two
 *  markers at one position. Parsing content as a sequence rather than a single
 *  label is what makes those 33 cases work. */
const MARKER_TOKEN_RE = /\[(\d+)\]|\((.+?)\)|(◦)/g;

export function parseMarkerTokens(content: string): string[] {
	const out: string[] = [];
	for (const m of content.matchAll(MARKER_TOKEN_RE)) out.push(m[1] ?? m[2] ?? m[3]);
	return out.length ? out : [content];
}

export interface NoteLike {
	/** Every notes array but a verse's keys on this. Number, or the string '◦'. */
	marker?: number | string;
	/** Verse notes key on this instead. A string: '1', or 'a'. */
	label?: string;
	text: string;
	/** Lectionary notes: saints'-day text from the print's Table of Epistles and Gospels. */
	table_text?: string;
	/** The whole note comes from that Table (no margin note in the print). */
	table_only?: boolean;
}

const TABLE_LABEL = 'Table of Epistles and Gospels:';

/** A note's text as exported: the printed note, then any Table text under its label. */
export function noteBody(n: NoteLike): string {
	if (n.table_only) return `${TABLE_LABEL} ${n.text}`;
	if (n.table_text) return `${n.text} ${TABLE_LABEL} ${n.table_text}`;
	return n.text;
}

export interface MarkerHit {
	token: string;
	noteIndex: number;
	/** Offset of the whole marker tag in the tagged text. */
	start: number;
	length: number;
}

export interface BindResult {
	hits: MarkerHit[];
	/** Tokens that matched no note. */
	unbound: string[];
	/** Indices of notes no marker referenced. */
	unreferenced: number[];
}

const noteKey = (n: NoteLike) => String(n.marker ?? n.label);

/**
 * Bind every marker in `text` to an entry of `notes`.
 *
 * The rule, verified against the whole corpus: the k-th occurrence of token t
 * binds to the k-th entry whose marker/label is t. A '◦' that matches no entry
 * binds instead to the next not-yet-consumed note in array order, because one
 * array can hold many notes all marked '◦' and the ring carries no number to
 * tell them apart.
 */
export function bindMarkers(
	text: string,
	notes: NoteLike[],
	block: BlockKind,
	ref: string
): BindResult {
	const markerTag = block === 'prose' ? 'mn' : 'na';
	const byToken = new Map<string, number[]>();
	notes.forEach((n, i) => {
		const k = noteKey(n);
		if (!byToken.has(k)) byToken.set(k, []);
		byToken.get(k)!.push(i);
	});

	const hits: MarkerHit[] = [];
	const unbound: string[] = [];
	const consumed = new Set<number>();
	const taken = new Map<string, number>();

	for (const node of tokenize(text, block, ref)) {
		if (node.kind !== 'tag' || node.close || node.name !== markerTag) continue;
		const full = `<${markerTag}>${node.content}</${markerTag}>`;
		for (const token of parseMarkerTokens(node.content)) {
			// A slot claimed by the ring fallback below is still on this token's
			// list (e.g. a note keyed '1' that a stray '◦' already consumed), so
			// skip past any already-consumed entries rather than trusting `taken`
			// alone. A token whose every entry is spoken for falls through to
			// unbound instead of double-binding someone else's note.
			const slots = byToken.get(token) ?? [];
			let nth = taken.get(token) ?? 0;
			while (nth < slots.length && consumed.has(slots[nth])) nth++;
			const slot = slots[nth];
			if (slot !== undefined) {
				taken.set(token, nth + 1);
				consumed.add(slot);
				hits.push({ token, noteIndex: slot, start: node.start, length: full.length });
				continue;
			}
			// A '◦' stands in for a note whose real marker never made it into the
			// text (or that isn't itself keyed '◦'). It claims the next unclaimed
			// note in array order; the `consumed` check above is what keeps that
			// claim from later being handed out a second time to a numbered token.
			if (token === '◦') {
				const next = notes.findIndex((_, i) => !consumed.has(i));
				if (next !== -1) {
					consumed.add(next);
					hits.push({ token, noteIndex: next, start: node.start, length: full.length });
					continue;
				}
			}
			unbound.push(token);
		}
	}

	const unreferenced = notes.map((_, i) => i).filter((i) => !consumed.has(i));
	return { hits, unbound, unreferenced };
}

/**
 * The names the defect inventories below are keyed by.
 *
 * A ref must name exactly one block. The obvious forms do not: a book has up
 * to three `intros`, `endMatters` and `articles` are arrays too, and a verse
 * can carry several annotations, so `matthew intro` once covered three
 * different blocks and 210 refs in all were shared. A pin written for one of
 * them silently excused the others. Array position — or the annotation's own
 * `part` — is what separates them.
 *
 * Built here so the renderer, the bundle script and the corpus test cannot
 * drift apart on the spelling.
 *
 * No ref is shared by two blocks; a repeated verse number is caught by
 * KNOWN_DUPLICATE_VERSE.
 */
export const introRef = (slug: string, i: number) => `${slug} intro[${i}]`;
export const endMatterRef = (slug: string, i: number) => `${slug} endMatter[${i}]`;
export const articleRef = (slug: string, chapter: number, i: number) =>
	`${slug} ${chapter} article[${i}]`;
export const summaryRef = (slug: string, chapter: number) => `${slug} ${chapter} summary`;
export const verseRef = (slug: string, chapter: number, verse: number) =>
	`${slug} ${chapter}:${verse}`;
export const annotationRef = (
	slug: string,
	chapter: number,
	ann: { verse: number; part?: number }
) => `${slug} ann ${chapter}:${ann.verse}${ann.part === undefined ? '' : `[${ann.part}]`}`;

/**
 * The two markers in the corpus that cannot bind, keyed per marker as
 * `${ref} marker ${token}`. Both are transcription defects in the source, not
 * forms the resolver fails to handle:
 *
 *   1-timothy 2:6        prints <na>[1]</na> twice against a single note
 *   ecclesiasticus 14:10 carries a <na>(†)</na> and has no notes array at all
 *
 * and the <na>(†)</na> editorial markers. Those point at a sidecar note in
 * odr-notes/<book>/<chapter>.json (shown in the study panel), not at the verse's
 * own notes array, so they never bind here: one per print correction, pinned below.
 *
 * Per marker, not per ref, so the pin excuses exactly the token it names: a
 * second unbindable marker added to 1-timothy 2:6 is still fatal. This matches
 * KNOWN_UNREFERENCED, which has always been per note.
 */
export const KNOWN_UNBOUND: ReadonlySet<string> = new Set([
	'ecclesiasticus 14:10 marker †',
	// editorial markers for print corrections (odr-notes sidecar), Nov 16 2026
	'1-esdras 2:50 marker †',
	'2-esdras 7:13 marker †',
	'2-esdras 7:39 marker †',
	'2-kings 13:3 marker †',
	'3-kings 10:7 marker †',
	'2-paralipomenon 33:23 marker †',
	'judges 6:22 marker †',
	'job 20:29 marker †',
	'exodus 24:4 marker †',
	'exodus 32:28 marker †',
	'jeremie 43:10 marker †',
	'1-kings 21:1 marker †',
	'isaie 24:19 marker †',
	'deuteronomy 19:5 marker †',
	'genesis 15 summary marker †'
]);

/** The 10 notes no marker references, as `${ref} note ${token}`. */
export const KNOWN_UNREFERENCED: ReadonlySet<string> = new Set([
	'1-corinthians 14 article[0] note 8',
	'acts endMatter[0] note 1',
	'matthew intro[1] note 1',
	'matthew intro[1] note 2',
	'romans ann 8:30 note 2',
	'romans ann 8:38 note 2',
	'romans ann 9:14 note ◦',
	'romans intro[1] note 1',
	'romans intro[1] note 2',
	'romans intro[1] note 3'
]);

/**
 * Annotations whose inline formatting does not balance inside a single note.
 * Now empty.
 *
 * It held `daniel ann 12:7` until 2026-12-25, when note 3 closed `</i>` and
 * note 4 opened `<i>` in both `odr/` and `odr-original/` (ledger entries
 * `daniel-12-7a1-mn3-close-italic`, `daniel-12-7a1-mn4-open-italic`). The set
 * stays as the mechanism so any future unbalanced note fails loudly.
 */
export const KNOWN_UNBALANCED: ReadonlySet<string> = new Set();

/**
 * Chapters that number two different entries the same. Now empty.
 *
 * It held `3-esdras 2:1` until 2026-11-12, when the corpus was repaired: the
 * chapter carried verse 1 twice, once as "CYRUS king of the Persians…" and once
 * as a lower-cased copy with citation residue ("2. . v. 22. 2. . v. 1. …")
 * trailing it. static/data/drc/3-esdras.json has the single entry, so the
 * second was dropped from odr/ and odr-original/. The set stays as the
 * mechanism: a repeated verse number at any ref is fatal, and a future one
 * must be listed here, with its reason, to be excused.
 */
export const KNOWN_DUPLICATE_VERSE: ReadonlySet<string> = new Set<string>();

/** Original-spelling print-apparatus markers/notes absent from modern `odr`. */
export const KNOWN_ORIGINAL_UNBOUND: ReadonlySet<string> = new Set(['esther 1 summary marker 1']);

export const KNOWN_ORIGINAL_UNREFERENCED: ReadonlySet<string> = new Set([
	'deuteronomy ann 30:11 note ◦',
	'esther 11:1 note 3',
	'esther 12:6 note 3',
	'esther 13:7 note 2',
	'esther 13:7 note 3',
	'matthew ann 16:18[2] note undefined',
	'romans 1 summary note 1'
]);

/**
 * Fail on any irregularity that is not one of the recorded pins above.
 *
 * The list is data rather than a tolerance rule on purpose. A rule that simply
 * skipped unbindable markers would absorb the next defect in silence; an exact
 * list makes a new one stop the build.
 */
export function assertOnlyKnownDefects(result: BindResult, notes: NoteLike[], ref: string): void {
	for (const token of result.unbound) {
		const entry = `${ref} marker ${token}`;
		if (!KNOWN_UNBOUND.has(entry) && !(ORIGINAL_SPELLING && KNOWN_ORIGINAL_UNBOUND.has(entry))) {
			throw new ExportError(ref, `marker ${token} binds to no note`);
		}
	}
	for (const i of result.unreferenced) {
		const entry = `${ref} note ${noteKey(notes[i])}`;
		if (
			!KNOWN_UNREFERENCED.has(entry) &&
			!(ORIGINAL_SPELLING && KNOWN_ORIGINAL_UNREFERENCED.has(entry))
		) {
			throw new ExportError(ref, `unreferenced note ${noteKey(notes[i])}`);
		}
	}
}

const MARKER_TAGS: ReadonlySet<TagName> = new Set<TagName>(['na', 'mn', 'cr']);

/** Plain prose: markers gone entirely, formatting delimiters gone but their
 *  words kept. Notes and cross-references survive as structured data in the
 *  JSON alongside, so nothing is actually lost by dropping the anchors here. */
export function stripMarkup(text: string, block: BlockKind, ref: string): string {
	let out = '';
	let skipUntilClose: TagName | null = null;

	for (const node of tokenize(text, block, ref)) {
		if (node.kind === 'tag') {
			if (skipUntilClose) {
				if (node.close && node.name === skipUntilClose) skipUntilClose = null;
				continue;
			}
			if (!node.close && MARKER_TAGS.has(node.name)) {
				skipUntilClose = node.name;
				continue;
			}
			if (node.name === 'br') out += '\n';
			continue;
		}
		if (!skipUntilClose) out += node.value;
	}

	// Removing a marker leaves the space on either side of it.
	return out.replace(/[ \t]{2,}/g, ' ').trim();
}

export interface BookCode {
	/** USFM 3.0 book identifier, for \id. */
	usfm: string;
	/** Paratext's number for that identifier. Recorded in the manifest only. */
	paratext: string;
	/** Position in the ODR canon, 1-76. Drives the filename prefix. */
	ordinal: number;
}

/**
 * Every slug in books.ts, in ODR canonical order.
 *
 * Filenames use `ordinal`, not `paratext`, because Paratext numbers the
 * deuterocanon from 68 up and would sort Tobias after Revelation. The ODR
 * prints them among the OT, and a bundle named for the ODR should list them
 * that way.
 *
 * Where the ODR ships a composite that USFM also publishes split, the
 * composite code wins: ESG not EST (Esther has the Greek additions as ch.
 * 11-16), DAG not DAN (Daniel has Susanna and Bel as ch. 13-14), BAR with the
 * Letter of Jeremiah as ch. 6 rather than a separate LJE, and 2ES not
 * EZA+5EZ+6EZ. Splitting would invent a structure the source does not have.
 */
export const BOOK_CODES: Readonly<Record<string, BookCode>> = {
	genesis: { usfm: 'GEN', paratext: '01', ordinal: 1 },
	exodus: { usfm: 'EXO', paratext: '02', ordinal: 2 },
	leviticus: { usfm: 'LEV', paratext: '03', ordinal: 3 },
	numbers: { usfm: 'NUM', paratext: '04', ordinal: 4 },
	deuteronomy: { usfm: 'DEU', paratext: '05', ordinal: 5 },
	josue: { usfm: 'JOS', paratext: '06', ordinal: 6 },
	judges: { usfm: 'JDG', paratext: '07', ordinal: 7 },
	ruth: { usfm: 'RUT', paratext: '08', ordinal: 8 },
	'1-kings': { usfm: '1SA', paratext: '09', ordinal: 9 },
	'2-kings': { usfm: '2SA', paratext: '10', ordinal: 10 },
	'3-kings': { usfm: '1KI', paratext: '11', ordinal: 11 },
	'4-kings': { usfm: '2KI', paratext: '12', ordinal: 12 },
	'1-paralipomenon': { usfm: '1CH', paratext: '13', ordinal: 13 },
	'2-paralipomenon': { usfm: '2CH', paratext: '14', ordinal: 14 },
	'1-esdras': { usfm: 'EZR', paratext: '15', ordinal: 15 },
	'2-esdras': { usfm: 'NEH', paratext: '16', ordinal: 16 },
	tobias: { usfm: 'TOB', paratext: '68', ordinal: 17 },
	judith: { usfm: 'JDT', paratext: '69', ordinal: 18 },
	esther: { usfm: 'ESG', paratext: '70', ordinal: 19 },
	'1-machabees': { usfm: '1MA', paratext: '78', ordinal: 20 },
	'2-machabees': { usfm: '2MA', paratext: '79', ordinal: 21 },
	job: { usfm: 'JOB', paratext: '18', ordinal: 22 },
	psalms: { usfm: 'PSA', paratext: '19', ordinal: 23 },
	proverbs: { usfm: 'PRO', paratext: '20', ordinal: 24 },
	ecclesiastes: { usfm: 'ECC', paratext: '21', ordinal: 25 },
	'canticle-of-canticles': { usfm: 'SNG', paratext: '22', ordinal: 26 },
	wisdom: { usfm: 'WIS', paratext: '71', ordinal: 27 },
	ecclesiasticus: { usfm: 'SIR', paratext: '72', ordinal: 28 },
	isaie: { usfm: 'ISA', paratext: '23', ordinal: 29 },
	jeremie: { usfm: 'JER', paratext: '24', ordinal: 30 },
	lamentations: { usfm: 'LAM', paratext: '25', ordinal: 31 },
	baruch: { usfm: 'BAR', paratext: '73', ordinal: 32 },
	ezechiel: { usfm: 'EZK', paratext: '26', ordinal: 33 },
	daniel: { usfm: 'DAG', paratext: '27', ordinal: 34 },
	osee: { usfm: 'HOS', paratext: '28', ordinal: 35 },
	joel: { usfm: 'JOL', paratext: '29', ordinal: 36 },
	amos: { usfm: 'AMO', paratext: '30', ordinal: 37 },
	abdias: { usfm: 'OBA', paratext: '31', ordinal: 38 },
	jonas: { usfm: 'JON', paratext: '32', ordinal: 39 },
	micheas: { usfm: 'MIC', paratext: '33', ordinal: 40 },
	nahum: { usfm: 'NAM', paratext: '34', ordinal: 41 },
	habacuc: { usfm: 'HAB', paratext: '35', ordinal: 42 },
	sophonias: { usfm: 'ZEP', paratext: '36', ordinal: 43 },
	aggeus: { usfm: 'HAG', paratext: '37', ordinal: 44 },
	zacharias: { usfm: 'ZEC', paratext: '38', ordinal: 45 },
	malachie: { usfm: 'MAL', paratext: '39', ordinal: 46 },
	'prayer-of-manasses': { usfm: 'MAN', paratext: '84', ordinal: 47 },
	'3-esdras': { usfm: '1ES', paratext: '82', ordinal: 48 },
	'4-esdras': { usfm: '2ES', paratext: '83', ordinal: 49 },
	matthew: { usfm: 'MAT', paratext: '41', ordinal: 50 },
	mark: { usfm: 'MRK', paratext: '42', ordinal: 51 },
	luke: { usfm: 'LUK', paratext: '43', ordinal: 52 },
	john: { usfm: 'JHN', paratext: '44', ordinal: 53 },
	acts: { usfm: 'ACT', paratext: '45', ordinal: 54 },
	romans: { usfm: 'ROM', paratext: '46', ordinal: 55 },
	'1-corinthians': { usfm: '1CO', paratext: '47', ordinal: 56 },
	'2-corinthians': { usfm: '2CO', paratext: '48', ordinal: 57 },
	galatians: { usfm: 'GAL', paratext: '49', ordinal: 58 },
	ephesians: { usfm: 'EPH', paratext: '50', ordinal: 59 },
	philippians: { usfm: 'PHP', paratext: '51', ordinal: 60 },
	colossians: { usfm: 'COL', paratext: '52', ordinal: 61 },
	'1-thessalonians': { usfm: '1TH', paratext: '53', ordinal: 62 },
	'2-thessalonians': { usfm: '2TH', paratext: '54', ordinal: 63 },
	'1-timothy': { usfm: '1TI', paratext: '55', ordinal: 64 },
	'2-timothy': { usfm: '2TI', paratext: '56', ordinal: 65 },
	titus: { usfm: 'TIT', paratext: '57', ordinal: 66 },
	philemon: { usfm: 'PHM', paratext: '58', ordinal: 67 },
	hebrews: { usfm: 'HEB', paratext: '59', ordinal: 68 },
	james: { usfm: 'JAS', paratext: '60', ordinal: 69 },
	'1-peter': { usfm: '1PE', paratext: '61', ordinal: 70 },
	'2-peter': { usfm: '2PE', paratext: '62', ordinal: 71 },
	'1-john': { usfm: '1JN', paratext: '63', ordinal: 72 },
	'2-john': { usfm: '2JN', paratext: '64', ordinal: 73 },
	'3-john': { usfm: '3JN', paratext: '65', ordinal: 74 },
	jude: { usfm: 'JUD', paratext: '66', ordinal: 75 },
	apocalypse: { usfm: 'REV', paratext: '67', ordinal: 76 }
};

export function bookCode(slug: string): BookCode {
	const code = BOOK_CODES[slug];
	if (!code) throw new ExportError(slug, 'no USFM book code for this slug');
	return code;
}

export function usfmFilename(slug: string): string {
	const { usfm, ordinal } = bookCode(slug);
	return `${String(ordinal).padStart(2, '0')}-${usfm}.usfm`;
}

export interface Verse {
	verse: number;
	text: string;
	notes?: NoteLike[];
	cross_refs?: Array<{ text: string; source?: string }>;
	has_annotation?: boolean;
	lemmas?: Array<[number, number, number]>;
}

const CHAR_MARKERS: Partial<Record<TagName, string>> = { i: 'it', sc: 'sc' };

/**
 * A character marker, opening or closing.
 *
 * `nested` emits the `\+` form, which USFM 3 requires for a character marker
 * used inside an existing character environment - a note body is one, so
 * everything inside \f/\ef/\x nests and body text does not.
 * See https://ubsicap.github.io/usfm/characters/nesting.html
 */
function charMarker(name: string, close: boolean, nested: boolean): string {
	const prefix = nested ? '\\+' : '\\';
	return close ? `${prefix}${name}*` : `${prefix}${name} `;
}

/**
 * Collapses every run of whitespace to one space.
 *
 * Only for values of markers whose content must stay on one line (\h, \toc1-3,
 * \mt1, \cd, \v): the corpus has literal newlines inside them, and a USFM line
 * that does not start with a backslash is unparseable. Deliberately NOT applied
 * inside stripMarkup, whose `\n` for <br> is what renderProse splits \ip on.
 */
const oneLine = (text: string): string => text.replace(/\s+/g, ' ').trim();

/**
 * Emits character markers, tracking how many are already open so one opened
 * inside another takes the nested form. USFM 3 wants \+sc inside an open \it
 * exactly as it wants \+it inside a note: 14 body lines nest <sc> within <i>,
 * mostly the divine name inside an italic quotation.
 */
function charMarkerStack(insideNote: boolean) {
	let open = 0;
	return (name: string, close: boolean): string => {
		if (close) {
			open = Math.max(0, open - 1);
			return charMarker(name, true, insideNote || open > 0);
		}
		const nested = insideNote || open > 0;
		open++;
		return charMarker(name, false, nested);
	};
}

/**
 * Drops a closing tag with no matching opener and appends closers for any tag
 * still open at the end, leaving everything else byte for byte as it was.
 * Void tags (<br>) are not tracked. Exists only for KNOWN_UNBALANCED refs; the
 * text is otherwise left to fail tokenize()'s strict balance check.
 */
export function balanceInline(text: string): string {
	const open: TagName[] = [];
	let out = '';
	let cursor = 0;

	for (const m of text.matchAll(TAG_RE)) {
		const [raw, slash, rawName] = m;
		const name = rawName as TagName;
		const at = m.index!;
		out += text.slice(cursor, at);
		cursor = at + raw.length;

		if (VOID_TAGS.has(name)) {
			out += raw;
			continue;
		}
		if (slash === '/') {
			if (open.length && open[open.length - 1] === name) {
				open.pop();
				out += raw;
			}
			// else: orphaned closer, dropped
		} else {
			open.push(name);
			out += raw;
		}
	}
	out += text.slice(cursor);
	for (let i = open.length - 1; i >= 0; i--) out += `</${open[i]}>`;
	return out;
}

/**
 * Inline formatting only. Used for note bodies, where markers never occur.
 *
 * `nested` is always true at every call site today - every one places the
 * result inside a \f or \ef - but it stays explicit so a body-text caller
 * cannot silently inherit the wrong form.
 */
function renderInline(text: string, block: BlockKind, ref: string, nested: boolean): string {
	const source = KNOWN_UNBALANCED.has(ref) ? balanceInline(text) : text;
	let out = '';
	for (const node of tokenize(source, block, ref)) {
		if (node.kind === 'text') {
			out += node.value;
		} else if (CHAR_MARKERS[node.name]) {
			out += charMarker(CHAR_MARKERS[node.name]!, node.close, nested);
		} else if (node.name === 'br') {
			out += '\n';
		}
	}
	return out;
}
/**
 * Every cross_ref must be anchored by a <cr> marker, except the ones added
 * from Sancta Clara Press (`source: 'sancta'`). Those are supplementary: they
 * sit after the printed references, mostly with no marker of their own (216
 * verses), and the study panel lists them by index. An unanchored one has no
 * place in the text, so the export leaves it out rather than inventing one.
 */
export function assertRefsConsumed(
	refs: Array<{ text: string; source?: string }>,
	consumed: number,
	ref: string
): void {
	const missing = refs.slice(consumed).filter((r) => r.source !== 'sancta');
	if (missing.length) {
		throw new ExportError(ref, `${missing.length} cross_refs with no marker`);
	}
}

/**
 * One verse as USFM.
 *
 * <alt> marks the span a marginal variant applies to. USFM has no body-text
 * marker for that, and needs none: \fq inside the note is exactly "the words
 * this note is about". So the span stays plain in the body and is repeated as
 * \fq in its footnote, which is the idiomatic form. Where the span anchors to
 * a <cr> instead, the same words go in as \xq, the cross-reference note's
 * equivalent element.
 * See https://ubsicap.github.io/usfm/notes_basic/xrefs.html
 */
export function renderVerse(
	verse: Verse,
	chapter: number,
	ref: string,
	/** What follows `\v`. Defaults to the verse number; the caller overrides it
	 *  only to add a segment letter for a pinned duplicate. */
	label: string = String(verse.verse)
): string {
	const notes = verse.notes ?? [];
	const refs = verse.cross_refs ?? [];
	const bound = bindMarkers(verse.text, notes, 'verse', ref);
	assertOnlyKnownDefects(bound, notes, ref);

	// Keyed by offset, and a list because one tag may carry several tokens:
	// `<na>(c)[1]</na>` is two markers at one position, so both notes print.
	const notesAt = new Map<number, MarkerHit[]>();
	for (const hit of bound.hits) {
		if (!notesAt.has(hit.start)) notesAt.set(hit.start, []);
		notesAt.get(hit.start)!.push(hit);
	}
	const altFor = new Map<number, string>(); // marker offset -> alt words
	const nodes = tokenize(verse.text, 'verse', ref);

	// Pair each <alt> with the nearest marker on either side.
	for (let i = 0; i < nodes.length; i++) {
		const n = nodes[i];
		if (n.kind !== 'tag' || n.close || n.name !== 'alt') continue;
		let words = '';
		for (let j = i + 1; j < nodes.length; j++) {
			const m = nodes[j];
			if (m.kind === 'tag' && m.close && m.name === 'alt') break;
			if (m.kind === 'text') words += m.value;
		}
		const before = nodes
			.slice(0, i)
			.reverse()
			.find((m) => m.kind === 'tag' && !m.close && m.name !== 'alt');
		const after = nodes
			.slice(i)
			.find((m) => m.kind === 'tag' && !m.close && (m.name === 'na' || m.name === 'cr'));
		const anchor =
			before?.kind === 'tag' && (before.name === 'na' || before.name === 'cr') ? before : after;
		if (anchor?.kind === 'tag') altFor.set(anchor.start, words.trim());
	}

	let out = `\\v ${label} `;
	let crossRefIndex = 0;
	const emitChar = charMarkerStack(false);
	let skipUntilClose: TagName | null = null;

	for (const node of nodes) {
		if (node.kind === 'text') {
			if (!skipUntilClose) out += node.value;
			continue;
		}
		if (skipUntilClose) {
			if (node.close && node.name === skipUntilClose) skipUntilClose = null;
			continue;
		}
		if (node.close) {
			// Body text, outside any character environment: no \+ prefix.
			if (CHAR_MARKERS[node.name]) out += emitChar(CHAR_MARKERS[node.name]!, true);
			continue;
		}
		if (CHAR_MARKERS[node.name]) {
			out += emitChar(CHAR_MARKERS[node.name]!, false);
		} else if (node.name === 'na') {
			skipUntilClose = 'na';
			const alt = altFor.get(node.start);
			// Empty when the marker is one of the pinned defects, in which case
			// it prints nothing rather than a dangling \f.
			for (const hit of notesAt.get(node.start) ?? []) {
				const body = renderInline(noteBody(notes[hit.noteIndex]), 'verse', ref, true);
				const fq = alt ? `\\fq ${alt} ` : '';
				out += `\\f ${hit.token} \\fr ${chapter}.${verse.verse} ${fq}\\ft ${body}\\f*`;
			}
		} else if (node.name === 'cr') {
			skipUntilClose = 'cr';
			const target = refs[crossRefIndex++];
			if (!target) throw new ExportError(ref, 'cross-reference marker with no cross_refs entry');
			// \xq is the cross-reference note's own "the words this note is
			// about", the counterpart of \fq in a footnote. Four <alt> spans
			// anchor to a <cr> rather than an <na> (matthew 19:4, mark 1:2,
			// acts 13:33, jude 1:11) and would otherwise be computed and dropped.
			const alt = altFor.get(node.start);
			const xq = alt ? `\\xq ${alt} ` : '';
			out += `\\x - ${xq}\\xt ${target.text}\\x*`;
		}
		// <alt> delimiters themselves emit nothing; their words fall through as text.
	}

	assertRefsConsumed(refs, crossRefIndex, ref);
	// oneLine, not just a space squeeze: 5 verse notes carry a literal newline,
	// and the `verse` block kind permits no <br>, so no real break is lost.
	return oneLine(out);
}

export interface Annotation {
	verse: number;
	part?: number;
	title?: string | null;
	text: string;
	notes?: NoteLike[];
}

const SUPERSCRIPTS = '⁰¹²³⁴⁵⁶⁷⁸⁹';
const superscript = (n: number) =>
	String(n)
		.split('')
		.map((d) => SUPERSCRIPTS[Number(d)])
		.join('');

/**
 * One annotation as an \ef study note.
 *
 * USFM notes cannot nest: the spec allows nested character markers via the \+
 * prefix, but there is no legal way to put an \f or \ef inside another. The
 * corpus nonetheless has two levels of apparatus, so the sub-notes are
 * flattened explicitly rather than misrepresented — each marker becomes a
 * superscript where it stood, and the notes follow as a trailing \fq/\ft run
 * inside the same \ef. Position, text, and association survive; structural
 * containment does not.
 *
 * The superscript comes from the note's ordinal within the annotation, not
 * from the marker token, because a '◦' carries no number to render.
 */
export function renderAnnotation(ann: Annotation, chapter: number, ref: string): string {
	const notes = ann.notes ?? [];
	const bound = bindMarkers(ann.text, notes, 'prose', ref);
	assertOnlyKnownDefects(bound, notes, ref);

	// A list per offset, since one tag may carry several tokens.
	const ordinalsAt = new Map<number, number[]>();
	bound.hits.forEach((hit, i) => {
		if (!ordinalsAt.has(hit.start)) ordinalsAt.set(hit.start, []);
		ordinalsAt.get(hit.start)!.push(i + 1);
	});

	let body = '';
	let skip = false;
	for (const node of tokenize(ann.text, 'prose', ref)) {
		if (node.kind === 'text') {
			if (!skip) body += node.value;
			continue;
		}
		if (skip) {
			if (node.close && node.name === 'mn') skip = false;
			continue;
		}
		if (node.name === 'mn' && !node.close) {
			skip = true;
			for (const ordinal of ordinalsAt.get(node.start) ?? []) body += superscript(ordinal);
		} else if (CHAR_MARKERS[node.name]) {
			// The whole body sits inside \ef, so these nest.
			body += charMarker(CHAR_MARKERS[node.name]!, node.close, true);
		} else if (node.name === 'br') {
			body += ' ';
		}
		// <col-left>/<col-right> collapse: USFM has no column model inside a note.
	}

	// Paragraph breaks cannot survive inside a note either.
	body = body
		.replace(/\n+/g, ' ')
		.replace(/[ \t]{2,}/g, ' ')
		.trim();

	const parts = [`\\ef - \\fr ${chapter}.${ann.verse}`];
	if (ann.title) parts.push(`\\fq ${ann.title}`);
	parts.push(`\\ft ${body}`);

	const trailing = bound.hits.map((hit, i) => {
		const text = renderInline(noteBody(notes[hit.noteIndex]), 'prose', ref, true);
		return `\\fq ${superscript(i + 1)} \\ft ${text}`;
	});

	return `${[...parts, ...trailing].join(' ')}\\ef*`;
}

export interface Prose {
	title?: string;
	text: string;
	notes?: NoteLike[];
}

export interface Chapter {
	chapter: number;
	verses: Verse[];
	summary?: string;
	summary_notes?: NoteLike[];
	articles?: Prose[];
}

export interface Book {
	book: string;
	book_title?: string;
	short_title?: string;
	intros?: Prose[];
	endMatters?: Prose[];
	chapters: Chapter[];
}

/**
 * An intro, article, or end-matter block.
 *
 * Paragraphs are real \ip here rather than collapsing, because unlike a note
 * body this is ordinary body text. Its <mn> markers become \f footnotes; they
 * cannot be passed through renderInline, which would drop the delimiters and
 * leave the marker's content ('[1]') sitting in the prose as literal text.
 */
function renderProse(block: Prose, ref: string, inChapter = false): string[] {
	const notes = block.notes ?? [];
	const bound = bindMarkers(block.text, notes, 'prose', ref);
	assertOnlyKnownDefects(bound, notes, ref);

	const notesAt = new Map<number, MarkerHit[]>();
	for (const hit of bound.hits) {
		if (!notesAt.has(hit.start)) notesAt.set(hit.start, []);
		notesAt.get(hit.start)!.push(hit);
	}

	let flat = '';
	const emitChar = charMarkerStack(false);
	let skip = false;
	for (const node of tokenize(block.text, 'prose', ref)) {
		if (node.kind === 'text') {
			if (!skip) flat += node.value;
			continue;
		}
		if (skip) {
			if (node.close && node.name === 'mn') skip = false;
			continue;
		}
		if (node.name === 'mn' && !node.close) {
			skip = true;
			for (const hit of notesAt.get(node.start) ?? []) {
				flat += `\\f - \\ft ${renderInline(noteBody(notes[hit.noteIndex]), 'prose', ref, true)}\\f*`;
			}
		} else if (CHAR_MARKERS[node.name]) {
			// Body text of an \ip paragraph, outside any character environment.
			flat += emitChar(CHAR_MARKERS[node.name]!, node.close);
		} else if (node.name === 'br') {
			flat += '\n';
		}
		// <col-left>/<col-right> have no USFM column model; their text runs on.
	}

	const lines: string[] = [];
	// \is is an introduction marker: _chapterContent admits \ip but not \is, so a
	// title after a \c has to be a section heading instead. \ip itself is legal
	// in both positions and stays as it is.
	if (block.title) lines.push(`\\${inChapter ? 's1' : 'is'} ${block.title}`);
	for (const para of flat.split(/\n+/).map((p) => p.trim())) {
		if (para) lines.push(`\\ip ${para}`);
	}
	return lines;
}

/**
 * The verse number the corpus uses for a summary that ran past its field.
 *
 * 49 chapters across 27 books store the tail of an over-long chapter summary
 * as a verse numbered 0 — `numbers 25` keeps "by God, and rewarded." there,
 * the end of the sentence its `summary` begins. USFM verse numbers start at 1
 * and the text is not scripture, so nothing here may emit it as a verse.
 */
export const SUMMARY_OVERFLOW_VERSE = 0;

/** Tobias alone carries a chapter 0, and it holds the book's preface rather
 *  than scripture. USFM chapters start at 1, so it goes out as introduction
 *  paragraphs ahead of \c 1 instead of as a chapter of its own. */
export const PREFACE_CHAPTER = 0;

/** Verse-segment letters, from the second entry sharing a number. */
const SEGMENTS = 'bcdefghijklmnopqrstuvwxyz';

/**
 * A verse-0 fragment as \cd material: the words, then its apparatus.
 *
 * The fragment is tagged as a verse, not a summary (`acts 7` puts <sc>Jesus</sc>
 * in one, which the summary vocabulary forbids), so it tokenizes as `verse`.
 * Its notes and cross-references travel with it in marker order, trailing the
 * text rather than sitting at their markers, because \cd is one line. 10 of
 * the 49 carry notes and one, the Tobias preface, carries cross-references.
 *
 * A cross-reference leaves as a standalone `\xt …\xt*`, not the `\x …\x*`
 * note a verse gets. The USFM 3 content model for \cd is
 * `repeat1(choice(text, _characterMarker, fig, xt_standalone))`: it admits the
 * standalone form and not the note, and unlike \f there is no \x alternative
 * in _chapterContent to recover on, so an \x here is a hard parse error.
 * See https://ubsicap.github.io/usfm/notes_basic/xrefs.html#xt
 */
function renderVerseInline(verse: Verse, ref: string): string {
	const notes = verse.notes ?? [];
	const refs = verse.cross_refs ?? [];
	const bound = bindMarkers(verse.text, notes, 'verse', ref);
	assertOnlyKnownDefects(bound, notes, ref);

	const notesAt = new Map<number, MarkerHit[]>();
	for (const hit of bound.hits) {
		if (!notesAt.has(hit.start)) notesAt.set(hit.start, []);
		notesAt.get(hit.start)!.push(hit);
	}

	// Walks the nodes rather than calling stripMarkup, which would discard the
	// formatting: 34 of the 49 fragments carry <i> or <sc>, and acts 7 ends
	// `<i>he commending his soul to <sc>Jesus</sc>…</i>`. \cd admits
	// _characterMarker, so the emphasis survives the fold.
	let body = '';
	let trailer = '';
	let crossRefIndex = 0;
	const emitChar = charMarkerStack(false);
	let skipUntilClose: TagName | null = null;

	for (const node of tokenize(verse.text, 'verse', ref)) {
		if (node.kind === 'text') {
			if (!skipUntilClose) body += node.value;
			continue;
		}
		if (skipUntilClose) {
			if (node.close && node.name === skipUntilClose) skipUntilClose = null;
			continue;
		}
		if (node.close) {
			// A \cd body is not a character environment, so these stay bare.
			if (CHAR_MARKERS[node.name]) body += emitChar(CHAR_MARKERS[node.name]!, true);
			continue;
		}
		if (CHAR_MARKERS[node.name]) {
			body += emitChar(CHAR_MARKERS[node.name]!, false);
		} else if (node.name === 'na') {
			skipUntilClose = 'na';
			for (const hit of notesAt.get(node.start) ?? []) {
				trailer += ` \\f - \\ft ${renderInline(noteBody(notes[hit.noteIndex]), 'verse', ref, true)}\\f*`;
			}
		} else if (node.name === 'cr') {
			skipUntilClose = 'cr';
			const target = refs[crossRefIndex++];
			if (!target) throw new ExportError(ref, 'cross-reference marker with no cross_refs entry');
			trailer += ` \\xt ${target.text}\\xt*`;
		}
	}
	assertRefsConsumed(refs, crossRefIndex, ref);
	return body + trailer;
}

export function renderUsfm(
	slug: string,
	book: Book,
	annotations: Map<number, Annotation[]>,
	opts: { includeAnnotations: boolean },
	fallbackTitle: string
): string {
	const { usfm } = bookCode(slug);
	// The three appendix books carry no book_title/short_title, so the caller
	// supplies odrName from books.ts. USFM requires \h and \mt1.
	// 34 book_title values carry a literal newline; \h/\toc/\mt1 are single-line.
	const long = oneLine(book.book_title ?? fallbackTitle);
	const short = oneLine(book.short_title ?? book.book ?? fallbackTitle);

	const lines: string[] = [
		`\\id ${usfm} Original Douay-Rheims (1582/1610)`,
		'\\usfm 3.0',
		'\\ide UTF-8',
		`\\h ${short}`,
		`\\toc1 ${long}`,
		`\\toc2 ${short}`,
		`\\toc3 ${usfm}`,
		`\\mt1 ${long}`
	];

	for (const [i, intro] of (book.intros ?? []).entries()) {
		lines.push(...renderProse(intro, introRef(slug, i)));
	}

	for (const chapter of book.chapters) {
		if (chapter.chapter !== PREFACE_CHAPTER) continue;
		for (const verse of chapter.verses) {
			const text = renderVerseInline(verse, verseRef(slug, chapter.chapter, verse.verse));
			if (text.trim()) lines.push(`\\ip ${oneLine(text)}`);
		}
	}

	for (const chapter of book.chapters) {
		if (chapter.chapter === PREFACE_CHAPTER) continue;
		lines.push(`\\c ${chapter.chapter}`);

		// The chapter description is the summary plus whatever the corpus spilled
		// into a verse numbered 0; either half may be absent.
		const cd: string[] = [];

		if (chapter.summary) {
			const ref = summaryRef(slug, chapter.chapter);
			const notes = chapter.summary_notes ?? [];
			const bound = bindMarkers(chapter.summary, notes, 'summary', ref);
			assertOnlyKnownDefects(bound, notes, ref);
			// \cd is a single-line chapter description, so its notes trail the
			// text rather than sitting at their markers. Marker position is the
			// one thing that does not survive here; the JSON keeps it.
			let text = stripMarkup(chapter.summary, 'summary', ref);
			for (const hit of bound.hits) {
				text += ` \\f - \\ft ${renderInline(noteBody(notes[hit.noteIndex]), 'prose', ref, true)}\\f*`;
			}
			cd.push(text);
		}

		const overflow = chapter.verses.find((v) => v.verse === SUMMARY_OVERFLOW_VERSE);
		if (overflow) {
			cd.push(renderVerseInline(overflow, verseRef(slug, chapter.chapter, SUMMARY_OVERFLOW_VERSE)));
		}

		// 113 summaries and their notes carry literal newlines; \cd is one line.
		if (cd.length) lines.push(`\\cd ${oneLine(cd.join(' '))}`);

		for (const [i, article] of (chapter.articles ?? []).entries()) {
			lines.push(...renderProse(article, articleRef(slug, chapter.chapter, i), true));
		}

		const byVerse = new Map<number, Annotation[]>();
		if (opts.includeAnnotations) {
			for (const ann of annotations.get(chapter.chapter) ?? []) {
				if (!byVerse.has(ann.verse)) byVerse.set(ann.verse, []);
				byVerse.get(ann.verse)!.push(ann);
			}
		}

		lines.push('\\p');
		const seen = new Map<number, number>();
		for (const verse of chapter.verses) {
			// Folded into \cd above: it is a summary tail, not scripture.
			if (verse.verse === SUMMARY_OVERFLOW_VERSE) continue;
			const ref = verseRef(slug, chapter.chapter, verse.verse);
			const nth = (seen.get(verse.verse) ?? 0) + 1;
			seen.set(verse.verse, nth);
			if (nth > 1 && !KNOWN_DUPLICATE_VERSE.has(ref)) {
				throw new ExportError(ref, `verse ${verse.verse} appears ${nth} times in this chapter`);
			}
			// Segment letters run b, c, … from the second entry. See
			// KNOWN_DUPLICATE_VERSE: this records a corpus defect, not an
			// editorial reading of the text.
			const label = nth === 1 ? String(verse.verse) : `${verse.verse}${SEGMENTS[nth - 2]}`;
			let line = renderVerse(verse, chapter.chapter, ref, label);
			for (const ann of byVerse.get(verse.verse) ?? []) {
				line += ` ${renderAnnotation(ann, chapter.chapter, annotationRef(slug, chapter.chapter, ann))}`;
			}
			lines.push(line);
		}
	}

	for (const [i, end] of (book.endMatters ?? []).entries()) {
		lines.push(...renderProse(end, endMatterRef(slug, i), true));
	}

	return `${lines.join('\n')}\n`;
}

/**
 * Refuses an output directory that the build would then delete recursively.
 *
 * The build's first act is `rmSync(OUT, { recursive: true, force: true })`, so
 * a mistyped `--out` is destructive with no confirmation: `--out .` from the
 * repo root removes the repo, `--out /` removes the filesystem. Pure string
 * logic on already-resolved absolute paths, so it lives here and is tested.
 *
 * Rejects: a missing or empty value, a non-absolute path, the filesystem root,
 * the home directory, the repo root, and any ancestor of the repo root (which
 * is what catches `..` and `/Users`).
 */
export function assertSafeOutDir(out: string | undefined, root: string, home: string): void {
	const ref = 'export --out';
	if (!out || !out.trim()) throw new ExportError(ref, 'no output directory given');
	if (!out.startsWith('/')) throw new ExportError(ref, `must be an absolute path, got ${out}`);

	const trim = (p: string) => (p.length > 1 && p.endsWith('/') ? p.slice(0, -1) : p);
	const o = trim(out);
	const r = trim(root);
	const h = trim(home);

	if (o === '/') throw new ExportError(ref, 'refusing to delete the filesystem root');
	if (o === h) throw new ExportError(ref, 'refusing to delete the home directory');
	if (o === r) throw new ExportError(ref, 'refusing to delete the repository root');
	if (r === o || r.startsWith(`${o}/`))
		throw new ExportError(ref, `refusing to delete ${o}, which contains the repository`);
}

/** The fragment a chapter summary overran into, kept beside the summary it
 *  completes rather than inside `verses[]`. */
export interface SummaryContinuation {
	text: string;
	notes?: unknown[];
	cross_refs?: unknown[];
}

/** Chapter keys in the order the JSON trees present them, so the folded
 *  continuation lands next to the summary it belongs to rather than after
 *  `articles`. Any key not listed keeps its original position after these. */
const CHAPTER_KEY_ORDER = ['chapter', 'verses', 'summary', 'summary_notes', 'summary_continuation'];

/**
 * Folds each verse-0 fragment into the summary it completes.
 *
 * 49 chapters number a fragment `verse: 0`. It is never scripture: it is the
 * tail of a chapter summary that ran past its field. Leaving it in `verses[]`
 * makes every consumer that iterates verses render editorial matter as a verse,
 * and leaves 12 chapters looking summary-less when the fragment *is* their
 * whole summary.
 *
 * The text joins the summary. The fragment also keeps its own entry, because
 * 10 fragments carry a note and the Tobias preface carries five
 * cross-references: merging the words alone would drop 15 pieces of apparatus,
 * which is what the previously published bundle did. Keeping the fragment
 * beside the summary also preserves the seam, so a consumer can still tell
 * which words overran.
 *
 * The apparatus is not converted. Verse notes key on `label` and summary notes
 * on `marker`; moving one into the other would risk binding a fragment's note
 * to an unrelated summary note of the same token.
 *
 * Returns a new book. The caller's copy is untouched, because the USFM render
 * folds these fragments into `\cd` itself and needs them where they are.
 */
export function foldSummaryOverflow<T extends { chapters: Record<string, unknown>[] }>(book: T): T {
	const out = structuredClone(book);

	for (const chapter of out.chapters) {
		const verses = chapter.verses as Record<string, unknown>[] | undefined;
		const fragment = verses?.find((v) => v.verse === SUMMARY_OVERFLOW_VERSE);
		if (!fragment) continue;

		chapter.verses = verses!.filter((v) => v !== fragment);

		const text = String(fragment.text ?? '');
		const summary = chapter.summary ? String(chapter.summary) : '';
		chapter.summary = summary ? `${summary} ${text}` : text;

		const continuation: SummaryContinuation = { text };
		if (Array.isArray(fragment.notes) && fragment.notes.length) continuation.notes = fragment.notes;
		if (Array.isArray(fragment.cross_refs) && fragment.cross_refs.length)
			continuation.cross_refs = fragment.cross_refs;
		chapter.summary_continuation = continuation;

		const ordered: Record<string, unknown> = {};
		for (const key of CHAPTER_KEY_ORDER) if (key in chapter) ordered[key] = chapter[key];
		for (const key of Object.keys(chapter)) if (!(key in ordered)) ordered[key] = chapter[key];
		for (const key of Object.keys(chapter)) delete chapter[key];
		Object.assign(chapter, ordered);
	}

	return out;
}
