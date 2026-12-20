/**
 * Writes src/lib/seo/odr-lastmod.json: the date each book's ODR text (modern, original spelling,
 * notes) last changed in git. The sitemap reads it so <lastmod> reflects real edits.
 * Committed rather than computed at build time because CI clones may be shallow.
 * Re-run after changing ODR data: npx tsx scripts/build-sitemap-lastmod.ts
 */
import { execFileSync } from 'node:child_process';
import { writeFileSync } from 'node:fs';
import { ALL_BOOKS } from '../src/lib/data/books';

const DIRS = ['odr', 'odr-original', 'odr-notes'];
const out: Record<string, string> = {};

for (const book of ALL_BOOKS) {
	const paths = DIRS.flatMap((d) => [
		`static/data/${d}/${book.slug}.json`,
		`static/data/${d}/${book.slug}`
	]);
	const date = execFileSync('git', ['log', '-1', '--format=%cs', '--', ...paths], {
		encoding: 'utf8'
	}).trim();
	if (date) out[book.slug] = date;
}

writeFileSync(
	new URL('../src/lib/seo/odr-lastmod.json', import.meta.url),
	JSON.stringify(out, null, '\t') + '\n'
);
console.log(`${Object.keys(out).length} books`);
