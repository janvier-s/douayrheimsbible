<script lang="ts">
	import type { PageData } from './$types';
	import { articleNode, chapterCrumbs, jsonLdScript } from '$lib/seo/jsonld';
	import { fade } from 'svelte/transition';
	import FathersBar from '$lib/components/FathersBar.svelte';
	import FathersReader from '$lib/components/FathersReader.svelte';
	import { chapterRefBookName } from '$lib/data/books';

	interface Props {
		data: PageData;
	}

	let { data }: Props = $props();

	const SITE = 'https://thedouayrheims.com';
	const OG_IMAGE = SITE + '/images/og-douay-rheims.jpg';

	let refName = $derived(chapterRefBookName(data.bookMeta.slug, data.bookMeta.odrName));
	let pageTitle = $derived(`${refName} ${data.chapter.chapter} according to the Church Fathers`);
	let pageDesc = $derived(
		`Patristic commentary on ${data.bookMeta.odrName} Chapter ${data.chapter.chapter} from the Church Fathers. Early Christian interpretation alongside the Douay-Rheims text.`
	);
	let pageUrl = $derived(`${SITE}/fathers/${data.bookMeta.slug}/${data.chapter.chapter}`);
	let hasCommentary = $derived((data.fathersData?.totalEntries ?? 0) > 0);

	let jsonLdTag = $derived(
		jsonLdScript(
			articleNode({
				headline: pageTitle,
				description: pageDesc,
				url: pageUrl,
				image: OG_IMAGE,
				breadcrumb: chapterCrumbs(
					'fathers',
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
	{#if !hasCommentary}
		<meta name="robots" content="noindex, follow" />
	{/if}
	<meta name="description" content={pageDesc} />
	<link rel="canonical" href={pageUrl} />
	<meta property="og:type" content="article" />
	<meta property="og:title" content={pageTitle} />
	<meta property="og:description" content={pageDesc} />
	<meta property="og:url" content={pageUrl} />
	<meta property="og:site_name" content="Douay-Rheims Bible" />
	<meta property="og:image" content={OG_IMAGE} />
	<meta name="twitter:card" content="summary_large_image" />
	<meta name="twitter:title" content={pageTitle} />
	<meta name="twitter:description" content={pageDesc} />
	<meta name="twitter:image" content={OG_IMAGE} />
	{@html jsonLdTag}
</svelte:head>

{#key `${data.bookMeta.slug}-${data.chapter.chapter}`}
	<main id="main-content" class="flex flex-col h-screen" in:fade={{ duration: 200 }}>
		<h1 class="sr-only">
			{data.bookMeta.odrName}
			{data.chapter.chapter}: commentary from the Church Fathers
		</h1>
		<FathersBar
			bookMeta={data.bookMeta}
			chapterNum={data.chapter.chapter}
			totalChapters={data.totalChapters}
		/>
		<FathersReader bookMeta={data.bookMeta} chapter={data.chapter} fathersData={data.fathersData} />
	</main>
{/key}
