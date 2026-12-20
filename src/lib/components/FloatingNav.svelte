<script lang="ts">
	import { onMount, tick } from 'svelte';
	import { fly, slide } from 'svelte/transition';
	import { cubicOut } from 'svelte/easing';
	import { ALL_BOOKS, getHebPsalmNum } from '$lib/data/books';
	import { prefs } from '$lib/stores/prefs';
	import { expandedBookScrollTop } from '$lib/utils/nav-scroll';
	import { toRoman } from '$lib/utils/text';

	interface Props {
		bookSlug: string;
		chapterNum: number;
		onClose: () => void;
		compareMode?: boolean;
		translationId?: string;
		routeBase?: string;
	}

	let {
		bookSlug,
		chapterNum,
		onClose,
		compareMode = false,
		translationId = 'odr',
		routeBase = ''
	}: Props = $props();

	let base = $derived(
		routeBase || (compareMode ? '/compare' : translationId === 'odr' ? '/odr' : `/${translationId}`)
	);

	type Testament = 'OT' | 'NT';
	// Seeded from bookSlug on mount, then owned by the user's tab clicks.
	// Every call site renders this component behind `{#if navOpen}`, so it
	// remounts each time the nav opens and re-seeds from the current book.
	// svelte-check's `state_referenced_locally` warning here is expected.
	let activeTestament: Testament = $state(
		ALL_BOOKS.find((b) => b.slug === bookSlug)?.testament ?? 'OT'
	);
	let expandedBooks = $state(new Set<string>(bookSlug ? [bookSlug] : []));

	const APPENDIX_SLUGS = new Set(['prayer-of-manasses', '3-esdras', '4-esdras']);
	const TRANSLATIONS_WITH_APPENDIX = new Set(['odr', 'drc']);
	let showAppendix = $derived(compareMode || TRANSLATIONS_WITH_APPENDIX.has(translationId));
	let isVulReader = $derived(!compareMode && translationId === 'vul');
	let useRoman = $derived(isVulReader && $prefs.romanNumerals);
	// The Hebrew numbering glosses the Vulgate's own numbers, so beside the
	// Vulgate itself it has nothing to add.
	let showHebPsalmNums = $derived($prefs.showPsalmNumbers && !isVulReader);
	let otBooks = $derived(
		ALL_BOOKS.filter((b) => b.testament === 'OT' && (showAppendix || !APPENDIX_SLUGS.has(b.slug)))
	);
	const ntBooks = ALL_BOOKS.filter((b) => b.testament === 'NT');

	async function toggleBook(slug: string) {
		const next = new Set(expandedBooks);
		const wasExpanded = next.has(slug);
		if (wasExpanded) {
			next.delete(slug);
		} else {
			next.add(slug);
		}
		expandedBooks = next;
		if (!wasExpanded) {
			await tick();
			// Wait for the slide transition (180ms) to finish, then bring the
			// expanded chapter grid into view.
			setTimeout(() => {
				const container = activeTestament === 'OT' ? otContainer : ntContainer;
				const grid = container?.querySelector(`[data-book-grid="${slug}"]`) as HTMLElement | null;
				const header = grid?.previousElementSibling as HTMLElement | null;
				if (!container || !grid || !header) return;

				const gridRect = grid.getBoundingClientRect();
				const headerRect = header.getBoundingClientRect();
				const containerRect = container.getBoundingClientRect();

				const top = expandedBookScrollTop({
					scrollTop: container.scrollTop,
					containerTop: containerRect.top,
					containerHeight: container.clientHeight,
					headerTop: headerRect.top,
					gridBottom: gridRect.bottom,
					blockHeight: headerRect.height + gridRect.height
				});

				if (top !== null) container.scrollTo({ top, behavior: 'smooth' });
			}, 200);
		}
	}

	let otContainer: HTMLElement | undefined = $state();
	let ntContainer: HTMLElement | undefined = $state();

	onMount(async () => {
		await tick();
		const container = activeTestament === 'OT' ? otContainer : ntContainer;
		const active = container?.querySelector('[data-active-book]') as HTMLElement | null;
		active?.scrollIntoView({ block: 'center', behavior: 'instant' });
	});

	function handleKeydown(e: KeyboardEvent) {
		if (e.key === 'Escape') onClose();
	}

	function bookLabel(book: { odrName: string; modernName: string; latinName?: string }): string {
		if (!compareMode && translationId === 'vul' && book.latinName) return book.latinName;
		return $prefs.modernBookNames ? book.modernName : book.odrName;
	}

	function focusTrap(node: HTMLElement) {
		const FOCUSABLE =
			'a[href], button:not([disabled]), input:not([disabled]), [tabindex]:not([tabindex="-1"])';
		const first = () => node.querySelectorAll<HTMLElement>(FOCUSABLE)[0];
		const last = () => {
			const els = node.querySelectorAll<HTMLElement>(FOCUSABLE);
			return els[els.length - 1];
		};

		function onKeydown(e: KeyboardEvent) {
			if (e.key !== 'Tab') return;
			if (e.shiftKey) {
				if (document.activeElement === first()) {
					e.preventDefault();
					last()?.focus();
				}
			} else {
				if (document.activeElement === last()) {
					e.preventDefault();
					first()?.focus();
				}
			}
		}

		node.addEventListener('keydown', onKeydown);
		// Move focus into the dialog on mount
		first()?.focus();
		return { destroy: () => node.removeEventListener('keydown', onKeydown) };
	}
