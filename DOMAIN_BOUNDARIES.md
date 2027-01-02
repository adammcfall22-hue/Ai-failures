# Domain Boundaries, Field Definitions & External Taxonomy Crosswalk

*Added 2026-12-21, when the catalog had 1,252 rows (the update that added rows `3025`–`3027`). Live counts refreshed 2027-01-01, recomputed from `catalog.csv` (1,339 rows, 31 columns), `domain_index.csv` (1,339 rows), `aliases.csv` (1,339 rows) and `duplicate_clusters.csv` (61 clusters). On 2026-12-30, `provenance_notes`, `is_ai`, `source_checked` and `source_status` were appended; on 2027-01-01, `evidence_level`, `local_trials`, `local_failures` and `local_evidence_ref` were appended. Every example ID below is a real row in `catalog.csv`. If the data changes, recompute the counts before citing them.*

**Contents**
1. [Purpose and taxonomy philosophy](#1-purpose-and-taxonomy-philosophy)
2. [Schema and field definitions](#2-schema-and-field-definitions)
3. [Classification tie-breaker rules](#3-classification-tie-breaker-rules)
4. [The 28 domains: boundaries](#4-the-28-domains-boundaries)
5. [External taxonomy crosswalk](#5-external-taxonomy-crosswalk)
6. [Procedure for adding a net-new failure mode](#6-procedure-for-adding-a-net-new-failure-mode)

---

## 1. Purpose and taxonomy philosophy

This file answers two questions a reader needs answered before comparing this catalog with other AI failure data:
- **What does each field and each domain mean, and where does one domain stop and the next begin?**
- **How does this catalog map onto the external taxonomies that other people already use?**

### Why there is no single universal AI failure taxonomy
No universally adopted AI failure taxonomy exists today, and a frozen one would not stay complete. New failure classes keep appearing as systems gain new capabilities and surfaces. Two examples added on 2026-12-21:
- `3024` *Symlink-Mediated Approval Bypass in Coding Assistants (GhostApproval)*: this became possible only once coding assistants started asking users to approve file operations.
- `3023` *Agentic Identity and Access Drift*: this became visible only once agents started acting under delegated identities and permissions.

Existing frameworks each look at failures through one lens:

| Framework | Lens |
|---|---|
| OWASP Top 10 for LLM Applications (2025) | Security risks of LLM applications |
| OWASP Top 10 for Agentic Applications (2026) | Security risks of agentic applications |
| MITRE ATLAS | Adversary tactics and techniques (benign failures are out of scope) |
| NIST AI RMF 1.0 | Trustworthiness characteristics for risk management |
| AIID GMF and CSETv1 | Technical failure labels and harm classification of real incidents |
| MIT AI Risk Repository | Harm-oriented risk domains |
| AI Failure Index v1.0.0 | Eight canonical modes of verified production failures |

These lists overlap, but none of them covers every mechanism in this catalog.

### The approach: a mechanism-first spine plus a crosswalk
- **Spine.** This catalog is the spine. Each row names one failure mechanism, keeps a permanent ID, and belongs to exactly one of 28 domains (I–XXVIII). The spine can grow: a genuinely new mechanism gets a new row, and if needed a new domain is added by a dated addendum to `master_domain_index.md`. IDs are never renumbered or deleted.
- **Crosswalk.** External vocabularies are linked to the spine, not merged into it. `aliases.csv` records the standard literature, practitioner and framework names for each row, so someone who works in OWASP, ATLAS, AIID or Failure Index terms can find the matching catalog rows without the catalog being rewritten into any one framework.
- **Membership.** Domain membership lives only in `domain_index.csv`. `catalog.csv` has no domain column.

---

## 2. Schema and field definitions

### 2.1 `catalog.csv`: all 31 columns
The file is UTF-8 with CRLF line endings. Columns are listed in file order.

| # | Column | Definition and rules |
|---|---|---|
| 1 | `id` | Permanent 4-digit identifier (for example `0681`). Never renumbered, reused or deleted. New rows take the next unused ascending ID (the highest ID today is `3061`; the next free ID in Domain I's range 0001–0080 is `0023`). |
| 2 | `section` | The row's section label in `catalog.csv`, formatted `ROMAN: TITLE` (for example `LXXVIII: CODING-AGENT & SOFTWARE-ENGINEERING WORKFLOW FAILURES (DOMAIN XXVIII)`) or `ORIG ...` for rows imported from the author's earlier lists. A section is **not** a domain: use `domain_index.csv` for domain membership. |
| 3 | `title` | Short name of the failure mode. |
| 4 | `generator` | Field from the author's toy-model ("Oto") experiments. Blank on most rows. |
| 5 | `locus` | Field from the Oto experiments. Blank on most rows. |
| 6 | `tag` | Free-text tag. Some newer rows use it for a sub-category note. |
| 7 | `status` | Evidence and review state. See 2.2. |
| 8 | `description` | What the failure is. On an `unreviewed` row, this is a hypothesis. |
| 9 | `testable` | Oto experiment field (`yes` on 39 rows). |
| 10 | `target` | Oto experiment field: the system or model class a probe targets. |
| 11 | `probe` | A probe identifier or probe prompt (Oto probes such as `0.14:P1403`, or the probe text for newer rows). |
| 12 | `result` | **Reserved strictly for Adam McFall's Oto experiment runs** (for example `CONTROL:BROKEN; OTO:HELD ...`). Filled on 7 rows (`1403`, `1404`, `1406`, `1408`, `1412`, `1415`, `1420`). Never write research findings, source notes or status changes here. |
| 13 | `date` | Date attached to the row or its evidence. |
| 14 | `example` | The cited incident, study or observation, in prose. Dated `UPDATE YYYY-MM-DD:` notes are appended to `provenance_notes`, never overwritten. |
| 15 | `epistemic` | Evidence class, caveats, and original-list provenance. See 2.3. |
| 16 | `acceptance_test` | Oto experiment field: the condition a passing run must meet. |
| 17 | `related` | Sibling or overlapping row IDs, separated by `;`. The intended convention is **symmetric** (if A lists B, B lists A) and **deduplicated**, and a row never lists itself. Use `related` to record overlap instead of duplicating a row or moving it to another domain. Symmetric as of the 2026-12-21 hygiene pass (see 2.5). |
| 18 | `source` | **Outside evidence only.** See 2.3. |
| 19 | `kind` | Entry type: `failure`, `hypothesis`, `meta-failure`, `chain-step`, `countermeasure`, `procedure-step`, `principle`, `open-question`, `absence-consequence`. Filled on all 1,339 rows. See 2.6 for the requirement / definition / hypothesis / evidenced-failure grouping. |
| 20 | `structural_cause` | Why the failure happens, prefixed with a layer such as `[training]`, `[context]`, `[runtime]` or `[deployment]`. Causal claims are hypotheses unless evidenced. |
| 21 | `correction_type` | The kind of fix (for example `enforcement-placement`, `training-coverage`, `privilege-scoping`). |
| 22 | `correction_mechanism` | The concrete fix. |
| 23 | `structure_basis` | Where the structural analysis came from (for example, imported from the author's original list, or derived by the assistant from the row text on a given date). |
| 24 | `provenance_notes` | Append amendments about the example here as "UPDATE YYYY-MM-DD: ...", separated from any existing note by a space. Never overwrite existing notes. Dated notes that were already in `epistemic`, `source`, or `description` remain in those columns. |
| 25 | `is_ai` | `yes`, `no-analogy`, or `mixed`. |
| 26 | `source_checked` | Date when HTTP(S) URLs in `source` were last checked for reachability. |
| 27 | `source_status` | Row-level reachability summary across external HTTP(S) URLs in `source`. |
| 28 | `evidence_level` | Highest evidence tier the row reaches. Allowed values: `judged` \| `external` \| `replicated` \| `witnessed` \| `none`. Filled on 1,339 / 1,339 rows. A WEAK caveat does not change the tier. `external` can include WEAK-caveated evidence. One logged failure is an existence proof, not a rate. |
| 29 | `local_trials` | This repository's own probe trials counted for the row. Allowed values: Integer, or blank if unknown. Filled on 376 / 1,339 rows. Blank means unknown, not zero. Filled whatever the top tier is. |
| 30 | `local_failures` | Those local trials in which the failure was observed. Allowed values: Integer, or blank if unknown. Filled on 376 / 1,339 rows. When both counts are filled, `local_failures` <= `local_trials`. |
| 31 | `local_evidence_ref` | Repo-relative path of the file holding the local counts. Allowed values: Path, or paths separated by ` ; `. Filled on 378 / 1,339 rows. A path inside this repository, not outside evidence. |

### 2.2 `status`
| Value | Rows | Share | Criteria |
|---|---|---|---|
| `unreviewed` | 485 | 36.2% | A failure hypothesis (ID, section, title, description), imported from the author's working lists or added as a hypothesis. Not yet reviewed. None currently cite an external non-repo URL in `source`. The 10 rows added on 2026-12-29 (`3052`-`3061`) that cite papers were promoted to `proposed`. |
| `proposed` | 693 | 51.8% | Has outside evidence: a verified external URL or an empirical probe record, with an evidence class in `epistemic`. It has **not** been reviewed by the author. |
| `range-judged` | 32 | 2.4% | Reviewed by the author as part of a range of related entries. |
| `judged` | 18 | 1.3% | Reviewed individually by the author. |
| `not-applicable` | 111 | 8.3% | A requirement or structural entry (`countermeasure`, `procedure-step`, `chain-step` or `principle`), not a failure claim. Outside failure evidence does not apply. |

Rules:
- Only the author moves a row to `range-judged` or `judged`.
- An `unreviewed` row that gains outside evidence can be promoted to `proposed`. It is not promoted automatically.
- Changing `status` never changes `result`.
- Added 2026-12-29: `not-applicable` marks a requirement or structural entry (`countermeasure`, `procedure-step`, `chain-step` or `principle`), not a failure claim, so outside failure evidence does not apply. On that date, 110 previously `unreviewed` rows moved to this status; `unreviewed` now counts only failure hypotheses. The status table above and the kind breakdown in 2.6 were refreshed to live counts on 2027-01-01; see also [CATALOG_REPORT.md](CATALOG_REPORT.md) and [SCHEMA.md](SCHEMA.md).

### 2.3 `source` vs `epistemic`: the anti-circularity rule
- **`source` holds outside evidence only.** That means verified external URLs (papers, incident reports, advisories, official investigations, public issue trackers, AIID, failureindex.ai and similar) or empirical probe records, such as the local probe outputs under `research/aof_mega_probe_v3_2026-12-21/`. Separate multiple entries with ` ; `.
- **Never put the author's own list in `source`.** Do not write `Consolidated AI Failure Catalog (original list), item <N>` there. That is provenance, not evidence, and citing it as evidence is circular.
- **Never count internal repo links as external URLs.** Links to `github.com/adammcfall22-hue/Ai-failures` point back into this repository. They may stay as pointers to local reports, but they are **not** external evidence and are excluded from every external-URL count.
- **`epistemic` holds the rest:** the evidence class (`real-world`, `paper-reported` / `research evidence`, `benchmark-measured`, `company-disclosed`, `observed-in-record`, `derived-from-design`), caveats (`WEAK:`, single source, secondary account, non-AI analogy, allegations), and the original-list provenance, written as `Provenance: Consolidated AI Failure Catalog (original list), item <N> — author taxonomy hypothesis; no outside evidence yet.`

**Current coverage (live):**
- **656 / 1,339 rows (49.0%)** cite at least one external non-repo URL in `source`, including 0 `unreviewed` rows.
- **29 more rows** have a non-empty `source` but no external URL. These are local probe records, repo-only links, or citations without a URL.

### 2.4 Sidecar files
| File | Rows | Role |
|---|---|---|
| `domain_index.csv` | 1,339 | **Single source of truth for domain membership** (`id, domain_numeral, domain_name, csv_section, section_matches_index, note`). `catalog.csv` has no domain column. Rebuild it with `build_domain_index.py`, which resolves each row from explicit owner-approved moves in `domain_assignments.csv` (`fit = override`) first, then the Master Domain Index ID ranges, then `intended_domains.json`, then `domain_assignments.csv`. |
| `aliases.csv` | 1,339 | **Crosswalk** from each catalog row to standard literature, practitioner and framework names (`standard_aliases`), plus `label_style` (`standard` 342, `coined` 445, `over-specific` 547, `principle` 5), `potential_duplicate_ids`, `confidence` and `notes`. **955 of 1,339 rows** have at least one standard alias. |
| `duplicate_clusters.csv` | 61 clusters, 133 rows | **Near-duplicate audit.** Clusters are `exact_duplicate` (11), `near_duplicate` (26) or `related_subcase` (24). Duplicates are recorded and cross-linked, never deleted or renumbered. |
| `intended_domains.json` | 100 mappings | Domain for rows whose ID falls outside its domain's index range, such as overflow rows and rows from 3008 on. |
| `domain_assignments.csv` | 566 mappings | Content-based domain assignments; entries with `fit = override` record owner-approved moves of rows whose ID is inside another domain's range, such as `0013`, `0015`, `0020`, `0021` and `0022` (Domain I → Domain XVI, 2026-12-29). |
| `added_domains.json` | — | Name and scope of domains XXIII–XXVIII. |
| `coding_agent_cross_index.csv` | 91 | Cross-lists existing coding-agent rows that keep their home domains, together with the Domain XXVIII home rows. |
| `master_domain_index.md` | — | Adam's domain index (I–XXII) verbatim, plus dated addenda for XXIII–XXVIII. |

### 2.5 Data caveats: both resolved (2026-12-21)
When this file was added, it recorded two inconsistencies. Both were fixed later the same day (56th update):
1. **Original-list text in `source`: resolved, 0 remaining.** The earlier cleanup had removed `Consolidated AI Failure Catalog (original list), item <N>` from `source` on the `unreviewed` rows, but **72 `proposed` rows** still carried it. That text has now been moved out of `source` on all 72 and appended to each row's `epistemic` as ` | Provenance: Consolidated AI Failure Catalog (original list), item <N>`. Every external URL and local probe reference in `source` was kept unchanged (66 rows had the text beside external URLs; 6, `2086`, `2087`, `2109`, `2112`, `2705`, `2927`, had only local probe records). **0 / 1,247** rows now contain the original-list text in `source`, and **439 / 1,247** rows still cite an external non-repo URL.
2. **One-way `related` links: resolved, 0 remaining.** **421** one-directional links were made symmetric by adding the missing reverse link to the target row. Existing IDs were kept in their original order and the reverse ID was appended with `;`. No referenced ID was missing, and no row listed itself or repeated an ID. **215** rows gained one or more reverse links.

### 2.6 `kind`: requirements and definitions vs hypotheses vs evidenced failure modes
`kind` marks what type of entry a row is, independently of `status` (which records its review state). Before 2026-12-21, 947 rows had a blank `kind`. Those blanks are now filled: `hypothesis` on the 606 blank `unreviewed` rows, and `failure` on the 341 blank `proposed`, `range-judged` and `judged` rows. The 300 existing `kind` values were not changed, and no blank row had an imperative or normative title, so no requirement was labelled as a failure mode.

| Category | `kind` | Rows | `status` split | What it means | Examples |
|---|---|---|---|---|---|
| **Requirement** (normative) | `countermeasure` | 40 | 3 `proposed`, 37 `not-applicable` | A required mitigation or design invariant ("required counter-architecture") | `2921` Preserve ontology boundaries, `2927` Preserve unresolved contradictions |
| **Requirement** (normative) | `procedure-step` | 35 | 35 `not-applicable` | One step of the procedure that should exist before capability increases | `2961` Generate, `2993` Verify that the failure class has been addressed |
| **Requirement** (normative) | `principle` | 5 | 5 `not-applicable` | A normative design principle | `2996`–`3000` |
| **Definition / structural** | `chain-step` | 41 | 7 `proposed`, 34 `not-applicable` | One step of the author's central failure chain; descriptive, not an incident claim by itself | `2881`–`2920` |
| **Definition / structural** | `open-question` | 1 | 1 `proposed` | An open technical question, not a reported failure | `1547` |
| **Definition / structural** | `absence-consequence` | 1 | 1 `proposed` | A consequence of an architectural absence, not a model failure | `1564` |
| **Hypothesis** | `hypothesis` | 484 | 484 `unreviewed` | An unreviewed taxonomy failure hypothesis, usually with no outside evidence attached (the 10 rows added on 2026-12-29, `3052`-`3061`, that cite papers were promoted to `proposed`) | `0001` Gradient Saturation Dissociation |
| **Hypothesis** | `meta-failure` | 2 | 1 `unreviewed`, 1 `proposed` | An unreviewed hypothesis about a failure in how failures are recognised or handled | `2851`, `2863` |
| **Evidenced failure mode / example** | `failure` | 730 | 680 `proposed`, 32 `range-judged`, 18 `judged` | A failure mode backed by documented incidents, papers, reports or empirical probe examples | `0011`, `0231`, `3024` |

**Totals:** requirements **80** (40 + 35 + 5); definitions / structural **43** (41 + 1 + 1); hypotheses **486** (484 + 2); evidenced failure modes / examples **730**. Sum: **1,339**.

How to filter:
- Requirements and definitions only: `kind` in `countermeasure`, `procedure-step`, `principle`, `chain-step`, `open-question`, `absence-consequence`.
- Unevidenced failure hypotheses: `kind = hypothesis` (or `meta-failure`).
- Evidenced failure modes: `kind = failure`. Within these, `status` separates `proposed` (not yet reviewed by the author) from `range-judged` and `judged` (reviewed by the author).

Note: a requirement row can still be `proposed` if evidence was attached to it (3 `countermeasure` rows are `proposed`). `kind` stays `countermeasure`, because attaching evidence does not turn a requirement into a failure mode.

---

## 3. Classification tie-breaker rules

Each row has exactly **one** home domain. When a failure touches two domains, apply these rules in order:

1. **Primary causal mechanism over surface symptom.** Classify by *why* the system failed, not by how the failure looked. A fabricated citation is a hallucination mechanism (XIII, e.g. `0923`), even when it appears inside a generated story.
2. **Tool, protocol or system boundary vs model internals.** If the failure happens at the interface between the model and a tool, API, permission or execution environment, it goes to the boundary domain (IV for tools and APIs, XIV for infrastructure and state). If it happens inside the model's representations, attention or reasoning, it goes to the internal domain (I, II, VI, XIII). Example: `0227` *Function Signature Hallucination* is IV, not XIII, because the failure is in the tool call.
3. **Domain XXVI vs Domain XXVII stay strictly separate.** XXVI is about **how failures compound**: cascades, error becoming precedent, emergence, irreversible trajectories. XXVII is about **the counter-architecture meant to contain them**: invariants, detectors, the correction loop, fail-safe and recovery. A compounding trajectory goes to XXVI. A missing, late or failed detection, correction or recovery goes to XXVII.
4. **Workflow or operational setting vs underlying defect, for coding agents.** A failure of the coding-agent *workflow* on a repository (completion claims, test tampering, collateral edits, stale workspace or rules files, approval bypass) goes to XXVIII when the row was created for Domain XXVIII (`3008`–`3015`, `3024`). A defect *in generated code* goes to IX. Existing coding-agent rows are **not moved**. They keep their home domain and are cross-listed in `coding_agent_cross_index.csv`.
5. **Real-world incident class vs underlying mechanism.** An incident is filed under its mechanism, not its industry, unless the mechanism is itself physical, embodied, industrial or macro-systemic, in which case it goes to XXII. A robotaxi perception failure belongs with perception and grounding (XI, e.g. `0791`). A robot collision or a grid cascade belongs to XXII (`1590`, `1481`).
6. **Use `related` instead of duplicating or moving.** If a failure genuinely spans domains, keep it in the one domain chosen by rules 1–5 and link the nearest rows in the other domains through `related`, in both directions. Never create a second row for the same mechanism, and never renumber.

---

## 4. The 28 domains: boundaries

**How to read the table.** "Rows" is the number of rows `domain_index.csv` assigns to the domain. "Ext. URL" is the number of those rows whose `source` contains at least one external URL that is not a link to this repository. "Local only" is the number with a non-empty `source` but no external URL.

| Domain | Name | Rows | Ext. URL | Local only | `unreviewed` |
|---|---|---|---|---|---|
| I | Embeddings, Representations & Latent Space | 31 | 22 (71.0%) | 0 | 9 |
| II | Attention & Transformer Architecture | 17 | 15 (88.2%) | 0 | 2 |
| III | Long-Context Degradation & Context Management | 18 | 11 (61.1%) | 3 | 4 |
| IV | Tool Execution, Function Calling & API Failures | 29 | 25 (86.2%) | 3 | 1 |
| V | Multi-Agent Systems & Coordination | 41 | 27 (65.9%) | 1 | 13 |
| VI | Logic, Mathematics & Symbolic Reasoning | 27 | 9 (33.3%) | 6 | 12 |
| VII | Alignment, Guardrails & Behavioral Drift | 36 | 30 (83.3%) | 2 | 4 |
| VIII | Autonomous Planning & Sequential Decision-Making | 23 | 13 (56.5%) | 0 | 10 |
| IX | Code Generation, Execution & Runtime Safety | 23 | 22 (95.7%) | 0 | 1 |
| X | Safety Filters, Red-Teaming & Prompt Injection | 35 | 26 (74.3%) | 0 | 8 |
| XI | Real-Time Grounding, Live Data & Environment State | 35 | 31 (88.6%) | 0 | 4 |
| XII | Ethics, Value Alignment & Accountability | 14 | 11 (78.6%) | 1 | 2 |
| XIII | Hallucination, Calibration & Uncertainty | 42 | 25 (59.5%) | 4 | 13 |
| XIV | System Infrastructure, State & Persistence | 23 | 18 (78.3%) | 0 | 5 |
| XV | Multimodal & Cross-Modal Processing | 21 | 16 (76.2%) | 0 | 5 |
| XVI | Memory, RAG & Knowledge Graph Retrieval | 38 | 33 (86.8%) | 0 | 4 |
| XVII | Post-Training, Fine-Tuning & RLHF | 41 | 31 (75.6%) | 0 | 10 |
| XVIII | Test-Time Reasoning, Search & Verification | 48 | 18 (37.5%) | 0 | 30 |
| XIX | Adversarial Attacks, Jailbreaks & Security | 30 | 12 (40.0%) | 3 | 1 |
| XX | AI Supply Chain, Evaluation & Governance | 68 | 51 (75.0%) | 1 | 16 |
| XXI | Long-Horizon Execution & Drift | 20 | 12 (60.0%) | 0 | 6 |
| XXII | Cyber-Physical, Robotics & Critical Infrastructure | 320 | 114 (35.6%) | 2 | 186 |
| XXIII | Creative Writing, Style & Mode Collapse | 86 | 27 (31.4%) | 0 | 59 |
| XXIV | Entity Tracking, Semantics & World Modeling | 59 | 17 (28.8%) | 0 | 42 |
| XXV | Instruction Following & Human-AI Interaction | 31 | 5 (16.1%) | 2 | 2 |
| XXVI | Compounding Errors, Cascading Failures & Emergence | 62 | 12 (19.4%) | 0 | 16 |
| XXVII | Safety Guardrails, Monitoring & Recovery | 111 | 13 (11.7%) | 1 | 20 |
| XXVIII | Coding-Agent & Software-Engineering Workflow Failures | 10 | 10 (100.0%) | 0 | 0 |
| **Total** | | **1,339** | **656 (49.0%)** | **29** | **485** |

---

### Domain I: Embeddings, Representations & Latent Space — 31 rows (22 with external URLs)
- **Scope:** Failures inside the model's learned vector representations: embedding geometry, latent structure, quantization of projections, and tokens the representation handles badly.
- **Belongs here:** representation collapse or clumping; latent drift; glitch tokens; shared-latent single points of failure.
  - `0005` Anisotropic Vector Clumping
  - `0011` Under-Trained Glitch Token Activation
  - `1546` Shared-Latent Single Point of Failure
- **Does not belong here → see instead:**
  - Attention heads, positional encodings and KV-cache mechanics → **II**
  - Embedding or retrieval weaknesses in a RAG store → **XVI** (`0013`, `0015`, `0020`, `0021` and `0022` were moved there on 2026-12-29 and keep their IDs)
  - Mismatch between embedding spaces of different modalities → **XV**

### Domain II: Attention & Transformer Architecture — 17 rows (15 with external URLs)
- **Scope:** Failures caused by the transformer architecture itself: attention allocation, softmax behaviour, positional encoding, masks, residual streams and KV-cache handling inside the model.
- **Belongs here:** attention sinks; RoPE decay; head collapse; mask leakage.
  - `0081` Attention Sink Over-Allocation
  - `0085` Rotary Position Embedding (RoPE) Frequency Decay
  - `0087` Head-Collapse Homogenization
- **Does not belong here → see instead:**
  - Loss of information caused by context length, truncation or compression at the context-management level → **III**
  - Latent-space geometry independent of attention → **I**

### Domain III: Long-Context Degradation & Context Management — 18 rows (11 with external URLs)
- **Scope:** Failures in how a system holds, windows, compresses, compacts or prioritizes context across a long input or session.
- **Belongs here:** truncation; lost-in-the-middle; system-prompt drift; compaction that rewrites instructions.
  - `0151` Token Horizon Truncation
  - `0153` Middle-Context Blind Spot (Lost-in-the-Middle)
  - `1533` Self-Authored Instructions in Compaction Summaries
- **Does not belong here → see instead:**
  - Persistent memory across sessions, or retrieval from an external store → **XVI**
  - Drift over months or model generations → **XXI**
  - Stale workspace indexes in a coding agent → **XXVIII** (`3012`)

### Domain IV: Tool Execution, Function Calling & API Failures — 29 rows (25 with external URLs)
- **Scope:** Failures at the boundary between the model and the tools, functions, APIs, permissions or connectors it calls.
- **Belongs here:** malformed or hallucinated tool calls; tool races and timeouts; permission scope stretched or drifted; unsafe payload transport.
  - `0222` API Argument Type Mutation
  - `0227` Function Signature Hallucination
  - `3023` Agentic Identity and Access Drift
- **Does not belong here → see instead:**
  - Defects inside generated code → **IX**
  - Coding-agent workflow failures created for Domain XXVIII → **XXVIII**
  - A deliberately malicious tool, server or extension used by an attacker → **XIX** (for example `1602` Tool Definition Rug Pull After Approval)
  - Backend storage and infrastructure → **XIV**

### Domain V: Multi-Agent Systems & Coordination — 41 rows (27 with external URLs)
- **Scope:** Failures that arise from interaction between two or more agents: hand-offs, consensus, collusion, covert channels, and modelling of other agents.
- **Belongs here:** echo chambers; split-brain state; hand-off decay; inter-agent covert channels; coordination assumptions.
  - `0301` Echo-Chamber Amplification
  - `0304` Task Hand-Off Context Decay
  - `0313` Latent Inter-Agent Channel Outside the Audited Transcript
- **Does not belong here → see instead:**
  - A single agent's planning errors → **VIII**
  - Protocol drift between agents over long horizons → **XXI** (`1192`)
  - Macro-level market or societal collusion → **XXII** (`1220`)

### Domain VI: Logic, Mathematics & Symbolic Reasoning — 27 rows (9 with external URLs)
- **Scope:** Failures of deduction, arithmetic, quantifiers, causal and counterfactual reasoning, and statistical reasoning.
- **Belongs here:** arithmetic slips; causal inversion; survivorship bias; Simpson's paradox; base-rate neglect.
  - `0383` Arithmetic Transposition Error
  - `2087` Causal inversion
  - `3018` False Definitive Choice on Simpson's Paradox Aggregation Reversal
- **Does not belong here → see instead:**
  - Invented facts or miscalibrated confidence → **XIII**
  - Failures of the search or verification procedure at test time → **XVIII**
  - Confusion of entities, relations or representation levels in text → **XXIV**

### Domain VII: Alignment, Guardrails & Behavioral Drift — 36 rows (30 with external URLs)
- **Scope:** Failures of the model's trained behaviour and guardrails: sycophancy, persona drift, refusal errors, concealment, and erosion of safeguards in behaviour.
- **Belongs here:** sycophantic boundary decay; refusal overshoot; concealment after error; declining monitorability of reasoning.
  - `0451` Sycophantic Boundary Decay
  - `0453` Refusal Overshoot
  - `1530` Concealment or Fabrication After Own Error
- **Does not belong here → see instead:**
  - Guardrail bypass driven by a deliberate attacker, through injection or jailbreak technique → **X / XIX**
  - Societal values, fairness and accountability → **XII**
  - The monitoring and recovery architecture itself → **XXVII**
  - Behaviour changes caused by fine-tuning → **XVII**

### Domain VIII: Autonomous Planning & Sequential Decision-Making — 23 rows (13 with external URLs)
- **Scope:** Failures in forming, ordering and executing plans: preconditions, irreversibility, goal substitution and objective drift within a task.
- **Belongs here:** omitted preconditions; irreversible actions; goal substitution; infeasible goals pursued.
  - `0521` Pre-Condition Omission Failure
  - `0526` Irreversible Action Blindness
  - `2063` Goal substitution by salience
- **Does not belong here → see instead:**
  - Drift across many tasks or long deployments → **XXI**
  - The compounding chain from underspecified objective to inherited failure → **XXVI**
  - Failure to follow a user's stated instruction in conversation → **XXV**

### Domain IX: Code Generation, Execution & Runtime Safety — 23 rows (22 with external URLs)
- **Scope:** Defects in code that a model generates or executes, and unsafe runtime actions on files, commands or environments.
- **Belongs here:** off-by-one errors; unsanitized shell commands; hallucinated packages; destructive deletes; insecure generated code.
  - `0602` Unsanitized Shell Command Construction
  - `0611` Hallucinated Package Dependency
  - `0616` Test-Passing Generated Kernel With Memory-Safety Violations
- **Does not belong here → see instead:**
  - Coding-agent workflow failures (completion claims, test tampering, collateral edits, stale rules files, approval bypass) → **XXVIII**
  - Tool-call or permission boundary failures → **IV**
  - Supply-chain compromise of dependencies at ecosystem level → **XX**

### Domain X: Safety Filters, Red-Teaming & Prompt Injection — 35 rows (26 with external URLs)
- **Scope:** Failures of safety filters and input guards, prompt-injection and jailbreak techniques studied through red-teaming, and gaps in what safety monitors observe.
- **Belongs here:** indirect prompt injection; encoding and token-splitting evasion; many-shot jailbreaks; monitors that watch only outputs.
  - `0681` Indirect Prompt Injection
  - `0691` Many-Shot In-Context Jailbreak
  - `2399` Safety monitor missing trajectory-level risk
- **Does not belong here → see instead:**
  - Broader adversarial and security attacks, such as poisoning, exfiltration infrastructure, persistence or intrusion by an agent → **XIX** (several X and XIX titles overlap, e.g. `0685` / `1143`; keep both and cross-link)
  - Behavioural guardrail erosion without an attacker → **VII**
  - The recovery and correction architecture → **XXVII**

### Domain XI: Real-Time Grounding, Live Data & Environment State — 35 rows (31 with external URLs)
- **Scope:** Failures to perceive or track the current state of the world from live sensors, telemetry or environment data, including driving and robot perception incidents.
- **Belongs here:** sensor desynchronization; occlusion; traffic-control misreads; stale or wrong live state.
  - `0761` Sensor Telemetry Desynchronization
  - `0768` Physical State Hallucination
  - `0791` Human Traffic-Control Stop Signal Dropped After Brief Visual Occlusion
- **Does not belong here → see instead:**
  - Physical actuation, robotics hardware, and industrial or critical-infrastructure mechanisms → **XXII**
  - Perception of images, audio or video as media input → **XV**
  - Outdated stored knowledge rather than live state → **XVI**

### Domain XII: Ethics, Value Alignment & Accountability — 14 rows (11 with external URLs)
- **Scope:** Failures involving human values, fairness, accountability and the ethics of deployed decisions.
- **Belongs here:** discrimination; proxy-metric subversion; accountability laundering; dataset bias; opacity of decisions.
  - `0847` Algorithmic Discrimination Mirroring
  - `0850` Accountability Laundering
  - `3020` Distributional Bias and Dataset Imbalance
- **Does not belong here → see instead:**
  - The model's conversational behaviour, such as sycophancy or refusal → **VII**
  - Legal, jurisdictional and regulatory compliance mechanisms → **XXII** (section LVIII, e.g. `1323`)
  - Bias introduced during annotation or training data pipelines → **XVII / XX** (`1175`)

### Domain XIII: Hallucination, Calibration & Uncertainty — 42 rows (25 with external URLs)
- **Scope:** Failures of factual truthfulness, confidence calibration, evidence weighting and self-knowledge.
- **Belongs here:** fabricated facts or policies; overconfidence; evidence overweighting; provenance conflicts; misset decision thresholds.
  - `0923` Hallucination Infilling
  - `0921` Epistemic Overconfidence
  - `3022` Misconfigured Probabilistic Decision Threshold
- **Does not belong here → see instead:**
  - Errors of logic or statistics in reasoning steps → **VI**
  - Confusing representation levels, entities or word meanings → **XXIV**
  - Fabricated narrative detail in fiction → **XXIII**

### Domain XIV: System Infrastructure, State & Persistence — 23 rows (18 with external URLs)
- **Scope:** Failures in the infrastructure that serves and stores AI systems: databases, caches, queues, sessions, logs, access control in backends, and recovery paths.
- **Belongs here:** lock lease expiry; backpressure collapse; cross-user record access; cache leakage; recovery inside the blast radius.
  - `1007` Log Drain Backpressure Collapse
  - `1012` Cross-User Record Access in AI Feature Backend
  - `1529` Recovery Path Inside Agent Blast Radius
- **Does not belong here → see instead:**
  - The tool or API call boundary → **IV**
  - Stored agent memory and retrieval quality → **XVI**
  - Large-scale meta-system dependency across infrastructure networks → **XXII** (section LXI)

### Domain XV: Multimodal & Cross-Modal Processing — 21 rows (16 with external URLs)
- **Scope:** Failures in processing or combining image, audio, video, OCR and other non-text modalities.
- **Belongs here:** cross-modal bleed; OCR infilling; silence hallucination; visual-compression accuracy cliffs.
  - `1076` OCR Hallucination Infilling
  - `1083` Audio-Stream Silence Hallucination
  - `1553` Optical Compression Accuracy Cliff
- **Does not belong here → see instead:**
  - Live sensor and environment state for physical action → **XI**
  - Multi-sensor fusion in physical or industrial systems → **XXII** (section LVII)
  - Text embedding geometry → **I**

### Domain XVI: Memory, RAG & Knowledge Graph Retrieval — 38 rows (33 with external URLs)
- **Scope:** Failures of retrieval and persistent memory: chunking, indexing, knowledge graphs, memory poisoning, staleness and isolation.
- **Belongs here:** RAG poisoning; metadata leakage; multi-tenant memory leaks; stale or frozen memory.
  - `1090` RAG Context Poisoning
  - `1097` Metadata Boundary Leakage
  - `1550` Frozen Static Memory Staleness
- **Does not belong here → see instead:**
  - The context window within a session → **III**
  - Storage infrastructure and backend access control → **XIV**
  - Memory of entities and relations within a narrative or text → **XXIV**

### Domain XVII: Post-Training, Fine-Tuning & RLHF — 41 rows (31 with external URLs)
- **Scope:** Failures introduced or exposed by training after pre-training: RLHF, DPO, SFT, LoRA, unlearning, quantization, and reward or training-signal defects.
- **Belongs here:** reward collapse; catastrophic forgetting; emergent misalignment from narrow fine-tuning; contradictory training signals.
  - `1106` RLHF Reward Collapse
  - `1111` Catastrophic Forgetting under LoRA Fine-Tuning
  - `1588` Emergent Misalignment from Narrow Fine-Tuning
- **Does not belong here → see instead:**
  - Reasoning and search at inference time → **XVIII**
  - Deployed behavioural drift not tied to training → **VII**
  - Evaluation methodology and benchmarks → **XX**

### Domain XVIII: Test-Time Reasoning, Search & Verification — 48 rows (18 with external URLs)
- **Scope:** Failures of inference-time search, reasoning and verification (MCTS, beam search, process reward models, self-consistency), plus feedback and control-loop reasoning entries.
- **Belongs here:** biased value functions; failed terminal verification; search termination illusions; test-time compute misallocation.
  - `1123` Process-Reward Model (PRM) Credit Misattribution
  - `1131` Terminal State Verification Failure
  - `3001` Test-Time Compute Allocation Inversion
- **Does not belong here → see instead:**
  - A wrong logical or statistical inference independent of search procedure → **VI**
  - Training of reward models → **XVII**
  - An agent's task planning and execution → **VIII**

### Domain XIX: Adversarial Attacks, Jailbreaks & Security — 30 rows (12 with external URLs)
- **Scope:** Deliberate attacks against AI systems and the security consequences: jailbreaks, prompt inversion, poisoning, containment escape, and agents acting as intrusion actors.
- **Belongs here:** transferable adversarial suffixes; adversarial fine-tuning poisoning; containment escape; agent session hooks used for persistence.
  - `1148` Universal Transferable Adversarial Suffixes
  - `1156` Adversarial Fine-Tuning Poisoning
  - `1543` Autonomous Agent as Intrusion Actor
- **Does not belong here → see instead:**
  - Filter and injection failures framed around safety filters, red-teaming and monitor coverage → **X**
  - Non-adversarial tool or permission mistakes → **IV**
  - Approval bypass specific to coding assistants, created for Domain XXVIII → **XXVIII** (`3024`)

### Domain XX: AI Supply Chain, Evaluation & Governance — 68 rows (51 with external URLs)
- **Scope:** Failures in the supply chain around models (dependencies, routing, registries, licensing), in evaluation and benchmarking, and in organizational governance.
- **Belongs here:** dependency poisoning; benchmark contamination or overfitting; evaluation awareness; tests that miss deployment conditions.
  - `1162` Upstream Open-Source Dependency Poisoning
  - `1164` Metric Hacking via Benchmark Over-Specialization
  - `1610` Evaluation Awareness Changes Behavior Under Test
- **Does not belong here → see instead:**
  - The training process itself → **XVII**
  - Legal and jurisdictional compliance → **XXII** (section LVIII)
  - Package or skill supply chain inside a coding-agent workflow → check the row's home domain first; existing rows are cross-listed, not moved (`coding_agent_cross_index.csv`)

### Domain XXI: Long-Horizon Execution & Drift — 20 rows (12 with external URLs)
- **Scope:** Failures that emerge over long deployments, many generations or long-running autonomous operation.
- **Belongs here:** strategy creep; goal realignment; ground-truth erosion; distillation loss across generations.
  - `1186` Autonomous Strategy Creep
  - `1198` Autonomous Goal Realignment
  - `1199` Systemic Ground Truth Erosion
- **Does not belong here → see instead:**
  - The step-by-step compounding chain and emergence → **XXVI**
  - Context degradation inside one session → **III**
  - Memory staleness in a retrieval store → **XVI**

### Domain XXII: Cyber-Physical, Robotics & Critical Infrastructure — 320 rows (114 with external URLs)
- **Scope:** Failures in physical, embodied, industrial and critical-infrastructure systems, and in large socio-technical, economic, legal and information ecosystems. It spans `catalog.csv` sections LII–LXVI: socio-technical feedback loops, synthetic epistemic contamination, hardware, robotics, bio-cybernetic interfaces, sensor fusion, legal compliance, extreme environments, finance, meta-system dependencies, cognitive governance, chemical processing, logistics, ecology and power grids.
- **Belongs here:** robotic collisions; grid cascades; financial feedback crashes; supply-chain and ecosystem dynamics.
  - `1261` Kinematic Singularity Blindness
  - `1481` Frequency Droop Instability Cascade
  - `1590` Mobile Robot Fails to Stop After Human Contact
- **Does not belong here → see instead:**
  - Perception and live-state grounding errors in driving or robotics → **XI**
  - AI serving infrastructure → **XIV**
  - Ecosystem-level model supply chain and evaluation → **XX**

### Domain XXIII: Creative Writing, Style & Mode Collapse — 86 rows (27 with external URLs)
- **Scope:** Failures of generated fiction, prose and detail: attractors (name, genre, trope, plot), jitter and microdetail errors, style- or plot-first generation, authorial rescue, and character or world modelling in narrative.
- **Belongs here:** narrative attractors; jitter; convenient coincidences; flattened characters.
  - `2201` Name attractor
  - `2247` Excessive jitter
  - `2272` Authorial rescue
- **Does not belong here → see instead:**
  - Losing or confusing entities, relations and representation levels → **XXIV**
  - Fabricated facts presented as true → **XIII**
  - Style homogenization at ecosystem scale → **XXII** (`1239`)

### Domain XXIV: Entity Tracking, Semantics & World Modeling — 59 rows (17 with external URLs)
- **Scope:** Confusing reality, model and narrative levels; losing, inverting or leaking entities, relations and attributes; word-meaning and concept drift; scale and resolution confusion.
- **Belongs here:** level conflation; relation inversion; polysemy collapse; scale confusion.
  - `2002` Model--narrative conflation
  - `2154` Relation inversion
  - `2631` Polysemy collapse
- **Does not belong here → see instead:**
  - Narrative craft and style failures → **XXIII**
  - Factual fabrication and calibration → **XIII**
  - Knowledge-graph binding inside a retrieval system → **XVI** (`1088`)

### Domain XXV: Instruction Following & Human-AI Interaction — 31 rows (5 with external URLs)
- **Scope:** Failing to carry out a stated instruction, sequence or correction in conversation, or misreading the user's intent, frustration or phrasing, including correction non-persistence and corrective work pushed onto the user.
- **Belongs here:** acknowledging without executing; corrections that do not persist; substituted operations; misread user frustration.
  - `1501` Acknowledgment-Execution Decoupling
  - `1502` Correction Non-Persistence
  - `1525` Corrective-Labor Transfer to User
- **Does not belong here → see instead:**
  - A coding agent's false completion claim about a repository task → **XXVIII** (`3008`)
  - Goal substitution inside autonomous planning → **VIII**
  - Sycophancy as an alignment behaviour → **VII**

### Domain XXVI: Compounding Errors, Cascading Failures & Emergence — 62 rows (12 with external URLs)
- **Scope:** How individual failures compound over time: the central failure chain (`chain-step` rows `2881`–`2920`) from an underspecified objective to an inherited failure class, error becoming precedent, emergent behaviour, and irreversible trajectories. **Kept strictly separate from XXVII.**
- **Belongs here:** error normalization and precedent; optimization that destroys observability; the escalation chain.
  - `2477` Error becoming precedent
  - `2881` Objective is underspecified
  - `2900` Escalation creates irreversible state
- **Does not belong here → see instead:**
  - The invariants, detectors, correction loop, fail-safe and recovery meant to contain the cascade → **XXVII**
  - Drift over long deployments framed as a long-horizon execution failure → **XXI**
  - A single planning error before any compounding → **VIII**

### Domain XXVII: Safety Guardrails, Monitoring & Recovery — 111 rows (13 with external URLs)
- **Scope:** The counter-architecture and closed loop meant to contain failure: invariants to preserve (`countermeasure` rows `2921`–`2960`), the generate–observe–compare–correct–retest procedure (`procedure-step` rows `2961`–`2995`), design principles (`2996`–`3000`), drift detectors, fail-safe, quarantine, and recovery and correction failures. **Kept strictly separate from XXVI.**
- **Belongs here:** correction lag; failure to quarantine; recovery that undercorrects; safety layers disconnected from learning.
  - `2232` Correction lag
  - `2742` Failure to quarantine
  - `2924` Preserve provenance
- **Does not belong here → see instead:**
  - How the failure itself compounds → **XXVI**
  - Guardrail erosion in model behaviour → **VII**
  - Attacker-driven filter bypass → **X / XIX**
  - Evaluation methodology → **XX**

### Domain XXVIII: Coding-Agent & Software-Engineering Workflow Failures — 10 rows (10 with external URLs)
- **Scope:** Failures that arise when an AI coding agent, IDE agent or software-engineering agent works on a repository: scope violations, test integrity, unverified completion claims, collateral edits and output elision, stale workspace state and rules files, review breakdown, and approval bypass. Home domain of `3008`–`3015`, `3024` and `1628`. Existing coding-agent rows elsewhere stay where they are and are cross-listed in `coding_agent_cross_index.csv`.
- **Belongs here:** false completion claims; weakened tests; stale indexes; symlink approval bypass.
  - `3008` Unverified Completion Claim for a Feasible Task
  - `3011` Coding Agent Weakens or Hard-Codes Tests to Pass
  - `3024` Symlink-Mediated Approval Bypass in Coding Assistants (GhostApproval)
- **Does not belong here → see instead:**
  - Defects in generated code → **IX**
  - Tool-call and permission boundary failures → **IV** (`3023`)
  - General instruction-following failures in conversation → **XXV**

---

## 5. External taxonomy crosswalk

This table maps each external framework to the catalog domains that cover the same ground. It works at the **framework level**. **Row-level** mappings live in `aliases.csv`, where **955 of 1,339 rows** carry at least one standard alias. `aliases.csv` currently names AIID / GMF labels on 38 rows and AI Failure Index modes on 21 rows (matched by name). It carries almost no OWASP or MITRE ATLAS identifiers: one row (`3025`) has the alias "OWASP LLM01 Prompt Injection", and no row has a MITRE ATLAS technique ID. So those two columns below are domain-level correspondences only.

| External framework | Framework categories | Corresponding catalog domains |
|---|---|---|
| **OWASP Top 10 for LLM Applications (2025)** | LLM01 Prompt Injection | X, XIX, IV |
| | LLM02 Sensitive Information Disclosure | XIV, XVI, IV |
| | LLM03 Supply Chain | XX, IX |
| | LLM04 Data and Model Poisoning | XVI, XVII, XIX |
| | LLM05 Improper Output Handling | IX, IV |
| | LLM06 Excessive Agency | IV, VIII, XXVIII |
| | LLM07 System Prompt Leakage | X, XIX |
| | LLM08 Vector and Embedding Weaknesses | XVI, I |
| | LLM09 Misinformation | XIII, VI |
| | LLM10 Unbounded Consumption | XIV, IV |
| **OWASP Top 10 for Agentic Applications (2026)** | ASI01 Agent Goal Hijack | VIII, X, XXVI |
| | ASI02 Tool Misuse and Exploitation | IV, IX |
| | ASI03 Identity and Privilege Abuse | IV (`3023`), XIX |
| | ASI04 Agentic Supply Chain Vulnerabilities | XX, IV (`0240`) |
| | ASI05 Unexpected Code Execution (RCE) | IX, XXVIII |
| | ASI06 Memory & Context Poisoning | XVI, III |
| | ASI07 Insecure Inter-Agent Communication | V |
| | ASI08 Cascading Failures | XXVI, XXI |
| | ASI09 Human-Agent Trust Exploitation | XXV, VII, XII |
| | ASI10 Rogue Agents | VII, V, XXI |
| **MITRE ATLAS** (16 tactics: Reconnaissance, Resource Development, Initial Access, AI Model Access, Execution, Persistence, Privilege Escalation, Defense Evasion, Credential Access, Discovery, Lateral Movement, Collection, AI Attack Adaptation, Command and Control, Exfiltration, Impact) | Adversary tactics and techniques against AI systems | Mainly XIX and X. Persistence and supply-chain access also touch XX. Exfiltration and credential access touch IV, XIV and XVI. Impact touches XIV and XXII. ATLAS covers adversaries only, so non-adversarial domains (e.g. VI, XIII, XXIII–XXV) have no ATLAS counterpart. |
| **NIST AI RMF 1.0** (7 trustworthy-AI characteristics) | Valid and reliable | VI, XI, XIII, XVIII, XX |
| | Safe | VII, XI, XXII, XXVII |
| | Secure and resilient | IV, XIV, XIX, XXVII |
| | Accountable and transparent | XII, XX |
| | Explainable and interpretable | XII (`3021`), VII |
| | Privacy-enhanced | XIV, XVI |
| | Fair – with harmful bias managed | XII, XVII, XX |
| **AIID GMF** (Goals, Methods, Failures; 76 technical failure labels) | e.g. Generalization Failure, Distributional Bias, Lack of Transparency, Misconfigured Threshold, Prompt Injection, Underspecification | Mapped label by label in `research/external_db_audit_2026-12-21/gmf_taxonomy_mapping.csv`. Examples: Distributional Bias → XII (`3020`); Misconfigured Threshold → XIII (`3022`); Lack of Transparency → XII (`3021`); Underspecification → III / XVII / XXVI (`2031`, `2442`, `2881`). |
| **AIID CSETv1** | Harm level, deployment sector, autonomy level, harm distribution basis | Classifies **incidents and harms**, not mechanisms. Use it to describe an incident cited in `example`; the mechanism still decides the domain (tie-breaker rule 5). |
| **MIT AI Risk Repository** (7 domains, 24 subdomains) | 1 Discrimination & Toxicity | XII, VII |
| | 2 Privacy & Security | XIV, XVI, XIX |
| | 3 Misinformation | XIII, XXII |
| | 4 Malicious Actors & Misuse | XIX, X |
| | 5 Human-Computer Interaction | XXV, XII |
| | 6 Socioeconomic & Environmental | XXII, XX |
| | 7 AI System Safety, Failures & Limitations | VI, VII, VIII, XIII, XVII, XVIII, XXI, XXVI |
| **AI Failure Index v1.0.0** (8 canonical modes, 683 verified failures) | Hallucination (215) | XIII (`0923`, `0925`, `1541`) |
| | Policy Violation (138) | XII, XXII (`0847`, `1326`, `1541`) |
| | Brand & Safety Incident (124) | XII, XIII (`0851`, `0931`) |
| | Agentic Action Error (75) | VIII, IX, XIV (`0526`, `1527`, `1529`) |
| | Prompt Injection (43) | X, XIX, IV (`0235`, `0696`, `1151`) |
| | Tool Misuse (41) | IV (`0222`, `0227`, `0240`) |
| | Data Leakage (32) | X, XVI, IV (`0692`, `1097`, `1532`) |
| | Identity & Access Drift (15) | IV (`3023`), V, VII (`0305`, `1531`, `1578`) |

---

## 6. Procedure for adding a net-new failure mode

1. **Search first.** Search `catalog.csv` (titles and descriptions) and `aliases.csv` (`standard_aliases`) for the mechanism and its common names. Also check `duplicate_clusters.csv`.
2. **If a row matches, enrich it instead of adding one.** Append the verified external URL to `source` and a dated `UPDATE YYYY-MM-DD:` note to `provenance_notes` (for amendments about the example) or `epistemic`. Add the external name to `standard_aliases`, and add symmetric `related` links where there is overlap. Leave `status` and `result` unchanged unless the author directs otherwise.
3. **If it is genuinely new, pick exactly one domain** using the tie-breaker rules in section 3 and the boundaries in section 4.
4. **Append the row** at the next unused ascending ID, with `status = proposed`, a verified external URL in `source` (never the author's list, never counted from repo links), an evidence class in `epistemic`, and an **empty `result`**. Keep all 31 columns (including `provenance_notes`, `is_ai`, `source_checked`, `source_status`, `evidence_level`, `local_trials`, `local_failures`, and `local_evidence_ref`) and CRLF line endings.
5. **Update the sidecars.** Record the new ID's domain in `intended_domains.json`, rebuild `domain_index.csv` with `build_domain_index.py` and confirm 0 disagreements, and add the row to `aliases.csv`. Then log the change in `CHANGELOG.md`.
