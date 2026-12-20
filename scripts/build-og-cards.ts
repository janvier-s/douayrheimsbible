/**
 * Per-book social share cards (1200×630) → static/images/og/<slug>.jpg.
 * Left: the 1582 title page cropped from the site card; right: book name.
 * Output is committed (needs the Garamond Premier Pro font, so not run in CI).
 * Re-run: npx tsx scripts/build-og-cards.ts
 */
import sharp from 'sharp';
import { mkdirSync } from 'node:fs';
import { ALL_BOOKS } from '../src/lib/data/books';

const BASE = 'static/images/og-douay-rheims.jpg';
const OUT = 'static/images/og';
const FONT = "'Garamond Premier Pro', 'EB Garamond', Garamond, serif";
const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');

mkdirSync(OUT, { recursive: true });
const left = await sharp(BASE).extract({ left: 0, top: 0, width: 412, height: 630 }).toBuffer();

for (const b of ALL_BOOKS) {
	const name = b.odrName;
	const size = Math.round(Math.max(56, Math.min(128, 660 / (name.length * 0.46))));
	const sub =
		(b.modernName !== name ? `${b.modernName} · ` : '') +
		`${b.chapters} chapter${b.chapters === 1 ? '' : 's'}`;
	const svg = `<svg width="788" height="630" xmlns="http://www.w3.org/2000/svg">
<rect width="788" height="630" fill="#141414"/>
<g font-family="${FONT}" fill="#f1e9d8">
<text x="58" y="160" font-size="30" letter-spacing="6" font-weight="500">THE ORIGINAL DOUAY-RHEIMS BIBLE</text>
<text x="54" y="${300 + (128 - size) * 0.3}" font-size="${size}" font-weight="500">${esc(name)}</text>
<rect x="58" y="372" width="120" height="4" fill="#a83a3a"/>
<text x="58" y="432" font-size="34" fill="#cbbfa6">${esc(sub)}</text>
<text x="58" y="470" font-size="30" fill="#cbbfa6">Read online, free</text>
<text x="58" y="570" font-size="26" fill="#8c8575">thedouayrheims.com</text>
</g></svg>`;
	await sharp({ create: { width: 1200, height: 630, channels: 3, background: '#141414' } })
		.composite([
			{ input: left, left: 0, top: 0 },
			{ input: Buffer.from(svg), left: 412, top: 0 }
		])
		.jpeg({ quality: 80, mozjpeg: true })
		.toFile(`${OUT}/${b.slug}.jpg`);
}
console.log(`wrote ${ALL_BOOKS.length} cards`);
