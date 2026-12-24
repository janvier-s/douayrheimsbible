import type { PageServerLoad } from './$types';
import { error, redirect } from '@sveltejs/kit';
import { loadTranslationBook } from '$lib/data/loader';
import { getBookBySlug, resolveBookSlugAlias } from '$lib/data/books';
import { TRANSLATIONS } from '$lib/stores/compare';
import type { Chapter } from '$lib/data/types';

// Server load: serializes only the requested chapter (not the full book JSON) and avoids
// client-side /data/*.json fetches during hydration.
export const load: PageServerLoad = async ({ params, fetch, setHeaders }) => {
	const { translation: translationId, book: slug, chapter: chapterStr } = params;

	const translation = TRANSLATIONS.find(
		(t) => t.id === translationId && t.id !== 'odr' && !t.compareOnly
	);
	if (!translation) throw error(404, `Unknown translation: ${translationId}`);

	if (translation.hidden) {
		setHeaders({ 'X-Robots-Tag': 'noindex' });
	}

	const bookMeta = getBookBySlug(slug);
	if (!bookMeta) {
		const alias = resolveBookSlugAlias(slug);
		if (alias) throw redirect(301, `/${translationId}/${alias}/${chapterStr}`);
		throw error(404, `Book not found: ${slug}`);
	}

	if (translation.ntOnly && bookMeta.testament === 'OT') {
		setHeaders({ 'X-Robots-Tag': 'noindex' });
		return {
			bookMeta,
			chapter: null,
			totalChapters: 0,
			translationId,
			ntOnly: true,
			translationLabel: translation.label,
			hidden: translation.hidden
		};
	}

	const chapterNum = parseInt(chapterStr, 10);
	if (isNaN(chapterNum) || chapterNum < 1) throw error(404, `Invalid chapter: ${chapterStr}`);

	let book;
	try {
		book = await loadTranslationBook(translationId, slug, fetch);
	} catch {
		throw error(404, `${translation.label}: ${bookMeta.odrName} not available`);
	}

	// TranslationChapter is structurally compatible with Chapter (extra fields are optional)
	const chapter = book.chapters.find((c) => c.chapter === chapterNum) as Chapter | undefined;
	if (!chapter) throw error(404, `Chapter ${chapterNum} not found`);

	return {
		bookMeta,
		chapter,
		totalChapters: book.chapters[book.chapters.length - 1].chapter,
		translationId,
		ntOnly: false,
		translationLabel: translation.label,
		hidden: translation.hidden,
		seoName: translation.seoName ?? translation.label,
		seoDesc: (translation.seoDesc ?? '')
			.replace(/\{book\}/g, bookMeta.odrName)
			.replace(/\{chapter\}/g, String(chapterNum))
	};
};
