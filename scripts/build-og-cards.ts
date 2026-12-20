/**
 * Social share cards (1200×630): the 1582 title page on the left, text on the right.
 *   static/images/og/<slug>.jpg      one per book
 *   static/images/og-douay-rheims.jpg  site-wide card
 * Type is IM Fell DW Pica (never Garamond). ImageMagick needs a TTF, so convert the repo's
 * woff2 first (fonttools + brotli) and pass it: FELL_TTF=/path/IMFellDWPica-Regular.ttf
 * Output is committed, so this is not run in CI.
 * Re-run: FELL_TTF=... npx tsx scripts/build-og-cards.ts
 */
import sharp from 'sharp';
import { execFileSync } from 'node:child_process';
import { mkdirSync, readFileSync, unlinkSync } from 'node:fs';
import { ALL_BOOKS } from '../src/lib/data/books';

const FONT = process.env.FELL_TTF;
if (!FONT) throw new Error('Set FELL_TTF to IMFellDWPica-Regular.ttf');
const SITE = 'static/images/og-douay-rheims.jpg';
const OUT = 'static/images/og';
const TMP = '/tmp/og-panel.png';
const CREAM = '#f1e9d8';
const MUTED = '#cbbfa6';
const DIM = '#8c8575';

mkdirSync(OUT, { recursive: true });
const left = await sharp(readFileSync(SITE))
	.extract({ left: 0, top: 0, width: 412, height: 630 })
	.toBuffer();

type Line = { x: number; y: number; size: number; color: string; text: string; spacing?: number };

async function card(lines: Line[], dest: string) {
	const args = ['-size', '788x630', 'xc:#141414', '-font', FONT!, '-gravity', 'NorthWest'];
	for (const l of lines) {
		args.push('-fill', l.color, '-pointsize', String(l.size), '-kerning', String(l.spacing ?? 0));
		args.push('-annotate', `+${l.x}+${l.y}`, l.text);
	}
	args.push('-fill', '#a83a3a', '-draw', 'rectangle 58,RULE,178,RULE4', TMP);
	return { args, dest };
}

async function render(lines: Line[], ruleY: number, dest: string, quality: number) {
	const { args } = await card(lines, dest);
	const a = args.map((s) => s.replace('RULE4', String(ruleY + 4)).replace('RULE', String(ruleY)));
	execFileSync('magick', a);
	const png = readFileSync(TMP);
	await sharp({ create: { width: 1200, height: 630, channels: 3, background: '#141414' } })
		.composite([
			{ input: left, left: 0, top: 0 },
			{ input: png, left: 412, top: 0 }
		])
		.jpeg({ quality, mozjpeg: true })
		.toFile(dest);
}

// ImageMagick -annotate y is the top of the text box; offsets below place text like the site card.
for (const b of ALL_BOOKS) {
	const name = b.odrName;
	const size = Math.round(Math.max(56, Math.min(120, 690 / (name.length * 0.46))));
	const sub =
		(b.modernName !== name ? `${b.modernName} · ` : '') +
		`${b.chapters} chapter${b.chapters === 1 ? '' : 's'}`;
	await render(
		[
			{
				x: 58,
				y: 118,
				size: 26,
				color: CREAM,
				text: 'THE ORIGINAL DOUAY-RHEIMS BIBLE',
				spacing: 4
			},
			{ x: 54, y: 215 + (120 - size) * 0.4, size, color: CREAM, text: name },
			{ x: 58, y: 395, size: 34, color: MUTED, text: sub },
			{ x: 58, y: 440, size: 30, color: MUTED, text: 'Read online, free' },
			{ x: 58, y: 545, size: 26, color: DIM, text: 'thedouayrheims.com' }
		],
		372,
		`${OUT}/${b.slug}.jpg`,
		80
	);
}

// Site-wide card (redrawn last; its left panel is unchanged)
await render(
	[
		{ x: 58, y: 105, size: 34, color: CREAM, text: 'THE ORIGINAL', spacing: 6 },
		{ x: 54, y: 175, size: 112, color: CREAM, text: 'Douay-Rheims' },
		{ x: 54, y: 285, size: 112, color: CREAM, text: 'Bible' },
		{ x: 58, y: 462, size: 34, color: MUTED, text: '1582–1610 · Read online, free' },
		{ x: 58, y: 545, size: 26, color: DIM, text: 'thedouayrheims.com' }
	],
	440,
	'/tmp/og-site.jpg',
	82
);
unlinkSync(TMP);
console.log(`wrote ${ALL_BOOKS.length} cards + /tmp/og-site.jpg`);
