<script lang="ts">
	import type { PageData } from './$types';
	import { BIBLE_WORK, articleNode, chapterCrumbs, jsonLdScript } from '$lib/seo/jsonld';
	import { chapterSeoLabel } from '$lib/seo/titles';
	import BibleReader from '$lib/components/BibleReader.svelte';

	interface Props {
		data: PageData;
	}

	let { data }: Props = $props();

	let shareImage = $derived(`https://thedouayrheims.com/images/og/${data.bookMeta.slug}.jpg`);
	let pageUrl = $derived(
		`https://thedouayrheims.com/odr/${data.bookMeta.slug}/${data.chapter.chapter}`
	);
	let seoLabel = $derived(chapterSeoLabel(data.bookMeta, data.chapter.chapter));
	let pageTitle = $derived(`${seoLabel} in the Original Douay-Rheims Bible`);
	// Chapter-specific text first (it is what differs between pages), edition boilerplate last,
	// all within ~160 characters so Google does not truncate it.
	let pageDesc = $derived(
		(() => {
			const lead = seoLabel;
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

	// A verse URL (/odr/genesis/1/5) serves the chapter, scrolled to the verse. Its canonical stays
	// the chapter; only the share-card fields (og:/twitter:) describe the verse, so a pasted link
	// shows the verse text.
	let sharedVerse = $derived(
		data.targetVerse !== undefined
			? data.chapter.verses?.find((v) => v.verse === data.targetVerse)
			: undefined
	);
	let shareTitle = $derived(
		sharedVerse
			? `${data.bookMeta.odrName} ${data.chapter.chapter}:${sharedVerse.verse} · Original Douay-Rheims Bible`
			: pageTitle
	);
	let shareDesc = $derived(
		(() => {
			if (!sharedVerse) return pageDesc;
			const text = (sharedVerse.text ?? '')
				.replace(/<[^>]*>/g, '')
				.replace(/\s+/g, ' ')
				.trim();
			if (!text) return pageDesc;
			const clipped =
				text.length > 200
					? text
							.slice(0, 199)
							.replace(/\s+\S*$/, '')
							.replace(/[,;:.\s]+$/, '') + '…'
					: text;
			return `“${clipped}” — ${data.bookMeta.odrName} ${data.chapter.chapter}:${sharedVerse.verse}, Original Douay-Rheims Bible (1582–1610)`;
		})()
	);
	let shareUrl = $derived(sharedVerse ? `${pageUrl}/${sharedVerse.verse}` : pageUrl);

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
	<meta property="og:title" content={shareTitle} />
	<meta property="og:description" content={shareDesc} />
	<meta property="og:url" content={shareUrl} />
	<meta property="og:site_name" content="Douay-Rheims Bible" />
	<meta property="og:image" content={shareImage} />
	<meta name="twitter:card" content="summary_large_image" />
	<meta name="twitter:title" content={shareTitle} />
	<meta name="twitter:description" content={shareDesc} />
	<meta name="twitter:image" content={shareImage} />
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
