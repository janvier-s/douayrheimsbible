import type { PageServerLoad } from './$types';
import { error } from '@sveltejs/kit';
// @ts-expect-error -- no @types/node in this project; this load only runs at build time (prerender)
import { readFile } from 'node:fs/promises';
import { getChapter } from '$lib/data/loader';
import { getBookBySlug } from '$lib/data/books';
import type { BookData } from '$lib/data/types';

export const prerender = true;

// Server load, not a universal load that fetch()es genesis.json: SvelteKit inlines every
// fetched response into the HTML for hydration, which put the whole 485 KB Genesis file
// into the homepage (615 KB). Read it at build time and hand the page only chapter 1; the
// reader fetches the full book itself once it mounts.
export const load: PageServerLoad = async () => {
	const bookMeta = getBookBySlug('genesis');
	if (!bookMeta) throw error(404, 'Genesis not found');

	const bookData: BookData = JSON.parse(await readFile('static/data/odr/genesis.json', 'utf8'));
	const chapter = getChapter(bookData, 1);
	if (!chapter) throw error(404, 'Chapter 1 not found');

	return {
		bookMeta,
		chapter,
		totalChapters: bookData.chapters[bookData.chapters.length - 1].chapter,
		hasStudyMode: true,
		showLayoutTopBar: false
	};
};
