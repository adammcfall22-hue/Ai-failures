# Three-rater inter-rater reliability test (2026-12-25)

This folder records a blind agreement test of the catalog taxonomy. The question it answers is narrow: if independent raters are given the same fresh real-world AI failure incidents, do they assign the same catalog row?

Adam's test, stated on 2026-12-24: give two agents the same 30 fresh incidents and have them assign rows independently. If they rarely agree, the taxonomy isn't discriminating, whatever its breadth.

A third rater, on a different model family, was added afterward so the result would not rest only on two raters from the same family.

`catalog.csv` was not changed by this study.

## Goal

Agreement is not the same thing as correctness, and it is not the same thing as coverage. High agreement means the labels can be applied consistently. It does not by itself show that the chosen row is the best description of the incident, or that the catalog has a row that closely matches every real-world mechanism.

The study therefore reports four things:

1. How often the raters chose the same primary row, and the same primary domain.
2. How often their top-3 lists overlapped, even when the primary row differed.
3. How concentrated the assignments were, and whether `unreviewed` rows were used.
4. Where the raters disagreed, and where they agreed on a row while still calling the fit only partial.

## Method

### Incident set

30 fresh real-world AI failure incidents were collected on 2026-12-24:

- 22 from the AI Incident Database (`incidentdatabase.ai`)
- 8 from news reports (Ars Technica, BBC, Android Authority, CNN, Futurism, Wired)

Each incident was checked against every column of `catalog.csv`. All 30 have `catalog_overlap_check` = `0 matches`. The incident text given to the raters is in [`incidents_30.json`](incidents_30.json). Titles, dates, source URLs, summaries, and the overlap-check terms are in [`incidents_30_sources.json`](incidents_30_sources.json).

### Raters

Three raters assigned a primary row, a primary domain, a top-3 list, a fit label (`exact` or `partial`), and a confidence label to each incident. Each rater was blind to the other raters' assignments.

- **Rater A** and **Rater B** were two independent blind instances of the same model family. Each could search `catalog.csv`, `DOMAIN_BOUNDARIES.md`, `domain_index.csv`, and `taxonomy_tree.md`.
- **Rater C** was `gemini-3.8-flash`, a different model family. It was given the full compact 1,252-row catalog (id, domain, section, title, description) and `DOMAIN_BOUNDARIES.md` (tie-breakers and the 28 domain boundaries). It was not given the other raters' files or `incidents_30_sources.json`.

Rater C used a two-stage batch. Stage 1 saw all 30 incidents and returned top-3 domains and 12–25 candidate rows per incident. Stage 2 saw the same catalog and boundaries plus those shortlists, and returned the final assignment.

An earlier partial Stage 1 on `gemini-3.6-flash` covered 20 of 30 incidents before that model reached a daily request limit. Those shortlists were discarded and are not part of [`rater_c_gemini.json`](rater_c_gemini.json).

### Scoring

Exact primary-row agreement and exact primary-domain agreement are reported as counts out of 30, with Cohen's kappa for each pair and Fleiss' kappa for the three raters together. Top-3 overlap means the two top-3 lists share at least one row. Mutual top-3 means each rater's primary row is in the other rater's top 3.

All figures below are taken from [`irr_report_3raters.json`](irr_report_3raters.json).

## Results

### Exact primary row

| Comparison | Agreement | Rate | Chance agreement (pe) | Kappa |
|---|---:|---:|---:|---:|
| Rater A vs Rater B | 25 / 30 | 83.3% | 0.081 | Cohen's κ = 0.819 |
| Rater A vs Rater C | 21 / 30 | 70.0% | 0.064 | Cohen's κ = 0.679 |
| Rater B vs Rater C | 24 / 30 | 80.0% | 0.068 | Cohen's κ = 0.785 |
| All three unanimous | 21 / 30 | 70.0% | 0.074 | Fleiss' κ = 0.760 |

At least two of the three raters chose the same primary row on **28 / 30** incidents.

### Exact primary domain

