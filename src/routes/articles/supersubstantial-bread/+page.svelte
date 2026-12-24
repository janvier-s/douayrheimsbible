<script lang="ts">
	import ProseLayout from '$lib/components/ProseLayout.svelte';

	const FAQ = [
		{
			q: 'Why does the Douay-Rheims say "supersubstantial bread" in Matthew 6:11?',
			a: 'It translates St. Jerome’s Latin Vulgate phrase "panem nostrum supersubstantialem." Jerome coined "supersubstantialis" to capture the rare Greek word "epiousios" ("above/beyond substance"), pointing beyond ordinary physical food to the spiritual nourishment of the Eucharist.'
		},
		{
			q: 'Why does the Douay-Rheims say "supersubstantial bread" in Matthew 6:11 but "daily bread" in Luke 11:3?',
			a: 'Because St. Jerome translated the same Greek word (epiousios) two different ways in the Vulgate: "supersubstantialem" in Matthew 6:11 and "quotidianum" ("daily") in Luke 11:3. The Douay-Rheims faithfully preserved Jerome’s distinction in both Gospels.'
		},
		{
			q: 'What does "supersubstantial" mean in the Lord’s Prayer?',
			a: 'Literally "above all substance" or "beyond ordinary essence." As the 1582 Rheims annotation explains, following St. Cyprian, St. Augustine, and St. Jerome, the petition asks not only for bodily sustenance but above all for Christ the living Bread in the Blessed Sacrament.'
		}
	];
</script>

<svelte:head>
	<title>Why "Supersubstantial Bread" Not "Daily Bread"? (Matt 6:11) · Douay-Rheims Bible</title>
	<meta
		name="description"
		content="Why the Douay-Rheims renders the Lord's Prayer as 'supersubstantial bread' in Matthew 6:11 and 'daily bread' in Luke 11:3: Greek epiousios, Jerome's Vulgate, and the Eucharist."
	/>
	<link rel="canonical" href="https://thedouayrheims.com/articles/supersubstantial-bread" />
	<meta property="og:type" content="article" />
	<meta
		property="og:title"
		content="Why “Supersubstantial Bread” Not “Daily Bread”? (Matthew 6:11)"
	/>
	<meta
		property="og:description"
		content="What supersubstantialem means in Matthew 6:11, why Luke 11:3 still reads 'daily bread', and the Eucharistic meaning noted by the Church Fathers."
	/>
	<meta property="og:url" content="https://thedouayrheims.com/articles/supersubstantial-bread" />
	<meta property="og:site_name" content="Douay-Rheims Bible" />
</svelte:head>

<ProseLayout
	title="Why “Supersubstantial Bread” Not “Daily Bread”? (Matt 6:11)"
	subtitle="In the most familiar prayer in Christianity, the Douay-Rheims stops readers in their tracks with a single Latinate adjective. Here is where it comes from."
	faqItems={FAQ}
	datePublished="2026-12-24"
>
	<p>
		Almost every English-speaking Christian recites the fourth petition of the Our Father as “Give
		us this day our daily bread.” Yet open <a href="/odr/matthew/6/11">Matthew 6:11</a> in the Original
		Douay-Rheims (1582), and you read:
	</p>

	<blockquote>
		<p><em>“Give us today our supersubstantial bread.”</em></p>
	</blockquote>

	<p>
		Even <a href="/articles/douay-rheims-vs-challoner">Bishop Challoner</a>, who simplified almost
		every other Latinism in the 1582 New Testament, kept <em>super-substantial bread</em> here. Why?
	</p>

	<h2>The Mystery Word: Greek <em>Epiousios</em></h2>

	<p>
		The Greek adjective in both Matthew 6:11 and Luke 11:3 is <em>epiousios</em>
		(ἐπιούσιος)—a word so rare that Origen remarked in the third century that it appeared nowhere else
		in all of Greek literature. Scholars have long debated whether it derives from
		<em>epi + ienai</em> (“for the coming day”) or <em>epi + ousia</em> (“above substance / necessary
		for existence”).
	</p>

	<p>
		When St. Jerome revised the Latin Gospels around AD 383, he did something remarkable. In
		<a href="/compare/luke/11">Luke 11:3</a> he retained the Old Latin liturgical rendering,
		<em>panem nostrum quotidianum</em> (“our daily bread”)—which the Original Douay-Rheims
		translates as <a href="/odr/luke/11/3"><em>“Our daily bread give us this day.”</em></a> In
		<a href="/compare/matthew/6">Matthew 6:11</a>, however, Jerome coined a precise Latin equivalent
		for <em>epi + ousia</em>: <strong><em>panem nostrum supersubstantialem</em></strong>.
	</p>

	<h2>The Eucharistic Meaning in the 1582 Rheims Notes</h2>

	<p>
		The Rheims translators refused to flatten Jerome’s two distinct renderings into one. In their
		<a href="/odr/matthew/6?tab=annotations&v=11">1582 annotation on Matthew 6:11</a>, they explain
		the word by citing St. Cyprian, St. Augustine, and St. Jerome:
	</p>

	<blockquote>
		<p>
			“By this bread so called here according to the Latin word and the Greek, we ask not only all
			necessary sustenance for the body, but much more all spiritual food, namely the blessed
			Sacrament itself, which is Christ the true bread that came from heaven, and the bread of life
			to us that eat his body... And therefore it is called here Supersubstantial, that is, the
			bread that passeth and excelleth all creatures.”
		</p>
	</blockquote>

	<p>
		By translating Matthew literally and Luke liturgically, the Douay-Rheims lets the two Gospels
		illuminate each other: the believer asks the Father both for each day’s bodily needs (<em
			>daily</em
		>) and for the Bread of Life that surpasses all created substance (<em>supersubstantial</em>).
	</p>

	<p>
		Explore the full patristic commentary in <a href="/fathers/matthew/6"
			>Matthew 6 according to the Church Fathers</a
		>, or compare all translations side by side on
		<a href="/compare/matthew/6">Matthew 6 Compare</a>.
	</p>
</ProseLayout>
