/**
 * Shared schema.org JSON-LD builders. Every page that emits structured data should
 * use these so the Book/Organization nodes, dates and breadcrumbs stay consistent.
 */

export const SITE = 'https://thedouayrheims.com';
export const SITE_NAME = 'Douay-Rheims Bible';
export const OG_IMAGE = `${SITE}/images/og-douay-rheims.jpg`;
export const BOOK_ID = `${SITE}/#douay-rheims-bible`;

/** When the site's text/content last changed. Also the sitemap <lastmod> for content pages. */
export const CONTENT_DATE = '2026-05-18';

/** Google's Article validation wants a full ISO 8601 datetime with a timezone, not a bare date. */
export function isoDateTime(date: string): string {
	return /^\d{4}-\d{2}-\d{2}$/.test(date) ? `${date}T00:00:00Z` : date;
}

export interface Crumb {
	name: string;
	/** Absolute URL. */
	item: string;
}

const PUBLISHER = {
	'@type': 'Organization',
	name: SITE_NAME,
	url: SITE,
	logo: { '@type': 'ImageObject', url: `${SITE}/favicon-96x96.png` }
} as const;

/** The Douay-Rheims work itself. Defined in full on ODR pages, referenced elsewhere. */
export const BIBLE_WORK = {
	'@type': 'Book',
	'@id': BOOK_ID,
	name: 'The Douay-Rheims Bible',
	alternateName: ['Douay Bible', 'Rheims Bible', 'Original Douay-Rheims'],
	sameAs: [
		'https://en.wikipedia.org/wiki/Douay%E2%80%93Rheims_Bible',
		'https://www.wikidata.org/wiki/Q1240869',
		'https://en.wikisource.org/wiki/Bible_(Douay-Rheims_Original)'
	],
	inLanguage: 'en',
	datePublished: '1610',
	publisher: { '@type': 'Organization', name: 'English College in Douai' },
	translationOfWork: { '@type': 'Book', name: 'Latin Vulgate', inLanguage: 'la' },
	description:
		'The first complete English Catholic translation of Sacred Scripture, rendered from the Latin Vulgate and published at Rheims (New Testament, 1582) and Douai (Old Testament, 1609\u20131610). This is the original pre-Challoner text, prior to Bishop Challoner\u2019s extensive revision of 1749\u20131752.'
} as const;

/** A reference to the work that is not left dangling when BIBLE_WORK is not on the page. */
export const BIBLE_WORK_REF = {
	'@type': 'Book',
	'@id': BOOK_ID,
	name: BIBLE_WORK.name
} as const;

/**
 * BreadcrumbList node. Google allows the last crumb to omit `item`; when the last crumb
 * would repeat the previous crumb's URL (e.g. "Isaie" and "Chapter 1" both at chapter 1)
 * the duplicate URL is left off instead of listing the same page twice.
 */
export function breadcrumbList(crumbs: Crumb[]) {
	return {
		'@type': 'BreadcrumbList',
		itemListElement: crumbs.map((c, i) => {
			const repeatsPrevious = i === crumbs.length - 1 && i > 0 && crumbs[i - 1].item === c.item;
			return {
				'@type': 'ListItem',
				position: i + 1,
				name: c.name,
				...(repeatsPrevious ? {} : { item: c.item })
			};
		})
	};
}

/** Breadcrumbs for a chapter route: Home > Book > Chapter N. */
export function chapterCrumbs(
	route: string,
	bookSlug: string,
	bookName: string,
	chapter: number | string
): Crumb[] {
	return [
		{ name: 'Home', item: `${SITE}/` },
		{ name: bookName, item: `${SITE}/${route}/${bookSlug}/1` },
		{ name: `Chapter ${chapter}`, item: `${SITE}/${route}/${bookSlug}/${chapter}` }
	];
}

export interface ArticleOptions {
	headline: string;
	description: string;
	url: string;
	image?: string;
	name?: string;
	datePublished?: string;
	dateModified?: string;
	breadcrumb?: Crumb[];
	/** Include a reference to the Douay-Rheims Book node (for Bible text pages). */
	partOfBible?: boolean;
}

export function articleNode(o: ArticleOptions) {
	return {
		'@type': 'Article',
		...(o.name ? { name: o.name } : {}),
		headline: o.headline,
		description: o.description,
		url: o.url,
		image: o.image ?? OG_IMAGE,
		...(o.datePublished ? { datePublished: isoDateTime(o.datePublished) } : {}),
		dateModified: isoDateTime(o.dateModified ?? CONTENT_DATE),
		author: { '@type': 'Organization', name: SITE_NAME, url: SITE },
		publisher: PUBLISHER,
		...(o.partOfBible ? { isPartOf: BIBLE_WORK_REF } : {}),
		...(o.breadcrumb ? { breadcrumb: breadcrumbList(o.breadcrumb) } : {})
	};
}

/** A <script type="application/ld+json"> tag for one or more nodes (wrapped in @graph if several). */
export function jsonLdScript(...nodes: object[]): string {
	const data =
		nodes.length === 1
			? { '@context': 'https://schema.org', ...nodes[0] }
			: { '@context': 'https://schema.org', '@graph': nodes };
	// Escape "<" so page text can never close the script element.
	const json = JSON.stringify(data).replace(/</g, '\\u003c');
	return '<' + 'script type="application/ld+json">' + json + '</' + 'script>';
}
