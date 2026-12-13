# AGENTS.md — Workspace Guidelines for AI Agents

This repository (`douayrheimsbible`) contains both the SvelteKit web application for the Douay-Rheims Bible and the tooling/transcription pipeline for the 1582 Rhemes New Testament on Wikisource.

---

## 1. Wikisource: 1582 Rhemes New Testament

The pipeline in `scripts/wikisource/` generates the pages in `wikisource/1582-rhemes-nt/pages/` from `static/data/odr-original` for [Index:1582_Rhemes_New_Testament.pdf](https://en.wikisource.org/wiki/Index:1582_Rhemes_New_Testament.pdf). Read these before you change anything:

- [`wikisource/1582-rhemes-nt/RULES.md`](wikisource/1582-rhemes-nt/RULES.md) says what is allowed: transcription, typography, page conventions, posting. It is the authority.
- [`wikisource/1582-rhemes-nt/PLAYBOOK.md`](wikisource/1582-rhemes-nt/PLAYBOOK.md) says how: sources, the evidence ladder, the `rh.py reconcile` loop, checking a book against the scans, posting.
- [`wikisource/1582-rhemes-nt/BOOKS.md`](wikisource/1582-rhemes-nt/BOOKS.md) gives the status of each book.
- `wikisource/1582-rhemes-nt/fixes/<book>.jsonl` is the fixes ledger: every data fix is one entry, applied with `rh.py fix apply` (RULES §6.5).

Hard rules:

1. **The print wins.** Never modernise ſ, vv, u/v, macrons, ligatures, italics or small caps. `odr-original` and the pages keep the print's misprints; only `odr` is corrected.
2. **Never edit a generated page.** Fix the data or the generator and regenerate. Only the frozen pages (`source: frozen` in `manifest.json`) are edited by hand.
3. **Never reduce fidelity silently.** `E-loss`/`E-shift` mean a print feature was lost: fix the cause. Override only for a decided change, with `--allow-loss`/`--allow-shift FEATURE:SCOPE --reason "…"`, and put the reason in the commit message.
4. **Never post to Wikisource without the owner's approval**, and never revert another editor's change (RULES §7).
5. **Before each commit**, run `python3 -m pytest -q scripts/wikisource/tests` and `python3 -I scripts/wikisource/rh.py lint wikisource/1582-rhemes-nt/pages --quiet` (0 errors).
6. Scripts run as `python3 -I`, text is NFC, and data JSON is written only through `jsonfmt.write_like()` while holding `$(git rev-parse --git-common-dir)/odr-data.lock`.
7. Read the XML and the OCR before the scans; scans cost the most tokens and are the last resort.

---

## 2. Web Application Guidelines (SvelteKit / Cloudflare)

### Tech Stack

- **SvelteKit 2** + **Svelte 5**
- **Tailwind CSS 3**
- **TypeScript**
- **Cloudflare Pages** + **Cloudflare Workers** (KV store for MiniSearch)

### Svelte 5 Conventions

- Use Svelte 5 runes (`$state()`, `$derived()`, `$props()`, `$effect()`).
- Use standard event attributes (`onclick`, `onmouseover`), never legacy `on:click`.
- Existing shared state in `src/lib/stores/` deliberately uses Svelte 4 stores (`writable`). Do not convert shared stores to runes unless requested.
- Build and verification commands:
  ```bash
  npm run check   # svelte-check + tsc
  npm run test    # vitest
  npm run lint    # eslint + prettier
  ```

## 3. Layout — where things go

- `src/` the app · `static/data/` generated Bible data · `tests/` unit tests
- `scripts/` build and data tools (`wikisource/`, `audit/`, `kjv1611/`) · `wikisource/` page sources per edition
- `docs/` only living documentation: `wikisource-publishing.md`, `odr-errata.md`,
  `audits/` (the owner's open work queues: `NT.md`, `OT.md`, `KJV1611.md`; add to these, do not start new audit files), `fixes-ot/` (fix ledgers), `archive/` (finished reports)
- Large or raw data (scans, exports, sources, clips): `~/Data/11.01-douayrheimsbible/`, never in the repo.

Rules for agents:

1. Do not create new files or folders at the repo root.
2. Plans, handoffs, brainstorms, screenshots, logs and scratch output are never committed. Write them
   to `~/Work/00-09-system/02-scratch/<YYYY-MM-DD>-<topic>/` (cleaned up automatically after 30 days).
3. Delete your own temporary files before you finish.
4. Past agent plans and handoffs are archived in `~/Data/11.01-douayrheimsbible/agent-history/`.
