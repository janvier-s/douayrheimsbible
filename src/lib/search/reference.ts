import { parseOsis, type OsisRange } from './osis';
import { bcv_parser } from 'bible-passage-reference-parser/esm/bcv_parser.js';
import * as lang from 'bible-passage-reference-parser/esm/lang/en.js';

const parser = new bcv_parser(lang);

const NORMALISE: [RegExp, string][] = [
	[/\bJosue\b/gi, 'Joshua'],
	[/\b(?:Isaie|Isaias|Esaias|Esaie)\b/gi, 'Isaiah'],
	[/\b(?:Jeremie|Jeremias)\b/gi, 'Jeremiah'],
	[/\bEzechiel\b/gi, 'Ezekiel'],
	[/\bOsee\b/gi, 'Hosea'],
	[/\bAbdias\b/gi, 'Obadiah'],
	[/\bJonas\b/gi, 'Jonah'],
	[/\bMicheas\b/gi, 'Micah'],
	[/\bHabacuc\b/gi, 'Habakkuk'],
	[/\bSophonias\b/gi, 'Zephaniah'],
	[/\bAggeus\b/gi, 'Haggai'],
	[/\bZacharias\b/gi, 'Zechariah'],
	[/\b(?:Malachie|Malachias)\b/gi, 'Malachi'],
	[/\bNehemias\b/gi, 'Nehemiah'],
	[/\bCanticles\b/gi, 'Song of Solomon'],
	[/\b3\s*Kings\b/gi, '1 Kings'],
	[/\b4\s*Kings\b/gi, '2 Kings'],
	[/\bMachabees\b/gi, 'Maccabees'],
	[/\bMachabee\b/gi, 'Maccabees'],
	[/\bTobias\b/gi, 'Tobit'],
	[/\bEcclus\b/gi, 'Sir'],
	[/\bEcclesiasticus\b/gi, 'Sir'],
	[/\b1\s*Paralipomenon\b/gi, '1 Chronicles'],
	[/\b2\s*Paralipomenon\b/gi, '2 Chronicles'],
	[/\bCanticle\s+of\s+Canticles\b/gi, 'Song of Solomon'],
	[/\bApocalypse\b/gi, 'Revelation'],
	[/\b1\s*Ma\b/gi, '1 Maccabees'],
	[/\b2\s*Ma\b/gi, '2 Maccabees'],
	[/\b1M\b/g, '1 Maccabees'],
	[/\b2M\b/g, '2 Maccabees']
];

function normaliseInput(input: string): string {
	return NORMALISE.reduce((s, [pat, rep]) => s.replace(pat, rep), input);
}

parser.set_options({
	book_alone_strategy: 'full_chapter',
	book_sequence_strategy: 'ignore',
	invalid_sequence_strategy: 'ignore',
	sequence_combination_strategy: 'combine',
	punctuation_strategy: 'us',
	zero_chapter_strategy: 'error',
	zero_verse_strategy: 'upgrade',
	single_chapter_1_strategy: 'chapter',
	osis_compaction_strategy: 'bc',
	captive_end_digits_strategy: 'delete',
	testaments: 'ona'
});

export interface ParsedReference {
	book: string;
	chapter: number;
	verse?: number;
}

/**
 * Parse a Psalm reference directly, bypassing bcv_parser's Protestant verse-count
 * validation. DR/LXX Psalms have different chapter/verse counts than Protestant.
 */
function parsePsalmRef(
	input: string
): { chapter: number; verse?: number; endVerse?: number } | null {
	const m = input.match(/^(?:Psalms?|Ps)\s*(\d+)(?:[:\s,]\s*(\d+)(?:\s*[-\u2013]\s*(\d+))?)?/i);
	if (!m) return null;
	return {
		chapter: parseInt(m[1]),
		verse: m[2] ? parseInt(m[2]) : undefined,
		endVerse: m[3] ? parseInt(m[3]) : undefined
	};
}

