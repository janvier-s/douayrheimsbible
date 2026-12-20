<script lang="ts">
	import { stopPropagation, createBubbler } from 'svelte/legacy';

	const bubble = createBubbler();
	import { onMount, onDestroy } from 'svelte';
	import { browser } from '$app/environment';
	import { chromeHidden } from '$lib/stores/chrome';
	import { isMobile } from '$lib/stores/mobile';
	import type { PageData } from './$types';
	import { prefs } from '$lib/stores/prefs';
	import { readerFontPx } from '$lib/data/fonts';
	import { compareStore, TRANSLATIONS, MAX_COLS } from '$lib/stores/compare';
	import type { TranslationId, Translation } from '$lib/stores/compare';
	import CompareBar from '$lib/components/CompareBar.svelte';
	import PageFooter from '$lib/components/PageFooter.svelte';
	import { fade } from 'svelte/transition';
	import { stripTags, allcapsToSmallcaps } from '$lib/utils/text';
	import { breadcrumbList, chapterCrumbs, jsonLdScript } from '$lib/seo/jsonld';

	interface Props {
		data: PageData;
	}

	let { data }: Props = $props();

	// Set compare-specific font size on mount, restore on destroy
	let prevFontSize = '';
	onMount(() => {
		// After hydration, never before: see compareStore.hydrate().
		compareStore.hydrate();
		prevFontSize = getComputedStyle(document.documentElement).getPropertyValue(
			'--font-size-reader'
		);
		document.documentElement.style.setProperty(
			'--font-size-reader',
			`${readerFontPx($prefs.compareFontSize, $prefs.fontFamily, $prefs.dyslexiaFont)}px`
		);
	});
	onDestroy(() => {
		if (browser && prevFontSize) {
			document.documentElement.style.setProperty('--font-size-reader', prevFontSize);
		}
	});

	let { bookMeta, chapter, rows, redivided, verseMaps, kjvPsalmLabel } = $derived(data);

	let jsonLd = $derived(
		jsonLdScript(
			breadcrumbList(chapterCrumbs('compare', bookMeta.slug, bookMeta.odrName, chapter.chapter))
		)
	);

	let prevChapter = $derived(chapter.chapter > 1 ? chapter.chapter - 1 : null);
	let nextChapter = $derived(chapter.chapter < bookMeta.chapters ? chapter.chapter + 1 : null);

	let hideChrome = $derived($isMobile && $chromeHidden);

	// Responsive column cap: 2 on mobile, MAX_COLS on desktop
	let innerWidth = $state(0);
	let effectiveMax = $derived(innerWidth > 0 && innerWidth < 768 ? 2 : MAX_COLS);

	// Derived view state from store
	let orderedTranslations = $derived(
		$compareStore.order
			.map((id: TranslationId) => TRANSLATIONS.find((t: Translation) => t.id === id)!)
			.filter((t: Translation) => !t.noCompare)
	);
	let activeCols = $derived(
		orderedTranslations.filter((t: Translation) => $compareStore.visible.has(t.id))
	);
	let safeOffset = $derived(
		Math.min($compareStore.columnOffset, Math.max(0, activeCols.length - effectiveMax))
	);
	let displayedCols = $derived(activeCols.slice(safeOffset, safeOffset + effectiveMax));
	let needsScroll = $derived(activeCols.length > effectiveMax);
	let canScrollLeft = $derived(safeOffset > 0);
	let canScrollRight = $derived(safeOffset + effectiveMax < activeCols.length);

	// Max-width scales with column count (405px per col → 2 cols = 810px)
	let containerMaxWidth = $derived(`${Math.min(displayedCols.length * 405, 1800)}px`);
	let isOT = $derived(bookMeta.testament === 'OT');

	// Drag-to-reorder columns
	let draggingId: TranslationId | null = $state(null);
	let hoveredVerse: number | null = $state(null);

	function onColDragStart(e: DragEvent, id: TranslationId) {
		draggingId = id;
		if (e.dataTransfer) e.dataTransfer.effectAllowed = 'move';
	}

	function onColDragOver(e: DragEvent, id: TranslationId) {
		e.preventDefault();
		if (!draggingId || draggingId === id) return;
		const newOrder = [...$compareStore.order];
		const from = newOrder.indexOf(draggingId);
		const to = newOrder.indexOf(id);
		newOrder.splice(from, 1);
		newOrder.splice(to, 0, draggingId);
		compareStore.reorder(newOrder);
	}

	function onColDragEnd() {
		draggingId = null;
	}

	let touchStartX = $state(0);
	let touchStartY = $state(0);

	function handleTouchStart(e: TouchEvent) {
		touchStartX = e.touches[0].clientX;
		touchStartY = e.touches[0].clientY;
	}

	function handleTouchEnd(e: TouchEvent) {
		const touchEndX = e.changedTouches[0].clientX;
		const touchEndY = e.changedTouches[0].clientY;
		const deltaX = touchStartX - touchEndX;
		const deltaY = touchStartY - touchEndY;

		// Trigger horizontal swipe if mostly horizontal and significant enough
		if (Math.abs(deltaX) > 50 && Math.abs(deltaX) > Math.abs(deltaY) * 1.5) {
			if (deltaX > 0 && canScrollRight) {
				compareStore.scrollBy(1, effectiveMax);
			} else if (deltaX < 0 && canScrollLeft) {
				compareStore.scrollBy(-1, effectiveMax);
			}
		}
	}
