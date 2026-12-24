import { describe, it, expect } from 'vitest';
import { chapterSeoLabel } from '../../src/lib/seo/titles';
import { getBookBySlug } from '../../src/lib/data/books';
import { BIBLE_WORK } from '../../src/lib/seo/jsonld';

describe('chapterSeoLabel', () => {
	it('includes modern book name when it differs from the Douay-Rheims name', () => {
		expect(chapterSeoLabel(getBookBySlug('ecclesiasticus')!, 42)).toBe(
			'Ecclesiasticus (Sirach) 42'
		);
		expect(chapterSeoLabel(getBookBySlug('isaie')!, 53)).toBe('Isaie (Isaiah) 53');
		expect(chapterSeoLabel(getBookBySlug('apocalypse')!, 12)).toBe('Apocalypse (Revelation) 12');
		expect(chapterSeoLabel(getBookBySlug('1-kings')!, 3)).toBe('1 Kings (1 Samuel) 3');
	});

	it('keeps plain Douay name when modern name is identical', () => {
		expect(chapterSeoLabel(getBookBySlug('genesis')!, 1)).toBe('Genesis 1');
		expect(chapterSeoLabel(getBookBySlug('matthew')!, 6)).toBe('Matthew 6');
	});

	it('includes Hebrew psalm number for Psalms where numbering diverges', () => {
		const psalms = getBookBySlug('psalms')!;
		expect(chapterSeoLabel(psalms, 1)).toBe('Psalm 1');
		expect(chapterSeoLabel(psalms, 9)).toBe('Psalm 9 (Hebrew Psalm 9\u201310)');
		expect(chapterSeoLabel(psalms, 26)).toBe('Psalm 26 (Hebrew Psalm 27)');
		expect(chapterSeoLabel(psalms, 150)).toBe('Psalm 150');
	});
});

describe('BIBLE_WORK structured data', () => {
	it('grounds the work to Wikipedia, Wikidata, and Wikisource via sameAs', () => {
		expect(BIBLE_WORK.sameAs).toContain('https://en.wikipedia.org/wiki/Douay%E2%80%93Rheims_Bible');
		expect(BIBLE_WORK.sameAs).toContain('https://www.wikidata.org/wiki/Q1240869');
		expect(BIBLE_WORK.sameAs).toContain(
			'https://en.wikisource.org/wiki/Bible_(Douay-Rheims_Original)'
		);
	});
});
