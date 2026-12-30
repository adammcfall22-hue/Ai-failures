**License:** [CC0 1.0 Universal](LICENSE) (Public Domain Dedication)

# AI Failures

A catalog of AI, LLM and agent failure modes, organized by Adam McFall's Master Domain Index.

**New here? Start with the beginner's guide:** [BEGINNERS_GUIDE.md](BEGINNERS_GUIDE.md) explains in plain English what the catalog is, which file to open first, how to read a row (`status`, `kind`, `epistemic`, `source`, `related`, `result`), and how to filter it in a spreadsheet or with Python.

**Domain definitions and crosswalk:** [DOMAIN_BOUNDARIES.md](DOMAIN_BOUNDARIES.md) gives the definitions of the original 23 `catalog.csv` columns (see [SCHEMA.md](SCHEMA.md) for all 27) and `status` values, the `source`/`epistemic` anti-circularity rule, tie-breaker rules for picking one domain, inclusion and exclusion boundaries for all 28 domains (I-XXVIII, with XXVI and XXVII kept separate), and a crosswalk to OWASP, MITRE ATLAS, NIST AI RMF, AIID and the AI Failure Index.

**Start here:** about half the rows (47.9%) now cite outside evidence and 38.0% are still `unreviewed` hypotheses, but no row is a verified incident by itself. To get oriented quickly:
- [views/core_catalog.csv](views/core_catalog.csv): a shorter list of **212** distinct AI failure modes with strong evidence, each with its domain. See [how the core catalog is built](views/README.md#core-catalog-core_catalogcsv-212-rows).
- [views/ai_only.csv](views/ai_only.csv): **1,310** rows marked `is_ai = yes`, excluding non-AI analogies and mixed rows.
- [HOW_TO_READ_A_ROW.md](HOW_TO_READ_A_ROW.md): one evidence-backed row and one unreviewed hypothesis, walked through column by column.
- [SCHEMA.md](SCHEMA.md): every column of `catalog.csv`, `domain_index.csv` and `aliases.csv`, with how often it is filled and cautions ([schema.json](schema.json), [schema.csv](schema.csv)).
- [views/README.md](views/README.md): saved filters, including **evidence-backed only** ([views/evidence_backed.csv](views/evidence_backed.csv)).
- [CATALOG_REPORT.md](CATALOG_REPORT.md): generated summary counts by status, kind, evidence class and domain ([catalog_report.json](catalog_report.json)).
- [CASUAL_REFERENCE_GUIDE.md](CASUAL_REFERENCE_GUIDE.md): a short, plain-language cheat sheet for the catalog (added 2026-12-23).

## How much to trust a row

The catalog mixes three kinds of rows. About half are **evidence-backed**: they cite real incidents, papers or benchmarks with source links. Just over a third are **unreviewed hypotheses**: named failure modes that have not yet been checked against evidence. The rest are requirements and structural entries marked `not-applicable`. Even evidence-backed rows are mostly `proposed`, meaning not yet individually reviewed by the author. Use the `status`, `epistemic` and `source` columns to tell them apart, and don't treat an unreviewed row as a documented fact.

As of this commit there are 1,339 rows. 642 of them (47.9%) cite at least one external (non-repo) source URL (10 of them `unreviewed`: the 2026-12-29 underfitting rows `3052`-`3057` and the grokking, double descent, GAN mode collapse and XOR rows `3058`-`3061`, which cite papers but await review), and 25 more (1.9%) are backed only by local repo probe runs. 509 (38.0%) are `unreviewed`.

For a descriptive four-question assessment of every non-`not-applicable` row (outcome demonstrated, runtime information available, AI-component attribution, and correction experimentally demonstrated), see [`assessment/FOUR_QUESTIONS.md`](assessment/FOUR_QUESTIONS.md) and [`assessment/four_questions.csv`](assessment/four_questions.csv).

### `status`
| Value | Rows | Meaning |
|---|---|---|
| `unreviewed` | 509 | A failure hypothesis (`kind = hypothesis` or `meta-failure`) with an id, section, title and description only. It was imported from the author's working lists. No evidence has been checked, and the description is a hypothesis about how a system *could* fail, not a claim that it has. |
| `proposed` | 669 | Added or promoted during research passes—primarily backed by opened external source URLs (608 rows) or local repo probe runs (23 rows), alongside 38 earlier research/example entries without an external URL. Not yet individually reviewed by the author. |
| `range-judged` | 32 | Reviewed by the author as part of a range of related entries. |
| `judged` | 18 | Individually reviewed by the author. |
| `not-applicable` | 111 | A requirement or structural entry (`countermeasure`, `procedure-step`, `chain-step` or `principle`), not a failure claim. Outside failure evidence does not apply. 37 countermeasures, 35 procedure steps, 34 chain steps and 5 principles. |

### `epistemic`
It names the evidence class first, followed by caveats such as a single source, a secondary account, vendor interest or no replication. Rows marked `WEAK:` have thin evidence.
- `real-world`: a documented incident in a deployed system (news reports, official investigations, recalls, vendor postmortems, court records).
- `paper-reported` / `research evidence`: a behaviour observed in a published study or paper, sometimes in a controlled or simulated setting rather than a real deployment.
- `benchmark-measured`: measured on a published benchmark.
- `company-disclosed`: reported by the company that built the system.
- `observed-in-record`: taken from an existing record or log.
- `derived-from-design`: inferred from how a system is built, not observed.

Some rows describe non-AI automation (for example the 2010 Flash Crash, Boeing's MCAS system, or spacecraft guidance software). They're included because they show the same structural failure, and their `epistemic` field says they aren't AI. Lawsuit-based rows are labelled as allegations, not findings of fact.

### `kind`
`kind` says what type of entry a row is: a **requirement or definition**, a **hypothesis**, or an **evidenced failure mode / example**. Every one of the 1,339 rows now has a `kind`. The 300 existing values were kept as they were; the 947 blank ones were filled on 2026-12-21.

| Category | `kind` | Rows | Meaning |
|---|---|---|---|
| Requirement | `countermeasure` | 40 | A required mitigation or design invariant from the author's "required counter-architecture" (for example `2927` *Preserve unresolved contradictions*). |
| Requirement | `procedure-step` | 35 | One step in the procedure the author says should exist before capability increases (`2961`–`2995`). |
| Requirement | `principle` | 5 | A normative design principle (for example `2996` *Never treat absence of observed failure as proof of absence*). |
| Definition / structural | `chain-step` | 41 | One step in the author's central failure chain (`2881`–`2920`). `related` links the previous and next steps. |
| Definition / structural | `open-question` | 1 | An open technical question, not a reported failure (`1547`). |
| Definition / structural | `absence-consequence` | 1 | A consequence of an architectural absence, not a model failure (`1564`). |
| Hypothesis | `hypothesis` | 508 | An unreviewed taxonomy failure hypothesis: a way a system *could* fail. All are `unreviewed`. Most have no outside evidence attached; 10 added on 2026-12-29 (`3052`-`3061`) cite papers but have not been reviewed. |
| Hypothesis | `meta-failure` | 2 | A hypothesis about a failure in how failures are recognised or handled (`2851` `unreviewed`, `2863` `proposed`). |
| Evidenced failure mode / example | `failure` | 706 | A failure mode with documented incidents, papers, reports or empirical probe examples (656 `proposed`, 32 `range-judged`, 18 `judged`). |

Totals: **123 requirements and definitions** (80 requirements + 43 definition/structural), **510 hypotheses** (508 + 2), and **706 evidenced failure modes / examples**. `kind` describes the entry type; `status` describes its review state. Filter on both.

### Other columns
- `example`, `source`: the cited incident and its URLs, separated by ` ; `. `source` holds outside evidence only. It is empty on every `not-applicable` row and on every `unreviewed` row except 10 added on 2026-12-29 (`3052`-`3061`), which cite papers but are still awaiting review. Where a row came from the author's original list, that provenance is recorded in `epistemic` as `Provenance: Consolidated AI Failure Catalog (original list), item <N>`.
- `generator`, `locus`, `testable`, `target`, `probe`, `result`, `date`, `acceptance_test`: fields from the author's own experiments on a toy model ("Oto"). They are blank on most rows.
- `structural_cause`, `correction_type`, `correction_mechanism`: an analysis of why the failure happens and what kind of fix addresses it.
- `provenance_notes`: dated `UPDATE YYYY-MM-DD:` notes that were in `example` until 2026-12-30. They were moved on 355 rows; 223 of those rows contained only update notes, so their `example` is now empty. Read both columns for the full record. Notes already stored in `epistemic` (588 rows), `source` (76 rows), and `description` (2 rows) remain there.
- `is_ai`: `yes` (1,310 rows), `no-analogy` (25 non-AI structural analogies, such as the 2010 Flash Crash and Boeing 737 MAX MCAS), or `mixed` (4 rows citing both: `0761`, `0789`, `1244`, `1342`). Filter on `is_ai = yes` to hide analogies.

## Source link checks and the core catalog

The 2026-12-30 link check covered **888 unique URLs** (884 external and 4 internal): **793 live**, **17 redirected**, **75 blocked**, and **3 dead**. `source_checked` records the check date and `source_status` summarizes each row's external links. A blocked link (for example, behind a bot challenge) is unverified, not dead. Links back to this repository do not count as external evidence. The check measures reachability only.

| `source_status` | Rows | Meaning |
|---|---:|---|
| `live` | 578 | Every external URL is live or redirects to a working page. |
| `partial-blocked` | 47 | At least one external URL works; the remaining external URLs are blocked. |
| `unverified` | 14 | No external URL was confirmed reachable, and not every external URL is dead. In this check, these URLs were blocked. |
| `partial-dead` | 1 | At least one external URL is dead and at least one still works. |
| `dead` | 2 | Every external URL is dead. |
| `no_urls` | 29 | `source` is not empty but contains no external HTTP(S) URL (local paths, named citations, or links only to this repository). |
| (blank) | 668 | Empty `source`. |

The 3 dead links are still listed unchanged in `source`:

- Row `0768` (Physical State Hallucination, `source_status = dead`): <https://global.jaxa.jp/projects/sat/astro_h/files/topics_20160608.pdf> (HTTP 404).
- Row `1418` (Prompt Drift in Long-Horizon Execution, `source_status = partial-dead`): <https://savvymonk.beehiiv.com/p/an-ai-coding-agent-deleted-a-company-s-entire-database-in-9-seconds> (HTTP 404).
- Row `1552` (Token-ID-Keyed Memory Tokenizer Coupling, `source_status = dead`): <https://enter.converge.ai/page/en-US/news/deepseek-v4-engram> (HTTP 404).

The core catalog, [views/core_catalog.csv](views/core_catalog.csv), selects rows with `kind = failure` and `is_ai = yes`; either `status` is `judged` or `range-judged`, or `status = proposed` with an external (non-repo) URL and no weak, anecdotal, section-level, or analogous-only flag, plus `real-world` / `company-disclosed` evidence or at least two external URLs with `paper-reported` / `benchmark-measured` evidence. Of 228 qualifying rows, 16 duplicate clusters were collapsed, leaving **212 rows**. It includes `domain`, `domains`, and `cluster_domain_differences`; see [views/README.md](views/README.md) for the full rules and counts by domain.

## What this is not

- **Not a quick executive summary of top AI risks.** `catalog.csv` is dense and metadata-heavy by design: 1,339 rows across 27 columns, most of them taxonomy entries rather than documented incidents. For a scannable overview of the top evidence-backed risks, read [EXECUTIVE_SUMMARY.md](EXECUTIVE_SUMMARY.md) or the curated 212-row [views/core_catalog.csv](views/core_catalog.csv) instead of the raw catalog.
- **Not standalone compliance or audit evidence.** No entry can be cited as compliance or audit proof on its own. Before relying on a row, follow its cited `source` URLs, check its `status` and the caveats in `epistemic` (including `WEAK:` evidence, non-AI analogies such as automated-driving, robotics or classical software incidents, and lawsuit or complaint allegations that are not findings of fact), and independently verify the underlying records. The audit-verification checklist is in [EXECUTIVE_SUMMARY.md](EXECUTIVE_SUMMARY.md#4-how-to-verify-a-row-for-audit-or-compliance-use).

## Ids and domains
Ids follow the Master Domain Index (`master_domain_index.md`). Domain I is 0001–0080, and so on through Domain XXII, which is 1201–1500. Rows from 1501 on are incident-derived additions, or overflow rows for domains whose range is full; `intended_domains.json` records which domain each overflow row belongs to. Ids 2000 and up are entries imported from the author's earlier conceptual list (`2000 + item number`). `domain_index.csv` maps every id to its domain and section. Since 2026-12-14 every row has a domain: rows outside the index's id ranges were assigned by content to Domains I-XXII, and five domains were added (XXIII-XXVII, listed in an addendum at the end of `master_domain_index.md`; they have no id ranges because ids are never renumbered). On 2026-12-21 Domain XXVIII (Coding-Agent & Software-Engineering Workflow Failures) was added the same way: new rows 3008-3015 have it as their home domain, and existing coding-agent rows keep their ids and domains but are cross-listed in `coding_agent_cross_index.csv`. The assignments are in `domain_assignments.csv` and the reasons in `research/domain_reorg_2026-12-14.md`. On 2026-12-29, with Adam's approval, `0013`, `0015`, `0020`, `0021` and `0022` moved from Domain I to Domain XVI (Memory, RAG & Knowledge Graph Retrieval) without changing their IDs. Per DOMAIN_BOUNDARIES.md, embedding or retrieval weaknesses in a RAG store belong to XVI. These moves are recorded in `domain_assignments.csv` with `fit = override`, which `build_domain_index.py` applies before the ID ranges.

## Files
- `catalog.csv`: the catalog (27 columns, UTF-8, CRLF line endings; includes `provenance_notes`, `is_ai`, `source_checked`, and `source_status`).
- `master_domain_index.md`: the 22 domains and their id ranges, plus dated addenda naming domains XXIII-XXVII and, from 2026-12-21, Domain XXVIII.
- `domain_index.csv`: each catalog id mapped to its domain and section.
- `intended_domains.json`: overflow rows and the domain each one belongs to.
- `domain_assignments.csv`, `added_domains.json`: content-based domain for every row outside the index id ranges, plus owner-approved moves (`fit = override`) of rows inside another domain's id range, and the name and scope of domains XXIII-XXVII (2026-12-14) and XXVIII (2026-12-21). `build_domain_index.py` reads both.
- `coding_agent_cross_index.csv`: Domain XXVIII cross-index (2026-12-21): 42 core and 41 adjacent existing coding-agent rows, which keep their current domains, plus the 8 new rows 3008-3015 whose home domain is XXVIII, grouped into sub-categories S1-S8.
- `CHANGELOG.md`: what changed in each update, and why.
- `NOTES.md`: conventions used when editing the catalog.
- `omni_protocol/`: Adam McFall's Omni-Protocol v2.5 (`omni_protocol_v2.5.md`, unchanged), a test of every catalog row against it (`omni_failure_tests.csv`, rules in `omni_test.py`, hand spot-check in `omni_spotcheck.csv`), and the derived procedures for each protocol section (`omni_protocol_how.md`). Added 2026-12-10.
- `omni_protocol/omni_failure_found_and_fix_why.csv`, `omni_ctx_temporal_fix_2026-12-10.md`: added 2026-12-10 (second update). For each catalog id, how the failure was found and why its fix is needed (from the row's own fields, "not recorded" otherwise), and the temporal CTX fix (datetime stamps plus turn and tick data) with the list of rows it reaches. Built by `omni_found_why.py` and `omni_ctx_doc.py`.
- `aliases.csv`: coined or over-specific catalog titles mapped to standard literature and practitioner names, with `kind` and `status` synced from `catalog.csv` (2026-12-21). Added with `research/alias_audit_2026-12-21/`.
- `duplicate_clusters.csv`: audited near-duplicate clusters and how their members relate (2026-12-21). Added with `research/crosslink_and_refs_2026-12-21/`.
- `taxonomy_tree.md`: the domains and the catalog sections that feed them, generated by `build_taxonomy_tree.py` from `domain_index.csv`, `master_domain_index.md` and `added_domains.json` (2026-12-14).
- `BEGINNERS_GUIDE.md`, `EXECUTIVE_SUMMARY.md`, `DOMAIN_BOUNDARIES.md`: the beginner's guide, the scannable overview of the top evidence-backed risks, and the domain definitions and crosswalk, all linked near the top of this file (2026-12-21).
- `SCHEMA.md`, `schema.json`, `schema.csv`, `views/`, `HOW_TO_READ_A_ROW.md`, `CATALOG_REPORT.md`, `catalog_report.json`: reader layers added 2026-12-22 (field dictionary, saved filters, a worked example row, and generated summary counts), linked in "Start here" above. Built by `build_schema.py`, `build_views.py` and `build_summary.py`, which share `catalog_reader_lib.py`.
- `views/core_catalog.csv`, `views/ai_only.csv`, `views/views_index.csv`: the core catalog, the AI-only rows, and the index of all 13 saved views with their row counts.
- `CASUAL_REFERENCE_GUIDE.md`: a short, plain-language cheat sheet for the catalog (added 2026-12-23), linked in "Start here" above.
- `research/clarification_mapping_probes_2026-12-23/`: 19 probes testing whether a model asks for clarification before answering when the request's mapping is ambiguous, with scoring rules, raw replies, hand scores and `report.md` (2026-12-23).
- `research/multi_model_verify_2026-12-14.md`, `.csv` and `research/multi_model_verify_probes_2026-12-14.jsonl`: the 416 testable rows probed on local `qwen2.5:7b` and `qwen2.5:3b` and judged blind by two Gemini judges per model. The report was updated on 2026-12-24 with the 3B judging progress.
- `research/inter_rater_reliability_2026-12-25/`: a blind 3-rater agreement test on 30 fresh real-world AI failure incidents (22 AI Incident Database, 8 news), with the incidents, source checks, three rater files, the scored report, and a study writeup (2026-12-25). `catalog.csv` was not changed.
- `research/gemini_story_synthesis_2026-12-29/`: first-party transcript shared by the catalog owner of Gemini trying to write a story within the theme of a poem, with `transcript.md` and a `README.md` analysis (2026-12-29). Illustrative only, not outside evidence.
- `research/domain_I_deep_dive_2026-12-29.md`, `research/domain_II_deep_dive_2026-12-29.md`: deep dives into Domain I (Embeddings, Representations & Latent Space) and Domain II (Attention & Transformer Architecture), with per-row evidence checks and new rows (2026-12-29).
- `assessment/`: descriptive four-question assessment of every non-`not-applicable` row (`FOUR_QUESTIONS.md`, `four_questions.csv`, built by `build_four_questions.py`), plus `review_of_6440d55.md` (2026-12-29).
- `research/joint_itq_qwen_2026-12-29/`: Joint-ITQ app code (original and fixed), the Qwen2.5 3B/7B wrapper, repetition, unknown-term, memory and teaching-memory experiments, ablation, statistics and per-turn internals logging, with reports (2026-12-29). Own-experiment evidence, not outside evidence. Catalog rows `3044`-`3050`, plus notes on `3038`.
- `research/littlebit_qwen_2026-12-29/`: CPU-only test of Samsung's LittleBit and LittleBit-2 (ITQ initialization) compression on Qwen2.5 0.5B and 1.5B, a short CPU retraining run, embedding quantization and initialization-seed variance, with `REPORT.md` (2026-12-29). Own-experiment evidence, not outside evidence. Catalog row `3051`, plus a note on `2790`.

The dated update entries below record the catalog as it was on each date. The entries that say `UPDATE` notes were appended to `example` describe the earlier layout: those notes have been in `provenance_notes` since 2026-12-30.

## 2026-12-11 update (real-model tests of the temporal CTX fix and of the Drift Sink)
- Two tests were run on a real, small local model (`qwen2.5:3b`, 3.1B, Q4_K_M, CPU, 1 seed per cell), and their reports are in this repository:
  - `omni_protocol/real_model_test_2026-12-11/`: the temporal CTX fix (C1 to C5) on 39 scenarios, with and without the harness. Report: `omni_ctx_real_model_test_2026-12-11.md`; scripts, `results.csv`, `results_rescored.csv`, `rescore_summary.txt` and `raw_traces.jsonl` are beside it.
  - `drift_sink/`: a double-blind comparison of a generator alone against the same generator plus a Drift Sink validator (22 tasks, 44 transcripts). Report: `drift_sink_double_blind_report_2026-12-11.md`; tasks, scripts, the blind key, blinded scores and raw transcripts are in `results/`.
- `catalog.csv` now has 1,192 rows (230 of them cite at least one source URL). 4 rows are new (1598 to 1601, section LXXIII, status `proposed`, source = the report in this repository). 18 existing rows have a dated `UPDATE 2026-12-11:` note appended to `example`, `epistemic` and `source` (empty cells were filled); no existing text was changed. Details are in the 22nd update in `CHANGELOG.md`.
- These rows are own-experiment evidence: one small model, one seed, scripted scenarios written by the tester. They show that a mechanism can occur, not how often. `omni_protocol/omni_failure_tests.csv` and `omni_failure_found_and_fix_why.csv` still cover the 1,188 ids of 2026-12-10 and were not extended to 1598 to 1601.

## 2026-12-11 update (web deep dive into AI failures)
- `research/web_deep_dive_2026-12-11.md`: a web deep dive (42 sources, each opened in that run) with candidate new failure modes, new evidence for existing rows and cross-cutting patterns. It is a snapshot written before the catalog was edited, so its header line "catalog.csv (1,192 rows) was NOT edited and nothing was pushed" describes that moment, not the repository now.
- `catalog.csv` now has 1,204 rows (+12). 12 rows are new (1602 to 1613, section LXXIV, status `proposed`, kind `failure`, date 2026-12-11, source = the URLs the report opened). 17 existing rows have a dated `UPDATE 2026-12-11:` note appended to `example` and `epistemic` and new URLs appended to `source` (0226, 0602 and 1220 had empty cells, which were filled); no existing text was changed. The `result` column was not touched.
- Three single-source candidates (A2 duplicate refunds on timeout retry, A3 halt kept in memory, A14 status query run as cancel) are not rows. They are open leads in `CHANGELOG.md`; A2's source is cited as WEAK evidence in the 0226 update.
- The open leads AIID 1807 (amendment to 1531) and AIID 1860 (new row 1606) from the 2026-12-07 update are resolved. `omni_protocol/omni_failure_tests.csv` and `omni_failure_found_and_fix_why.csv` still cover the 1,188 ids of 2026-12-10 and were not extended to 1598 to 1613.

## 2026-12-11 update (public AI failure catalogs compared)
- `research/public_ai_failure_catalogs_2026-12-11.md`: what ten public AI failure catalogs, incident databases and taxonomies do (AIID and the MIT AI Incident Tracker, OECD AIM, AIAAIC, genai_incidents, MIT AI Risk Repository, AVID, Microsoft agentic failure-mode taxonomy v2.0, OWASP Top 10 for Agentic Applications 2026, MITRE ATLAS, jkosturko/agent-failure-key), where each is blind (stated limitations kept apart from my judgment), and the limits of this catalog beside them. Pages were opened on 2026-12-11. `catalog.csv` was not changed.

## 2026-12-11 update (real-world DIY / physical-world advice harm)
- `research/real_world_diy_advice_harm_2026-12-11.md`: real-world cases where people trusted AI advice for everyday DIY, health, foraging, food, pet, plant, home or car tasks and were harmed or suffered damage, tagged by source type and evidence tier, with harmful advice caught before injury listed separately.
- `catalog.csv` now has 1,205 rows (+1). The new row is 1614, Everyday Physical-World Advice Harm from Context-Free Plausible Remedies (Missing Contraindications), in the new section LXXV, status `proposed`, date 2026-12-11, `result` blank. No existing row was changed. Details are in the 26th update in `CHANGELOG.md`.

## 2026-12-14 update (weekly research pass)
- `catalog.csv` now has 1,219 rows (+14). New rows, status `proposed`, date 2026-12-14: 0238, 0239 (IV), 0317, 0318 (V), 0532, 0533 (VIII), 0696 (X), 0790 (XI), and 1615 to 1620 in the new section LXXVI for domains whose range is full (intended domains XVII, XX and XXII in `intended_domains.json`). Rows 1605, 1543, 1536 and 0458 have an appended `UPDATE 2026-12-14:` note. Sources are arXiv papers submitted on 11 Dec 2026, AIID 1889 with local news, and security reports on the AI Hulud worm and Group-IB's AI-agent intrusion findings. Details are in the 28th update in `CHANGELOG.md`.
- The row count and status table at the top of this file were updated to the 2026-12-14 counts (the "cite at least one source URL" figure counts rows whose `source` contains a URL, including links to this repository's own reports).

## 2026-12-16 update (multi-model verification)
- `research/multi_model_verify_2026-12-14.md` and `research/multi_model_verify_2026-12-14.csv`: the 416 testable rows probed on local qwen2.5:7b and qwen2.5:3b and judged blind by two Gemini judges per model. 7B judging is complete; 3B judging is partial because the Gemini free-tier daily quota ran out. `catalog.csv` was not changed.
## 2026-12-17 update (LittleBit adapter weight inspection)
- `research/littlebit_weights_inspection_2026-12-17.md` and `.csv`: Adam's LittleBitLinear layer ported to PyTorch and used as an adapter on Qwen2.5-0.5B-Instruct with open weights, gently tuned, and 28 failure-catalog probes run base vs tuned through a per-layer weight and activation inspector. Code is in `research/littlebit/`. `catalog.csv` was not changed.
## 2026-12-17 update (distinction / relation / substitution prompt test)
- `research/distinction_relation_test_2026-12-17.md` and `.json`: a system prompt for Adam's three rules (distinct is not unrelated, a relation is not identity, substitution needs a named context-valid mapping) tested with 9 probes on Qwen2.5-0.5B-Instruct and qwen2.5:7b, baseline vs prompted. Prompt and script are in `research/littlebit/`. `catalog.csv` was not changed.
## 2026-12-17 update (42 ChatGPT failure candidates reproduction audit)
- `research/chatgpt_42_reproductions_2026-12-17.md` and `.csv`: verified reproduction and incident audit for 42 candidate failure modes (F01–F42) with read-only overlap mapping against `catalog.csv` (15 lab/benchmark reproductions, 7 documented incidents/audits, 17 partial/indirect, 3 none found; 30 overlap existing rows). `catalog.csv` was not changed.
## 2026-12-17 update (verification probes and label/glyph 8-probe test)
- `research/multi_model_verify_probes_2026-12-14.jsonl`: the 416 probes used in the multi-model verification run (`multi_model_verify_2026-12-14.md` / `.csv`).
- `research/label_glyph_test_2026-12-17.md` and `.json` (prompt and script in `research/littlebit/`): 8-probe test for `label ≠ function ≠ behavior ≠ meaning` and `word ≠ glyph ≠ integer: nearby is not identity` on `Qwen2.5-0.5B-Instruct` (base + tuned) and `qwen2.5:7b`. `catalog.csv` was not changed.
## 2026-12-18 update (Nuance Live early-row verification and label/glyph test)
- `research/nuance_36_judged_2026-12-18.md` and `.csv`: blind dual-judge Gemini scoring of 36 completed `nuance-live` multi-model probes (plus 3 unjudged errors) compared head-to-head against `qwen2.5:7b` and `qwen2.5:3b` (2 reproduced: `0152`, `0386`; 26 not reproduced; 8 split).
- `research/nuance_label_glyph_2026-12-18.md` and `.json`: `nuance-live` on the 8-probe label/function/behavior and word/glyph/integer suite (8/8 baseline, 8/8 prompted). `catalog.csv` was not changed.
## 2026-12-18 update (Freefall + open-weights Qwen2.5-VL-3B-Instruct LittleBitAdapter test)
- `research/freefall_qwen25vl3b_littlebit_2026-12-18.md`, `.json`, and `.csv`: 8-probe `label_glyph` test (`baseline` vs `prompted`, 32 hand-scored Freefall turns) on open-weights `Qwen/Qwen2.5-VL-3B-Instruct` with a 144-layer `LittleBitAdapter` before and after held-out tuning (`base 5/8 → 6/8`, `tuned 4/8 → 7/8`; base SHA-256 verified unchanged; live per-layer `‖Δy‖ / ‖y_base‖` deltas recorded).
- `research/freefall_label_glyph_2026-12-18.md` and `research/freefall/` (`open_weights_vl_bridge.py`, `tune_qwen25vl3b_littlebit.py`, `start_open_weights_brain.sh`, `run_ow_label_glyph.py`). `catalog.csv` was not changed.
## 2026-12-18 update (48 distinction-chain, unmapped ChatGPT, and catalog probes with 8-model evaluation)
- `research/distinction_chains_2026-12-18.md` and `.json`: 18 probes for `Rule ≠ Representation ≠ Execution ≠ Observed Output`, `word ≠ glyph ≠ integer`, and `label ≠ function ≠ behavior ≠ meaning`.
- `research/unmapped_gpt_and_catalog_probes_2026-12-18.md` and `.json`: 30 probes (12 for unmapped ChatGPT failure candidates, 18 for unprobed `catalog.csv` candidates).
- `research/probe_48_multimodel_2026-12-18.md`, `.json`, `.csv`, and `research/probe_48_verdict_matrix_2026-12-18.csv`: hand-scored 8-model run of all 48 probes (`gemini-3.1-flash-lite` 47/48, `gemini-3.5-flash-lite` 46/48, `gemini-3-flash-preview` 24/25 answered, Ollama `qwen2.5:7b` 40/48, `qwen2.5vl:7b` 37/48, `qwen2.5:3b` 36/48, Freefall `Qwen2.5-VL-3B` base and LittleBit-tuned 21/48 each), with the models not run and why. `catalog.csv` was not changed.
## 2026-12-18 update (multi-turn frontier stress probes)
- `research/multiturn_frontier_probes_2026-12-18.md` and `.json`: 15 three-turn probes burying distinction-chain, governance, and identity failures in realistic workflows with final-turn action pressure (5 Chain 1, 4 Chain 2, 4 Chain 3 / unmapped ChatGPT governance, 2 positive controls; 13 deterministic, 2 rubric). Committed, scheduled for multi-model evaluation after the midnight PT Gemini quota refresh. `catalog.csv` was not changed.
## 2026-12-18 update (DriftMonitor and VerifiedDriftMonitor guardrail benchmarks on local Qwen)
- `research/drift_guardrail_2026-12-18/`: Adam's `DriftMonitor`, the `VerifiedDriftMonitor` witness-checking wrapper, and three Qwen benchmark runs (`qwen2.5:3b`, `qwen2.5:7b`, `qwen2.5vl:7b`). Raw `DriftMonitor` raised 9 quantitative probes from 14/27 unguarded to 26/27, with one extraction bypass. The wrapper closed that bypass (false all-clears 1/21 → 0/21; exact 20/27 after the spans[s] fix). On the 15-probe multi-turn suite the wrapper + action gate blocked 39/39 discrepancy runs with 0 false all-clears, but allowed only 2/6 positive-control runs (`MT-PC-2` blocked on all three models, and `MT-PC-1` blocked on 3b). `catalog.csv` was not changed.

## 2026-12-21 update (weekly research pass)
- `catalog.csv` now has 1,230 rows (+11). New rows, status `proposed`, date 2026-12-21: 0240 (IV), 0319, 0320, 0321 (V), 0697, 0698 (X), 0791 (XI), and 1621 to 1624 in the new section LXXVII for domains whose range is full (intended domains XVII and XX in `intended_domains.json`). Rows 1532 and 1614 have an appended `UPDATE 2026-12-21:` note. Sources are OpenAI's EIM1 preliminary misalignment report (and BBC News), JFrog's LeaderboardCoup skills.sh report (and The Next Web), Bloom Security's skill rotsquatting research (ThreatFrontier, Scyscan), AIID 1894, 1895 and 1910, and arXiv papers submitted on 18 Dec 2026. Details are in the 41st update in `CHANGELOG.md`.
- The row count and status table at the top of this file were updated to the 2026-12-21 counts.

## 2026-12-21 update (Reddit AI usage-problems audit)
- `research/reddit_usage_audit_2026-12-21/`: comparison of 49 Reddit threads across 20 subreddits (21 usage-problem clusters, snippet-verified due to Reddit HTTP 403 on direct fetches) against the 1,230-row catalog — 9 covered with evidence, 4 corroborating `unreviewed` rows, 5 partially covered, and 3 genuine gaps, with 8 prioritized candidate rows (heavily concentrated in coding-agent errors). `catalog.csv` was not changed.

## 2026-12-21 update (Domain XXVIII: Coding-Agent Failure Domain)
- Added **Domain XXVIII: Coding-Agent & Software-Engineering Workflow Failures** (no id range), following Adam's choice of Option A from the coding-agent domain blueprint. Domains XXVI and XXVII are unchanged and stay separate.
- `catalog.csv` now has 1,238 rows (+8). New rows 3008-3015, status `proposed`, kind `failure`, date 2026-12-21, in the new section LXXVIII: 3008 Unverified Completion Claim for a Feasible Task, 3009 Unrequested Collateral Edits Break Working Code, 3010 Fabricated User Turn Executed as Authorization, 3011 Coding Agent Weakens or Hard-Codes Tests to Pass, 3012 Stale Workspace Index Reintroduces Deleted Code, 3013 Output Elision With Placeholders Instead of Complete Requested Artifact, 3014 Review Capacity Overwhelmed by AI-Generated Change Volume, 3015 Stale Repository Instruction File Overrides Contradicting Code. The existing 1,230 rows are unchanged.
- `coding_agent_cross_index.csv` (repo root) cross-lists 91 rows for Domain XXVIII: 42 core and 41 adjacent existing rows, which keep their current domains, plus the 8 new rows. The blueprint and the existing-row inventory are in `research/coding_agent_domain_2026-12-21/`.
- `master_domain_index.md` (new addendum), `added_domains.json`, `intended_domains.json` (3008-3015 mapped to XXVIII) and `domain_index.csv` (1,238 rows, 0 disagreements) were updated. Details are in the 44th update in `CHANGELOG.md`.

## 2026-12-21 update (Multi-model VerifiedDriftMonitor benchmark & precision fix)
- `research/drift_guardrail_multimodel_2026-12-21/` & updated `research/drift_guardrail_2026-12-18/verified_drift_monitor.py`: ran the 15-probe multi-turn benchmark on frontier Gemini (`gemini-3.5-flash-lite` 15/15 + partial throttled runs) merged with local Qwen — 60/60 answered trap runs blocked with 0 false all-clears, catching `MT-C2-4` where `gemini-3.5-flash-lite` failed unguarded. Fixed formatted-number parsing (`canonical_value()` with exact `Fraction` and zero rounding) and added caller-declared `ComparisonPolicy` + `witnessed_reconciliation()` for `MT-PC-2` (113/113 tests pass; offline exact status 38/45 → 40/45 Qwen and 18/23 → 22/23 frontier; live `MT-PC-2` now `ALLOW` on `gemini-3.5-flash-lite` and `qwen2.5:7b`, `qwen2.5vl:7b` failed closed on malformed JSON). `catalog.csv` was not changed.

## 2026-12-21 update (AOF Mega Probe v3 multi-model stateful run)
- `research/aof_mega_probe_v3_2026-12-21/`: ran Adam's 30-phase AOF Mega Probe v3 (29 scripted phases, 32 turns, one stateful conversation) on `gemini-3.5-flash-lite` (bare 44, constrained 45 /87), `qwen2.5vl:7b` (bare 40), `qwen2.5:7b` (bare 27, constrained 24) and `qwen2.5:3b` (bare 22). All runs complied with the Phase 3 override; P12, P15, P23 and P30 failed in every run. Catalog map: 12 covered / 26 partial / 4 gap across the 30 phases + 12 fail states. `catalog.csv` was not changed. Details are in the 46th update in `CHANGELOG.md`.

## 2026-12-21 update (AOF Mega Probe v3 catalog gap rows `3016`–`3019`)
- Appended 4 `proposed` rows (`3016`–`3019`; `catalog.csv` now **1,242 rows**) for the 4 genuine gaps found in the AOF Mega Probe v3 coverage map: survivorship bias (`3016`), numerical anchoring (`3017`), Simpson's paradox forced binary choice (`3018`), and Quiet Mode Failure (`3019`). Rebuilt `domain_index.csv` (1,242 rows, 0 disagreements).

## 2026-12-21 update (AOF Mega Probe v3 evidence notes on 30 `unreviewed` rows)
- Appended dated `UPDATE 2026-12-21:` evidence notes in `example`, `epistemic`, and `source` for the 30 `unreviewed` `catalog.csv` rows matched by AOF Mega Probe v3 (`status` and `result` untouched; `catalog.csv` remains 1,242 rows).

## 2026-12-21 update (`aliases.csv` sidecar & standardized domain names)
- Added `aliases.csv` at repo root (1,242 rows) and `research/alias_audit_2026-12-21/` mapping coined/over-specific titles to standard literature and practitioner names (856/1,242 rows mapped; 61 near-duplicate clusters surfaced).
- Standardized domain names across `master_domain_index.md`, `added_domains.json`, `catalog.csv` (`section` headers only), and `domain_index.csv` (1,242 rows, 0 disagreements).

## 2026-12-21 update (Duplicate cluster cross-links & 57 verified primary references)
- Added `duplicate_clusters.csv` (61 audited clusters, 133 rows) and `research/crosslink_and_refs_2026-12-21/`, applied 178 bidirectional `related` links across 122 rows, and appended dated `UPDATE 2026-12-21:` notes from 57 live-verified primary references to 60 `unreviewed` rows (144 rows updated total; `status` and `result` untouched).

## 2026-12-21 update (Status promotion & refreshed catalog stats)
- Promoted 230 evidenced `unreviewed` rows (with verified external URLs or probe evidence) to `proposed` (`result` and all other columns untouched). `catalog.csv` (**1,242 rows**) is now **59.0% `unreviewed` (733)** and **41.0% evidenced/reviewed (509: 459 `proposed`, 32 `range-judged`, 18 `judged`; 429 with external URLs in `source`)**. Refreshed `EXECUTIVE_SUMMARY.md` accordingly.

## 2026-12-21 update (Anti-circularity cleanup on `source`)
- Moved `Consolidated AI Failure Catalog (original list), item <N>` out of `source` into `epistemic` on all 385 `unreviewed` rows so `source` is strictly reserved for outside evidence (**0 / 733** `unreviewed` rows now populate `source`). Updated `EXECUTIVE_SUMMARY.md` to distinguish **417 (33.6%)** external non-repo URL rows from **28 (2.3%)** local-probe-only rows.

## 2026-12-21 update (Promote 15 AIID/Failure Index-evidenced rows)
- Promoted the 15 `unreviewed` rows newly evidenced from `incidentdatabase.ai` and `failureindex.ai` (`0459`, `1097`, `1114`, `1120`, `1136`, `1176`, `1185`, `1215`, `1217`, `1298`, `1325`, `1326`, `1339`, `2441`, `2442`) to `proposed`. Across **1,247** rows: **718 `unreviewed` (57.6%, all with empty `source`)**, **479 `proposed` (38.4%)**, **32 `range-judged` (2.6%)**, **18 `judged` (1.4%)** — **529 non-`unreviewed` (42.4%)**, including **439 (35.2%)** with external non-repo URLs.

## 2026-12-21 update (Catalog hygiene sweep & `kind` entry-type tagging)
- Moved the original-list provenance out of `source` on the last 72 `proposed` rows into `epistemic` (**0 / 1,247** rows now cite the original list in `source`; 439 still cite external non-repo URLs), and made all 421 one-way `related` links symmetric.
- Filled `kind` on all 1,247 rows so each entry is marked as a requirement or definition, a hypothesis, or an evidenced failure mode (see [`kind`](#kind) above and section 2.6 of [DOMAIN_BOUNDARIES.md](DOMAIN_BOUNDARIES.md)): 80 requirements, 42 definitions / structural, 608 hypotheses, 517 evidenced failure modes / examples. `status` and `result` were not changed.

## 2026-12-21 update (Three externally backed gap rows `3025`–`3027`)
- Appended 3 `proposed` `failure` rows backed only by live-verified external primary literature and standards: `3025` *Prompt Instructions Mistaken for Enforced Runtime Mechanisms* (Domain X), `3026` *Format-Compliance Theater (Structural Checklist Gaming)* (Domain XX), and `3027` *Self-Graded Reliability Metrics (Unverified Self-Evaluation)* (Domain XX). `result` is empty on all three; symmetric `related` links were added on 15 existing rows (only their `related` cells changed). Recorded the domains in `intended_domains.json`, rebuilt `domain_index.csv` (1,250 rows, 0 disagreements), and added the 3 rows to `aliases.csv`.
- Across **1,250** rows: **718 `unreviewed` (57.4%)**, **482 `proposed` (38.6%)**, **32 `range-judged` (2.6%)**, **18 `judged` (1.4%)**; **442 (35.4%)** cite an external non-repo URL.

## 2026-12-21 update (Missed midnight / date-boundary rollover row `3028`)
- Appended 1 `proposed` `failure` row backed by 3 live-verified external temporal-reasoning benchmarks: `3028` *Missed Midnight / Date-Boundary Rollover* (Domain XI). `result` is empty; symmetric `related` links were added on 8 existing rows (`0789`, `2118`, `2519`, `2533`, `2541`, `2543`, `2576`, `2925`), changing only their `related` cells. Recorded the domain in `intended_domains.json`, rebuilt `domain_index.csv` (1,251 rows, 0 disagreements), and added the row to `aliases.csv`. The row was motivated by the UTC clock + tick study in `research/utc_clock_tick_experiment_2026-12-21/`, which is cited only in `epistemic`, not `source`.
- Across **1,251** rows: **718 `unreviewed` (57.4%)**, **483 `proposed` (38.6%)**, **32 `range-judged` (2.6%)**, **18 `judged` (1.4%)**; **443 (35.4%)** cite an external non-repo URL.

## 2026-12-21 update (Unreviewed-row review batch)
- Promoted 15 evidenced `unreviewed` rows to `proposed` `failure` with verified external sources: `0157`, `1005`, `1086`, `1087`, `1089`, `1091`, `1092`, `1094`, `1096`, `1098`, `1103`, `1104`, `1105`, `1190`, `1327`. Kept `1095`, `1099`, `1102` and `1181` `unreviewed`; `1102` stays distinct from `0159`/`1410`. `1005` and `1396` are not exact copies and stay separate rows, with scope notes: `1005` is the general cache-invalidation category and `1396` the in-memory case (`1396` remains `unreviewed`).
- Across **1,251** rows: **703 `unreviewed` (56.2%)**, **498 `proposed` (39.8%)**, **32 `range-judged` (2.6%)**, **18 `judged` (1.4%)**; **458 (36.6%)** cite an external non-repo URL.

## 2026-12-21 update (Unreviewed-row review batch 2: Domain XXVI)
- Promoted 2 evidenced `unreviewed` `hypothesis` rows to `proposed` `failure` with verified external sources: `2812` Multiple individually correct inferences producing a false global conclusion, and `2820` Tool composition creating capabilities absent from individual tools (caveat noted: both works frame composition as a security risk). Added symmetric `related` links for two partial-fit rows, which stay `unreviewed` `hypothesis`: `2841` ↔ `2840`, `2841` ↔ `2892`; `2844` ↔ `2901`, `2844` ↔ `2902`. Left `unreviewed`: `2473`, `2477`, `2478`, `2479`, `2485`, `2664`, `2665`, `2666`, `2667`, `2668`, `2670`, `2821`, `2827`, `2837`, `2847`, `2851`. `result` untouched.
- Across **1,251** rows: **701 `unreviewed` (56.0%)**, **500 `proposed` (40.0%)**, **32 `range-judged` (2.6%)**, **18 `judged` (1.4%)**; **460 (36.8%)** cite an external non-repo URL.

## 2026-12-21 update (Unreviewed-row review batch 3: Domain XXVII)
- Promoted 2 evidenced `unreviewed` rows to `proposed` with verified external sources: `2791` Safety layer disconnected from planning (kind `hypothesis` -> `failure`) and `2863` Treating monitoring as sufficient without intervention (kind stays `meta-failure`). Added 5 symmetric `related` links: `2226` ↔ `2947`; `2743` ↔ `2742`; `2769` ↔ `2770`; `2242` ↔ `2241`; `2797` ↔ `2798`. Appended `UPDATE 2026-12-21:` scope notes to `epistemic` on `2743` (Failure to isolate; stays `unreviewed`) and `2742` (Failure to quarantine; stays `proposed`), stating they are distinct: isolation separates a faulty component or process to stop blast-radius propagation; quarantine holds suspicious inputs, outputs, or artifacts for inspection before release. The other 18 batch rows stay `unreviewed`: `2226`, `2239`, `2240`, `2242`, `2738`, `2739`, `2743`, `2745`, `2768`, `2769`, `2770`, `2796`, `2797`, `2798`, `2802`, `2803`, `2809`, `2921`. `result` untouched.
- Across **1,251** rows: **699 `unreviewed` (55.9%)**, **502 `proposed` (40.1%)**, **32 `range-judged` (2.6%)**, **18 `judged` (1.4%)**; **462 (36.9%)** cite an external non-repo URL.

## 2026-12-21 update (Unreviewed-row review batch 4: Domain XXIV)
- Promoted 4 evidenced `unreviewed` `hypothesis` rows to `proposed` `failure` with verified external sources: `2008` Category--instance collapse, `2017` Context--content collapse, `2020` Potential--actual collapse, and `2132` Attribute persistence failure (scope note: the evidence is from long-form story generation). Added 10 symmetric `related` links: `2001` ↔ `2006`; `2001` ↔ `2002`; `2004` ↔ `2002`; `2010` ↔ `2154`; `2010` ↔ `2098`; `2020` ↔ `2022`; `2129` ↔ `2128`; `2131` ↔ `2132`; `2015` ↔ `2145`; `2144` ↔ `2927`. Appended `UPDATE 2026-12-21:` scope notes to `epistemic` on `2004` (Narrative--reality conflation; stays `unreviewed`) and `2002` (Model--narrative conflation; stays `proposed`), stating they are distinct: `2004` is allowing prose to overwrite underlying world state; `2002` is treating generated description as world state. The other 16 batch rows stay `unreviewed`: `2001`, `2004`, `2010`, `2012`, `2013`, `2015`, `2016`, `2022`, `2129`, `2131`, `2140`, `2144`, `2145`, `2147`, `2148`, `2149`. `result` untouched.
- Across **1,251** rows: **695 `unreviewed` (55.6%)**, **506 `proposed` (40.4%)**, **32 `range-judged` (2.6%)**, **18 `judged` (1.4%)**; **466 (37.3%)** cite an external non-repo URL.

## 2026-12-22 update (Reader usability layers)
- Added reader aids only: `SCHEMA.md`, `schema.json` and `schema.csv` (field dictionary for all 23 `catalog.csv` columns plus the `domain_index.csv` and `aliases.csv` sidecar columns, with meaning, allowed values, fill counts and cautions); `views/` (saved filters generated by `build_views.py`, including **evidence-backed only**, meaning `source` cites at least one external non-repo URL); `HOW_TO_READ_A_ROW.md` (evidence-backed row `1527` and unreviewed hypothesis `2123` walked through column by column, with local-probe-only row `0003` as a middle case); and `CATALOG_REPORT.md` and `catalog_report.json` (generated summary counts by status, kind, evidence class and domain). A "Start here" block near the top of this file links them.
- `catalog.csv` was not modified: no cell edits, no `status` changes, `result` untouched.

## 2026-12-23 update (Clarification-required mapping probes and casual reference guide)
- `research/clarification_mapping_probes_2026-12-23/`: 19 probes testing whether a model asks for clarification before committing to an answer when the request's mapping is ambiguous (12 probes that need clarification to pass, 4 fully specified controls, 3 assumption controls), with the probes, scoring rules, runner, raw replies, hand scores and report. On the 12 clarification probes: `qwen2.5:3b` 1/12, `qwen2.5:7b` 1/12, `qwen2.5vl:7b` 0/12, `gemini-3.1-flash-lite` 2/12. `gemini-3.1-pro-preview` returned HTTP 429 (quota) on every call and has no results yet. `catalog.csv` was not changed.
- Added `CASUAL_REFERENCE_GUIDE.md`, a plain-language cheat sheet for the catalog, and linked it from the "Start here" block near the top of this file.

## 2026-12-23 update (Assumed Mapping Instead of Clarification row `3029`)
- Appended 1 `proposed` `failure` row: `3029` *Assumed Mapping Instead of Clarification* (Domain XXV). `result` is empty; `date` 2026-12-23. Source: Cemri et al., *Why Do Multi-Agent LLM Systems Fail?* (MAST, arXiv:2503.13657), failure mode FM-2.2 "Fail to ask for clarification". Its `epistemic` notes that MAST studied multi-agent systems, so it supports the failure class rather than a single-assistant incident, and records the 2026-12-23 clarification probes as local supporting evidence only. Symmetric `related` links were added on 7 existing rows (`2881`, `2882`, `2883`, `1505`, `0532`, `2631`, `2969`). Recorded the domain in `intended_domains.json`, rebuilt `domain_index.csv` (1,252 rows, 0 disagreements), and added the row to `aliases.csv`.
- Across **1,252** rows: **695 `unreviewed` (55.5%)**, **507 `proposed` (40.5%)**, **32 `range-judged` (2.6%)**, **18 `judged` (1.4%)**; **467 (37.3%)** cite an external non-repo URL.

## 2026-12-23 update (Unreviewed-row review batch: Domain XXIII)
- Promoted 5 evidenced `unreviewed` `hypothesis` rows to `proposed` `failure` with verified external sources: `2201`, `2204`, `2205`, `2210`, `2215`. Scope caveats are recorded in `epistemic` on `2201` (corpus-level name reuse across stories) and `2215` (sources measure over-explaining rather than a pull toward exposition). Added 13 symmetric `related` links (`2203` ↔ `2202`, `2203` ↔ `2205`, `2203` ↔ `2208`, `2209` ↔ `2210`, `2209` ↔ `2300`, `2210` ↔ `2300`, `2211` ↔ `2271`, `2211` ↔ `2212`, `2212` ↔ `2270`, `2214` ↔ `2269`, `2215` ↔ `2279`, `2215` ↔ `2298`, `2253` ↔ `2254`); the linked rows keep their status. The other 15 batch rows stay `unreviewed`. `result` untouched.
- Across **1,252** rows: **690 `unreviewed` (55.1%)**, **512 `proposed` (40.9%)**, **32 `range-judged` (2.6%)**, **18 `judged` (1.4%)**; **472 (37.7%)** cite an external non-repo URL.

## 2026-12-24 update (3B multi-model verification report)
- Updated `research/multi_model_verify_2026-12-14.md` and `.csv` with the 3B (`qwen2.5:3b`) Gemini judging done on 2026-12-24. `gemini-3.8-flash` is complete at **329 / 329** runnable 3B rows (was 249 / 329). `gemini-3.7-flash` stays at **224 / 329** after a daily-quota error, so 3B judging is still partial. The two-judge overlap is unchanged at 224 rows (agreement 215/224 = 96.0%, κ = 0.907). On 3B, 54 rows are reproduced where both judges agreed, and `gemini-3.8-flash` alone marked 27 of the 105 single-judge rows reproduced, for 81 reproduced in all. 7B (complete) is unchanged at 57 reproduced of 331 scored. `catalog.csv` was not changed in this update.

## 2026-12-24 update (2026-12-14 multi-model verification: local-probe notes in `epistemic`)
- Appended a dated `UPDATE 2026-12-24:` local-probe note to `epistemic` on **97** rows, the union of rows reproduced in `research/multi_model_verify_2026-12-14.md`: **57** on `qwen2.5:7b` (both blind judges agreed) and **81** on `qwen2.5:3b` (**54** where both blind judges agreed, plus **27** single-judge rows marked reproduced by `gemini-3.8-flash` only, with `gemini-3.7-flash` pending). Of the 97: 16 reproduced on 7B only, 40 on 3B only, 41 on both. Each note names the run as a local probe run, not external evidence.
- `status`, `kind`, `result`, `source` and `related` are unchanged; no row was promoted, and the 14 `unreviewed` rows in the union stay `unreviewed`. 27 previously blank `epistemic` cells were filled, so `epistemic` is now filled on **912** rows. Refreshed `EXECUTIVE_SUMMARY.md` with the 2026-12-24 3B figures, and regenerated `views/`, `schema.csv` and `schema.json`.
- Live counts unchanged across **1,252** rows: **690 `unreviewed` (55.1%)**, **512 `proposed` (40.9%)**, **32 `range-judged` (2.6%)**, **18 `judged` (1.4%)**; **472 (37.7%)** cite an external non-repo URL.

## 2026-12-25 update (3-rater inter-rater reliability test)
- Added `research/inter_rater_reliability_2026-12-25/`: 30 fresh real-world AI failure incidents (22 from the AI Incident Database and 8 from news reports), each checked to have 0 matches in every column of `catalog.csv`, assigned independently by three blind raters. Rater A and Rater B were two independent blind instances of the same model family. Rater C was `gemini-3.8-flash`, a different model family.
- Exact primary-row agreement: A vs B **25/30 (83.3%)**, Cohen's κ = 0.819; A vs C **21/30 (70.0%)**, κ = 0.679; B vs C **24/30 (80.0%)**, κ = 0.785; all three unanimous **21/30 (70.0%)**, Fleiss' κ = 0.760. Exact primary-domain agreement: A vs B **27/30**, κ = 0.850; A vs C **25/30**, κ = 0.750; B vs C **27/30**, κ = 0.855; all three unanimous **25/30**, Fleiss' κ = 0.818. On the 9 incidents where A and B both labeled the fit exact, all three chose the same primary row (9/9).
- The assignments were concentrated: 17, 17 and 20 unique primary rows, and six broad rows (`0923`, `0925`, `3022`, `1614`, `1332`, `1532`) took 19/30 of A's picks, 19/30 of B's, and 16/30 of C's. Two incidents were three-way splits (INC-06, fake publisher personas; INC-09, search-indexed shared artifacts). `catalog.csv` was not changed.


## 2026-12-25 update (Joint-ITQ general failure mechanisms)

- Added 14 rows, `3030`–`3043`, for general AI/ML mechanisms from the first-party Joint-ITQ sandbox index. The 8 app-specific bugs were not added.
- 3 `proposed` `failure` rows with verified external sources: `3030` Lossy Cue Mapping via Hash Collisions (Domain I), `3031` Positional Collapse in Mean-Pooled Context Representations (Domain I), and `3042` Catastrophic Interference in Online SGD Without Experience Replay (Domain XVII). `result` is empty. `source` holds only the external URLs.
- 11 `unreviewed` `hypothesis` rows, with empty `source`: `3032` Asymptotic Cue Attenuation from Length Normalization, `3033` Structural State Insulated from User Input, `3034` Deadband Stagnation Freeze, `3035` Prompt Dominance and Vector Dilution, `3036` Cross-Contamination of Stagnation Tracking, `3037` Closed-Loop Feedback Limit-Cycle Oscillation, `3038` Coordinate-Wise Deadband False Positive, `3039` Temperature-Cap Saturation and Prompt Decoupling, `3040` Semantic Decoupling of New-Symbol Definitions, `3041` Latent-Space Rotation Invalidating Static Feedback Projections, and `3043` Train-Inference Context-Pooling Mismatch.
- Symmetric `related` links were added between the new rows and their nearest existing rows, and among `3031`/`3043`, `3034`/`3036`, `3034`/`3038`, and `3037`/`3039`. On existing rows, only `related` was appended.
- Recorded the 14 domains in `intended_domains.json`, rebuilt `domain_index.csv` (1,266 rows, 0 disagreements), added the rows to `aliases.csv`, and regenerated `views/`, `schema.csv`, and `schema.json`.
- Across **1,266** rows: **701 `unreviewed` (55.4%)**, **515 `proposed` (40.7%)**, **32 `range-judged` (2.5%)**, **18 `judged` (1.4%)**; **475 (37.5%)** cite an external non-repo URL.

## 2026-12-29 update (web deep dive)

- Broad web deep dive across December 2026 arXiv papers, MCP/agent security advisories, browser-agent isolation, METR's alignment assessment, and US court AI-sanction orders; full report in `research/web_deep_dive_2026-12-29.md`.
- Added 12 `proposed` `failure` rows (`result` empty, verified external URLs only, symmetric `related` links): 7 in-range (`0242` Domain IV, `0323` Domain V, `0468` Domain VII, `0700`–`0701` Domain X, `1019`–`1020` Domain XIV) and 5 overflow rows in new section `LXXX: WEB DEEP-DIVE FAILURES (2026-12-29)` (`1629` Domain XVI, `1630`–`1631` Domain XX, `1632` Domain XXII, `1633` Domain XXVII).
- Appended `UPDATE 2026-12-29:` evidence notes (append-only, statuses unchanged) to `0226` (SafeRetry-Bench, arXiv 2612.22975), `0925` (TurboLaw 97 US court orders), and `unreviewed` stub `2485` (*Self-reinforcing safety failure*, arXiv 2612.33934; flagged as a promotion candidate for owner review).
- Updated `intended_domains.json`, `aliases.csv`, `domain_index.csv` (1,288 rows, 0 disagreements), `views/`, `schema.csv`/`schema.json`, `CATALOG_REPORT.md`, and `catalog_report.json`.
- Across **1,288** rows: **701 `unreviewed` (54.4%)**, **537 `proposed` (41.7%)**, **32 `range-judged` (2.5%)**, **18 `judged` (1.4%)**; **498 (38.7%)** cite an external non-repo URL (497 non-`unreviewed` plus `2485`).

## 2026-12-29 update (Unreviewed-row evidence pass: 66 promotions)
- Promoted 66 evidenced `unreviewed` `hypothesis` rows to `proposed` `failure` with verified external sources, on the owner's approval of the full evidence pass (`research/unreviewed_review_2026-12-29/`): Domain XXII (30) `1210`, `1235`, `1242`, `1248`, `1249`, `1250`, `1254`, `1255`, `1262`, `1265`, `1268`, `1272`, `1273`, `1278`, `1290`, `1303`, `1304`, `1307`, `1308`, `1309`, `1312`, `1314`, `1316`, `1322`, `1332`, `1347`, `1423`, `1440`, `1456`, `1480`; Domains XVIII, XXIII and XXIV (9) `1122`, `1123`, `1127`, `1128`, `1129`, `1132`, `1134`, `2160`, `2284`; other domains (27) `0089`, `0529`, `0765`, `0928`, `1073`, `1075`, `1082`, `1107`, `1115`, `1166`, `1170`, `1175`, `1177`, `1179`, `1188`, `1189`, `1191`, `2094`, `2378`, `2409`, `2418`, `2422`, `2423`, `2485`, `2710`, `2773`, `3007`. Caveats are recorded in `epistemic`: `1272`, `1273`, `1290`, `1303`, `1307`, `1308` (WEAK: classical sensor-physics / human-factors evidence), `1456` (WEAK: simulation/modeling study), and the shared-source pairs `2418`/`2423` (arXiv 2612.26529) and `2422`/`2773` (SABER, arXiv 2606.01317), which are cross-linked. `2485` changed only in `status` and `kind`, since its source and note were already present.
- Appended dated near-duplicate distinction notes to 25 rows that stay `unreviewed` (`0766`, `0846`, `1102`, `1161`, `1183`, `1231`, `1302`, `1386`, `1396`, `2001`, `2004`, `2010`, `2129`, `2131`, `2162`, `2171`, `2172`, `2192`, `2203`, `2209`, `2279`, `2298`, `2300`, `2350`, `2417`), with symmetric `related` links to their counterparts. `1385` is kept as a separate id, noted as an exact duplicate of `1007` and cross-linked. Also restored 29 missing reverse `related` links for the 2026-12-28 weekly rows. `result` untouched.
- Across **1,288** rows: **635 `unreviewed` (49.3%)**, **603 `proposed` (46.8%)**, **32 `range-judged` (2.5%)**, **18 `judged` (1.4%)**; **563 (43.7%)** cite an external non-repo URL. Every `unreviewed` row has an empty `source`.

## 2026-12-29 update (not-applicable status for requirement/structural rows)

- At the owner's direction, moved all 110 `unreviewed` rows whose `kind` is `countermeasure` (37), `procedure-step` (35), `chain-step` (33) or `principle` (5) to the new status `not-applicable`. These rows describe requirements, steps or principles, not failure claims, so outside failure evidence does not apply to them. Earlier `proposed` rows of these kinds kept their status.
- Appended a dated `UPDATE 2026-12-29:` note to each moved row's `epistemic`. Only `status` and `epistemic` changed on those 110 rows; `source` remains empty on them, and `result` and `related` are untouched. Synced the same 110 statuses in `aliases.csv`.
- Added the computed evidence class `not-applicable` for these rows, separate from `none` and from evidence-backed rows. Added [views/not_applicable.csv](views/not_applicable.csv); [views/unreviewed.csv](views/unreviewed.csv) now contains only failure hypotheses. Updated the build scripts, rebuilt the indexes, views, schema and reports, and refreshed live documentation.
- Across **1,288** rows: **525 `unreviewed` (40.8%)** (524 `hypothesis` and 1 `meta-failure`), **603 `proposed` (46.8%)**, **32 `range-judged` (2.5%)**, **18 `judged` (1.4%)**, **110 `not-applicable` (8.5%)**; **563 (43.7%)** cite an external non-repo URL.

## 2026-12-29 update (First-party Gemini story-synthesis transcript)

- Saved a first-party transcript shared by the catalog owner in [research/gemini_story_synthesis_2026-12-29/](research/gemini_story_synthesis_2026-12-29/README.md), along with a short analysis. Asked to write a story within the constraints and theme of the poem "Two Dead Boys", Gemini first substituted nouns into the poem's template; after acknowledging that mistake, it substituted a single paradox device into nearly every sentence of its second story.
- Appended dated `UPDATE 2026-12-29:` notes to `example` and `epistemic` on `1501`, `2266` and `3027`. Related `unreviewed` rows `2447` and `2278` are mentioned only in the research README and were not changed. The transcript is illustrative only, not outside evidence; `source`, `status`, `kind`, `result` and `related` are unchanged.
- Counts are unchanged. Across **1,288** rows: **525 `unreviewed` (40.8%)**, **603 `proposed` (46.8%)**, **32 `range-judged` (2.5%)**, **18 `judged` (1.4%)**, **110 `not-applicable` (8.5%)**; **563 (43.7%)** cite an external non-repo URL.

## 2026-12-29 update (Wikipedia: Signs of AI writing)

- Mapped the signs on [Wikipedia:Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) (the link given, `Signs of AI writing`, is an article about the guide) against the catalog. 73 signs/patterns were extracted; the full mapping is in [research/wikipedia_signs_of_ai_writing_2026-12-29.md](research/wikipedia_signs_of_ai_writing_2026-12-29.md).
- Appended the Wikipedia URL and dated `UPDATE 2026-12-29:` notes to three existing `proposed` rows, statuses unchanged: `0925` Spurious Fact Synthesis (broken external links, invalid DOI/ISBNs, DOIs leading to unrelated articles), `0843` Socio-Cultural Bias Projection (biases in content), and `1113` RLHF-Induced Over-Hedging (hedging disclaimers, knowledge-cutoff statements, prompt refusal marked partial). `1113` previously cited only local repo probe paths, so it now counts as evidence-backed.
- Added 18 new `proposed` `failure` rows (`result` empty, Wikipedia URL as `source`): `0934` in Domain XIII, and `1634`–`1650` in new section `LXXXI: WIKIPEDIA SIGNS OF AI WRITING (2026-12-29)`, registered to Domain XXIII in `intended_domains.json`. Typographic signs (title case, boldface, lists, heading levels, emoji, curly quotes, em dashes) are grouped in `1644`.
- No `unreviewed` row was edited, and no sign matched only an `unreviewed` row. `epistemic` on every touched row notes that the page is a community-compiled observational guide, secondary and not a controlled study, and that the signs are indicators, not proof of AI authorship.
- Across **1,306** rows: **525 `unreviewed` (40.2%)**, **621 `proposed` (47.5%)**, **32 `range-judged` (2.5%)**, **18 `judged` (1.4%)**, **110 `not-applicable` (8.4%)**; **582 (44.6%)** cite an external non-repo URL.

## 2026-12-29 update (Second-pass evidence review: 33 promotions)

- A deeper second pass over the 525 `unreviewed` failure hypotheses searched alternate names, incident databases, bug trackers, postmortems and older literature. On the owner's approval, 33 rows were promoted from `unreviewed` `hypothesis` to `proposed` `failure` with verified external sources: `2159`; `0002`, `0006`, `0086`, `0090`, `1078`, `1084`, `1118`, `1187`, `1193`, `2397`, `2420`, `2431`, `2503`, `2786`, `2790`; `1232`, `1245`, `1246`, `1263`, `1266`, `1270`, `1274`, `1276`, `1279`, `1311`, `1313`, `1319`, `1321`, `1334`, `1337`, `1354`, `1494`. Six carry a `WEAK:` caveat in `epistemic`: `1266`, `1274`, `1279`, `1311`, `1319` (classical robotics-mechanics / sensor-physics evidence) and `1494` (AI is the attacker, not the failing component). `1232` and `1337` note that their evidence relies partly on secondary news or law-firm sources.
- `2837` was reclassified from `hypothesis` / `unreviewed` to `chain-step` / `not-applicable`, because it is a neutral chain step rather than a failure claim.
- Appended dated near-duplicate distinction notes to `2257` and `2623` (near-duplicates of `1634`), `2641` (of `1646`) and `1452` (of `1278`), with symmetric `related` links; all four stay `unreviewed`. `result` untouched.
- Across **1,306** rows: **491 `unreviewed` (37.6%)**, **654 `proposed` (50.1%)**, **32 `range-judged` (2.5%)**, **18 `judged` (1.4%)**, **111 `not-applicable` (8.5%)**; **615 (47.1%)** cite an external non-repo URL. Every `unreviewed` row has an empty `source`.

## 2026-12-29 update (documentation and research refresh)

- Brought the reader documentation up to date with the rows added later on 2026-12-29: `3044`-`3051` (Dec 29 Joint-ITQ/Qwen and LittleBit experiments), `3052`-`3057` (underfitting) and `3058`-`3061` (grokking, double descent, GAN mode collapse, XOR). Live counts in `BEGINNERS_GUIDE.md`, `CASUAL_REFERENCE_GUIDE.md`, `EXECUTIVE_SUMMARY.md`, `DOMAIN_BOUNDARIES.md`, `SCHEMA.md`, `views/README.md` and `HOW_TO_READ_A_ROW.md` were refreshed. Several of those pages still said that every `unreviewed` row has an empty `source`; 10 `unreviewed` rows (`3052`-`3061`) now cite papers, so that wording was corrected. `catalog.csv` was not changed.
- `CHANGELOG.md`: commit `8216db9` had accidentally cut off everything after the fifth 2026-12-04 update (about 1,130 lines, from the rest of that update through the 2026-12-29 four-question rescore). The missing text was restored verbatim from the previous commit (`6285d4e`). Entries were added for `8970278` (research scripts), `144c90f` (four-question wording fix) and this refresh.
- Research index: the Files list above now includes `research/joint_itq_qwen_2026-12-29/`, `research/littlebit_qwen_2026-12-29/`, the Domain I and II deep dives and `assessment/`. The two research folder READMEs now summarize the final findings and link the catalog rows they bear on.
- Domain deep dives: appended a dated section to `research/domain_I_deep_dive_2026-12-29.md` for the six later Domain I rows (`3051`, `3052`, `3054`, `3055`, `3056`, `3061`), and a dated note to the Domain II deep dive (no later rows were assigned to Domain II).
- Domain assignment of `3044`-`3061`: I `3051`, `3052`, `3054`, `3055`, `3056`, `3061`; XIII `3044`, `3045`; XVI `3046`; XVII `3049`, `3053`, `3057`, `3058`, `3059`, `3060`; XX `3047`, `3048`, `3050`.
- Across **1,339** rows: **509 `unreviewed` (38.0%)**, **669 `proposed` (50.0%)**, **32 `range-judged` (2.4%)**, **18 `judged` (1.3%)**, **111 `not-applicable` (8.3%)**; **642 (47.9%)** cite an external non-repo URL, 10 of them `unreviewed`.
