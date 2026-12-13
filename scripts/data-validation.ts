// scripts/data-validation.ts
// Validates the paragraph/format sidecars against their JSON Schemas and
// checks the references the schema cannot express: chapter/verse existence,
// ordering, and offsets into the verse text.
//
// Run directly with `npm run validate:data`, from `prebuild`, or through
// scripts/data-validation.test.ts in the Vitest suite.

import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import Ajv2020 from 'ajv8/dist/2020.js';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const DATA = join(ROOT, 'static', 'data');
const SCHEMAS = join(ROOT, 'schemas');

type JsonObject = Record<string, unknown>;

function readJson(path: string): unknown {
	return JSON.parse(readFileSync(path, 'utf8'));
}

function schema(name: string): JsonObject {
	return readJson(join(SCHEMAS, name)) as JsonObject;
}

function describeErrors(validate: {
	errors?: { instancePath: string; message?: string }[] | null;
}): string {
	return (validate.errors ?? [])
		.map((e) => `${e.instancePath || '/'} ${e.message ?? 'is invalid'}`)
		.join('; ');
}

/** Chapter number -> verse number -> verse text. */
function verseMap(book: JsonObject): Map<number, Map<number, string>> {
	const chapters = new Map<number, Map<number, string>>();
	for (const ch of (book.chapters as JsonObject[] | undefined) ?? []) {
		const verses = new Map<number, string>();
		for (const v of (ch.verses as JsonObject[] | undefined) ?? []) {
			verses.set(Number(v.verse), String(v.text));
		}
		chapters.set(Number(ch.chapter), verses);
	}
	return chapters;
}

function validateSourceParagraphs(
	validate: ReturnType<Ajv2020['compile']>,
	errors: string[]
): void {
	for (const translation of readdirSync(DATA, { withFileTypes: true })) {
		if (!translation.isDirectory()) continue;
		const translationDir = join(DATA, translation.name);
		for (const entry of readdirSync(translationDir, { withFileTypes: true })) {
			if (!entry.isDirectory()) continue;
			const path = join(translationDir, entry.name, 'paragraphs.json');
			if (!existsSync(path)) continue;
			const label = `${translation.name}/${entry.name}/paragraphs.json`;
			const data = readJson(path);
			if (!validate(data)) {
				errors.push(`${label}: ${describeErrors(validate)}`);
				continue;
			}
			const bookPath = join(translationDir, `${entry.name}.json`);
			if (!existsSync(bookPath)) {
				errors.push(`${label}: no matching book file ${entry.name}.json`);
				continue;
			}
			const chapters = verseMap(readJson(bookPath) as JsonObject);
			for (const [chKey, starts] of Object.entries(data as Record<string, [number, number][]>)) {
				const ch = Number(chKey);
				const verses = chapters.get(ch);
				if (!verses) {
					errors.push(`${label}: chapter ${ch} is not in the book`);
					continue;
				}
				let previous: [number, number] | null = null;
				for (const [verse, word] of starts) {
					if (!verses.has(verse)) {
						errors.push(`${label}: ${ch}:${verse} does not exist`);
					}
					if (previous && (verse < previous[0] || (verse === previous[0] && word <= previous[1]))) {
						errors.push(`${label}: ${ch}:${verse} word ${word} is out of order or duplicated`);
					}
					previous = [verse, word];
				}
			}
		}
	}
}

