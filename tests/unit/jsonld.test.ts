import { describe, it, expect } from 'vitest';
import {
	breadcrumbList,
	chapterCrumbs,
	jsonLdScript,
	articleNode,
	BOOK_ID
} from '../../src/lib/seo/jsonld';

describe('jsonld helpers', () => {
	it('omits the item of a last crumb that repeats the previous URL', () => {
		const list = breadcrumbList(chapterCrumbs('fathers', 'isaie', 'Isaie', 1));
		expect(list.itemListElement).toHaveLength(3);
		expect(list.itemListElement[1].item).toBe('https://thedouayrheims.com/fathers/isaie/1');
		expect('item' in list.itemListElement[2]).toBe(false);
		const ch2 = breadcrumbList(chapterCrumbs('fathers', 'isaie', 'Isaie', 2));
		expect(ch2.itemListElement[2].item).toBe('https://thedouayrheims.com/fathers/isaie/2');
	});
	it('escapes "<" so text cannot close the script tag', () => {
		const out = jsonLdScript({ '@type': 'Thing', name: '</script><b>' });
		expect(out.match(/<\/script>/g)).toHaveLength(1);
		expect(out).toContain('\\u003c/script>');
	});
	it('wraps several nodes in @graph and a single node directly', () => {
		const parse = (s: string) => JSON.parse(s.replace(/^<script[^>]*>|<\/script>$/g, ''));
		expect(parse(jsonLdScript({ '@type': 'A' }, { '@type': 'B' }))['@graph']).toHaveLength(2);
		expect(parse(jsonLdScript({ '@type': 'A' }))['@type']).toBe('A');
	});
	it('articles carry author, publisher, dateModified and a resolvable Book reference', () => {
		const a = articleNode({
			headline: 'h',
			description: 'd',
			url: 'https://x/',
			partOfBible: true
		});
		expect(a.author.name).toBeTruthy();
		expect(a.publisher.logo.url).toContain('favicon');
		expect(a.dateModified).toMatch(/^\d{4}-\d{2}-\d{2}T00:00:00Z$/);
		expect(
			articleNode({ headline: 'h', description: 'd', url: 'u', datePublished: '2026-03-27' })
				.datePublished
		).toBe('2026-03-27T00:00:00Z');
		expect(a.isPartOf).toMatchObject({ '@id': BOOK_ID, name: 'The Douay-Rheims Bible' });
	});
});