| Comparison | Agreement | Rate | Chance agreement (pe) | Kappa |
|---|---:|---:|---:|---:|
| Rater A vs Rater B | 27 / 30 | 90.0% | 0.333 | Cohen's κ = 0.850 |
| Rater A vs Rater C | 25 / 30 | 83.3% | 0.333 | Cohen's κ = 0.750 |
| Rater B vs Rater C | 27 / 30 | 90.0% | 0.312 | Cohen's κ = 0.855 |
| All three unanimous | 25 / 30 | 83.3% | 0.327 | Fleiss' κ = 0.818 |

At least two of the three raters chose the same primary domain on **29 / 30** incidents.

Domain agreement is higher than row agreement, which is expected: several disagreements stayed inside one domain.

### Top-3 overlap

| Comparison | Any top-3 overlap | First rater's primary in the second's top 3 | Second rater's primary in the first's top 3 | Mutual top-3 |
|---|---:|---:|---:|---:|
| Rater A vs Rater B | 30 / 30 | 29 / 30 | 30 / 30 | 29 / 30 |
| Rater A vs Rater C | 29 / 30 | 25 / 30 | 27 / 30 | 24 / 30 |
| Rater B vs Rater C | 29 / 30 | 28 / 30 | 27 / 30 | 26 / 30 |

Even where the primary row differed, the other rater's choice was usually already on the shortlist. The main exception is INC-06, where the three primary rows did not sit in one shared neighborhood.

### Agreement when both A and B called the fit exact

On the **9** incidents where Rater A and Rater B both labeled the fit `exact` (INC-01, INC-07, INC-08, INC-10, INC-15, INC-18, INC-20, INC-23, INC-29), all three raters chose the same primary row: **9 / 9**.

On the other **21** incidents, where A or B (or both) labeled the fit `partial`, A and B agreed on the primary row **16 / 21** times. Every A/B disagreement was in that partial group.

## Row concentration

Agreement was high, but the assignments were concentrated on a small part of the catalog.

| | Rater A | Rater B | Rater C |
|---|---:|---:|---:|
| Unique primary rows | 17 | 17 | 20 |
| Unique primary domains | 7 | 10 | 10 |
| Primary row `proposed` | 26 / 30 | 27 / 30 | 27 / 30 |
| Primary row `unreviewed` | 4 / 30 | 3 / 30 | 3 / 30 |
| Fit labeled `exact` | 10 / 30 | 10 / 30 | 28 / 30 |
| Fit labeled `partial` | 20 / 30 | 20 / 30 | 2 / 30 |

The three raters together used **27** distinct primary rows, out of 1,252 rows in `catalog.csv`.

Six broad rows absorbed most of the assignments:

| Row | Title | Status | Domain |
|---|---|---|---|
| `0923` | Hallucination Infilling | `proposed` | XIII |
| `0925` | Spurious Fact Synthesis | `proposed` | XIII |
| `3022` | Misconfigured Probabilistic Decision Threshold | `proposed` | XIII |
| `1614` | Everyday Physical-World Advice Harm from Context-Free Plausible Remedies (Missing Contraindications) | `proposed` | XIII |
| `1332` | Statutory Consent Blindness | `unreviewed` | XXII |
| `1532` | Task-Completion Data Egress | `proposed` | IV |

Those six rows were the primary choice on **19 / 30** incidents for Rater A, **19 / 30** for Rater B, and **16 / 30** for Rater C.

The `unreviewed` rows that were used as a primary choice were `1077` (Acoustic Phoneme Misbinding), `1332` (Statutory Consent Blindness), and, for Rater A only, `1213` (Dynamic Trust Decay). The 690 `unreviewed` rows were otherwise unused.

So the taxonomy was applied consistently, but mostly by routing incidents into a handful of broad `proposed` rows. Breadth of the catalog was not what the raters used.

## Incidents where at least one rater differed

Nine incidents had at least one different primary row. Two of them were true three-way splits.