function validateFormatFile(
	data: Record<string, { b: [number, number, 0 | 1][]; l: Record<string, number[]> }>,
	label: string,
	book: JsonObject,
	errors: string[]
): void {
	const chapters = verseMap(book);
	for (const [chKey, fmt] of Object.entries(data)) {
		const ch = Number(chKey);
		const verses = chapters.get(ch);
		if (!verses) {
			errors.push(`${label}: chapter ${ch} is not in the book`);
			continue;
		}
		let previous: [number, number] | null = null;
		for (const [verse, offset] of fmt.b) {
			const text = verses.get(verse);
			if (text === undefined) {
				errors.push(`${label}: ${ch}:${verse} does not exist`);
			} else if (offset > text.length) {
				errors.push(
					`${label}: ${ch}:${verse} block offset ${offset} exceeds ${text.length} characters`
				);
			}
			if (previous && (verse < previous[0] || (verse === previous[0] && offset < previous[1]))) {
				errors.push(`${label}: block ${ch}:${verse}@${offset} is out of order`);
			}
			previous = [verse, offset];
		}
		for (const [verseKey, offsets] of Object.entries(fmt.l)) {
			const verse = Number(verseKey);
			const text = verses.get(verse);
			if (text === undefined) {
				errors.push(`${label}: line breaks for ${ch}:${verse}, which does not exist`);
				continue;
			}
			let previousOffset = -1;
			for (const offset of offsets) {
				if (offset > text.length) {
					errors.push(
						`${label}: ${ch}:${verse} line offset ${offset} exceeds ${text.length} characters`
					);
				}
				if (offset < previousOffset) {
					errors.push(`${label}: ${ch}:${verse} line offsets are out of order`);
				}
				previousOffset = offset;
			}
		}
	}
}

function validateFormats(
	validate: ReturnType<Ajv2020['compile']>,
	validateManifest: ReturnType<Ajv2020['compile']>,
	errors: string[]
): void {
	const formatDir = join(DATA, 'format');
	const manifestPath = join(formatDir, 'manifest.json');
	const manifest = readJson(manifestPath) as Record<string, string[]>;
	if (!validateManifest(manifest)) {
		errors.push(`format/manifest.json: ${describeErrors(validateManifest)}`);
		return;
	}
	const declared = new Map(Object.entries(manifest).map(([id, books]) => [id, new Set(books)]));
	for (const entry of readdirSync(formatDir, { withFileTypes: true })) {
		if (entry.isDirectory() && !declared.has(entry.name)) {
			errors.push(`format/${entry.name}: directory is missing from manifest.json`);
		}
	}
	for (const [id, books] of declared) {
		const dir = join(formatDir, id);
		if (!existsSync(dir)) {
			errors.push(`format/${id}: directory is missing`);
			continue;
		}
		const textDir = join(DATA, id);
		if (!existsSync(textDir)) {
			errors.push(`format/${id}: no verse-text directory static/data/${id}`);
			continue;
		}
		for (const file of readdirSync(dir)) {
			if (file.endsWith('.json') && !books.has(file.slice(0, -5))) {
				errors.push(`format/${id}/${file}: file is missing from manifest.json`);
			}
		}
		for (const slug of books) {
			const label = `format/${id}/${slug}.json`;
			const path = join(dir, `${slug}.json`);
			if (!existsSync(path)) {
				errors.push(`${label}: file is missing`);
				continue;
			}
			const bookPath = join(textDir, `${slug}.json`);
			if (!existsSync(bookPath)) {
				errors.push(`${label}: no verse text at static/data/${id}/${slug}.json`);
				continue;
			}
			const data = readJson(path);
			if (!validate(data)) {
				errors.push(`${label}: ${describeErrors(validate)}`);
				continue;
			}
			validateFormatFile(
				data as Record<string, { b: [number, number, 0 | 1][]; l: Record<string, number[]> }>,
				label,
				readJson(bookPath) as JsonObject,
				errors
			);
		}
	}
}

/** All schema and cross-reference errors, or an empty array when the data is sound. */
export function validateData(): string[] {
	const ajv = new Ajv2020({ allErrors: true, strict: true });
	const validateParagraphs = ajv.compile(schema('paragraphs.schema.json'));
	const validateFormat = ajv.compile(schema('format.schema.json'));
	const validateManifest = ajv.compile(schema('format-manifest.schema.json'));
	const errors: string[] = [];
	validateSourceParagraphs(validateParagraphs, errors);
	validateFormats(validateFormat, validateManifest, errors);
	return errors;
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
	const errors = validateData();
	if (errors.length) {
		console.error(errors.join('\n'));
		process.exit(1);
	}
	console.log('JSON data: OK');
}