</script>

<svelte:window onkeydown={handleKeydown} />

<div
	class="fixed top-[var(--header-height)] left-1/2 -translate-x-1/2 z-[65] bg-panel border border-border rounded-sm shadow-xl w-80 max-h-[72vh] max-md:max-h-[calc(100vh-var(--header-height)-56px)] flex flex-col font-ui"
	role="dialog"
	aria-label="Bible navigation"
	aria-modal="true"
	transition:fly={{ y: -6, duration: 160, easing: cubicOut }}
	use:focusTrap
>
	<!-- OT / NT tabs -->
	<div class="flex border-b border-border shrink-0" role="tablist" aria-label="Testament">
		{#each ['OT', 'NT'] as Testament[] as t}
			<button
				role="tab"
				aria-selected={activeTestament === t}
				tabindex={activeTestament === t ? 0 : -1}
				class="flex-1 py-[15px] text-[12px] uppercase tracking-[0.15em] font-medium transition-colors duration-fast
               {activeTestament === t
					? 'bg-background text-accent border-b-2 border-accent'
					: 'text-subtle hover:text-foreground'}"
				onclick={() => (activeTestament = t)}
			>
				{#if translationId === 'vul' && !compareMode}
					{t === 'OT' ? 'Vetus Testamentum' : 'Novum Testamentum'}
				{:else}
					{t === 'OT' ? 'Old Testament' : 'New Testament'}
				{/if}
			</button>
		{/each}
	</div>

	<!-- Both lists always in DOM — hidden preserves each testament's scroll position -->
	<div class="flex-1 flex flex-col min-h-0">
		<div
			bind:this={otContainer}
			class="overflow-y-auto flex-1 py-[6px] nav-scroll"
			class:hidden={activeTestament !== 'OT'}
		>
			{#each otBooks as book}
				{@const isAppendix =
					book.slug === 'prayer-of-manasses' ||
					book.slug === '3-esdras' ||
					book.slug === '4-esdras'}
				<div
					class:border-t={book.slug === 'prayer-of-manasses'}
					class:border-border={book.slug === 'prayer-of-manasses'}
					class:mt-[6px]={book.slug === 'prayer-of-manasses'}
					class:pt-[6px]={book.slug === 'prayer-of-manasses'}
				>
					<button
						data-active-book={book.slug === bookSlug ? 'true' : undefined}
						aria-expanded={expandedBooks.has(book.slug)}
						class="w-full text-left px-[16px] py-[9px] text-[16px] font-medium transition-colors duration-fast
                 {book.slug === bookSlug
							? 'text-accent bg-background hover:bg-border'
							: 'text-foreground hover:bg-border hover:text-accent'}"
						onclick={() => toggleBook(book.slug)}
					>
						<span class:italic={isAppendix}>{bookLabel(book)}</span>
					</button>
					{#if expandedBooks.has(book.slug)}
						<div
							data-book-grid={book.slug}
							transition:slide={{ duration: 180 }}
							class="px-[16px] pb-[10px] pt-[4px] gap-[4px]"
							class:grid={true}
							class:grid-cols-4={useRoman}
							class:grid-cols-7={!useRoman && !(showHebPsalmNums && book.slug === 'psalms')}
							class:grid-cols-5={!useRoman && showHebPsalmNums && book.slug === 'psalms'}
						>
							{#each Array.from({ length: book.chapters }, (_, i) => i + 1) as ch}
								<a
									href="{base}/{book.slug}/{ch}"
									aria-current={book.slug === bookSlug && ch === chapterNum ? 'page' : undefined}
									onclick={onClose}
									class="py-[8px] rounded-[2px] hover:bg-accent hover:text-white transition-colors duration-fast text-center block tabular-nums font-medium leading-tight
                       {book.slug === bookSlug && ch === chapterNum
										? 'bg-accent-fill text-white'
										: 'text-subtle'}"
								>
									<span class="block text-[14px]">{useRoman ? toRoman(ch) : ch}</span>
									{#if showHebPsalmNums && book.slug === 'psalms' && getHebPsalmNum(ch) !== null}
										<span class="block text-[9px] opacity-60">{getHebPsalmNum(ch)}</span>
									{/if}
								</a>
							{/each}
						</div>
					{/if}
				</div>
			{/each}
		</div>

		<div
			bind:this={ntContainer}
			class="overflow-y-auto flex-1 py-[6px] nav-scroll"
			class:hidden={activeTestament !== 'NT'}
		>
			{#each ntBooks as book}
				<div>
					<button
						data-active-book={book.slug === bookSlug ? 'true' : undefined}
						aria-expanded={expandedBooks.has(book.slug)}
						class="w-full text-left px-[16px] py-[9px] text-[16px] font-medium transition-colors duration-fast
                 {book.slug === bookSlug
							? 'text-accent bg-background hover:bg-border'
							: 'text-foreground hover:bg-border hover:text-accent'}"
						onclick={() => toggleBook(book.slug)}
					>
						{bookLabel(book)}
					</button>
					{#if expandedBooks.has(book.slug)}
						<div
							data-book-grid={book.slug}
							transition:slide={{ duration: 180 }}
							class="px-[16px] pb-[10px] pt-[4px] gap-[4px]"
							class:grid={true}
							class:grid-cols-4={useRoman}
							class:grid-cols-7={!useRoman && !(showHebPsalmNums && book.slug === 'psalms')}
							class:grid-cols-5={!useRoman && showHebPsalmNums && book.slug === 'psalms'}
						>
							{#each Array.from({ length: book.chapters }, (_, i) => i + 1) as ch}
								<a
									href="{base}/{book.slug}/{ch}"
									aria-current={book.slug === bookSlug && ch === chapterNum ? 'page' : undefined}
									onclick={onClose}
									class="py-[8px] rounded-[2px] hover:bg-accent hover:text-white transition-colors duration-fast text-center block tabular-nums font-medium leading-tight
                       {book.slug === bookSlug && ch === chapterNum
										? 'bg-accent-fill text-white'
										: 'text-subtle'}"
								>
									<span class="block text-[14px]">{useRoman ? toRoman(ch) : ch}</span>
									{#if showHebPsalmNums && book.slug === 'psalms' && getHebPsalmNum(ch) !== null}
										<span class="block text-[9px] opacity-60">{getHebPsalmNum(ch)}</span>
									{/if}
								</a>
							{/each}
						</div>
					{/if}
				</div>
			{/each}
		</div>
	</div>
</div>

<style>
	.nav-scroll {
		scrollbar-width: thin;
		scrollbar-color: var(--color-border) transparent;
	}
	.nav-scroll::-webkit-scrollbar {
		width: 4px;
	}
	.nav-scroll::-webkit-scrollbar-track {
		background: transparent;
	}
	.nav-scroll::-webkit-scrollbar-thumb {
		background: var(--color-border);
		border-radius: 2px;
	}
	.nav-scroll::-webkit-scrollbar-thumb:hover {
		background: var(--color-subtle);
	}
</style>
