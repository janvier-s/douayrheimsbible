import type { BookMeta } from '$lib/data/types';
import { getHebPsalmNum } from '$lib/data/books';

/**
 * Chapter reference formatted for SEO titles and meta descriptions.
 * Keeps the Douay-Rheims book name first, while surfacing modern book names
 * (e.g. "Ecclesiasticus (Sirach) 42") and Hebrew/Protestant psalm numbers
 * (e.g. "Psalm 26 (Hebrew Psalm 27)") so readers searching modern names find
 * the chapter without altering URLs or on-page Douay headings.
 */
export function chapterSeoLabel(bookMeta: BookMeta, chapter: number): string {
	if (bookMeta.slug === 'psalms') {
		const heb = getHebPsalmNum(chapter);
		return heb ? `Psalm ${chapter} (Hebrew Psalm ${heb})` : `Psalm ${chapter}`;
	}
	if (bookMeta.modernName && bookMeta.modernName !== bookMeta.odrName) {
		return `${bookMeta.odrName} (${bookMeta.modernName}) ${chapter}`;
	}
	return `${bookMeta.odrName} ${chapter}`;
}
