<script lang="ts">
	import type { PageData } from './$types';
	import { BIBLE_WORK, articleNode, chapterCrumbs, jsonLdScript } from '$lib/seo/jsonld';
	import BibleReader from '$lib/components/BibleReader.svelte';

	interface Props {
		data: PageData;
	}

	let { data }: Props = $props();

	let pageUrl = $derived(
		`https://thedouayrheims.com/odr/${data.bookMeta.slug}/${data.chapter.chapter}`
	);
	let pageTitle = $derived(
		`${data.bookMeta.odrName} ${data.chapter.chapter} in the Original Douay-Rheims Bible`
	);
	// Chapter-specific text first (it is what differs between pages), edition boilerplate last,
	// all within ~160 characters so Google does not truncate it.
	let pageDesc = $derived(
		(() => {
			const lead = `${data.bookMeta.odrName} ${data.chapter.chapter}`;
			const tail = ' · Original Douay-Rheims Bible (1582–1610)';
			const fallback = `Read ${lead} in the original Douay-Rheims Bible (1582–1610), the pre-Challoner English Catholic translation from the Latin Vulgate.`;
			const strip = (t: string) =>
				t
					.replace(/<[^>]*>/g, '')
					.replace(/\s+/g, ' ')
					.trim();
			const summary = data.chapter.summary;
			const body =
				summary && summary !== '---' ? strip(summary) : strip(data.chapter.verses?.[0]?.text ?? '');
			if (!body) return fallback;
			const room = 160 - tail.length - lead.length - 2;
			let text = body;
			if (text.length > room) {
				text =
					text
						.slice(0, room - 1)
						.replace(/\s+\S*$/, '')
						.replace(/[,;:.\s]+$/, '') + '…';
			}
			return `${lead}: ${text}${tail}`;
		})()
	);

	let jsonLdTag = $derived(
		jsonLdScript(
			BIBLE_WORK,
			articleNode({
				name: `${data.bookMeta.odrName} Chapter ${data.chapter.chapter}`,
				headline: pageTitle,
				description: pageDesc,
				url: pageUrl,
				partOfBible: true,
				breadcrumb: chapterCrumbs(
					'odr',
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
	<meta name="description" content={pageDesc} />
	<link rel="canonical" href={pageUrl} />
	<meta property="og:type" content="article" />
	<meta property="og:title" content={pageTitle} />
	<meta property="og:description" content={pageDesc} />
	<meta property="og:url" content={pageUrl} />
	<meta property="og:site_name" content="Douay-Rheims Bible" />
	<meta property="og:image" content="https://thedouayrheims.com/images/dr-1582-rheims.webp" />
	<meta name="twitter:card" content="summary_large_image" />
	<meta name="twitter:title" content={pageTitle} />
	<meta name="twitter:description" content={pageDesc} />
	<meta name="twitter:image" content="https://thedouayrheims.com/images/dr-1582-rheims.webp" />
	{@html jsonLdTag}
</svelte:head>

{#key `${data.bookMeta.slug}-${data.chapter.chapter}`}
	<div>
		<BibleReader
			initialBookMeta={data.bookMeta}
			initialChapter={data.chapter}
			initialTotalChapters={data.totalChapters}
			targetVerse={data.targetVerse}
			routeBase="/odr"
			initialBookTitle={data.bookTitle}
			initialShortTitle={data.shortTitle}
		/>
	</div>
{/key}
