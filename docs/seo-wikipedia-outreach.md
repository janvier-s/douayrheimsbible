# SEO, Wikipedia / Wikisource & Editorial Outreach Guide

This document collects ready-to-post Wikimedia actions and high-value editorial backlink targets for `thedouayrheims.com`.

---

## 1. Wikipedia & Wikimedia Actions (Policy-Compliant)

Wikipedia external links are `rel="nofollow"`, so their value is referral traffic, brand/entity recognition, and AI/LLM grounding rather than PageRank. Because you maintain `thedouayrheims.com`, follow **WP:COI**: do not directly edit your own website link in article space—post a brief `{{request edit}}` on the article's Talk page instead.

### A. `Talk:Douay–Rheims Bible` (Update existing link + add 1582–1610 Wikisource edition)

`https://thedouayrheims.com` is already listed under `==External links==` on [Douay–Rheims Bible](https://en.wikipedia.org/wiki/Douay%E2%80%93Rheims_Bible), alongside `{{wikisource|Bible (Douay-Rheims)}}` (which points only to Challoner's revision). Post this on [Talk:Douay–Rheims Bible](https://en.wikipedia.org/wiki/Talk:Douay%E2%80%93Rheims_Bible):

```wikitext
== External links update: 1582–1610 Wikisource edition and description ==
{{request edit}}

Disclosure: I maintain thedouayrheims.com and contributed to the 1582–1610 English Wikisource transclusion.

Two factual updates to ==External links== for an independent editor's review:

1. Alongside {{tl|wikisource|Bible (Douay-Rheims)}} (which holds the Challoner revision), English Wikisource now hosts a complete transclusion of the original 1582–1610 edition at [[s:Bible (Douay-Rheims Original)|Bible (Douay-Rheims Original)]] (proofread from the 1582 Rheims NT and 1609–1610 Douay OT scans). Adding a Wikisource link to that edition would let readers access the original pre-Challoner text directly on Wikimedia.

2. Under "Complete Douay–Rheims Bible", the existing bullet for thedouayrheims.com currently reads:
: <code>[https://thedouayrheims.com Douay-Rheims 1582 and 1610 Online] (this site offers the complete text and annotations, with "spelling and punctuation lightly modernized")</code>
The site now also offers the original 1582/1609–1610 spelling alongside the lightly modernized text, as well as downloadable PDF/EPUB editions. Suggested neutral wording:
: <code>[https://thedouayrheims.com Douay-Rheims 1582 and 1610 Online] (complete text and annotations in both original and lightly modernized spelling)</code>

Thank you! ~~~~
```

### B. Neutral Wikisource Links on Related Wikipedia Articles

Because `s:Bible (Douay-Rheims Original)` is a Wikimedia sister-project primary source (not a personal site), linking it in `==External links==` on closely related articles is directly aligned with WP:EL:

- **[Gregory Martin (scholar)](https://en.wikipedia.org/wiki/Gregory_Martin_(scholar))** (currently has no `==External links==` section):
  ```wikitext
  == External links ==
  * {{wikisource-inline|Bible (Douay-Rheims Original)|Bible (Douay-Rheims Original) (1582–1610)}} — Gregory Martin's original translation on [[Wikisource]]
  ```
- **[English College, Douai](https://en.wikipedia.org/wiki/English_College,_Douai)** (currently has no `==External links==` section):
  ```wikitext
  == External links ==
  * {{wikisource-inline|Bible (Douay-Rheims Original)|Bible (Douay-Rheims Original) (1582–1610)}} on [[Wikisource]]
  ```
- **Wikidata item [Q1240869](https://www.wikidata.org/wiki/Q1240869)** (*Douay–Rheims Bible*):
  - Confirm `enwikisource` or `has edition or translation (P747)` links `Bible (Douay-Rheims Original)`. `thedouayrheims.com`'s JSON-LD `BIBLE_WORK` now includes `sameAs` pointing to `Q1240869`, Wikipedia, and Wikisource.

---

## 2. Editorial Backlink Targets (Closing the `/` Authority Gap)

In Google Search Console, `/download` has 79 external links and achieves **18.4% CTR** on `"douay rheims bible pdf"`, while `/` has only 17 external links and **0.75%–1.5% CTR** on `"douay rheims bible"` / `"douay rheims bible online"`. Earning ~15–25 genuine editorial links to `/` and `/articles/*` is the single highest-leverage SEO move.

### High-Authority Target Categories

1. **Catholic University & Seminary Library Guides (LibGuides)**
   - Librarians actively maintain "Catholic Scripture / Bible Translations / Early Modern English Bibles" LibGuides and welcome free, ad-free, open-data scholarly editions (especially with 1582/1609–1610 facsimiles, original spelling, and Church Fathers commentary).
   - Targets: University of Notre Dame (Hesburgh Libraries), Catholic University of America, Fordham, Boston College, Steubenville (Franciscan University), Thomas Aquinas College, University of St. Thomas, Oxford/Cambridge Theology & Early Modern English subject guides, Pontifical universities.
   - Pitch angle: *"Free, open-access digital edition of the pre-Challoner 1582–1610 Douay-Rheims with original annotations, 1582/1609 spelling toggle, side-by-side Vulgate/Challoner/KJV comparison, and open JSON/EPUB/PDF downloads."*

2. **Catholic Bible Blogs, Substacks, Podcasts & YouTube Channels**
   - Creators covering Bible translations, apologetics, and traditional Catholic resources frequently link to `drbo.org` (Challoner) without realizing a clean, complete **pre-Challoner 1582–1610** web edition exists.
   - Pitch the new explainer articles (`/articles/douay-rheims-vs-challoner`, `/articles/genesis-3-15-she-shall-crush`, `/articles/supersubstantial-bread`, `/articles/do-penance`, `/articles/full-of-grace`) as reference links when those passages come up.

3. **Early Modern English & Digital Humanities Directories**
   - Early Modern OCR / TEI / historical Bible translation resource lists (note the open GitHub corpus `janvier-s/original-douay-rheims` and the Wikisource proofread edition).

4. **Community Sharing Best Practice**
   - When sharing on Reddit (`r/Catholicism`, `r/catholicbibles`, `r/AcademicBiblical`) or forums, link directly to `/` or specific `/articles/*` / `/compare/*` pages rather than only `/download`, so referral traffic and secondary blog citations flow to the homepage and explainer hub.
