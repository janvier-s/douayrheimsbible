// @ts-expect-error -- no @types/node in this project; sitemap.xml only runs at build time (prerender)
import { readFileSync } from 'node:fs';
import { ALL_BOOKS } from '$lib/data/books';
import { TRANSLATION_CONFIGS } from '$lib/data/reference';
import { CONTENT_DATE } from '$lib/seo/jsonld';
import odrLastmod from '$lib/seo/odr-lastmod.json';
import fathersManifest from '../../../static/data/fathers/manifest.json';

// Differentiated translations included in the sitemap: ODR (our primary pre-Challoner
// 1582–1610 text and annotations) and Haydock (extensive Catholic commentary).
// Other translations (vul, drc, knox, kjv, cpdv, conf) remain live and crawlable for
// readers, but are omitted from the sitemap so crawl budget focuses on unique content
// rather than duplicating widely available Bible editions.
const SITEMAP_TRANSLATIONS = ['odr', 'haydock'] as const;
// Translations that include the OT appendix (prayer-of-manasses, 3-esdras, 4-esdras)
const TRANSLATIONS_WITH_APPENDIX = new Set(['odr']);

const SITE = 'https://thedouayrheims.com';

// Static content published / last significantly updated
const DATE_BIBLE_TEXT = CONTENT_DATE;
const DATE_CONTENT = CONTENT_DATE;
const DATE_TODAY = new Date().toISOString().slice(0, 10);

export const prerender = true;

export function GET() {
	const urls: string[] = [];

	// Homepage
	urls.push(entry('/', '1.0', 'monthly', DATE_TODAY));

	// Chapter pages for our differentiated translations (ODR + Haydock)
	for (const prefix of SITEMAP_TRANSLATIONS) {
		const priority = prefix === 'odr' ? '0.8' : '0.7';
		for (const book of ALL_BOOKS) {
			if (book.navSkip && !TRANSLATIONS_WITH_APPENDIX.has(prefix)) continue;
			for (let ch = 1; ch <= book.chapters; ch++) {
				// ODR has per-book dates from git (scripts/build-sitemap-lastmod.ts); the rest share one.
				const lastmod =
					prefix === 'odr'
						? ((odrLastmod as Record<string, string>)[book.slug] ?? DATE_BIBLE_TEXT)
						: DATE_BIBLE_TEXT;
				urls.push(entry(`/${prefix}/${book.slug}/${ch}`, priority, 'yearly', lastmod));
			}
		}
	}

	// /compare/* is deliberately not listed: it is a side-by-side of text that already has its own
	// page (/odr, /drc, ...) and Google files it as a near-duplicate. The pages stay crawlable.

	// Book index pages
	urls.push(entry('/books/old-testament', '0.7', 'monthly', DATE_CONTENT));
	urls.push(entry('/books/new-testament', '0.7', 'monthly', DATE_CONTENT));

	// Content pages
	urls.push(entry('/history', '0.9', 'monthly', DATE_CONTENT));
	urls.push(entry('/about', '0.9', 'monthly', DATE_CONTENT));
	urls.push(entry('/history/the-douay-rheims', '0.9', 'monthly', DATE_CONTENT));
	urls.push(entry('/articles', '0.9', 'monthly', '2026-12-24'));
	for (const slug of [
		'douay-rheims-vs-challoner',
		'genesis-3-15-she-shall-crush',
		'supersubstantial-bread',
		'do-penance',
		'full-of-grace'
	]) {
		urls.push(entry(`/articles/${slug}`, '0.8', 'monthly', '2026-12-24'));
	}
	urls.push(entry('/history/origins', '0.9', 'monthly', DATE_CONTENT));
	urls.push(entry('/history/translation-philosophy', '0.9', 'monthly', DATE_CONTENT));
	urls.push(entry('/history/rheims-1582', '0.9', 'monthly', DATE_CONTENT));
	urls.push(entry('/history/annotations', '0.9', 'monthly', DATE_CONTENT));
	urls.push(entry('/history/forbidden-bible', '0.9', 'monthly', DATE_CONTENT));
	urls.push(entry('/history/influence-on-kjv', '0.9', 'monthly', DATE_CONTENT));
	urls.push(entry('/history/challoner', '0.9', 'monthly', DATE_CONTENT));
	urls.push(entry('/history/after-challoner', '0.9', 'monthly', DATE_CONTENT));
	urls.push(entry('/history/america', '0.9', 'monthly', DATE_CONTENT));
	urls.push(entry('/history/original-tongues', '0.9', 'monthly', DATE_CONTENT));
	urls.push(entry('/history/scripture-for-all', '0.9', 'monthly', DATE_CONTENT));

	// Reference material
	urls.push(entry('/reference', '0.7', 'monthly', DATE_CONTENT));
	for (const config of TRANSLATION_CONFIGS) {
		urls.push(entry(`/reference/${config.id}`, '0.7', 'monthly', DATE_CONTENT));
		for (const article of config.articles) {
			urls.push(
				entry(
					`/reference/${config.id}/${article.section}/${article.slug}`,
					'0.6',
					'yearly',
					DATE_CONTENT
				)
			);
		}
	}

	// About sub-pages
	urls.push(entry('/about/features', '0.8', 'monthly', DATE_CONTENT));
	urls.push(entry('/about/translations', '0.8', 'monthly', DATE_CONTENT));
	urls.push(entry('/about/stats', '0.7', 'monthly', DATE_CONTENT));
	urls.push(entry('/changelog', '0.5', 'monthly', '2026-11-12'));

	// Fathers/patristic commentary pages — skip chapters with zero patristic entries
	// (those pages render with noindex, follow so Google doesn't flag them as Soft 404s)
	for (const [slug, chapters] of Object.entries(fathersManifest)) {
		for (const ch of chapters as number[]) {
			try {
				const raw = readFileSync(`static/data/fathers/${slug}/${ch}.json`, 'utf8');
				const parsed = JSON.parse(raw) as { totalEntries?: number };
				if (!parsed.totalEntries) continue;
			} catch {
				continue;
			}
			urls.push(entry(`/fathers/${slug}/${ch}`, '0.6', 'monthly', DATE_CONTENT));
		}
	}

	// Static pages
	urls.push(entry('/search', '0.6', 'monthly', DATE_CONTENT));
	urls.push(entry('/download', '0.5', 'monthly', DATE_CONTENT));
	urls.push(entry('/api', '0.5', 'monthly', DATE_CONTENT));
	urls.push(entry('/contact', '0.3', 'yearly', DATE_CONTENT));
	urls.push(entry('/privacy', '0.2', 'yearly', DATE_CONTENT));
	urls.push(entry('/terms', '0.2', 'yearly', DATE_CONTENT));

	const xml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls.join('\n')}
</urlset>`;

	return new Response(xml, {
		headers: {
			'Content-Type': 'application/xml',
			'Cache-Control': 'max-age=86400'
		}
	});
}

function entry(path: string, priority: string, changefreq: string, lastmod: string): string {
	return `  <url>
    <loc>${SITE}${path}</loc>
    <lastmod>${lastmod}</lastmod>
    <changefreq>${changefreq}</changefreq>
    <priority>${priority}</priority>
  </url>`;
}
