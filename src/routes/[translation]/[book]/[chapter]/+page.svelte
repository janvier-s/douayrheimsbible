<script lang="ts">
	import type { PageData } from './$types';
	import { articleNode, chapterCrumbs, jsonLdScript } from '$lib/seo/jsonld';
	import { chapterSeoLabel } from '$lib/seo/titles';
	import BibleReader from '$lib/components/BibleReader.svelte';

	interface Props {
		data: PageData;
	}

	let { data }: Props = $props();

	const SITE = 'https://thedouayrheims.com';
	const OG_IMAGE = SITE + '/images/og-douay-rheims.jpg';

	let seoLabel = $derived(chapterSeoLabel(data.bookMeta, data.chapter.chapter));
	let pageTitle = $derived(`${seoLabel} in the ${data.seoName ?? data.translationLabel}`);
	let pageDesc = $derived(
		(() => {
			const base = data.seoDesc || '';
			if (base.length >= 80) return base;
			const firstVerse = data.chapter?.verses?.[0]?.text ?? '';
			const plain = firstVerse.replace(/<[^>]*>/g, '').trim();
			const snippet = plain.length > 100 ? plain.slice(0, 100) + '…' : plain;
			if (!snippet) return base;
			return base ? `${base} ${snippet}`.slice(0, 160) : snippet.slice(0, 160);
		})()
	);
	let pageUrl = $derived(
		`${SITE}/${data.translationId}/${data.bookMeta.slug}/${data.chapter.chapter}`
	);

	let jsonLdTag = $derived(
		jsonLdScript(
			articleNode({
				headline: pageTitle,
				description: pageDesc,
				url: pageUrl,
				image: OG_IMAGE,
				partOfBible: true,
				breadcrumb: chapterCrumbs(
					data.translationId,
					data.bookMeta.slug,
					data.bookMeta.odrName,
					data.chapter.chapter
				)
			})
		)
	);
</script>

<svelte:head>
	<title>{pageTitle}</title>
	{#if data.hidden}
		<meta name="robots" content="noindex" />
	{/if}
	{#if pageDesc}
		<meta name="description" content={pageDesc} />
	{/if}
	{#if data.chapter}
		<link rel="canonical" href={pageUrl} />
		<meta property="og:type" content="article" />
		<meta property="og:title" content={pageTitle} />
		{#if pageDesc}<meta property="og:description" content={pageDesc} />{/if}
		<meta property="og:url" content={pageUrl} />
		<meta property="og:site_name" content="Douay-Rheims Bible" />
		<meta property="og:image" content={OG_IMAGE} />
		<meta name="twitter:card" content="summary_large_image" />
		<meta name="twitter:title" content={pageTitle} />
		{#if pageDesc}<meta name="twitter:description" content={pageDesc} />{/if}
		<meta name="twitter:image" content={OG_IMAGE} />
		{@html jsonLdTag}
	{/if}
</svelte:head>

{#if data.chapter}
	{#key `${data.translationId}-${data.bookMeta.slug}-${data.chapter.chapter}`}
		<div>
			<BibleReader
				initialBookMeta={data.bookMeta}
				initialChapter={data.chapter}
				initialTotalChapters={data.totalChapters}
				routeBase={`/${data.translationId}`}
				translationId={data.translationId}
			/>
		</div>
	{/key}
{/if}
