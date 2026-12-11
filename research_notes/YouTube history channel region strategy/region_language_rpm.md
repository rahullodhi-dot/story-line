# YouTube Ad Revenue Economics (CPM/RPM) by Viewer Country and Language, for a Faceless Animated History Channel Run from India (2025-2026)

Research date: 2026-11-19. Label key: **[OFFICIAL]** = YouTube/Google help page; **[TRACKER]** = an aggregated dataset from an MCN or analytics firm that discloses its sample (e.g. AIR Media-Tech); **[VENDOR EST]** = SEO/tool-vendor blog with undisclosed methodology. Treat these as directional only. CPM (what advertisers pay per 1,000 ad impressions) and RPM (what the creator nets per 1,000 views, after YouTube's cut and counting unmonetized views) are NOT interchangeable. Several sources mix them up.

---

## Q1. How YouTube decides ad revenue: viewer location vs channel country; can an India-based creator earn US-level RPM; US tax withholding

### Takeaway
Ad rates follow the **viewer's** location and the advertiser demand for that market, not where the creator lives. An Indian creator whose English videos are watched mostly in the US earns US-market CPMs. The one India-specific cost is US withholding tax on **US-viewer earnings only**: 15% with a valid W-8BEN treaty claim (India-US treaty), 30% with a W-8BEN but no treaty claim, and up to 24% backup withholding on **total worldwide** YouTube earnings if no tax info is submitted at all.

### Cited Findings
- Long-form: the creator keeps 55% of ad revenue and YouTube keeps 45%. Several sources describe RPM as net of YouTube's "45% share" [TRACKER] — [AIR Media-Tech, YouTube Monetization Statistics 2026](https://air.io/en/air-data-findings/youtube-monetization-statistics-2026)
- The viewer's location, not the creator's, sets the rate. Your passport does not set your rate; your viewers' location does, because advertisers bid by market [VENDOR EST] — [Travelpayouts, 2026](https://travelpayouts.com/blog/youtube-cpm-rates/); [Subscribr, low-RPM international audience](https://subscribr.ai/youtube-strategy/youtube-monetization-international-audience-low-rpm); [Papercup blog](https://papercup.com/blog/why-your-cpm-is-low-and-how-you-can-improve-it)
- Illustration: a video whose traffic is mostly US or German "might earn $10+ RPM", while the same video watched from India or Indonesia "could bring in less than $1" [VENDOR EST] — [ytgrowth.io, education US](https://ytgrowth.io/youtube-earnings/education/united-states) (summarised via search snippet)
- Shorts are explicitly allocated **per viewer country**: the Creator Pool "is distributed ... based on their share of total engaged views from monetizing creators' Shorts in each country" [OFFICIAL] — [YouTube Help: Shorts monetization policies](https://support.google.com/youtube/answer/12504220)
- **Official tax rules** [OFFICIAL] — [YouTube Help: US tax requirements for YouTube earnings](https://support.google.com/youtube/answer/10391362):
  - Every YPP creator must give US tax info, wherever they live.
  - For non-US creators with valid tax info, "only the portion of your earnings from viewers in the United States will be subject to tax withholding."
  - The withholding covers US-viewer earnings from ads, YouTube Premium, Super Chat, Super Stickers, Super Thanks and Channel Memberships.
  - Non-US creators pay 0-30% depending on whether their country has a US tax treaty. YouTube's own worked example uses an Indian creator: $100 of US-viewer earnings means $15 withheld with the treaty (15%) and $30 without it (30%).
  - With **no tax info**, an individual faces backup withholding of up to **24% of total worldwide earnings**. The page's example: $1,000 total earnings means $240 withheld.
  - Tax info is submitted in AdSense for YouTube under Payments > Payments info > Manage settings. Treaty claims must be in by Dec 10 each year. Forms expire at the end of the third full calendar year after signing. Form 1042-S is generally issued by April 14.
- The 15% India rate is the royalty rate under Article 12 of the India-US treaty. A PAN can serve as the foreign TIN, so most Indian creators don't need an ITIN [VENDOR EST / tax blog] — [TaxGuru](https://taxguru.in/?p=764022); [AIR, W-8BEN guide](https://air.io/en/monetization/youtube-tax-info-w-8ben); [vidIQ, W-8BEN guide](https://vidiq.com/blog/post/non-u-s-creators-24-percent-tax-youtube-revenue/)
- When the form expires, Google may revert to 24% without clear notice, so renew before expiry [VENDOR EST] — [FluxNote W-8BEN 2026](https://fluxnote.io/guides/youtube-tax-withholding-w8ben-2026)

### Inferences
- **Yes**, an India-based creator can earn US-level RPM, if the audience really is US/UK/CA/AU. Studio > Analytics > Revenue > Geography shows the actual mix. An English channel run from India typically still gets a sizeable share of Indian and other South Asian viewers, which dilutes the blended RPM. The blended RPM is roughly the view-weighted average of the per-country RPMs.
- Worked example (my arithmetic, not sourced): 1M views per month, 60% US at about $8 RPM and 40% elsewhere at about $2. US revenue is $4,800; 15% withholding costs $720. Net effect: the US slice effectively shrinks by 15%, so US RPM of $8 behaves like $6.80. That still beats India-viewer RPM by more than 10x.
- For a Hindi channel with almost no US viewers, the withholding is negligible. But the form must still be filed, or the 24% backup withholding hits **all** earnings.

### Gaps
- Indian income-tax treatment (claiming a foreign tax credit for the US 15% via Form 67, and GST on export of services) was not researched. Ask a CA.
- I found no YouTube help page that says outright "channel country setting does not affect ad rates." The channel country field mainly governs eligibility and features. The viewer-location rule is inferred from the official Shorts per-country allocation and from consistent tracker and vendor statements.

---

## Q2. Typical RPM/CPM ranges for history/education by viewer country

### Takeaway
Education/science is the highest-RPM niche in AIR's 2025-26 tracker (median **$10.22 RPM**, IQR $2.31-$19.50, global mixed audiences). By country, ad prices for US viewers run about **14-20x** those for Indian viewers. Australia, Canada, the UK and Germany sit 0.65-0.9x of the US. Spain, France, Mexico and Brazil trail far behind (about 0.1-0.4x of the US). History-specific RPMs come only from vendor estimates, at roughly $3-14, mostly $4-9 for US/UK audiences.

### Cited Findings
**Niche-level RPM (long-form, all countries blended)**
- AIR Media-Tech [TRACKER]: 300 channels, 3,595 monetized channel-months, May 2025 to May 2026. **Education & Science median RPM $10.22** (P25-P75 $2.31-$19.50), the top of 13 niches. The all-niche median was $2.30. By comparison, Entertainment was $2.43, Gaming $2.05 and News & Politics $2.60. Monthly all-niche median runs from $1.56 in Jan (low) to $2.35 in Nov (Q4 peak). Small channels (10K-100K subs) had a median RPM of $2.14. History and documentary are not broken out separately — [AIR, YouTube Monetization Statistics 2026](https://air.io/en/air-data-findings/youtube-monetization-statistics-2026)
- History-specific RPMs [VENDOR EST, no methodology]: "$4-$9 RPM with US/UK audiences" in one guide, "$6-14 RPM" in another, "history documentaries: $3-$6 RPM" in a third, and "English history RPM $5-$8" elsewhere — [FluxNote: how much history channel makes](https://fluxnote.io/guides/how-much-history-youtube-channel-makes); [FluxNote: history channel guide 2026](https://fluxnote.io/blog/history-youtube-channel-guide-2026); [EasyViral 2026](https://easyviral.ai/blog/how-much-do-faceless-youtube-channels-make-2026); [Kineclip](https://kineclip.com/blog/how-much-faceless-youtube-channels-make/)
- A worked vendor example: a 50K-sub faceless history channel with 200K-400K views/month at $4-6 RPM makes about **$800-2,400/month** in ads. History channels "typically earn $400-$5,000/month" [VENDOR EST] — [FluxNote](https://fluxnote.io/guides/how-much-history-youtube-channel-makes)
- Education RPM by country [VENDOR EST]: US $8-18 RPM (CPM about $15-33). Canada slightly below US/UK — [ytgrowth.io US](https://ytgrowth.io/youtube-earnings/education/united-states); [ytgrowth.io Canada](https://ytgrowth.io/youtube-earnings/education/canada)

**Country-level CPM (all niches) — two AIR datasets that disagree in absolute level**
| Country | AIR CPM, June 2025 (3,000+ channels) [TRACKER] | AIR CPM, localisation article, updated Aug 2025 [TRACKER] |
|---|---|---|
| United States | $14.67 | $7.33 |
| Australia | $13.30 | $6.64 |
| Canada | — | $4.97 |
| Germany | — | ~$4.89 |
| France | — | ~$3.38 |
| Spain | — | $2.80 |
| Puerto Rico | — | $2.10 |
| Japan / S. Korea | — | $2.84 / $2.86 |
| UAE / Saudi Arabia | — | $1.93 / $0.99 |
| Chile / Mexico / Argentina | — | $1.01 / $0.91 / $0.55 |
| Brazil | — | ~$0.82 |
| India | $0.74 | ~$0.53 ("Hindi") |
| Pakistan / Bangladesh | $0.53 / $0.53 | — |
Sources: [AIR 2026 stats page (cites June 2025 CPM study)](https://air.io/en/air-data-findings/youtube-monetization-statistics-2026); [AIR, Top languages to localize 2025](https://air.io/en/audience-growth/top-languages-to-localize-your-youtube-content-in-2025). The two AIR figures differ by about 2x for the US (likely different periods or averaging); the ratios are the more reliable part. US/India is about 14x in one and about 20x in the other.

- Other 2025 CPM estimates [VENDOR EST, methodology unclear and mutually inconsistent]:
  - Awisee (May/Jul 2025): US $30-40; Germany/Norway "regularly above $20"; UAE/Saudi $8-14; UK/France about $10; Mexico/Brazil $3-5; India/Pakistan/Bangladesh "often under $2" — [Awisee](https://awisee.com/blog/youtube-cpm-rates)
  - thesrzone (2025): Germany $20.67, Spain $15.64, Mexico $10.46, Brazil $7.32 — [thesrzone](https://www.thesrzone.com/2021/07/youtube-cpm-and-cpc-rates-by-country.html)
  - Digital Information World (Aug 2025): Spain about $3.14, Mexico about $1.64, Brazil about $1.33 — [DIW](https://www.digitalinformationworld.com/2025/08/youtube-cpm-rates-in-2025-how-location.html)
- Music-channel RPM by country (Dynamoi 2025, illustrative) [VENDOR EST]: Germany $3-5, Spain $1.50-3, Brazil $0.80-2, Mexico $0.70-1.50, India $0.20-0.80 — [Dynamoi](https://dynamoi.com/learn/statistics/youtube-rpm-by-country-2025)

### Inferences
- An illustrative long-form RPM band for an education/history channel by dominant viewer country (my synthesis of the above, NOT a sourced figure): US $6-15; AU/CA/UK $5-12; Germany $4-10; France $3-6; Spain $2-5; US-Hispanic viewers count as US geography and earn at US rates; Mexico $0.8-2; Brazil $0.7-2; India $0.3-1.5 (₹25-120).
- US Hispanic audiences are counted as **US** viewers by geography, so Spanish content that reaches them earns at US rates. This is a structural advantage of Spanish over Portuguese.

### Gaps
- No tracker publishes RPM by **niche × country** together. History-specific figures are all vendor estimates.
- No 2025-26 UK-specific CPM from AIR was found. Awisee's UK "about $10" applies to beauty content.
- No creator-published, screenshot-verified income report from a faceless history channel was found.

---

## Q3. Hindi history content: RPM, audience size, competition

### Takeaway
Hindi pays roughly **₹40-120 (about $0.5-1.4) per 1,000 views** for education-adjacent long-form, by vendor estimates. That is about 10-20x below US-audience English. Hindi is, however, the largest single-language YouTube audience in the world's biggest YouTube market (about 460-500M+ Indian users). Hindi history has established players, but sources describe the quality-animated faceless segment as relatively thin.

### Cited Findings
- India education RPM: "INR 40-120 [UPSC/JEE earn most]" for 2026 [VENDOR EST] — [FluxNote, India education RPM 2026](https://fluxnote.io/guides/youtube-rpm-india-education-niche-2026)
- Other India RPM claims [VENDOR EST, conflicting]:
  - education ₹100-300 in one niche chart, ₹100-150 for finance/education in another, education at "₹25-80" in a third
  - general Hindi content INR 40-80; finance INR 200-500
  - long-form ₹15-300+, Shorts ₹5-40
  Sources: [upGrowth, India CPM guide](https://upgrowth.in/youtube-cpm-in-india-complete-guide/); [upGrowth 2026](https://upgrowth.in/youtube-cpm-india-guide-2026/); [FluxNote India 1000 views](https://fluxnote.io/guides/how-much-youtube-pays-per-1000-views-india); [WsCube Tech](https://www.wscubetech.com/blog/youtube-income-per-1000-views/)
- English content from Indian creators earns about **2-4x** (some sources say 3-5x CPM) the RPM of Hindi content in the same niche [VENDOR EST] — [upGrowth](https://upgrowth.in/youtube-cpm-in-india-complete-guide/); [FluxNote India RPM 2026](https://fluxnote.io/guides/youtube-rpm-india-2026)
- India CPM [TRACKER]: $0.74 (AIR June 2025); Hindi/India about $0.53 (AIR Aug 2025) — sources in Q2.
- Audience size:
  - India has about 500M YouTube users (third-party estimate; US about 254M) — [Search Engine Land guide](https://searchengineland.com/guide/youtube-users); [GrabOn](https://www.grabon.in/indulge/statistics/youtube-users-statistics/)
  - AIR cites 610M+ Indian YouTube users, with Hindi spoken by more than half — [AIR localisation](https://air.io/en/audience-growth/top-languages-to-localize-your-youtube-content-in-2025)
  - "What 462 Mn Indians watch on YouTube" — [ReadOn Substack](https://readon.substack.com/p/what-462-mn-indians-watch-on-youtube)
- Language preference (OLDER DATA):
  - Google 2018: "over 95% of all video consumption ... in India is from vernacular languages"
  - An older Google survey: 54% preferred Hindi videos vs 16% English — [TechRadar](https://techradar.com/news/1-in-3-indians-watch-online-videos-usually-in-hindi-says-google)
  - Inc42 (2025-era): Hindi leads YouTube India's language charts — [Inc42](https://inc42.com/?p=230564)
- 77% of Gen Z (YouTube 2025 Culture & Trends) watch content translated from other languages — [Business Today, Dec 2025](https://www.businesstoday.in/technology/news/story/indian-gen-z-embraces-translated-international-content-as-language-barriers-dissolve-507375-2025-12-19)
- Hindi history competition (sample):
  - History Of The World In Hindi: about 599K subs (Oct 2026) — [Qoruz](https://qoruz.com/historyoftheworldinhindi/youtube)
  - History info: about 267K (Apr 2025) — [vidIQ](https://vidiq.com/youtube-stats/channel/UC4Q1KOpj6G6rZDOuRrlmcnQ)
  - Historic Hindi — [Qoruz](https://qoruz.com/Historic_Hindi/youtube)
  - Larger explainer personalities are face-driven brands: Dhruv Rathee 33.2M subs and 6.4B views (Oct 2026), occasional history videos — [vidIQ](https://vidiq.com/youtube-stats/channel/@dhruvrathee/index.md); Nitish Rajput 8.64M subs — [Social Blade](https://socialblade.com/youtube/handle/nitishrajput)
- "Indian history content in Hindi has massive demand with limited quality competition"; "few channels are doing this successfully faceless" [VENDOR EST, opinion] — [FluxNote faceless history guide](https://fluxnote.io/guides/faceless-history-youtube-channel-guide); [Autonolab](https://blog.autonolab.com/niches/2025-12-10-faceless-youtube-history/)

### Inferences
- Per 1M views: Hindi/India-dominant at about ₹40-120 RPM comes to roughly **₹40K-1.2L (about $480-1,450)**. English with a US/UK-heavy audience at $5-10 RPM comes to **$5,000-10,000**. Hindi needs roughly 7-15x the views to match, but plausibly reaches a much larger addressable audience at lower competition per topic.
- Hindi view volume can partly offset low RPM, and Hindi channels can monetize via Indian brand sponsorships. Sponsorship rates were not researched.

### Gaps
- No Hindi **history-specific** creator-reported RPM was found, and no ET, Moneycontrol or YourStory article with creator-disclosed RPMs surfaced.
- No current (2025-26) official Hindi share of Indian YouTube watch time.

---

## Q4. English history niche: audience size, saturation, difficulty for new channels

### Takeaway
English history is a large, mature niche with entrenched animated leaders (OverSimplified, Kings and Generals, The Armchair Historian, Extra History, Knowledgia, History Scope). Sources agree that broad survey topics are crowded but that narrow sub-niches are still open. It is the highest-RPM option, but also the hardest to break into.

### Cited Findings
- History is described as "mature", and "new channels covering the same topics with similar production will struggle to rank" [VENDOR EST] — search summary of [Autonolab history niche](https://blog.autonolab.com/niches/2025-12-10-faceless-youtube-history/) / [FluxNote](https://fluxnote.io/guides/start-history-youtube-channel-2026)
- Saturation views conflict: one FluxNote guide calls broad history "the most saturated history sub-niche", while another says it's "not too competitive if you focus on a specific sub-topic". Autonolab rates military history saturation "Medium" and says naval disaster analysis is still niche [VENDOR EST] — [FluxNote medieval](https://fluxnote.io/guides/medieval-history-youtube-channel); [Autonolab military history](https://blog.autonolab.com/niches/2025-12-30-faceless-youtube-military-history/)
- The animated history audience is "extremely loyal and niche-specific". OverSimplified co-watch links go to Knowledgia and History Scope — [OutlierKit](https://outlierkit.com/channel/animatedhistoryy)
- Viewers watch 12-20 min history videos at "80%+ completion" (unverified claim) — [FluxNote medieval](https://fluxnote.io/guides/medieval-history-youtube-channel)
- History channels take about 4-12 months to reach YPP with consistent publishing [VENDOR EST] — [FluxNote](https://fluxnote.io/guides/how-much-history-youtube-channel-makes)
- History back catalogues are evergreen ("videos still generating views years later") [VENDOR EST] — [FluxNote history guide 2026](https://fluxnote.io/blog/history-youtube-channel-guide-2026)

### Inferences
- The English market is global (US, UK, CA, AU, plus English-speaking India, the Philippines and others). A new channel's audience mix may skew toward lower-RPM English-speaking countries until the algorithm finds the US/UK audience.
- Differentiation (an underserved sub-topic like Indian, Asian or African history explained for Western audiences, or distinctive animation) matters more than in Hindi.

### Gaps
- No hard data on the number of English history channels or on 2025-26 growth curves for new animated channels. That would need Social Blade or a paid tool.

---

## Q5. Other languages (Spanish, Portuguese, German, French, Arabic): competition vs RPM

### Takeaway
German has the best RPM among non-English options (CPM about $4.9 in AIR's data, about 0.65x US). French is next (about $3.4). Spanish splits between Spain at $2.80 and LatAm at about $0.5-1.0, but it also reaches US Hispanic viewers at US rates. Portuguese/Brazil is low-CPM (about $0.82) but has a huge audience. Arabic is mixed: Gulf at $1-2, rest of MENA low. No source quantified history-niche competition in these languages.

### Cited Findings
- AIR [TRACKER, Aug 2025]:
  - German/Germany about $4.89 CPM; French/France about $3.38
  - Spanish: Spain $2.80, Puerto Rico $2.10, Chile $1.01, Costa Rica $0.96, Mexico $0.91, Argentina $0.55
  - Portuguese/Brazil about $0.82
  - Arabic: UAE $1.93, Qatar $1.13, Saudi $0.99, Bahrain $0.83, Oman $0.75
  - Audience: Spanish 600M+ speakers; Brazil 147M+ users; Arabic 310M native speakers
  - AIR argues Brazil's watch time and engagement can offset low CPM — [AIR localisation](https://air.io/en/audience-growth/top-languages-to-localize-your-youtube-content-in-2025)
- Shorts RPM (AIR) puts Germany ($0.163) at the level of UK/Canada, while France ($0.102), Brazil ($0.045) and Mexico ($0.040) sit far below [TRACKER] — [AIR Shorts RPM](https://air.io/es/monetization/what-rpm-can-you-expect-from-shorts-in-2026)
- AIR markets translation/dubbing as a revenue lever ("boost revenue from YouTube ads with translation") — [AIR](https://air.io/en/how-video-translation-can-boost-revenue-from-youtube-ads). Note that AIR sells translation services.
- No source found on Spanish, German or Portuguese **history-niche** competition — search returned only English-focused vendor content.

### Inferences
- **German** offers the strongest RPM-to-competition ratio on paper (a high-income market with a smaller creator pool than English). But it needs native-quality German voiceover and scripting, which is hard for an Indian creator without AI dubbing or a translator.
- **Spanish** offers a big audience plus the US-Hispanic upside, but the blended RPM likely lands at $1-3 because most views come from LatAm.
- A pragmatic path the data suggests (my inference): produce in English, then add multi-language audio tracks (YouTube's auto-dubbing or multi-audio feature) to capture German, Spanish and Portuguese views on the same video without running separate channels.

### Gaps
- No competition counts or examples of history channels in the Spanish, Portuguese, German, French or Arabic markets.
- No 2025-26 RPM (as opposed to CPM) by language for education/history.

---

## Q6. Long-form vs Shorts RPM by region; Shorts revenue-sharing mechanics

### Takeaway
Shorts pay about **3-14% of long-form RPM**. US Shorts RPM is about $0.33 and India about $0.008-0.01, roughly a **40x** gap, wider than long-form's 14-20x. For a history channel, Shorts are a discovery tool, not a revenue line, especially for Indian audiences.

### Cited Findings
- Official mechanics [OFFICIAL] — [YouTube Help: Shorts monetization](https://support.google.com/youtube/answer/12504220):
  - Shorts Feed ad revenue is pooled monthly.
  - Music licensing is carved out per Short: with 1 track, half goes to the Creator Pool; with 2 tracks, a third does.
  - The pool is allocated by each creator's share of engaged views **in each country**.
  - "Monetizing creators will keep 45% of their allocated revenue." Long-form, by comparison, pays the creator 55%.
- AIR Shorts RPM by viewer country [TRACKER, medians, "thousands of channels", page updated Nov 2026]:
  - High-RPM markets: US $0.328, Switzerland $0.205, Australia $0.193, S. Korea $0.185, UK $0.166, Canada $0.165, Germany $0.163, Japan $0.144, Austria $0.135, NZ $0.113
  - Lower-RPM markets: France $0.102, Brazil $0.045, Mexico $0.040, Turkey $0.024, Philippines $0.023, Indonesia $0.012, India $0.008 (FAQ says about $0.01)
  - Source: [AIR Shorts RPM](https://air.io/es/monetization/what-rpm-can-you-expect-from-shorts-in-2026)
- AIR niche study [TRACKER] (274 channels, 3,044 channel-months):
  - Shorts RPM ranges from $0.02 to $1.48 by niche and is 3-14% of long-form RPM.
  - It takes 11,000-34,000 Shorts views to equal 1,000 long-form views.
  - For most channels, Shorts are under 2% of total revenue.
  - Source: [AIR 2026 stats](https://air.io/en/air-data-findings/youtube-monetization-statistics-2026)
- Creator-reported (small self-selected Discord sample) [CREATOR]:
  - A channel with 61% India audience: Shorts RPM about $0.03.
  - A channel with 54% US audience: about $0.17.
  - A channel with 49% US audience: about $0.16.
  - Source: [Lilys.ai summary](https://lilys.ai/en/notes/shorts-monetization-20251208/yt-shorts-rpm-calculated)
- Vendor estimates for Shorts RPM [VENDOR EST]:
  - FluxNote 2026: US/DE $0.08-0.15 (Germany $0.09-0.16), Brazil $0.03-0.05, Mexico $0.03-0.04, India $0.02 — [FluxNote Shorts by country](https://fluxnote.io/guides/youtube-shorts-rpm-by-country)
  - US/UK $0.18-0.30, India $0.01-0.02 — [Travelpayouts](https://travelpayouts.com/blog/youtube-cpm-rates/)
  - India Shorts ₹5-40 per 1,000 views — [WsCube Tech](https://www.wscubetech.com/blog/youtube-income-per-1000-views/)

### Inferences
- At $0.008 RPM, 10M Indian Shorts views earn about **$80**. The same 10M US Shorts views earn about $3,300. Avoid copyrighted music in Shorts so the full allocation reaches the Creator Pool (music halves it per track).
- For a Hindi channel, Shorts revenue is close to zero. Their value is subscriber acquisition that feeds long-form.

### Gaps
- No Shorts RPM specific to the education/history niche by country.
