# AGENTS.md: Workspace Guidelines for AI Agents

`douayrheimsbible`: SvelteKit Douay-Rheims Bible app + 1582 Rhemes NT Wikisource tooling/transcription.

## 1. Wikisource: 1582 Rhemes New Testament

`scripts/wikisource/` generates `wikisource/1582-rhemes-nt/pages/` from `static/data/odr-original` for [Index:1582_Rhemes_New_Testament.pdf](https://en.wikisource.org/wiki/Index:1582_Rhemes_New_Testament.pdf). Read before changes:

- `wikisource/1582-rhemes-nt/RULES.md`: authority for transcription, typography, page conventions, posting.
- `wikisource/1582-rhemes-nt/PLAYBOOK.md`: sources, evidence ladder, `rh.py reconcile` loop, per-book scan checks, posting.
- `wikisource/1582-rhemes-nt/BOOKS.md`: book status.
- `wikisource/1582-rhemes-nt/fixes/<book>.jsonl`: one entry per data fix; apply with `rh.py fix apply` (RULES §6.5).

Hard rules:

1. **Print wins:** never modernise ſ, vv, u/v, macrons, ligatures, italics or small caps. `odr-original` and pages keep print misprints; only `odr` is corrected.
2. **Never edit generated pages:** fix data/generator and regenerate. Only frozen pages (`source: frozen` in `manifest.json`) are manual.
3. **Never reduce fidelity silently:** `E-loss`/`E-shift` mean a print feature was lost: fix the cause. Override only for a decided change, with `--allow-loss`/`--allow-shift FEATURE:SCOPE --reason "…"`, and put the reason in the commit message.
4. **Never post without the owner's approval** or revert another editor's change (RULES §7).
5. **Before each commit:** `python3 -m pytest -q scripts/wikisource/tests` and `python3 -I scripts/wikisource/rh.py lint wikisource/1582-rhemes-nt/pages --quiet` (0 errors).
6. Scripts: `python3 -I`; text: NFC; data JSON: only `jsonfmt.write_like()` while holding `$(git rev-parse --git-common-dir)/odr-data.lock`.
7. Read XML and OCR before scans; scans cost the most tokens and are the last resort.

## 2. Web Application Guidelines (SvelteKit / Cloudflare)

**Stack:** SvelteKit 2 + Svelte 5 · Tailwind CSS 3 · TypeScript · Cloudflare Pages + Workers (KV store for MiniSearch).

- Use Svelte 5 runes (`$state()`, `$derived()`, `$props()`, `$effect()`).
- Use standard event attributes (`onclick`, `onmouseover`), never legacy `on:click`.
- Shared state in `src/lib/stores/` deliberately uses Svelte 4 `writable` stores. Do not convert shared stores to runes unless requested.

```bash
npm run check   # svelte-check + tsc
npm run test    # vitest
npm run lint    # eslint + prettier
```

## 3. Layout: where things go

- `src/` app · `static/data/` generated Bible data · `tests/` unit tests.
- `scripts/`: build/data tools (`wikisource/`, `kjv1611/`). `wikisource/`: page sources per edition.
- `docs/`: only living documentation (`wikisource-publishing.md`, `odr-errata.md`, `audits/` for the owner's open work queues: `NT.md`, `OT.md`, `KJV1611.md`; add to these, do not start new audit files; `fixes-ot/` for fix ledgers).
- Large/raw data and archived reports (scans, exports, sources, clips, finished audits): `~/Data/11.01-douayrheimsbible/`, never in the repo.

Rules for agents:

1. Do not create new files or folders at the repo root.
2. Plans, handoffs, brainstorms, screenshots, logs and scratch output are never committed; use `~/Work/00-09-system/02-scratch/<YYYY-MM-DD>-<topic>/` (cleaned up automatically after 30 days).
3. Delete your own temporary files before finishing.
4. Past agent plans and handoffs: `~/Data/11.01-douayrheimsbible/agent-history/`.
