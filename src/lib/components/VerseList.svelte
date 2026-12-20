<script lang="ts">
	import { run } from 'svelte/legacy';

	import { afterNavigate } from '$app/navigation';
	import { onMount, onDestroy, tick } from 'svelte';
	import { browser } from '$app/environment';
	import { get } from 'svelte/store';
	import { prefs } from '$lib/stores/prefs';
	import { studyPanel, scrollTrigger, readerSyncScrolling } from '$lib/stores/studyPanel';
	import type { StudyTab } from '$lib/stores/studyPanel';
	import { readingPosition } from '$lib/stores/reading';
	import MarkerPopover from '$lib/components/MarkerPopover.svelte';
	import { allcapsToSmallcaps, toRoman } from '$lib/utils/text';
	import { injectDropcap, stripOpeningSmallCaps } from '$lib/utils/dropcap';
	import { highlightLemmas, lemmasForPart } from '$lib/utils/lemmas';
	import { getBookBySlug } from '$lib/data/books';
	import { PRINT_CITATION_MARK, PRINT_UNMARKED_MARK, printNoteMarks } from '$lib/utils/printMarks';
	import { applyClarifications, clarificationsForPart } from '$lib/utils/clarifications';
	import type { BookClarifications, Clarification } from '$lib/utils/clarifications';
	import type {
		Verse,
		LemmaSpan,
		ConfChapterFootnotes,
		ConfChapterCommentary
	} from '$lib/data/types';
	import type { TranslationCrossRef, TranslationNote } from '$lib/data/translation-types';
	import {
		loadTranslationCrossRefs,
		loadHaydockCommentary,
		loadTranslationNotes,
		loadConfFootnotes,
		loadConfCommentary,
		loadTranslationFormat,
		loadGlossa,
		loadClarifications
	} from '$lib/data/loader';
	import type {
		HaydockCommentaryEntry,
		BookFormat,
		ChapterFormat,
		GlossaEntry
	} from '$lib/data/loader';
	interface Props {
		verses: Verse[];
		targetVerse: number | undefined;
		bookSlug: string;
		chapterNum: number;
		translationId?: string;
	}

	let { verses, targetVerse, bookSlug, chapterNum, translationId = 'odr' }: Props = $props();
	let isVul = $derived(translationId === 'vul');
	let useRoman = $derived(isVul && $prefs.romanNumerals);
	const verseLabel = (n: number) => (useRoman ? toRoman(n) : String(n));
	/**
	 * Roman numerals run far wider than digits, and a label that outgrows its
	 * box overflows to the right, into the verse text: XXXVIII carries 48px of
	 * ink in the 24px column, and text-align has nothing left to work with.
	 * Sizing the column to the chapter's longest label keeps the numbers right
	 * aligned and every verse starting on the same edge.
	 */
	let verseNumWidth = $derived(
		useRoman
			? // Never below the 1.5rem the column has when it holds digits, so the
				// text edge does not shift about as short chapters are opened.
				`max(1.5rem, ${Math.max(...verses.map((v) => verseLabel(v.verse).length), 1)}ch)`
			: null
	);

	// ── DRC cross-refs (loaded automatically for hover popovers) ────
	// ── Paragraph data (lazy-loaded to avoid 28KB in initial bundle) ────
	type ParagraphStarts = Record<string, Record<number, number[]>>;
	let paragraphStarts: ParagraphStarts | null = $state(null);

	if (browser) {
		import('$lib/data/paragraphs').then((m) => {
			paragraphStarts = m.PARAGRAPH_STARTS;
		});
	}

	// ── Per-translation format (paragraphing + poetry from its own edition) ──
	// The shared paragraph starts above come from CPDV and stand in for every
	// translation. A translation that ships its own sidecar overrides them, so
	// its text is broken up the way its own edition breaks it up.
	let bookFormat: BookFormat | null = $state(null);
	let lastFormatKey = $state('');

	run(() => {
		const key = `${translationId}/${bookSlug}`;
		if (browser && key !== lastFormatKey) {
			lastFormatKey = key;
			bookFormat = null;
			loadTranslationFormat(translationId, bookSlug, fetch).then((f) => {
				if (lastFormatKey === key) bookFormat = f;
			});
		}
	});

	let chapterFormat = $derived(bookFormat?.[String(chapterNum)] ?? null);

	// ── DRC cross-refs (loaded automatically for hover popovers) ────
	let drcCrossRefs: TranslationCrossRef[] | null = $state(null);
	let lastDrcKey = $state('');

	run(() => {
		const key = `${bookSlug}/${chapterNum}`;
		if (browser && translationId === 'drc' && key !== lastDrcKey) {
			lastDrcKey = key;
			loadTranslationCrossRefs('drc', bookSlug, chapterNum, fetch)
				.then((data) => {
					if (`${bookSlug}/${chapterNum}` === lastDrcKey) drcCrossRefs = data;
				})
				.catch(() => {});
		} else if (translationId !== 'drc') {
			drcCrossRefs = null;
		}
	});

	// ── Haydock commentary (loaded for hover popovers) ────
	let haydockCommentary: HaydockCommentaryEntry[] | null = $state(null);
	let lastHaydockKey = $state('');
	let glossa: GlossaEntry[] | null = $state(null);
	let lastGlossaKey = '';

	run(() => {
		const key = `${bookSlug}/${chapterNum}`;
		if (browser && translationId === 'haydock' && key !== lastHaydockKey) {
			lastHaydockKey = key;
			loadHaydockCommentary(bookSlug, chapterNum, fetch)
				.then((data) => {
					if (`${bookSlug}/${chapterNum}` === lastHaydockKey) haydockCommentary = data;
				})
				.catch(() => {});
		} else if (translationId !== 'haydock') {
			haydockCommentary = null;
		}

		if (browser && translationId === 'vul' && key !== lastGlossaKey) {
			lastGlossaKey = key;
			loadGlossa(bookSlug, chapterNum, fetch)
				.then((data) => {
					if (`${bookSlug}/${chapterNum}` === lastGlossaKey) glossa = data;
				})
				.catch(() => {});
		} else if (translationId !== 'vul') {
			glossa = null;
		}
	});

	// ── Translation notes (DRC / CPDV / Knox) ────────────────────────
	let translationNotes: TranslationNote[] | null = $state(null);
	let lastTranslationNotesKey = $state('');
	let hasTranslationNotes = $derived(
		translationId === 'drc' || translationId === 'cpdv' || translationId === 'knox'
	);
	run(() => {
		const key = `${translationId}/${bookSlug}/${chapterNum}`;
		if (browser && hasTranslationNotes && key !== lastTranslationNotesKey) {
			lastTranslationNotesKey = key;
			const id = translationId;
			loadTranslationNotes(id, bookSlug, chapterNum, fetch)
				.then((data) => {
					if (`${id}/${bookSlug}/${chapterNum}` === lastTranslationNotesKey)
						translationNotes = data;
				})
				.catch(() => {});
		} else if (!hasTranslationNotes) {
			translationNotes = null;
		}
	});

	// ── Confraternity footnotes + commentary ─────────────────────────
	let confFootnotes: ConfChapterFootnotes | null = $state(null);
	let confCommentary: ConfChapterCommentary | null = $state(null);
	let lastConfKey = $state('');
	run(() => {
		const key = `${bookSlug}/${chapterNum}`;
		if (browser && translationId === 'conf' && key !== lastConfKey) {
			lastConfKey = key;
			loadConfFootnotes(bookSlug, chapterNum, fetch)
				.then((data) => {
					if (`${bookSlug}/${chapterNum}` === lastConfKey) confFootnotes = data;
				})
				.catch(() => {});
			loadConfCommentary(bookSlug, chapterNum, fetch)
				.then((data) => {
					if (`${bookSlug}/${chapterNum}` === lastConfKey) confCommentary = data;
				})
				.catch(() => {});
		} else if (translationId !== 'conf') {
			confFootnotes = null;
			confCommentary = null;
		}
	});

	// ── Unified annotated-verse set ──────────────────────────────────
	// Drives the dotted underline + click handler for every translation.
	let annotatedVerseSet = $derived.by(() => {
		const set = new Set<number>();
		if (translationId === 'odr') {
			for (const v of verses) if (v.has_annotation) set.add(v.verse);
			return set;
		}
		if (translationId === 'haydock') {
			if (haydockCommentary) for (const e of haydockCommentary) set.add(e.verse);
			return set;
		}
		if (translationId === 'vul') {
			if (glossa) for (const e of glossa) set.add(e.verse);
			return set;
		}
		if (hasTranslationNotes) {
			if (translationNotes) for (const n of translationNotes) set.add(n.verse);
			if (translationId === 'drc' && drcCrossRefs) for (const c of drcCrossRefs) set.add(c.verse);
			return set;
		}
		if (translationId === 'conf') {
			if (confFootnotes) for (const fn of confFootnotes.footnotes) set.add(fn.verse);
			if (confCommentary) {
				for (const s of confCommentary.sections) {
					for (let v = s.startVerse; v <= s.endVerse; v++) set.add(v);
				}
			}
			return set;
		}
		return set;
	});

	let verseEls: Record<number, HTMLElement> = $state({});

	// Lazy-load text-vide only when bionic reading is first enabled
	let textVideFn: ((_text: string, _opts: object) => string) | null = $state(null);
	let bionicReady = $state(false);
	run(() => {
		if ($prefs.bionicReading && !textVideFn) {
			import('text-vide').then((m) => {
				textVideFn = m.textVide;
				bionicReady = true;
			});
		} else if (!$prefs.bionicReading) {
			bionicReady = false;
		}
	});

	function applyBionic(text: string): string {
		if (!textVideFn) return text;
		const fixation = $prefs.bionicFixation ?? 3;
		const saccade = $prefs.bionicSaccade ?? 0;
		const bionic = textVideFn(text, { fixationPoint: fixation });
		if (saccade === 0) return bionic;
		let n = 0;
		return bionic.replace(/<b>([^<]*)<\/b>/g, (_match, inner) => {
			n++;
			return n % (saccade + 1) === 1 ? `<b>${inner}</b>` : inner;
		});
	}

	// applySmallCaps is no longer needed — allcapsToSmallcaps handles <sc> tags directly.

	/** Strip <cr> and <na> tags+content for reading mode. Optionally strip <i> tags. */
	function stripStudyMarkers(text: string, showItalics: boolean): string {
		let t = text
			.replace(/<cr>[^<]*<\/cr>/g, '')
			.replace(/<na>[^<]*<\/na>/g, '')
			.replace(/  +/g, ' ')
			.trim();
		if (!showItalics) {
			t = t.replace(/<\/?i>/g, '');
		}
		return t;
	}

	/** Render <cr> and <na> content as clickable accent superscript for study mode.
	 *  Handles multi-marker patterns like [1][2], [1](d), (a)(a), (a)[1].
	 *  Embeds data-verse so hover can look up content without DOM traversal. */
	function renderStudyMarkers(text: string, verseNum: number): string {
		// In the original-spelling NT the buttons show the printed marks; the
		// label stays in data-marker, so lookup and scrolling are unchanged.
		const marks = noteMarksByVerse?.get(verseNum);
		function mkCr(n: string) {
			const shown = noteMarksByVerse ? PRINT_CITATION_MARK : n;
			return `<button class="study-marker" data-marker-type="cross_ref" data-marker="${n}" data-verse="${verseNum}" aria-label="Cross-reference ${n}">${shown}</button>`;
		}
		function mkNote(l: string) {
			const shown = noteMarksByVerse ? (marks?.get(l) ?? l) : l;
			return `<button class="study-marker" data-marker-type="note" data-marker="${l}" data-verse="${verseNum}" aria-label="Note ${l}">${shown}</button>`;
		}
		function mkEditorial(l: string) {
			return `<button class="study-marker editorial-marker" data-marker-type="editorial" data-marker="${l}" data-verse="${verseNum}" aria-label="Editorial note">${l}</button>`;
		}

		// A citation stored at the very end of the verse stands in the print's
		// margin with no * in the text, so it gets the unmarked sign.
		if (noteMarksByVerse) {
			text = text.replace(/<cr>\[(\d+)\]<\/cr>\s*$/, (_, n) =>
				mkCr(n).replace(`>${PRINT_CITATION_MARK}</button>`, `>${PRINT_UNMARKED_MARK}</button>`)
			);
		}
		// <cr> may contain [N] cross-refs and (x) note refs mixed together
		text = text.replace(/<cr>(.*?)<\/cr>/g, (_, content) => {
			const buttons: string[] = [];
			for (const m of content.matchAll(/\[(\d+)\]/g)) buttons.push(mkCr(m[1]));
			for (const m of content.matchAll(/\((\w+)\)/g)) buttons.push(mkNote(m[1]));
			return buttons.length > 0 ? buttons.join('') : content;
		});

		// <na> may contain (x) note refs, [N] refs, or (†) editorial markers
		text = text.replace(/<na>(.*?)<\/na>/g, (_, content) => {
			if (content === '(†)') return mkEditorial('†');
			const buttons: string[] = [];
			for (const m of content.matchAll(/\((\w+)\)/g)) buttons.push(mkNote(m[1]));
			for (const m of content.matchAll(/\[(\d+)\]/g)) buttons.push(mkNote(m[1]));
			return buttons.length > 0 ? buttons.join('') : content;
		});

		return text;
	}

	/** Unicode superscript digits → regular digit */
	const SUPER_TO_DIGIT: Record<string, string> = {
		'\u2070': '0',
		'\u00B9': '1',
		'\u00B2': '2',
		'\u00B3': '3',
		'\u2074': '4',
		'\u2075': '5',
		'\u2076': '6',
		'\u2077': '7',
		'\u2078': '8',
		'\u2079': '9'
	};
	const SUPER_RE = /[\u2070\u00B9\u00B2\u00B3\u2074-\u2079]+/g;

	/** Convert DRC superscript markers (¹²³) to clickable buttons in study mode */
	function renderDrcMarkers(text: string, verseNum: number): string {
		return text.replace(SUPER_RE, (match) => {
			const num = match
				.split('')
				.map((c) => SUPER_TO_DIGIT[c] ?? c)
				.join('');
			return `<button class="study-marker" data-marker-type="drc-crossref" data-marker="${num}" data-verse="${verseNum}" aria-label="Cross-reference ${num}">${num}</button>`;
		});
	}

	/** Convert Haydock superscript markers (¹²³) to clickable buttons in study mode */
	function renderHaydockMarkers(text: string, verseNum: number): string {
		return text.replace(SUPER_RE, (match) => {
			const num = match
				.split('')
				.map((c) => SUPER_TO_DIGIT[c] ?? c)
				.join('');
			return `<button class="study-marker" data-marker-type="haydock-commentary" data-marker="${num}" data-verse="${verseNum}" aria-label="Commentary ${num}">${num}</button>`;
		});
	}

	/** Strip DRC superscript markers in reading mode */
	function stripDrcMarkers(text: string): string {
		return text.replace(SUPER_RE, '');
	}

	/**
	 * Editorial labels the Vulgate carries inline: the speakers of the Canticle
	 * (<Sponsa>, <Chorus Adolescentularum>), the Hebrew letters heading each
	 * stanza of Lamentations (<Aleph>), and headings like <Prologus>.
	 *
	 * They are distinguished from the markup tags by their leading capital, and
	 * without this they reach the DOM as unknown empty elements and vanish.
	 */
	const SPEAKER_RE = /<([A-ZÀ-Þ][^<>]*)>/g;
	function renderSpeakerLabels(text: string): string {
		return text.replace(
			SPEAKER_RE,
			(_m, label: string) => `<span class="speaker">${label}</span> `
		);
	}

	function renderVerse(
		text: string,
		bionic: boolean,
		isStudy: boolean,
		showItalics: boolean,
		verseNum: number,
		smallCaps: boolean,
		isChapterOpen: boolean = false,
		isDropcap: boolean = false,
		lemmas: LemmaSpan[] | null = null,
		clar: Clarification[] | null = null
	): string {
		// Before anything else: the offsets are into the text as it is stored.
		let t =
			lemmas && lemmas.length > 0
				? highlightLemmas(text, lemmas, verseNum, isStudy, noteMarksByVerse !== null)
				: text;
		if (SPEAKER_RE.test(t)) {
			SPEAKER_RE.lastIndex = 0;
			t = renderSpeakerLabels(t);
		}
		// Superscript markers (¹²³) — convert to buttons in study mode, strip in reading mode
		if (SUPER_RE.test(t)) {
			SUPER_RE.lastIndex = 0;
			if (isStudy) {
				t =
					translationId === 'haydock'
						? renderHaydockMarkers(t, verseNum)
						: renderDrcMarkers(t, verseNum);
			} else {
				t = stripDrcMarkers(t);
			}
		}
		if (isStudy) {
			t = renderStudyMarkers(t, verseNum);
		} else {
			t = stripStudyMarkers(t, showItalics);
		}
		const t2 = bionic ? applyBionic(t) : t;
		// The opening run stays in small caps after the drop cap, as the print sets it.
		// With small caps off, unwrap it so the drop cap still finds its letter.
		const t3 = isChapterOpen && !smallCaps ? stripOpeningSmallCaps(t2) : t2;
		const result = smallCaps ? allcapsToSmallcaps(t3) : t3;
		// Dropcap: only when bionic is off (bionic wraps letters in <b>, complicating injection)
		const final = isDropcap && !bionic ? injectDropcap(result) : result;
		// Last, so it sees the finished HTML: marker buttons, bionic <b> runs and the drop cap.
		return clar ? applyClarifications(final, clar) : final;
	}

	// ── Marker click handling ────────────────────────────────────────

	function handleMarkerClick(e: MouseEvent, fallbackVerse: number) {
		const btn = (e.target as HTMLElement).closest('[data-marker-type]') as HTMLElement | null;
		if (!btn) return;
		e.stopPropagation();
		const type = btn.dataset.markerType as
			| 'cross_ref'
			| 'note'
			| 'editorial'
			| 'drc-crossref'
			| 'haydock-commentary'
			| 'lemma';
		const marker = btn.dataset.marker ?? '';
		const verseNum = parseInt(btn.dataset.verse ?? String(fallbackVerse));
		if (type === 'drc-crossref') {
			// Switch to Cross-Refs tab and scroll to the marker
			studyPanel.update((s) => ({ ...s, activeTab: 'cross-refs' as StudyTab }));
			scrollTrigger.set({ verse: verseNum, type: 'cross_ref', marker });
			return;
		}
		if (type === 'haydock-commentary') {
			studyPanel.update((s) => ({
				...s,
				activeTab: 'commentary' as StudyTab,
				annotatedVerse: verseNum
			}));
			scrollTrigger.set({ verse: verseNum, type: 'annotation', marker });
			return;
		}
		if (type === 'lemma') {
			// The tint is a second way into the annotation the inline marker already
			// opens, so it routes to the same place with the part it belongs to.
			studyPanel.update((s) => ({ ...s, annotatedVerse: verseNum }));
			scrollTrigger.set({ verse: verseNum, type: 'annotation', marker });
			return;
		}
		if (type === 'editorial') {
			studyPanel.update((s) => ({ ...s, activeTab: 'notes' as StudyTab }));
			scrollTrigger.set({ verse: verseNum, type: 'editorial', marker });
			return;
		}
		studyPanel.update((s) => ({ ...s, annotatedVerse: verseNum }));
		scrollTrigger.set({ verse: verseNum, type, marker });
	}

	// ── Verse click (annotation) ─────────────────────────────────────

	function openAnnotation(verse: number) {
		studyPanel.update((s) => ({ ...s, annotatedVerse: verse }));
		scrollTrigger.set({ verse, type: 'annotation' });
	}

	function handleVerseClick(e: MouseEvent, v: Verse) {
		// Don't fire if a marker was clicked (handled above)
		if ((e.target as HTMLElement).closest('[data-marker-type]')) return;
		if (!annotatedVerseSet.has(v.verse)) return;
		openAnnotation(v.verse);
	}

	// ── Copy a verse link (reading mode, ODR) ───────────────────────
	// Study mode has its own copy button in the study panel; here a click on a verse number copies
	// /odr/<book>/<chapter>/<verse>, whose share card carries the verse text.

	let copiedVerse: number | null = $state(null);
	let copiedTimer: ReturnType<typeof setTimeout> | null = null;

	function handleNumberClick(e: MouseEvent) {
		if (!canCopyVerseLink) return;
		const el = (e.target as HTMLElement).closest<HTMLElement>('[data-copy-verse]');
		if (!el) return;
		const verse = Number(el.dataset.copyVerse);
		const url = `${window.location.origin}/odr/${bookSlug}/${chapterNum}/${verse}`;
		navigator.clipboard?.writeText(url).then(
			() => {
				copiedVerse = verse;
				if (copiedTimer) clearTimeout(copiedTimer);
				copiedTimer = setTimeout(() => (copiedVerse = null), 1800);
			},
			() => {}
		);
	}

	// ── Inline clarifications (ODR only, off by default) ─────────────

	let clarData: BookClarifications | null = $state(null);
	// Clarifications are keyed to the modern wording, so they stay off in original spelling.
	let clarOn = $derived(
		translationId === 'odr' &&
			($prefs.showClarifications ?? false) &&
			($prefs.spelling ?? 'modern') === 'modern'
	);
	$effect(() => {
		if (!clarOn) return;
		let live = true;
		loadClarifications(bookSlug, fetch)
			.then((d) => {
				if (live) clarData = d;
			})
			.catch(() => {});
		return () => {
			live = false;
		};
	});
	let verseTextByNum = $derived(new Map(verses.map((v) => [v.verse, v.text])));
	const partVerseText = (n: number) => verseTextByNum.get(n) ?? '';
	function clarsFor(verse: number): Clarification[] | undefined {
		return clarOn ? clarData?.[chapterNum]?.[verse] : undefined;
	}

	// ── Marker hover popover ─────────────────────────────────────────

	interface PopoverState {
		label: string;
		content: string;
		/** Table of Epistles and Gospels text, set apart from the printed note. */
		table?: string;
		/** The whole note comes from the Table (no margin note in the print). */
		tableOnly?: boolean;
		type: 'cross_ref' | 'note';
	}

	let openPopover: PopoverState | null = $state(null);
	let popoverAnchorEl: HTMLElement | null = $state(null);
	let hoverTimer: ReturnType<typeof setTimeout> | null = null;

	/** Split concatenated Bible references onto separate lines.
	 *  Detects new reference starts: ". " followed by a capital+lowercase word
	 *  (e.g. "Isa.", "Ezech.") or a digit-prefix book (e.g. "1. Cor.", "2. Reg."). */
	function splitCrossRefLines(text: string): string {
		return text.replace(/\.\s+(?=\d+\.\s+[A-Z]|[A-Z][a-z])/g, '.\n').trim();
	}

	function resolveMarkerContent(btn: HTMLElement): PopoverState | null {
		const type = btn.dataset.markerType as
			| 'cross_ref'
			| 'note'
			| 'drc-crossref'
			| 'haydock-commentary'
			| 'lemma';
		const marker = btn.dataset.marker ?? '';
		const verseNum = parseInt(btn.dataset.verse ?? '0');

		// The tint says nothing a preview could add, and its marker is a part
		// number, which would otherwise be read as a note label further down.
		if (type === 'lemma') return null;

		if (type === 'drc-crossref') {
			const cr = drcCrossRefs?.find((c) => c.marker === parseInt(marker));
			if (!cr) return null;
			return { label: marker, content: cr.refs, type: 'cross_ref' };
		}

		if (type === 'haydock-commentary') {
			const entry = haydockCommentary?.find((c) => c.verse === verseNum && c.marker === marker);
			if (!entry) return null;
			// Show first 200 chars of commentary in popover
			const preview = entry.text.replace(/<hr>/g, ' — ').slice(0, 200);
			return {
				label: marker,
				content: preview + (entry.text.length > 200 ? '...' : ''),
				type: 'note'
			};
		}

		const verse = verseNum > 0 ? verses.find((v) => v.verse === verseNum) : null;
		if (!verse) return null;

		if (type === 'cross_ref') {
			const idx = parseInt(marker) - 1;
			const ref = verse.cross_refs?.[idx];
			if (!ref) return null;
			return { label: marker, content: splitCrossRefLines(ref.text), type };
		} else {
			const note = verse.notes?.find(
				(n) => n.label === marker || n.label === `(${marker})` || n.label === `[${marker}]`
			);
			if (!note) return null;
			return {
				label: note.label,
				content: note.text,
				table: note.table_text,
				tableOnly: note.table_only,
				type
			};
		}
	}

	function handleMarkerMouseover(e: Event) {
		const btn = (e.target as HTMLElement).closest('.study-marker') as HTMLElement | null;
		if (!btn) return;
		if (hoverTimer) {
			clearTimeout(hoverTimer);
			hoverTimer = null;
		}
		const data = resolveMarkerContent(btn);
		if (!data) return;
		openPopover = data;
		popoverAnchorEl = btn;
	}

	function handleMarkerMouseout(e: Event) {
		const btn = (e.target as HTMLElement).closest('.study-marker') as HTMLElement | null;
		if (!btn) return;
		schedulePopoverDismiss();
	}

	function schedulePopoverDismiss() {
		hoverTimer = setTimeout(() => {
			openPopover = null;
			popoverAnchorEl = null;
			hoverTimer = null;
		}, 120);
	}

	function cancelPopoverDismiss() {
		if (hoverTimer) {
			clearTimeout(hoverTimer);
			hoverTimer = null;
		}
	}

	function dismissPopover() {
		cancelPopoverDismiss();
		openPopover = null;
		popoverAnchorEl = null;
	}

	// ── IntersectionObserver for scroll sync ─────────────────────────

	let verseObserver: IntersectionObserver | null = $state(null);
	// Suppress activeVerse updates while programmatically scrolling the reader
	// to avoid triggering a redundant panel re-scroll.
	let programmaticReaderScroll = false;
	let programmaticReaderScrollTimer: ReturnType<typeof setTimeout> | null = null;
	// Track all currently-intersecting verses so we can always pick the topmost one.
	// This fixes scroll-up: multiple verses may intersect simultaneously and the last
	// entry in the batch is not reliably the topmost one.
	const intersectingReaderVerses = new Map<number, number>(); // verse → boundingClientRect.top

	onMount(async () => {
		mounted = true;
		// Let the reactive {#each} re-render with isStudy=true before observing.
		await tick();
		if (!browser) return;
		verseObserver = new IntersectionObserver(
			(entries) => {
				for (const entry of entries) {
					const vNum = parseInt((entry.target as HTMLElement).dataset.verseNum ?? '0');
					if (vNum <= 0) continue;
					if (entry.isIntersecting) {
						intersectingReaderVerses.set(vNum, entry.boundingClientRect.top);
					} else {
						intersectingReaderVerses.delete(vNum);
					}
				}
				if (programmaticReaderScroll || intersectingReaderVerses.size === 0) return;
				// With infinite scroll, several chapters' VerseList instances can be mounted
				// at once. Only the one matching the reader's current chapter may drive the
				// panel — otherwise a preloaded neighboring chapter's observer can win the
				// race and point the panel at the wrong chapter's section.
				const pos = get(readingPosition);
				if (!pos || bookSlug !== pos.bookSlug || chapterNum !== pos.chapter) return;
				// Pick the topmost intersecting verse (smallest top value)
				const active = [...intersectingReaderVerses.entries()].sort((a, b) => a[1] - b[1])[0][0];
				// Clear annotatedVerse on free scroll so the underline doesn't persist on
				// the wrong verse as the user scrolls past verses they didn't select.
				studyPanel.update((s) => ({ ...s, activeVerse: active, annotatedVerse: null }));
			},
			{ rootMargin: '-0% 0px -70% 0px' } // top ~30% of viewport
		);

		// Observe existing verse elements
		for (const [, el] of Object.entries(verseEls)) {
			if (el) verseObserver.observe(el);
		}

		setupPanelSync();
	});

	// Re-observe when verses change.
	// Disconnect first so we don't double-observe if Svelte re-runs this block.
	// verseEls entries are kept — bind:this keeps them current; the loop below
	// re-registers only live elements (el is non-null for mounted nodes).
	run(() => {
		if (verseObserver && verses) {
			verseObserver.disconnect();
			intersectingReaderVerses.clear();
			for (const [, el] of Object.entries(verseEls)) {
				if (el) verseObserver.observe(el);
			}
		}
	});

	onDestroy(() => {
		verseObserver?.disconnect();
		panelSyncUnsub?.();
		if (hoverTimer) clearTimeout(hoverTimer);
		if (programmaticReaderScrollTimer) clearTimeout(programmaticReaderScrollTimer);
	});

	// Scroll to target verse after navigation
	afterNavigate(() => {
		if (targetVerse && verseEls[targetVerse]) {
			verseEls[targetVerse].scrollIntoView({ behavior: 'instant', block: 'center' });
		}
	});

	// Panel→reader sync: scroll the reader window when the panel observer moves to a verse.
	// Uses a direct store subscription instead of $: reactives to avoid Svelte's reactive
	// batching potentially running the scroll check with stale verseEls.
	// Guard with chapterNum/bookSlug so only the active chapter's VerseList scrolls
	// (with infinite scroll, multiple VerseList instances can be in the DOM at once).
	let panelSyncUnsub: (() => void) | null = null;
	let lastSyncedVerse: number | null = null;

	function setupPanelSync() {
		panelSyncUnsub?.();
		// Pre-seed with current value so the immediate subscribe fire on mount doesn't
		// treat a stale panelScrollVerse as a new event and jump the reader to that verse.
		lastSyncedVerse = get(studyPanel).panelScrollVerse;
		panelSyncUnsub = studyPanel.subscribe((state) => {
			if (state.panelScrollVerse === lastSyncedVerse) return;
			lastSyncedVerse = state.panelScrollVerse;
			if (state.panelScrollVerse == null) return;
			if (!get(prefs).annotationSync) return;
			const pos = get(readingPosition);
			if (!pos || bookSlug !== pos.bookSlug || chapterNum !== pos.chapter) return;
			const el = verseEls[state.panelScrollVerse];
			if (el) {
				programmaticReaderScroll = true;
				readerSyncScrolling.set(true);
				if (programmaticReaderScrollTimer) clearTimeout(programmaticReaderScrollTimer);
				el.scrollIntoView({ behavior: 'smooth', block: 'center' });
				programmaticReaderScrollTimer = setTimeout(() => {
					programmaticReaderScroll = false;
					readerSyncScrolling.set(false);
				}, 800);
			}
		});
	}

	// mounted gate: keeps isStudy false during SSR/pre-render (where readingMode
	// defaults to 'reading'), so the hydrated HTML matches the pre-rendered HTML.
	// After onMount fires, isStudy flips to the real value → triggers {#each}
	// re-render → renderStudyMarkers runs and injects the marker buttons.
	let mounted = $state(false);
	let isStudy = $derived(mounted && $prefs.readingMode === 'study');
	let canCopyVerseLink = $derived(!isStudy && translationId === 'odr');

	/** The catchword spans to tint, by verse.
	 *
	 *  ODR alone records them, and only study mode shows them: the tint leads to
	 *  the annotation panel, and outside study mode there is no panel to lead to.
	 *  Hanging it on isStudy also keeps it clear of hydration, which discards a
	 *  client {@html} that disagrees with the server's. isStudy is false until
	 *  mount, so the server never renders a tint and the client always re-renders
	 *  once it is up. */
	let lemmaByVerse = $derived(
		isStudy && translationId === 'odr'
			? new Map(verses.filter((v) => v.lemmas?.length).map((v) => [v.verse, v.lemmas!]))
			: null
	);
	/** The 1582 Rheims NT in original spelling shows its printed marks (*, ∷, ‖)
	 *  in place of our numbers. The modern text, and the 1609 OT, whose marks
	 *  have not been checked against the print yet, keep the numbers. */
	let printMarks = $derived(
		translationId === 'odr' &&
			($prefs.spelling ?? 'modern') === 'original' &&
			getBookBySlug(bookSlug)?.testament === 'NT'
	);
	/** label → printed mark, by verse; null when the numbers are shown. */
	let noteMarksByVerse = $derived(
		printMarks ? new Map(verses.map((v) => [v.verse, printNoteMarks(v.notes)])) : null
	);
	let activeAnnotatedVerse = $derived($studyPanel.annotatedVerse);
	let showItalics = $derived($prefs.showItalics);
	let showSmallCaps = $derived($prefs.showSmallCaps ?? true);
	let bionic = $derived($prefs.bionicReading && bionicReady);

	// Group verses into paragraphs using the paragraph reference data
	function groupIntoParagraphs(
		vv: Verse[],
		slug: string,
		ch: number,
		starts: ParagraphStarts | null
	): Verse[][] {
		const chStarts = starts?.[slug]?.[ch] ?? [];
		// A stanza heading always opens a paragraph, with or without paragraph data.
		if (chStarts.length === 0 && !vv.some((v) => v.heading)) return [vv];
		const startSet = new Set(chStarts);
		const groups: Verse[][] = [];
		let current: Verse[] = [];
		for (const v of vv) {
			if ((startSet.has(v.verse) || v.heading) && current.length > 0) {
				groups.push(current);
				current = [];
			}
			current.push(v);
		}
		if (current.length > 0) groups.push(current);
		return groups;
	}
	// ── Reading blocks ──────────────────────────────────────────────────
	//
	// A block is one paragraph of prose or one stanza of poetry. Where the
	// translation ships its own format sidecar the blocks come from its own
	// edition, poetry included; otherwise they are the shared CPDV paragraphs,
	// which is what every translation used before the sidecars existed.

	type Part = { verse: number; text: string; verseStart: boolean; off: number };
	type ReadingBlock = { poetry: boolean; lines: Part[][]; heading?: string };

	function buildBlocks(
		vv: Verse[],
		fmt: ChapterFormat | null,
		slug: string,
		ch: number,
		starts: ParagraphStarts | null
	): ReadingBlock[] {
		if (!fmt) {
			return groupIntoParagraphs(vv, slug, ch, starts).map((group) => ({
				poetry: false,
				heading: group[0].heading,
				lines: [group.map((v) => ({ verse: v.verse, text: v.text, verseStart: true, off: 0 }))]
			}));
		}

		const startsBy = new Map<number, { off: number; poetry: boolean }[]>();
		for (const [v, off, kind] of fmt.b) {
			startsBy.set(v, [...(startsBy.get(v) ?? []), { off, poetry: kind === 1 }]);
		}

		const blocks: ReadingBlock[] = [];
		// A heading waits for the next block opened, whether the heading verse
		// opens it itself or the format sidecar opens one at the verse's start.
		let pendingHeading: string | undefined;
		const openBlock = (poetry: boolean) => {
			blocks.push({ poetry, lines: [[]], heading: pendingHeading });
			pendingHeading = undefined;
		};
		const newLine = () => {
			blocks[blocks.length - 1]?.lines.push([]);
		};
		const currentLine = (): Part[] => {
			const b = blocks[blocks.length - 1];
			return b.lines[b.lines.length - 1];
		};

		for (const verse of vv) {
			const bs = [...(startsBy.get(verse.verse) ?? [])].sort((a, b) => a.off - b.off);
			const breaks = [...(fmt.l[String(verse.verse)] ?? [])].sort((a, b) => a - b);

			// Inside a stanza every verse opens its own line, which is how the
			// source lays out poetry and why those breaks are not stored.
			const open = blocks[blocks.length - 1];
			const opensAtStart = bs.some((b) => b.off === 0);
			if (verse.heading) {
				pendingHeading = verse.heading;
				if (!opensAtStart) openBlock(open?.poetry ?? false);
			} else {
				if (open?.poetry && !opensAtStart) newLine();
				if (!open) openBlock(false);
			}

			const events = [
				...bs.map((b) => ({ off: b.off, block: true, poetry: b.poetry })),
				...breaks.map((o) => ({ off: o, block: false, poetry: false }))
			].sort((a, b) => a.off - b.off || (a.block ? -1 : 1));

			let pos = 0;
			let started = false;
			const emit = (text: string, off: number) => {
				if (!text.trim()) return;
				currentLine().push({ verse: verse.verse, text, verseStart: !started, off });
				started = true;
			};

			for (const e of events) {
				if (e.off > pos) {
					emit(verse.text.slice(pos, e.off), pos);
					pos = e.off;
				}
				if (e.block) openBlock(e.poetry);
				else newLine();
			}
			emit(verse.text.slice(pos), pos);
		}

		return blocks.filter((b) => b.lines.some((l) => l.length > 0));
	}

	let blocks = $derived(buildBlocks(verses, chapterFormat, bookSlug, chapterNum, paragraphStarts));

	// Two ways to show where a paragraph begins: hang its opening verse number
	// out in the margin, or indent its first line the way a book does. Doing
	// both would say the same thing twice, so the indent takes over whenever
	// the hanging numbers are turned off.
	let hangingNumbers = $derived($prefs.hangingVerseNumbers ?? false);
	let indentParagraphs = $derived($prefs.showVerseNumbers ? !hangingNumbers : true);
	/**
	 * A gutter is only worth reserving if a number is going to hang in it.
	 * Genesis opens its first paragraph on a dropcap and the next one in the
	 * middle of a verse, so nothing ever fills the indent and the chapter reads
	 * as pushed off its own left edge. Settled for the chapter rather than the
	 * paragraph: were each paragraph to decide for itself, the ones opening
	 * mid-verse would start a gutter's width left of the ones that do not.
	 */
	let proseHangs = $derived(
		$prefs.showVerseNumbers &&
			hangingNumbers &&
			blocks.some(
				(blk, bi) =>
					!blk.poetry && blk.lines[0][0]?.verseStart && !(bi === 0 && ($prefs.showDropcap ?? true))
			)
	);

	let showDropcap = $derived(($prefs.showDropcap ?? true) && !bionic);
	/**
	 * A chapter that opens on a one-line verse (Genesis 1:1) leaves the drop
	 * cap hanging below its own text. A book lets the next line run on beside
	 * the cap rather than drop under it, keeping the page's line rhythm.
	 *
	 * Paragraph view gets that from the float itself: nothing contains it, so
	 * the next paragraph's first line wraps beside it, and all that is needed
	 * is to drop that line's indent. Verse view cannot: each row is its own
	 * formatting context and grows to hold the cap. There the row is pulled
	 * back up to its text (capPull) and the next verse's first line indented
	 * past the cap (capIndent). Both depend on how the text wraps, so both are
	 * measured, against the text's line boxes rather than the row's height,
	 * which the cap itself props open.
	 */
	let capPull = $state(0);
	let capIndent = $state(0);
	$effect(() => {
		// Rerun whenever what is on the page changes.
		void [verses, blocks, $prefs, showDropcap];
		if (!browser || !showDropcap) {
			capPull = capIndent = 0;
			return;
		}
		let host: HTMLElement | null = null;
		const measure = () => {
			const cap = verseEls[verses[0]?.verse]?.querySelector<HTMLElement>('.dropcap');
			host = cap?.closest('p') ?? null;
			if (!cap || !host) return void (capPull = capIndent = 0);
			const c = cap.getBoundingClientRect();
			const h = host.getBoundingClientRect();
			const width = Math.ceil(c.right - h.left + parseFloat(getComputedStyle(cap).marginRight));
			const row = host.closest('li');
			if (!row) {
				capPull = 0;
				const nextTop = host.nextElementSibling?.getBoundingClientRect().top ?? Infinity;
				capIndent = c.bottom > nextTop + 1 ? width : 0;
				return;
			}
			// The text after the cap, rounded out to whole line boxes.
			const range = document.createRange();
			range.setStartAfter(cap);
			range.setEnd(host, host.childNodes.length);
			const lh = parseFloat(getComputedStyle(host).lineHeight);
			const lines = Math.max(
				1,
				Math.ceil((range.getBoundingClientRect().bottom - h.top) / lh - 0.01)
			);
			const hang = c.bottom - (h.top + lines * lh);
			const next = row.nextElementSibling;
			const gap = next ? parseFloat(getComputedStyle(next).marginTop) : 0;
			capPull = hang > 0 ? hang : 0;
			capIndent = hang > gap + 1 ? width : 0;
		};
		const ro = new ResizeObserver(measure);
		tick().then(() => {
			measure();
			if (host) ro.observe(host);
		});
		document.fonts?.ready.then(measure);
		return () => ro.disconnect();
	});
