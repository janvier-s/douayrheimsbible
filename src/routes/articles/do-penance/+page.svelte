<script lang="ts">
	import ProseLayout from '$lib/components/ProseLayout.svelte';

	const FAQ = [
		{
			q: 'Why does the Douay-Rheims say "do penance" instead of "repent" in Matthew 4:17?',
			a: 'It renders the Latin Vulgate imperative "poenitentiam agite" word for word ("do penance"). Both St. John the Baptist (Matthew 3:2) and Jesus (Matthew 4:17) open their preaching with this phrase, which Latin Christian antiquity understood to mean not only interior change of mind but contrition, confession, and outward works of satisfaction.'
		},
		{
			q: 'Does the Greek word "metanoeite" mean "repent" or "do penance"?',
			a: 'In classical Greek, metanoeo meant a change of mind or regret, but in Biblical Greek (including the Septuagint and New Testament) it took on the deeper Hebrew sense of shuv—turning back to God in heart and deed. Protestant Reformers preferred "repent" to detach the verse from the Catholic sacrament of Penance; Catholic translators retained "do penance" to preserve the ancient Latin expression and its link to tangible conversion.'
		},
		{
			q: 'Does the Douay-Rheims ever use the word "repent"?',
			a: 'Yes, where the Latin uses verbs of sorrow or regret without "poenitentiam agere," but wherever the Vulgate uses the liturgical and pastoral phrase "poenitentiam agite," the 1582 Rheims translators consistently rendered it "do penance."'
		}
	];
</script>

<svelte:head>
	<title>Why "Do Penance" Not "Repent"? (Matt 4:17) · Douay-Rheims Bible</title>
	<meta
		name="description"
		content="Why Matthew 3:2 and 4:17 read 'Do penance' in the Douay-Rheims where Protestant Bibles say 'Repent': Latin poenitentiam agite, Greek metanoeite, and the 1582 Rheims notes."
	/>
	<link rel="canonical" href="https://thedouayrheims.com/articles/do-penance" />
	<meta property="og:type" content="article" />
	<meta property="og:title" content="Why “Do Penance” Not “Repent”? (Matthew 4:17)" />
	<meta
		property="og:description"
		content="What poenitentiam agite actually means, why Reformation translations switched to 'repent', and how the 1582 Rheims translators defended 'do penance'."
	/>
	<meta property="og:url" content="https://thedouayrheims.com/articles/do-penance" />
	<meta property="og:site_name" content="Douay-Rheims Bible" />
</svelte:head>

<ProseLayout
	title="Why “Do Penance” Not “Repent”? (Matt 4:17)"
	subtitle="No translation choice divided sixteenth-century Catholics and Protestants more sharply than the first command of Christ’s public ministry."
	faqItems={FAQ}
	datePublished="2026-12-24"
>
	<p>
		In the Original Douay-Rheims (1582), Jesus opens his public preaching in
		<a href="/odr/matthew/4/17">Matthew 4:17</a> with the very same command St. John the Baptist had
		proclaimed in <a href="/odr/matthew/3/2">Matthew 3:2</a>:
	</p>

	<blockquote>
		<p>
			“From that time Jesus began to preach, and to say: <strong>Do penance</strong>, for the
			Kingdom of Heaven is at hand.”
		</p>
	</blockquote>

	<p>
		Where the King James Version (and nearly every modern translation, including many recent
		Catholic editions) reads <em>“Repent,”</em> both the Original Douay-Rheims and Challoner keep
		<strong>“Do penance.”</strong> Why did this single phrase become one of the fiercest battlegrounds
		of the English Reformation?
	</p>

	<h2>From <em>Metanoeite</em> to <em>Poenitentiam Agite</em></h2>

	<p>
		The Greek verb is <em>metanoeite</em> (μετανοεῖτε), which Erasmus translated in his 1516 Latin
		New Testament as <em>resipiscite</em> (“come to your senses / amend your mind”). In 1517, Martin Luther’s
		very first of the Ninety-Five Theses turned on this phrase—arguing that Christ’s command referred
		to a lifelong interior attitude rather than to the sacrament of Penance administered by priests. William
		Tyndale followed suit in 1526, replacing the traditional English “do penance” with “repent.”
	</p>

	<p>
		The Latin Vulgate, however, reads <strong><em>Poenitentiam agite</em></strong>—literally “do
		penance.” That phrasing was not invented by medieval scholastics; it was already standard Latin
		Christian usage in the Old Latin Bibles quoted by Tertullian and St. Cyprian in the third
		century and St. Augustine in the fourth.
	</p>

	<h2>The 1582 Rheims Defense</h2>

	<p>
		Gregory Martin and the Rheims scholars saw “repent” (and still more “amend your lives”) as an
		attempt to narrow Biblical conversion down to a private mental shift. In their
		<a href="/odr/matthew/3?tab=annotations&v=2">1582 annotation on Matthew 3:2</a>, they cite St.
		Cyprian and St. Augustine to argue that <em>poenitentiam agite</em> captures the full scriptural pattern
		of conversion:
	</p>

	<blockquote>
		<p>
			“So is the Latin, word for word, so readeth all antiquity, namely S. Cyprian ep. 52. often,
			and S. Augustine li. 13. Confes. c. 12. and it is a very usual speech in the New Testament,
			specially in the preaching of S. John Baptist, Christ himself, and the Apostles: to signify
			perfect repentance, which hath not only confession and amendment, but contrition or sorrow for
			the offence, and painful satisfaction.”
		</p>
	</blockquote>

	<p>
		Notice that the Rheims translators did not oppose interior repentance—they insisted that true
		repentance in Scripture bears concrete, embodied fruit (“yield therefore fruit worthy of
		penance,” <a href="/odr/matthew/3/8">Matthew 3:8</a>; compare sackcloth and ashes in
		<a href="/odr/matthew/11/21">Matthew 11:21</a>).
	</p>

	<p>
		Compare how the Original Douay-Rheims, Challoner, Vulgate, Knox, and KJV render the passage in
		<a href="/compare/matthew/4">Matthew 4 Compare</a>, or read the early Christian commentary in
		<a href="/fathers/matthew/4">Matthew 4 according to the Church Fathers</a>.
	</p>
</ProseLayout>
