import type { PageServerLoad, EntryGenerator } from './$types';
import { error, redirect } from '@sveltejs/kit';
import { loadBook, getChapter } from '$lib/data/loader';
import { getBookBySlug, resolveBookSlugAlias, ALL_BOOKS } from '$lib/data/books';

// 'auto', not true: SvelteKit drops fully prerendered routes from the runtime manifest, so with
// `true` every URL not listed in `entries` (alias slugs, verse URLs) fell through to the
// [translation] route and returned a 404 instead of running this load. The pages in `entries`
// are still prerendered; the route stays available to the Worker.
export const prerender = 'auto';

// Tell the static adapter every book+chapter URL to pre-render (~1,360 pages)
export const entries: EntryGenerator = () =>
	ALL_BOOKS.flatMap((book) =>
		Array.from({ length: book.chapters }, (_, i) => ({
			book: book.slug,
			chapter: String(i + 1),
			verse: undefined
		}))
	);

// Server load (not universal +page.ts): serializes only the current chapter into the hydration
// payload instead of re-fetching the entire book JSON from /data/ during browser/Googlebot
// hydration. That prevents any transient /data/ fetch failure from replacing the prerendered
// chapter with a client-side 500 error (Soft 404).
export const load: PageServerLoad = async ({ params, fetch }) => {
	const { book: slug, chapter: chapterStr, verse: verseStr } = params;

	const bookMeta = getBookBySlug(slug);
	if (!bookMeta) {
		const alias = resolveBookSlugAlias(slug);
		if (alias) throw redirect(301, `/odr/${alias}/${chapterStr}${verseStr ? `/${verseStr}` : ''}`);
		throw error(404, `Book not found: ${slug}`);
	}

	const chapterNum = parseInt(chapterStr, 10);
	if (isNaN(chapterNum) || chapterNum < 1) throw error(404, `Invalid chapter: ${chapterStr}`);

	const bookData = await loadBook(slug, fetch);
	const chapter = getChapter(bookData, chapterNum);
	if (!chapter) throw error(404, `Chapter ${chapterNum} not found in ${bookMeta.odrName}`);

	const verseNum = verseStr ? parseInt(verseStr, 10) : undefined;

	return {
		bookMeta,
		chapter,
		targetVerse: verseNum,
		totalChapters: bookData.chapters[bookData.chapters.length - 1].chapter,
		bookTitle: bookData.book_title ?? null,
		shortTitle: bookData.short_title ?? null
	};
};