</script>

{#if $prefs.paragraphView}
	{#each blocks as blk, bi (blk.lines[0][0].verse + (blk.poetry ? 'y' : 'p') + bi)}
		{#if blk.heading}
			<h2 class="stanza-heading font-reader" class:stanza-heading-first={bi === 0}>
				{blk.heading}
			</h2>
		{/if}
		<!-- svelte-ignore a11y_no_static_element_interactions, a11y_click_events_have_key_events, a11y_no_noninteractive_element_interactions -->
		<p
			class="para-block font-reader leading-[var(--line-height-reader)] text-[length:var(--font-size-reader)]"
			class:text-justify={$prefs.justifiedText && !blk.poetry}
			class:poetry-block={blk.poetry}
			class:bionic-fade={bionic}
			class:para-hanging={$prefs.showVerseNumbers && (blk.poetry || proseHangs) && !useRoman}
			class:para-hanging-roman={$prefs.showVerseNumbers && (blk.poetry || proseHangs) && useRoman}
			class:para-indent={indentParagraphs &&
				bi > 0 &&
				!blk.poetry &&
				!blk.heading &&
				!(bi === 1 && capIndent > 0)}
			class:para-clear-cap={bi === 1 &&
				$prefs.showVerseNumbers &&
				(blk.poetry || (proseHangs && blk.lines[0][0]?.verseStart))}
			style={bi > 0 && !indentParagraphs && !blk.heading ? 'margin-top: 1em' : ''}
			onmouseover={isStudy ? handleMarkerMouseover : undefined}
			onfocus={isStudy ? handleMarkerMouseover : undefined}
			onmouseout={isStudy ? handleMarkerMouseout : undefined}
			onblur={isStudy ? handleMarkerMouseout : undefined}
			onclick={(e) => (isStudy ? handleMarkerClick(e, 0) : handleNumberClick(e))}
		>
			{#each blk.lines as ln, li}
				{#if li > 0 && !blk.poetry}<br />{/if}
				<!-- Stanza lines are block-level so a verse number can hang in the
				     gutter and every line of the stanza starts on one edge. Prose
				     keeps its inline flow. -->
				<span class={blk.poetry ? 'poetry-line' : 'contents'}>
					{#each ln as part, pi (part.verse + ':' + part.text.slice(0, 12))}
						{@const opensBlock = li === 0 && pi === 0}
						{@const hangs = blk.poetry ? pi === 0 : opensBlock}
						{@const hanging = hangs && (blk.poetry || proseHangs)}
						{@const isChapterOpen = bi === 0 && opensBlock && !blk.poetry}
						{@const isDropcap = isChapterOpen && ($prefs.showDropcap ?? true)}
						{@const partLemmas = lemmaByVerse
							? lemmasForPart(lemmaByVerse.get(part.verse) ?? [], part.off, part.text.length)
							: null}
						{#if part.verseStart}
							<!-- inline anchor for intersection observer + scroll target -->
							<span
								bind:this={verseEls[part.verse]}
								id="v{part.verse}"
								data-verse-num={part.verse}
								class:verse-active-annotation={isStudy &&
									annotatedVerseSet.has(part.verse) &&
									activeAnnotatedVerse === part.verse}
								class:verse-tinted={lemmaByVerse?.has(part.verse)}
							>
								{#if $prefs.showVerseNumbers && !isDropcap}<sup
										class="font-ui verse-num text-[10px] select-none mr-[3px] tabular-nums"
										class:verse-num-link={canCopyVerseLink}
										data-copy-verse={canCopyVerseLink ? part.verse : undefined}
										title={canCopyVerseLink ? 'Copy link to this verse' : undefined}
										class:verse-num-roman={useRoman}
										class:verse-num-hang={hanging}
										class:verse-num-hang-roman={useRoman && hanging}
										class:verse-num-inline={!hanging}
										style="color: var(--color-verse-num); font-weight: {isStudy &&
										annotatedVerseSet.has(part.verse)
											? 600
											: 300}">{verseLabel(part.verse)}</sup
									>{hanging ? ' ' : '\u00a0'}{/if}{@html renderVerse(
									part.text,
									bionic,
									isStudy,
									showItalics,
									part.verse,
									showSmallCaps,
									isChapterOpen,
									isDropcap,
									partLemmas,
									clarificationsForPart(
										clarsFor(part.verse),
										partVerseText(part.verse),
										part.off,
										part.text.length
									)
								)}{' '}
							</span>
						{:else}
							{@html renderVerse(
								part.text,
								bionic,
								isStudy,
								showItalics,
								part.verse,
								showSmallCaps,
								false,
								false,
								partLemmas,
								clarificationsForPart(
									clarsFor(part.verse),
									partVerseText(part.verse),
									part.off,
									part.text.length
								)
							)}{' '}
						{/if}
					{/each}
				</span>
			{/each}
		</p>
	{/each}
	<!-- A chapter of one short paragraph would otherwise let the cap hang out
	     past the end of the text. -->
	<div class="clear-both"></div>
{:else}
	<ol class="list-none space-y-[0.7rem]">
		{#each verses as v, vi (v.verse)}
			{@const isChapterOpen = vi === 0}
			<!-- The cap may hang into the next row only when that row is a verse
			     whose first line can make room for it, not a heading. -->
			{@const capMayHang = isChapterOpen && showDropcap && !!verses[1] && !verses[1].heading}
			{#if v.heading}
				<li class="list-none">
					<h2 class="stanza-heading font-reader" class:stanza-heading-first={isChapterOpen}>
						{v.heading}
					</h2>
				</li>
			{/if}
			<!-- The click handler here is a mouse-only convenience: tapping anywhere on
			     an annotated verse opens its annotation. Keyboard and screen-reader
			     users get the equivalent through the focusable button rendered at the
			     end of the verse below, so these suppressions do not hide a gap. -->
			<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_noninteractive_element_interactions -->
			<li
				bind:this={verseEls[v.verse]}
				id="v{v.verse}"
				data-verse-num={v.verse}
				class="relative flex gap-sm max-md:gap-0"
				class:verse-target={targetVerse === v.verse}
				class:verse-annotated={isStudy && annotatedVerseSet.has(v.verse)}
				class:verse-tinted={lemmaByVerse?.has(v.verse)}
				class:verse-active-annotation={isStudy &&
					annotatedVerseSet.has(v.verse) &&
					activeAnnotatedVerse === v.verse}
				onclick={(e) => (isStudy ? handleVerseClick(e, v) : handleNumberClick(e))}
				data-pagefind-meta="verse:{bookSlug} {chapterNum}:{v.verse}"
			>
				{#if $prefs.showVerseNumbers}
					<span
						class:verse-num-link={canCopyVerseLink}
						data-copy-verse={canCopyVerseLink ? v.verse : undefined}
						title={canCopyVerseLink ? 'Copy link to this verse' : undefined}
						class="font-ui verse-num text-[13px] max-md:text-[10px] select-none w-6 max-md:w-fit max-md:mr-[5px] shrink-0 text-right tabular-nums leading-[var(--line-height-reader)] pt-[0.15em] max-md:pt-[0.25em]"
						style="color: var(--color-verse-num); font-weight: {isStudy &&
						annotatedVerseSet.has(v.verse)
							? 600
							: 300}{verseNumWidth ? `; width: ${verseNumWidth}` : ''}"
					>
						{verseLabel(v.verse)}
					</span>
				{/if}
				<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions, a11y_no_noninteractive_element_interactions -->
				<p
					class="font-reader leading-[var(--line-height-reader)] text-[length:var(--font-size-reader)]"
					class:text-justify={$prefs.justifiedText}
					class:bionic-fade={bionic}
					style={capMayHang && capPull > 0
						? `margin-bottom: -${capPull}px`
						: vi === 1 && !v.heading && capIndent > 0
							? `text-indent: ${capIndent}px`
							: undefined}
					onclick={(e) => isStudy && handleMarkerClick(e, v.verse)}
					onmouseover={isStudy ? handleMarkerMouseover : undefined}
					onfocus={isStudy ? handleMarkerMouseover : undefined}
					onmouseout={isStudy ? handleMarkerMouseout : undefined}
					onblur={isStudy ? handleMarkerMouseout : undefined}
				>
					{@html renderVerse(
						v.text,
						bionic,
						isStudy,
						showItalics,
						v.verse,
						showSmallCaps,
						isChapterOpen,
						isChapterOpen && showDropcap,
						lemmaByVerse?.get(v.verse) ?? null,
						clarsFor(v.verse) ?? null
					)}
				</p>
				{#if isStudy && annotatedVerseSet.has(v.verse)}
					<!-- Keyboard and screen-reader route to the annotation. Most annotated
					     verses (about 70% in ODR) carry no inline marker button, so without
					     this their annotation is reachable by mouse only. Visually hidden
					     until focused, so the reading column is unchanged for sighted users
					     and the verse text stays plain text rather than becoming a widget. -->
					<button
						type="button"
						class="verse-annotation-key"
						onclick={() => openAnnotation(v.verse)}
					>
						Open annotation for verse {v.verse}
					</button>
				{/if}
			</li>
		{/each}
	</ol>
{/if}

<MarkerPopover
	anchorEl={popoverAnchorEl}
	visible={!!openPopover}
	on:dismiss={() => dismissPopover()}
	on:mouseenter={cancelPopoverDismiss}
	on:mouseleave={schedulePopoverDismiss}
>
	{#if openPopover}
		<span class="marker-popover-content"
			>{#if openPopover.tableOnly}<span class="marker-popover-table-label"
					>Table of Epistles and Gospels:</span
				>{/if}{' '}{@html allcapsToSmallcaps(openPopover.content)}{#if openPopover.table}<span
					class="marker-popover-table"
					><span class="marker-popover-table-label">Table of Epistles and Gospels:</span>
					{@html allcapsToSmallcaps(openPopover.table)}</span
				>{/if}</span
		>
	{/if}
</MarkerPopover>

<div
	class="verse-link-toast"
	class:verse-link-toast-on={copiedVerse !== null}
	role="status"
	aria-live="polite"
>
	{#if copiedVerse !== null}Link to verse {copiedVerse} copied{/if}
</div>

<style>
	:global(.verse-num-link) {
		cursor: pointer;
	}
	:global(.verse-num-link:hover) {
		text-decoration: underline;
		text-underline-offset: 3px;
	}

	.verse-link-toast {
		position: fixed;
		left: 50%;
		bottom: 24px;
		transform: translateX(-50%) translateY(8px);
		padding: 8px 14px;
		border-radius: 8px;
		background: var(--color-surface, #222);
		color: var(--color-text);
		border: 1px solid var(--color-border);
		font-size: 13px;
		opacity: 0;
		pointer-events: none;
		transition:
			opacity 0.15s,
			transform 0.15s;
		z-index: 50;
	}
	.verse-link-toast-on {
		opacity: 1;
		transform: translateX(-50%) translateY(0);
	}
	@media (prefers-reduced-motion: reduce) {
		.verse-link-toast {
			transition: none;
		}
	}

	/* Visually hidden until focused, then shown as a small chip pinned to the
	   verse so the keyboard user can see what they have landed on. */
	.verse-annotation-key {
		position: absolute;
		width: 1px;
		height: 1px;
		padding: 0;
		margin: 0;
		overflow: hidden;
		clip-path: inset(50%);
		white-space: nowrap;
		border: 0;
	}

	.verse-annotation-key:focus-visible {
		position: absolute;
		right: 0;
		top: -0.25rem;
		z-index: 10;
		width: auto;
		height: auto;
		clip-path: none;
		padding: 0.15rem 0.5rem;
		border-radius: 0.25rem;
		font-family: var(--font-ui, inherit);
		font-size: 0.75rem;
		background: var(--color-bg, #fff);
		color: var(--color-verse-num, inherit);
		outline: 2px solid currentColor;
		outline-offset: 1px;
	}

	/* Poetry, as the Clementine edition sets it: italic and indented from the
	   prose around it. */
	.poetry-block {
		font-style: italic;
	}

	/* Each stanza line is its own block, so a line too long for the measure
	   wraps under itself rather than back to the margin and a wrap never reads
	   as a new line of verse. Every line starts on the same edge, which leaves
	   the verse numbers hanging in the gutter beside them. */
	.poetry-line {
		display: block;
		padding-left: 1.2em;
		text-indent: -1.2em;
		position: relative;
	}

	/* Lifting the number out of the inline flow is what keeps a numbered line
	   starting on exactly the same edge as an unnumbered one: in flow it eats
	   part of the line's negative indent and drags the verse left. */
	.poetry-line :global(sup.verse-num-hang) {
		position: absolute;
		/* Anchored by its right edge rather than given a box to sit in: the
		   right edge of the line's padding box is where the line's own first
		   character starts, so every number ends the same short step before
		   the verse whatever its length, and a numeral wider than any box we
		   could guess at (CXXXVIII) grows leftward into the gutter instead of
		   overflowing into the text. */
		right: calc(100% + 0.5rem);
		top: 0;
		width: auto;
		/* The in-flow gutter below sets its trailing margin with !important, to
		   get past the utility class on the element; out of flow that margin
		   would land on top of the offset above and double the gap. */
		margin: 0 !important;
		padding-right: 0;
		text-indent: 0;
		/* Out of flow, vertical-align no longer applies, so the number has to
		   take the line's own height to sit beside the line it numbers. */
		line-height: inherit;
		vertical-align: baseline;
	}

	/* Verse numbers stay upright inside a stanza. */
	.poetry-block :global(sup) {
		font-style: normal;
	}

	/* Speakers of the Canticle, the Hebrew letters over each stanza of
	   Lamentations, and headings like Prologus. */
	:global(.speaker) {
		font-style: normal;
		font-weight: 600;
		font-size: 0.88em;
		letter-spacing: 0.02em;
		color: var(--color-verse-num);
	}

	.para-hanging {
		padding-left: 2rem;
	}

	.para-hanging-roman {
		padding-left: 3rem;
	}

	/* A band of space after every paragraph and stanza. Collapses with the 1em
	   top margin the hanging-number mode sets, so that mode keeps its own gap
	   rather than gaining a second one. */
	.para-block {
		margin-bottom: 1rem;
	}

	/* A stanza heading (Psalm 118's Hebrew letters), centred between stanzas as
	   the 1609 sets it. The block under it takes no indent and no extra top gap. */
	.stanza-heading {
		clear: left;
		margin: 1.5rem 0 0.5rem;
		text-align: center;
		font-size: calc(var(--font-size-reader) * 0.9);
		font-weight: 400;
		letter-spacing: 0.04em;
		color: var(--color-heading);
	}
	.stanza-heading-first {
		margin-top: 0;
	}

	/* Paragraphs run on with an indented first line, as a book sets them. */
	.para-indent {
		text-indent: 1em;
	}

	/* The drop cap is left free to hang below a one-line opening paragraph, so
	   the next paragraph runs on beside it as in print. A paragraph whose
	   opening number hangs in the gutter cannot: the number would land on the
	   cap, so that paragraph starts below it instead. */
	.para-clear-cap {
		clear: left;
	}

	/* In flow the number cannot be anchored to the text edge, so the box has to
	   span the gutter exactly: width, trailing margin and the word space the
	   markup collapses in after it add up to the paragraph's own indent, which
	   is what puts the first line on the same edge as the ones that follow it.
	   The margin carries !important past the utility class on the element. */
	:global(.verse-num-hang) {
		display: inline-block;
		width: 1.5rem;
		margin-left: -2rem;
		margin-right: 0.25rem !important;
		text-align: right;
		padding-right: 0;
		box-sizing: border-box;
	}

	:global(.verse-num-hang-roman) {
		width: 2.5rem;
		margin-left: -3rem;
	}

	:global(.verse-num-roman) {
		display: inline-block;
		padding-right: 0.9em;
		margin-right: 0 !important;
	}

	:global(.verse-num-roman.verse-num-hang-roman) {
		padding-right: 0;
		margin-right: 0.25rem !important;
	}

	/* A verse number set in the run of text opens the verse that follows it, so
	   the space belongs in front of it. With the gap trailing instead, the
	   number drifts toward the verse it has just ended and reads as part of it.
	   Both gaps also carry a collapsed word space from the markup, so what is
	   set here is only the part on top of that, and em resolves against the
	   number's own small size rather than the reader's. */
	:global(sup.verse-num-inline) {
		margin-left: 0.2em;
		margin-right: -0.1em !important;
	}

	:global(sup.verse-num-roman.verse-num-inline) {
		/* Set inline rather than inline-block: an inline-block is an atomic box,
		   and a browser will break the line at its edge whatever follows it, so
		   the hard space that keeps the number with the word it opens only holds
		   once the number is text like the rest of the line. */
		display: inline;
		padding-right: 0;
		margin-left: 0.25em;
		margin-right: -0.1em !important;
	}

	:global(.dropcap) {
		font-family: var(--font-dropcap, inherit);
		font-size: 3.4em;
		line-height: 0.62;
		float: left;
		margin-right: 0.06em;
		margin-top: 0.24em;
		color: var(--color-accent);
	}

	.verse-target {
		box-shadow: inset 3px 0 0 var(--color-accent);
	}

	.verse-annotated {
		cursor: pointer;
	}

	.verse-annotated p {
		text-decoration: underline;
		text-decoration-style: dotted;
		text-underline-offset: 3px;
		text-decoration-color: color-mix(in srgb, var(--color-accent-text) 60%, transparent);
	}

	.verse-annotated:hover p {
		text-decoration-style: solid;
		text-decoration-color: var(--color-accent-text);
	}

	.verse-annotated:hover {
		background: color-mix(in srgb, var(--color-accent) 4%, transparent);
		border-radius: 2px;
	}

	/* List view active annotation underline */
	.verse-active-annotation p,
	.verse-active-annotation.verse-annotated p {
		text-decoration: underline;
		text-decoration-style: solid;
		text-underline-offset: 3px;
		text-decoration-color: var(--color-accent-text);
	}

	/* The tint names the words the annotation quotes, which is what the underline
	   was for and more besides, so a verse that carries one drops the underline
	   rather than wearing both under a bold number. A verse whose annotation
	   quotes nothing keeps it: Psalms 9:21 is a note on how the Psalm is divided
	   and has no catchword to tint. */
	.verse-annotated.verse-tinted p,
	.verse-annotated.verse-tinted:hover p,
	.verse-active-annotation.verse-tinted p,
	.verse-active-annotation.verse-annotated.verse-tinted p,
	p .verse-active-annotation.verse-tinted {
		text-decoration: none;
	}

	/* List view active annotation background */
	.verse-active-annotation {
		background: color-mix(in srgb, var(--color-accent) 6%, transparent);
		border-radius: 2px;
	}

	/* Paragraph view - target the inline span directly */
	p .verse-active-annotation {
		text-decoration: underline;
		text-decoration-style: solid;
		text-underline-offset: 3px;
		text-decoration-color: var(--color-accent-text);
	}

	:global(.bionic-fade) {
		color: color-mix(
			in srgb,
			var(--color-text) calc(var(--bionic-opacity, 0.4) * 100%),
			transparent
		);
	}

	:global(.bionic-fade b) {
		font-weight: var(--bionic-bold-weight, 700);
		color: var(--color-text);
	}

	/* Study marker superscript — colored badge so they're visible even when
	   the parent <p> has text-decoration which bleeds through child elements */
	/* Catchword tint: the words an annotation quotes, marked inside the verse.
	   <mark> arrives with a UA yellow and a forced black foreground that would
	   fight every theme, so both go and the tint is mixed from the accent at a
	   colour the theme names (see --lemma-fill-* in app.css).

	   The fill is the whole of the mark. It is also the only thing saying which
	   words are quoted, since the tint replaced the verse underline, so it is
	   pitched to be read as a highlight on its own rather than as a wash under
	   some other cue.

	   data-depth counts the catchwords covering a run. Where two annotations
	   quote overlapping words the tint deepens rather than nesting, which is
	   also what lets a pair that crosses without nesting render at all. Two is
	   as deep as the corpus goes; three shares the same fill so a later overlap
	   cannot land somewhere untested. */
	/* Inline clarifications: a faint dotted underline, quiet enough to read past. */
	:global(.clar) {
		text-decoration: underline dotted;
		text-decoration-color: var(--color-muted);
		text-decoration-thickness: 1px;
		text-underline-offset: 0.2em;
		cursor: pointer;
		-webkit-tap-highlight-color: transparent;
	}
	:global(.clar:hover) {
		text-decoration-color: var(--color-accent);
	}
	:global(.clar:focus-visible) {
		outline: 2px solid var(--color-accent);
		outline-offset: 2px;
		border-radius: 2px;
	}

	:global(mark.lemma) {
		background: var(--lemma-fill-1);
		color: inherit;
		border-radius: 2px;
		/* Each wrapped line keeps its own rounded ends rather than one box
		   stretched across the break. */
		box-decoration-break: clone;
		-webkit-box-decoration-break: clone;
	}

	:global(mark.lemma[data-depth='2']),
	:global(mark.lemma[data-depth='3']) {
		background: var(--lemma-fill-2);
	}

	:global(mark.lemma[data-marker-type]) {
		cursor: pointer;
	}

	/* Hover draws a ring rather than deepening the fill, so the feedback is the
	   same whether or not the run is already the deeper of the two, and so it
	   costs the text no contrast. */
	:global(mark.lemma[data-marker-type]:hover) {
		box-shadow: inset 0 0 0 1px var(--color-accent-text);
	}

	/* A reader who has asked for more contrast gets an outline, which is a shape
	   rather than more colour. Deepening the fill instead would take contrast
	   away from the text, which is the wrong direction for exactly this reader. */
	@media (prefers-contrast: more) {
		:global(mark.lemma) {
			box-shadow: inset 0 0 0 1px var(--color-accent-text);
		}
	}

	@media (prefers-contrast: less) {
		:global(mark.lemma),
		:global(mark.lemma[data-depth='2']),
		:global(mark.lemma[data-depth='3']) {
			background: color-mix(in srgb, var(--lemma-fill-1) 55%, var(--color-bg));
		}
	}

	/* A marker's own chip is a translucent wash of the accent, and the tint under
	   it is more of the same accent, so the two stack and the 10px digit ends up
	   accent on accent: 2.38:1 in sepia, 2.95:1 in light, against the 4.5:1 that
	   text this size needs. Mixing the chip over the page instead of over
	   whatever it lands on makes it opaque, so a marker reads the same on a tint
	   as off one. */
	:global(.print-mark) {
		color: var(--color-accent, currentColor);
		margin-right: 0.15em;
	}

	:global(mark.lemma .study-marker) {
		background: color-mix(in srgb, var(--color-accent) 14%, var(--color-bg));
	}

	/* The dropcap sits in front of a catchword that opens the verse, so it keeps
	   its own colour rather than taking the tint's. */
	:global(mark.lemma > .dropcap) {
		background: none;
	}

	:global(.study-marker) {
		position: relative;
		font-size: 10px;
		font-family: var(--font-ui);
		letter-spacing: 0.4px;
		font-weight: 600;
		vertical-align: super;
		line-height: 1;
		cursor: pointer;
		border: none;
		padding: 2px 4px;
		margin: 0 1px;
		border-radius: 2px;
		color: var(--color-accent-text);
		background: color-mix(in srgb, var(--color-accent-text) 14%, transparent);
	}

	@media (pointer: coarse) {
		:global(.study-marker::before) {
			content: '';
			position: absolute;
			top: 50%;
			left: 50%;
			transform: translate(-50%, -50%);
			min-width: 44px;
			min-height: 44px;
		}
	}

	:global(.study-marker:hover) {
		opacity: 0.75;
	}

	:global(.editorial-marker) {
		font-size: 15px;
		color: var(--color-subtle);
		background: color-mix(in srgb, var(--color-subtle) 12%, transparent);
		cursor: pointer;
	}

	:global(.marker-popover-content) {
		opacity: 0.9;
		white-space: pre-line;
	}

	:global(.marker-popover-table) {
		display: block;
		margin-top: 4px;
		font-size: 0.92em;
		opacity: 0.75;
	}

	:global(.marker-popover-table-label) {
		font-size: 10px;
		letter-spacing: 0.07em;
		text-transform: uppercase;
		opacity: 0.8;
		margin-right: 5px;
	}
</style>