function parseCatholicExtra(
	input: string
): { book: string; chapter: number; verse?: number; endVerse?: number } | null {
	// e.g. "Esther 11" or "Dan 14:1-5"
	const m = input.match(
		/^(Esther|Esth|Est|Daniel|Dan)\s*(\d+)(?:[:\s,]\s*(\d+)(?:\s*[-\u2013]\s*(\d+))?)?/i
	);
	if (!m) return null;
	const bookName = m[1].toLowerCase();
	let book = '';
	if (bookName.startsWith('est')) book = 'Esth';
	if (bookName.startsWith('dan')) book = 'Dan';

	const chapter = parseInt(m[2], 10);
	if (book === 'Esth' && chapter >= 11 && chapter <= 16) {
		return {
			book,
			chapter,
			verse: m[3] ? parseInt(m[3]) : undefined,
			endVerse: m[4] ? parseInt(m[4]) : undefined
		};
	}
	if (book === 'Dan' && chapter >= 13 && chapter <= 14) {
		return {
			book,
			chapter,
			verse: m[3] ? parseInt(m[3]) : undefined,
			endVerse: m[4] ? parseInt(m[4]) : undefined
		};
	}
	return null;
}

export function parseReference(input: string): ParsedReference | null {
	const normalised = normaliseInput(input.trim()).replace(/^(\d)\s+/, '$1');

	// Bypass bcv_parser for Psalms — Protestant verse counts differ from DR/LXX
	const ps = parsePsalmRef(normalised);
	if (ps) return { book: 'Ps', chapter: ps.chapter, verse: ps.verse };

	// Bypass bcv_parser for Catholic additions (Esther 11-16, Daniel 13-14)
	const cathExtra = parseCatholicExtra(normalised);
	if (cathExtra)
		return { book: cathExtra.book, chapter: cathExtra.chapter, verse: cathExtra.verse };

	const result = parser.parse(normalised);
	const passages = result.osis_and_indices();

	if (!passages.length) return null;

	const osisStr: string = passages[0].osis;

	// Handle range like "Mark.1-Mark.16" (book-alone with full_chapter strategy)
	const rangeMatch = osisStr.match(/^([^.]+)\.(\d+)-[^.]+\.\d+$/);
	if (rangeMatch) {
		return { book: rangeMatch[1], chapter: parseInt(rangeMatch[2], 10) };
	}

	const parts = osisStr.split('.');

	if (parts.length < 2) {
		return { book: parts[0], chapter: 1 };
	}

	return {
		book: parts[0],
		chapter: parseInt(parts[1], 10),
		verse: parts[2] ? parseInt(parts[2], 10) : undefined
	};
}

/**
 * Parse input into all OSIS references.
 * Handles multi-reference queries like "Matt 3:2-12, John 5:1-6".
 */
export function parseAllReferences(input: string): OsisRange[] {
	const normalised = normaliseInput(input.trim()).replace(/^(\d)\s+/, '$1');

	// Bypass bcv_parser for Psalms — Protestant verse counts differ from DR/LXX
	const ps = parsePsalmRef(normalised);
	if (ps) {
		const { chapter: ch, verse: sv, endVerse: ev } = ps;
		let osis: string;
		if (sv !== undefined) {
			osis = ev !== undefined && ev !== sv ? `Ps.${ch}.${sv}-Ps.${ch}.${ev}` : `Ps.${ch}.${sv}`;
		} else {
			osis = `Ps.${ch}`;
		}
		const range = parseOsis(osis);
		if (range) return [range];
	}

	// Bypass bcv_parser for Catholic additions (Esther 11-16, Daniel 13-14)
	const cathExtra = parseCatholicExtra(normalised);
	if (cathExtra) {
		const { book, chapter: ch, verse: sv, endVerse: ev } = cathExtra;
		let osis: string;
		if (sv !== undefined) {
			osis =
				ev !== undefined && ev !== sv
					? `${book}.${ch}.${sv}-${book}.${ch}.${ev}`
					: `${book}.${ch}.${sv}`;
		} else {
			osis = `${book}.${ch}`;
		}
		const range = parseOsis(osis);
		if (range) return [range];
	}

	const result = parser.parse(normalised);
	const passages = result.osis_and_indices();

	if (!passages.length) return [];

	const ranges: OsisRange[] = [];

	for (const passage of passages) {
		// Each passage.osis may contain comma-separated refs e.g. "Matt.3.2-Matt.3.12,John.5.1-John.5.6"
		const osisRefs = passage.osis.split(',');
		for (const osis of osisRefs) {
			const range = parseOsis(osis);
			if (range) ranges.push(range);
		}
	}

	return ranges;
}