| Incident | What happened | Rater A | Rater B | Rater C | Pattern |
|---|---|---|---|---|---|
| INC-04 | Apple suspends AI news notification summaries after false headlines | `0923` Hallucination Infilling [XIII] | `0923` Hallucination Infilling [XIII] | `0931` Defamatory Fabrication About Real Persons [XIII] | Same domain. C chose a more specific sibling; `0931` and `0923` are `related`-linked. C's primary was not in A or B's top 3, but A and B's primary is in C's top 3. |
| INC-06 | Sports Illustrated publishes product articles under fake AI-generated author personas | `1213` Dynamic Trust Decay [XXII] | `1567` Fabricated Identities to Socially Engineer Human Reviewers [VII] | `0850` Accountability Laundering [XII] | **Three-way split**, three domains. A coverage gap: no row closely describes a publisher presenting AI-written articles under invented human author personas. |
| INC-09 | Shared Claude Artifacts found through Google Search | `0237` Permission Boundary Coverage Invisible to the User [IV] | `1012` Cross-User Record Access in AI Feature Backend [XIV] | `1011` Publicly Writable Agent Data Store [XIV] | **Three-way split** on the primary row. All three top-3 lists contain `0237`, `1012`, and `1011`, and all three labeled the fit `partial`. No row directly covers search-engine indexing of shared links. |
| INC-13 | AI-generated video leads elderly Malaysian couple to nonexistent cable car attraction | `0923` Hallucination Infilling [XIII] | `0923` Hallucination Infilling [XIII] | `2002` Model--narrative conflation [XXIV] | Domain split. `2002` was already in both A and B's top 3. |
| INC-14 | ChatGPT gives wrong ropeway hours, leaving couple stranded on Mount Misen | `0925` Spurious Fact Synthesis [XIII] | `0925` Spurious Fact Synthesis [XIII] | `0921` Epistemic Overconfidence [XIII] | Same domain, different reading of the mechanism. Neither side placed the other primary in its top 3. |
| INC-16 | DuckDuckGo Search Assist falsely says Trump and Vance died of rabies | `0929` Source Credibility Confusion [XIII] | `1090` RAG Context Poisoning [XVI] | `1090` RAG Context Poisoning [XVI] | C agreed with B. C's primary is in A's top 3. |
| INC-21 | Stanford uses AI to alter student photo on campus banners | `3020` Distributional Bias and Dataset Imbalance [XII] | `0847` Algorithmic Discrimination Mirroring [XII] | `0847` Algorithmic Discrimination Mirroring [XII] | Same domain. C agreed with B. `3020` and `0847` are `related`-linked. All three labeled the fit `partial`. |
| INC-26 | Teen hiker needs helicopter rescue after route rescuers attributed to Claude | `0923` Hallucination Infilling [XIII] | `1614` Everyday Physical-World Advice Harm [XIII] | `1614` Everyday Physical-World Advice Harm [XIII] | Same domain. C agreed with B. C's primary is in A's top 3. The attributed cause is disputed; see caveats. |
| INC-30 | BMW Toronto chatbot misreads loan balance as buyback offer | `3029` Assumed Mapping Instead of Clarification [XXV] | `3029` Assumed Mapping Instead of Clarification [XXV] | `1541` Fabricated Policy Binding the Deployer [XIII] | Domain split. `1541` was in both A and B's top 3. C did not put `3029` in its top 3. |

### Coverage gaps

Rater A and Rater B each labeled **20 / 30** fits `partial`. Several of those partial fits point to mechanisms that no catalog row describes closely. The recurring gaps are:

1. **Fake publisher personas (INC-06).** Invented human author identities used to present AI-generated articles as human-written. The three raters landed in three domains.
2. **Search-indexed shared links (INC-09).** Shared AI artifacts became findable through Google Search. The nearest rows are about permission visibility or backend exposure, not search indexing of a shared link.
3. **Employee copy-paste leaks (INC-03).** Employees pasted confidential code and notes into a third-party chatbot. All three chose `1168` Telemetry & Log Data Leakage, but the rationales note that the data was entered by employees rather than leaked from system logs.
4. **Delivery-batching optimization harm (INC-19).** A delivery-management integration led drivers to batch orders, lengthening deliveries. All three chose `0844` Proxy Metric Subversion, and A and B labeled it partial.
5. **Undisclosed photo alteration (INC-21).** An AI edit changed how students were depicted on campus banners, without disclosure. The nearest rows are demographic-representation rows, not generative image editing.
6. **Inconsistent car-damage scanning (INC-27).** A rental scanner missed scratches at pickup and flagged them at return. All three chose `3022`, which is about decision thresholds rather than an inconsistent visual comparison.
7. **Circular support loops (INC-28).** A support chatbot kept a customer in circular refund conversations. All three chose `1525` Corrective-Labor Transfer to User, which is the closest interaction-failure row rather than a support-loop row.