</script>

<svelte:window bind:innerWidth />

<svelte:head>
	<title>{bookMeta.odrName} {chapter.chapter} · Compare with the Original Douay-Rheims Bible</title>
	<meta
		name="description"
		content="Compare {bookMeta.odrName} Chapter {chapter.chapter} side-by-side across multiple Bible translations: Original Douay-Rheims, Challoner, Vulgate, KJV, Knox, and more."
	/>
	<link
		rel="canonical"
		href="https://thedouayrheims.com/compare/{bookMeta.slug}/{chapter.chapter}"
	/>
	{@html jsonLd}
	<meta property="og:type" content="article" />
	<meta property="og:title" content="{bookMeta.odrName} {chapter.chapter} · Compare Translations" />
	<meta
		property="og:description"
		content="Compare {bookMeta.odrName} Chapter {chapter.chapter} across multiple Bible translations."
	/>
	<meta
		property="og:url"
		content="https://thedouayrheims.com/compare/{bookMeta.slug}/{chapter.chapter}"
	/>
	<meta property="og:site_name" content="Douay-Rheims Bible" />
	<meta property="og:image" content="https://thedouayrheims.com/images/og-douay-rheims.jpg" />
	<meta name="twitter:card" content="summary_large_image" />
	<meta
		name="twitter:title"
		content="{bookMeta.odrName} {chapter.chapter} · Compare Translations"
	/>
	<meta
		name="twitter:description"
		content="Compare {bookMeta.odrName} Chapter {chapter.chapter} across multiple Bible translations."
	/>
	<meta name="twitter:image" content="https://thedouayrheims.com/images/og-douay-rheims.jpg" />
</svelte:head>

<CompareBar {bookMeta} chapterNum={chapter.chapter} />

