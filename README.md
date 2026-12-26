# Original Douay-Rheims Bible

The Original Douay-Rheims Bible online: the first complete English Catholic Bible, translated from the Latin Vulgate by the English College at Rheims (New Testament, 1582) and Douai (Old Testament, 1609–1610).

- **Web reader (original & modernized spelling):** [thedouayrheims.com](https://thedouayrheims.com)
- **Wikisource 1:1 transcription (all 3 volumes, 3,062 pages, open for proofreading):** [Bible (Douay-Rheims Original)](<https://en.wikisource.org/wiki/Bible_(Douay-Rheims_Original)>)
  - [Index:1609 Doway Old Testament.pdf](https://en.wikisource.org/wiki/Index:1609_Doway_Old_Testament.pdf) (Vol. 1: Genesis–Job)
  - [Index:1610 Douai Old Testament.pdf](https://en.wikisource.org/wiki/Index:1610_Douai_Old_Testament.pdf) (Vol. 2: Psalms–2 Machabees & Apocrypha)
  - [Index:1582 Rhemes New Testament.pdf](https://en.wikisource.org/wiki/Index:1582_Rhemes_New_Testament.pdf) (Vol. 3: Matthew–Apocalypse)
- **Open dataset (CC0 — JSON, USFM, EPUB, OSIS, DOCX, HTML, SQLite):** [janvier-s/original-douay-rheims](https://github.com/janvier-s/original-douay-rheims)
- **TEI XML companion repos:** [original-douay-rheims-ot](https://github.com/janvier-s/original-douay-rheims-ot) (`A11777.xml`) · [original-douay-rheims-nt](https://github.com/janvier-s/original-douay-rheims-nt) (`A16049.xml`)

## What lives in this repo

```
src/                  # SvelteKit 2 / Svelte 5 web application (thedouayrheims.com)
static/data/
  odr/                # Modernized-spelling Original Douay-Rheims corpus (76 books + annotations)
  odr-original/       # 1582/1609–1610 original-spelling corpus (long s, u/v, vv, macrons)
  reference/          # Prefaces, tables, glossaries, and historical front/back matter
wikisource/
  1609-douai-ot-vol1/ # Generated Wikisource pages, Index, CSS, and fix ledgers (Vol. 1)
  1610-douai-ot-vol2/ # Generated Wikisource pages, Index, CSS, and fix ledgers (Vol. 2)
  1582-rhemes-nt/     # Generated Wikisource pages, Index, CSS, and fix ledgers (Vol. 3)
  mainspace/          # 1,465 transclusion pages for Bible (Douay-Rheims Original)
scripts/
  prepare-data.ts     # Build-time data compiler for the website
  build-export-bundle.ts # Builds the CC0 janvier-s/original-douay-rheims bundle & ebooks
  wikisource/rh.py    # Wikisource generator, linter, fix-ledger engine, and poster
docs/
  audits/             # Living OT and NT audit queues (OT.md, NT.md)
```

## Stack

- **SvelteKit 2** with Svelte 5, **Tailwind CSS 3**, **TypeScript**
- **Cloudflare Pages** (static assets) + **Cloudflare Workers** (dynamic routes)
- **Python 3** (`scripts/wikisource/rh.py`) for Wikisource page generation, linting, and ledger verification

## Local Development

```bash
npm install
npm run dev       # http://localhost:5173
npm run build     # runs prebuild data compilation + validation, then Vite build
npm test          # Vitest suite (including corpus & export invariants)
python3 -m pytest -q scripts/wikisource/tests
```

## Building the Open-Data Export Bundle

To regenerate the [janvier-s/original-douay-rheims](https://github.com/janvier-s/original-douay-rheims) distribution bundle (JSON, USFM, verse-only exports, EPUB, OSIS, DOCX, HTML, and SQLite) from the committed corpus:

```bash
npx tsx scripts/build-export-bundle.ts --out /tmp/odr-modern
ODR_SPELLING=original npx tsx scripts/build-export-bundle.ts --out /tmp/odr-original
```

## Deploy

Pushing to `main` triggers `.github/workflows/deploy.yml`, which builds the site, deploys to Cloudflare Pages via Wrangler, and purges the Cloudflare CDN cache.

## License

- **Website code (`src/`):** All rights reserved; source available for reference.
- **Douay-Rheims Bible text & exported datasets:** Public domain ([CC0 1.0](https://github.com/janvier-s/original-douay-rheims/blob/main/LICENSE)).