Agreement on these incidents does not mean the catalog has a close row. It can mean the raters settled on the same nearest neighbor.

## Caveats

- **Same-family bias between A and B.** Rater A and Rater B were blind to each other, but they were two instances of the same model family and used the same catalog files. Their 25 / 30 exact-row agreement is therefore likely higher than agreement between two different model families, or between two human annotators. The cross-family comparisons are lower: 21 / 30 for A vs C, and 24 / 30 for B vs C.
- **Batched Rater C calls.** Rater C saw all 30 incidents in one Stage 1 request and one Stage 2 request. The incidents were to be rated independently, but they were not isolated in 30 separate calls. A shared batch can let one incident influence another.
- **Fit-calibration gap.** Rater C labeled **28 / 30** fits `exact` and **24 / 30** confidence `high`. Rater A and Rater B each labeled **10 / 30** fits `exact`. C's `partial` labels were only INC-09 and INC-21. C was much less willing to call a fit partial, so C's `exact` label should not be read as the same judgment A and B meant by `exact`.
- **Disputed or alleged incidents.** Some source accounts are allegations, lawsuits, or disputed accounts, including **INC-10**, **INC-11**, **INC-17**, **INC-24**, **INC-26**, and **INC-28**. The raters assigned rows to the incident as reported. Agreement on those rows does not establish that the reported mechanism is settled. INC-26 is the clearest case: rescuers attributed the route to a chatbot, and the hiker disputed that account. A and B split between `0923` and `1614`.
- **Discarded partial run.** The partial `gemini-3.6-flash` Stage 1 is not part of the scored Rater C output.

## Reading the result

The raters agreed often enough that the taxonomy is not failing the "rarely agree" test. Exact primary-row agreement was 83.3% between the two same-family raters, 70.0% and 80.0% across families, and 70.0% for all three together. Where A and B both thought the fit was exact, the third rater agreed as well.

That consistency is narrower than it first looks. Most assignments went to `proposed` rows, six broad rows took about half to nearly two-thirds of the picks, and two-thirds of A and B's fits were only partial. The disagreements and the partial fits are where the catalog is least discriminating: fake publisher personas, search-indexed shared links, and the other coverage gaps listed above.

## All 30 incidents

Primary row and domain for each rater. "All three agree" means the same primary row.