<main id="main-content" in:fade={{ duration: 140 }}>
	<h1 class="sr-only">
		{bookMeta.odrName}
		{chapter.chapter}: translations compared side by side
	</h1>
	<!-- Fixed carousel arrows — vertical rectangles, only when >MAX_COLS translations active -->
	{#if needsScroll}
		<button
			onclick={() => compareStore.scrollBy(-1, effectiveMax)}
			disabled={!canScrollLeft}
			aria-label="Previous translation"
			class="fixed left-[8px] top-[57%] -translate-y-1/2 z-40 w-[28px] h-[64px] flex items-center justify-center rounded-[4px] text-[22px] font-light transition-all duration-fast
			{canScrollLeft
				? 'bg-[#696666] text-white border border-[#696666]/30 shadow-lg hover:bg-[#555252]'
				: 'opacity-0 pointer-events-none'}"
		>
			‹
		</button>
		<button
			onclick={() => compareStore.scrollBy(1, effectiveMax)}
			disabled={!canScrollRight}
			aria-label="Next translation"
			class="fixed right-[8px] top-[57%] -translate-y-1/2 z-40 w-[28px] h-[64px] flex items-center justify-center rounded-[4px] text-[22px] font-light transition-all duration-fast
			{canScrollRight
				? 'bg-[#696666] text-white border border-[#696666]/30 shadow-lg hover:bg-[#555252]'
				: 'opacity-0 pointer-events-none'}"
		>
			›
		</button>
	{/if}

	<!-- Chapter prev / next — above table -->
	<div
		class="mx-auto flex justify-between items-center mt-[12px] px-[4px] font-ui"
		style="max-width: {containerMaxWidth};"
	>
		{#if prevChapter}
			<a
				href="/compare/{bookMeta.slug}/{prevChapter}"
				class="flex items-center gap-[5px] text-subtle hover:text-accent transition-colors duration-fast text-[11px] uppercase tracking-[0.15em]"
			>
				<span class="text-[16px] leading-none">‹</span>
				{bookMeta.slug === 'psalms' ? 'Ps.' : 'Ch.'}
				{prevChapter}
			</a>
		{:else}
			<span></span>
		{/if}
		{#if nextChapter}
			<a
				href="/compare/{bookMeta.slug}/{nextChapter}"
				class="flex items-center gap-[5px] text-subtle hover:text-accent transition-colors duration-fast text-[11px] uppercase tracking-[0.15em]"
			>
				{bookMeta.slug === 'psalms' ? 'Ps.' : 'Ch.'}
				{nextChapter} <span class="text-[16px] leading-none">›</span>
			</a>
		{:else}
			<span></span>
		{/if}
	</div>

	<!-- Table container — border-x provides outer left/right edges; bg-background outside contrasts with bg-panel inside cells -->
	<div
		role="table"
		aria-label="{bookMeta.odrName} {chapter.chapter} in each selected translation"
		class="mx-auto border-x border-t border-border mt-[8px]"
		style="max-width: {containerMaxWidth}; overflow-anchor: none;"
		ontouchstart={handleTouchStart}
		ontouchend={handleTouchEnd}
	>
		<!-- Sticky column headers — draggable to reorder -->
		<div
			role="row"
			class="sticky z-20 border-b-2 border-border grid transition-[top] duration-300"
			style="grid-template-columns: repeat({displayedCols.length}, minmax(0, 1fr)); top: {hideChrome
				? '0px'
				: 'var(--header-height)'};"
		>
			{#each displayedCols as t, colIdx (t.id)}
				<div
					draggable="true"
					role="columnheader"
					aria-label={t.label}
					tabindex="0"
					ondragstart={(e) => onColDragStart(e, t.id)}
					ondragover={(e) => onColDragOver(e, t.id)}
					ondragend={onColDragEnd}
					class="group relative px-[20px] max-md:px-[10px] py-[13px] max-md:py-[8px] flex items-center gap-[8px] max-md:gap-[4px] cursor-grab active:cursor-grabbing select-none bg-panel
					{colIdx < displayedCols.length - 1 ? 'border-r border-border' : ''}
					{draggingId === t.id ? 'opacity-50' : ''}"
				>
					<div class="flex items-center gap-[9px] min-w-0">
						<!-- Drag handle indicator -->
						<span
							class="text-subtle/35 text-[12px] leading-none shrink-0 max-md:hidden"
							aria-hidden="true">⠿</span
						>
						<div class="min-w-0 font-ui">
							<span
								class="text-[13px] max-md:text-[11px] font-semibold text-foreground leading-tight block mt-[5px] min-h-[2.6em]"
							>
								{t.label}
							</span>
							<div
								class="max-md:grid max-md:transition-[grid-template-rows,opacity] max-md:duration-300 {hideChrome
									? 'max-md:grid-rows-[0fr] max-md:opacity-0'
									: 'max-md:grid-rows-[1fr] max-md:opacity-100'}"
							>
								<div class="max-md:overflow-hidden max-md:min-h-0">
									<span class="text-[11px] text-subtle mt-[3px] block">
										{t.year}{#if t.id === 'kjv' && kjvPsalmLabel}<span
												class="ml-[6px] text-accent"
												title="The KJV numbers the psalms from the Hebrew; this page follows the Vulgate numbering."
												>{kjvPsalmLabel}</span
											>{/if}
									</span>
									{#if t.micro}
										<span
											class="text-[9px] uppercase tracking-[0.12em] text-accent/70 mt-[2px] block font-medium"
											>{t.micro}</span
										>
									{/if}
								</div>
							</div>
						</div>
					</div>
					<button
						class="absolute top-[5px] right-[5px] opacity-0 group-hover:opacity-100 transition-opacity duration-fast flex items-center justify-center w-[26px] h-[26px] rounded-[3px] text-[#9ca3af] hover:text-[#6b7280] hover:bg-[#9ca3af]/15"
						aria-label="Remove {t.label}"
						onclick={stopPropagation(() => compareStore.toggle(t.id, isOT))}
						ondragstart={stopPropagation(bubble('dragstart'))}
					>
						<svg
							width="11"
							height="11"
							viewBox="0 0 11 11"
							fill="none"
							stroke="currentColor"
							stroke-width="1.8"
							stroke-linecap="round"
							aria-hidden="true"
						>
							<line x1="1" y1="1" x2="10" y2="10" /><line x1="10" y1="1" x2="1" y2="10" />
						</svg>
					</button>
				</div>
			{/each}
		</div>

		{#if redivided}
			<p class="font-ui text-[11px] text-subtle px-[16px] py-[8px] border-b border-border bg-panel">
				Rows use the Vulgate verse numbering. In this chapter the Original Douay-Rheims divides the
				verses as printed in 1609, so its verse numbers appear in (parentheses).
			</p>
		{/if}

		<!-- Verse grid: one cell per (verse × column) — CSS grid auto-flow aligns rows -->
		<div
			role="rowgroup"
			class="grid"
			style="grid-template-columns: repeat({displayedCols.length}, minmax(0, 1fr));"
		>
			{#each rows as row (row)}
				<div role="row" class="contents">
					{#each displayedCols as t, colIdx (t.id)}
						<!-- svelte-ignore a11y_no_static_element_interactions, a11y_interactive_supports_focus -->
						<div
							role="cell"
							data-col-id={t.id}
							data-verse={row}
							class="verse-cell px-[16px] py-[12px] max-md:px-[5px] max-md:py-[8px] border-b border-border bg-panel font-reader text-[length:var(--font-size-reader)] leading-[var(--line-height-reader)] flex items-start gap-[3px]
						{colIdx < displayedCols.length - 1 ? 'border-r border-border' : ''}"
							class:text-justify={$prefs.justifiedText}
							class:verse-row-hover={hoveredVerse === row}
							onmouseenter={() => (hoveredVerse = row)}
							onmouseleave={() => (hoveredVerse = null)}
						>
							{#if $prefs.showVerseNumbers}
								<span
									class="text-subtle font-ui text-[11px] font-light select-none shrink-0 tabular-nums pt-[0.25em] text-right w-fit md:mr-[6px]"
									>{row}</span
								>
							{/if}
							<span
								>{@html allcapsToSmallcaps(
									stripTags(verseMaps[t.id]?.[row] ?? '').replace(/[¹²³⁴⁵⁶⁷⁸⁹⁰]+/g, '')
								)}</span
							>
						</div>
					{/each}
				</div>
			{/each}
		</div>
	</div>

	<!-- Chapter prev / next — below table -->
	<div
		class="mx-auto flex justify-between items-center mt-[12px] mb-[40px] max-md:mb-[100px] px-[4px] font-ui"
		style="max-width: {containerMaxWidth};"
	>
		{#if prevChapter}
			<a
				href="/compare/{bookMeta.slug}/{prevChapter}"
				class="flex items-center gap-[5px] text-subtle hover:text-accent transition-colors duration-fast text-[11px] uppercase tracking-[0.15em]"
			>
				<span class="text-[16px] leading-none">‹</span>
				{bookMeta.slug === 'psalms' ? 'Ps.' : 'Ch.'}
				{prevChapter}
			</a>
		{:else}
			<span></span>
		{/if}
		{#if nextChapter}
			<a
				href="/compare/{bookMeta.slug}/{nextChapter}"
				class="flex items-center gap-[5px] text-subtle hover:text-accent transition-colors duration-fast text-[11px] uppercase tracking-[0.15em]"
			>
				{bookMeta.slug === 'psalms' ? 'Ps.' : 'Ch.'}
				{nextChapter} <span class="text-[16px] leading-none">›</span>
			</a>
		{:else}
			<span></span>
		{/if}
	</div>

	<PageFooter
		{bookMeta}
		chapterNum={chapter.chapter}
		totalChapters={bookMeta.chapters}
		routeBase="/compare"
	/>
</main>

<style>
	/* ─── Verse row hover highlight ────────────────── */
	.verse-cell {
		transition: background-color 120ms ease;
	}

	.verse-row-hover {
		background-color: color-mix(in srgb, var(--color-accent) 12%, var(--color-panel));
	}
</style>