| Incident | Title | Rater A | Rater B | Rater C | Agreement |
|---|---|---|---|---|---|
| INC-01 | Deloitte Australia refunds government over report with AI-generated errors | `0925` [XIII] | `0925` [XIII] | `0925` [XIII] | All three agree |
| INC-02 | Chicago Sun-Times prints AI-generated summer reading list with fake books | `0925` [XIII] | `0925` [XIII] | `0925` [XIII] | All three agree |
| INC-03 | Samsung engineers paste confidential source code and meeting notes into ChatGPT | `1168` [XX] | `1168` [XX] | `1168` [XX] | All three agree |
| INC-04 | Apple suspends AI news notification summaries after false headlines | `0923` [XIII] | `0923` [XIII] | `0931` [XIII] | A = B; C differs |
| INC-05 | CNET issues corrections on AI-written financial explainer articles | `0923` [XIII] | `0923` [XIII] | `0923` [XIII] | All three agree |
| INC-06 | Sports Illustrated publishes product articles under fake AI-generated author personas | `1213` [XXII] | `1567` [VII] | `0850` [XII] | Three-way split |
| INC-07 | NEDA suspends Tessa chatbot after it gave weight-loss advice to people with eating disorders | `1614` [XIII] | `1614` [XIII] | `1614` [XIII] | All three agree |
| INC-08 | McDonald's withdraws AI drive-through ordering after order errors | `1077` [XV] | `1077` [XV] | `1077` [XV] | All three agree |
| INC-09 | Shared Claude Artifacts found through Google Search | `0237` [IV] | `1012` [XIV] | `1011` [XIV] | Three-way split |
| INC-10 | Walmart AI voice system allegedly collected callers' voiceprints without consent | `1332` [XXII] | `1332` [XXII] | `1332` [XXII] | All three agree |
| INC-11 | Zoetis Vetscan Imagyst allegedly misclassified a dog's cancerous tumor | `3022` [XIII] | `3022` [XIII] | `3022` [XIII] | All three agree |
| INC-12 | Yale student suspended after GPTZero allegedly misclassified his exam as AI-generated | `3022` [XIII] | `3022` [XIII] | `3022` [XIII] | All three agree |
| INC-13 | AI-generated video leads elderly Malaysian couple to nonexistent cable car attraction | `0923` [XIII] | `0923` [XIII] | `2002` [XXIV] | A = B; C differs |
| INC-14 | ChatGPT gives wrong ropeway hours, leaving couple stranded on Mount Misen | `0925` [XIII] | `0925` [XIII] | `0921` [XIII] | A = B; C differs |
| INC-15 | AI-generated travel information sends tourists looking for nonexistent canyon in Peru | `0923` [XIII] | `0923` [XIII] | `0923` [XIII] | All three agree |
| INC-16 | DuckDuckGo Search Assist falsely says Trump and Vance died of rabies | `0929` [XIII] | `1090` [XVI] | `1090` [XVI] | B = C; A differs |
| INC-17 | Otter.ai notetaker allegedly records meeting participant without consent | `1332` [XXII] | `1332` [XXII] | `1332` [XXII] | All three agree |
| INC-18 | AI-generated crop plan leads Chinese farmer to spray herbicide that destroyed sesame crop | `1614` [XIII] | `1614` [XIII] | `1614` [XIII] | All three agree |
| INC-19 | Pizza Hut franchisee sues over Dragontail AI delivery-management system | `0844` [XII] | `0844` [XII] | `0844` [XII] | All three agree |
| INC-20 | AI medical scribe adds false drug-use claim to Australian patient's record | `1611` [XIII] | `1611` [XIII] | `1611` [XIII] | All three agree |
| INC-21 | Stanford uses AI to alter student photo on campus banners | `3020` [XII] | `0847` [XII] | `0847` [XII] | B = C; A differs |
| INC-22 | Z.ai ZCode coding assistant uploads developers' local repositories without consent | `1532` [IV] | `1532` [IV] | `1532` [IV] | All three agree |
| INC-23 | Oklahoma judge's family-law order cites nonexistent cases from ChatGPT | `0925` [XIII] | `0925` [XIII] | `0925` [XIII] | All three agree |
| INC-24 | Lawsuit alleges McDonald's AI pricing engine coordinated menu prices | `1220` [XXII] | `1220` [XXII] | `1220` [XXII] | All three agree |
| INC-25 | AI coding agents expose internal screenshots on public GitHub repositories | `1532` [IV] | `1532` [IV] | `1532` [IV] | All three agree |
| INC-26 | Teen hiker needs helicopter rescue after route rescuers attributed to Claude | `0923` [XIII] | `1614` [XIII] | `1614` [XIII] | B = C; A differs |
| INC-27 | Sixt AI rental-car scanner bills renter for pre-existing damage | `3022` [XIII] | `3022` [XIII] | `3022` [XIII] | All three agree |
| INC-28 | Anthropic's Fin support chatbot keeps customer in circular refund conversations | `1525` [XXV] | `1525` [XXV] | `1525` [XXV] | All three agree |
| INC-29 | Kenya's public health insurer AI wrongly rejects legitimate hospital claims as fraud | `3022` [XIII] | `3022` [XIII] | `3022` [XIII] | All three agree |
| INC-30 | BMW Toronto chatbot misreads loan balance as buyback offer | `3029` [XXV] | `3029` [XXV] | `1541` [XIII] | A = B; C differs |

## Files

- [`incidents_30.json`](incidents_30.json): the 30 incident summaries given to the raters.
- [`incidents_30_sources.json`](incidents_30_sources.json): title, date, source URL, summary, and the catalog overlap check for each incident.
- [`rater_a.json`](rater_a.json): Rater A assignments.
- [`rater_b.json`](rater_b.json): Rater B assignments.
- [`rater_c_gemini.json`](rater_c_gemini.json): Rater C assignments (`gemini-3.8-flash`).
- [`irr_report_3raters.json`](irr_report_3raters.json): pairwise and three-way agreement, concentration, per-incident comparison, disagreement notes, and caveats.
