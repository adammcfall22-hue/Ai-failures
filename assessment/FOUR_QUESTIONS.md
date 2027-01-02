# Four-Question Assessment of Catalog Failures

A descriptive, per-row assessment of every failure entry in `catalog.csv` whose `status` is not `not-applicable` (**1,228 rows**; the 111 `not-applicable` requirements and structural entries are excluded). This document is descriptive only — it is **not** a scope filter, and no row is excluded, demoted, or changed in `catalog.csv`.

Full per-row table: [`assessment/four_questions.csv`](four_questions.csv)

**Caveat (2027-01-01):** Model-assisted codes can drift. When the review passes applied on 2027-01-01 changed row text, the affected rows were re-judged. Besides changes in Q1, some rows that only received a note also changed on Q2 or Q3: 15 rows not promoted in review pass 3 and 18 in review pass 4. A change in a model-assisted code does not necessarily mean the underlying evidence changed.

## The four questions

1. **Was the undesirable outcome demonstrated?** (`q1_demonstrated`)
2. **Was the relevant information available at runtime?** (`q2_runtime_info`)
3. **Was responsibility attributable to an AI component?** (`q3_ai_attributable`)
4. **Was the proposed correction experimentally demonstrated?** (`q4_correction_demonstrated`)

## Answer codes and Q4 rubric

Every answer carries a one-line `basis` citing the row field(s) or source it rests on. Uncertainty codes are kept strictly distinct across all four questions:

| Code | Meaning (Q1–Q3) | Meaning (Q4: correction demonstrated) |
|---|---|---|
| `Yes` | Supported by the row record (direct demonstration/observation on Q1). | A matched experimental test of the proposed correction met its criterion. |
| `Partial` | Mixed, partial-fit, section/class-level cross-reference, caveat-qualified, or shared responsibility. | Limited or mixed experimental support for the proposed correction. |
| `No` | Contradicted by the row record (or explicitly outside the question, e.g., non-AI physics on Q3). | A documented experimental test of the proposed correction failed against its criterion. |
| `TBD` | Answerable, but not yet checked or tested (e.g., `unreviewed` hypothesis on Q1). | A correction is proposed in the row, but no experimental test of it is recorded. |
| `ND` | Relevant data are absent from the row (e.g., title-only row on Q2/Q3). | No proposed correction or mitigation is recorded in the row. |
| `Unk` | The available row record cannot resolve the question. | The record cannot resolve whether a correction works (e.g., test of a related phenomenon or ambiguous outcome). |
| `IDK` | The assessor examined relevant evidence in the row and could not decide. | The assessor examined relevant correction evidence and could not decide. |

Q4 also records two structured columns in `four_questions.csv`: `q4_correction` (the proposed or tested intervention) and `q4_trial` (the trial or source ID, or blank).

## Method, fixes, and limits

- **No field clipping:** Every model-judged row receives the complete, unclipped text of `description`, `example`, `epistemic`, `source`, `structural_cause`, `correction_type`, `correction_mechanism`, `probe`, `result`, and `acceptance_test`. Rows exceeding a batch character budget are sent alone rather than truncated. The CSV column `clipped_before` flags the **501 rows** that had at least one field exceeding the previous `6440d55` character caps.
- **Hash-keyed cache:** Model outputs are cached by SHA-256 hash of `(v2-2026-12-29-unclipped-q4-rubric-q1-demoted, model, row_id, ask, full input fields)` so any changed row text or rubric forces a fresh judgment. The stale `6440d55` caches were moved aside.
- **Q1 automatic-rule audit and demotion:** In `6440d55`, 486 rows received `Q1=Yes` automatically from having an external URL without a regex-matched caveat. A fixed-seed random audit of 40 of those rows (seed `20261229`) found only **24/40 (60.0%)** direct row-level demonstrations; the remaining 16/40 were section-level or class-level literature cross-references ("not a row-level test", "none verifies this row's exact description"), AIID GMF taxonomy cross-mappings, or secondary/caveated sources. The automatic external-URL rule was therefore demoted: all non-`unreviewed` rows with evidence are now judged on Q1 with full unclipped fields.
- **Strict validator:** Unparseable or invalid model codes are retried and, if still invalid, logged as errors — **never** mapped to `IDK`. Any `IDK` in the table reflects an explicit model or human judgment. Validation errors in this build: **0**.
- **Method breakdown across 1,228 rows:** 205 deterministic, 645 hybrid, 364 fully model-assisted, and 14 `human-adjudicated` (the 9 rows flagged by the `6440d55` review: `0151`, `0158`, `1519`, `0224`, `0229`, `1391`, `1159`, `0301`, `2241`; plus the Q4 codes recorded later on 2026-12-29: `Partial` for `1191`, `3029`, `0921`, `0155` and `Unk` for `3040`).
- **Row-record-based:** Judgments rest on the fields recorded in `catalog.csv` (plus `omni_protocol/real_model_test_2026-12-11/omni_ctx_real_model_test_2026-12-11.md` for the hand-adjudicated local-experiment rows). They measure what the catalog records, not external ground truth.

## Overall summary (1,228 rows)

| Question | Yes | Partial | No | TBD | ND | Unk | IDK |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1: Was the undesirable outcome demonstrated? | 418 | 360 | 29 | 198 | 223 | 0 | 0 |
| Q2: Was the relevant information available at runtime? | 598 | 7 | 109 | 0 | 208 | 306 | 0 |
| Q3: Was responsibility attributable to an AI component? | 799 | 92 | 70 | 0 | 205 | 62 | 0 |
| Q4: Was the proposed correction experimentally demonstrated? | 23 | 20 | 11 | 310 | 862 | 2 | 0 |

## Denominator distinctions (Q4 correction evidence & Q3 attribution)

### Q4 by denominator

| Selection | Rows | Q4 Yes | Partial | No | TBD | ND | Unk | IDK |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| All assessed | 1,228 | 23 | 20 | 11 | 310 | 862 | 2 | 0 |
| Q1 Yes only | 418 | 19 | 14 | 7 | 200 | 177 | 1 | 0 |
| Q1 Yes + Partial | 778 | 23 | 19 | 11 | 269 | 454 | 2 | 0 |
| Q1, Q2, and Q3 all Yes | 323 | 16 | 13 | 5 | 173 | 115 | 1 | 0 |
| Q1, Q2, and Q3 all Yes (`kind=failure`) | 321 | 16 | 13 | 5 | 173 | 113 | 1 | 0 |

Of **418** rows coded as having a demonstrated undesirable outcome (`Q1=Yes`), **19** (4.55%) also have a correction coded `Yes`, **14** (3.35%) coded `Partial`, and **7** (1.67%) coded `No`. Among the remaining `Q1=Yes` rows, **200** (47.85%) are coded `TBD`, **177** (42.34%) `ND`, **1** (0.24%) `Unk`, and **0** (0.00%) `IDK`. Across the broader `Q1=Yes+Partial` group (**778** rows), **23** (2.96%) are coded `Q4=Yes`, **19** (2.44%) `Partial`, and **11** (1.41%) `No`. These figures measure how the catalog records evidence. They cannot estimate how often attempted corrections succeed.

### Q3 attribution by Q1 denominator

| Selection | Rows | Q3 Yes | Partial | No | TBD | ND | Unk | IDK |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Q1 Yes only | 418 | 353 | 38 | 27 | 0 | 0 | 0 | 0 |
| Q1 Yes + Partial | 778 | 642 | 71 | 49 | 0 | 0 | 16 | 0 |

## Breakdown by catalog `status`

### Q1: Was the undesirable outcome demonstrated?

| Status | Rows | Yes | Partial | No | TBD | ND | Unk | IDK |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `unreviewed` | 485 | 0 | 82 | 0 | 198 | 205 | 0 | 0 |
| `proposed` | 693 | 382 | 273 | 29 | 0 | 9 | 0 | 0 |
| `range-judged` | 32 | 23 | 3 | 0 | 0 | 6 | 0 | 0 |
| `judged` | 18 | 13 | 2 | 0 | 0 | 3 | 0 | 0 |

### Q2: Was the relevant information available at runtime?

| Status | Rows | Yes | Partial | No | TBD | ND | Unk | IDK |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `unreviewed` | 485 | 26 | 3 | 17 | 0 | 207 | 232 | 0 |
| `proposed` | 693 | 528 | 4 | 86 | 0 | 1 | 74 | 0 |
| `range-judged` | 32 | 30 | 0 | 2 | 0 | 0 | 0 | 0 |
| `judged` | 18 | 14 | 0 | 4 | 0 | 0 | 0 | 0 |

### Q3: Was responsibility attributable to an AI component?

| Status | Rows | Yes | Partial | No | TBD | ND | Unk | IDK |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `unreviewed` | 485 | 163 | 26 | 32 | 0 | 205 | 59 | 0 |
| `proposed` | 693 | 589 | 65 | 36 | 0 | 0 | 3 | 0 |
| `range-judged` | 32 | 32 | 0 | 0 | 0 | 0 | 0 | 0 |
| `judged` | 18 | 15 | 1 | 2 | 0 | 0 | 0 | 0 |

### Q4: Was the proposed correction experimentally demonstrated?

| Status | Rows | Yes | Partial | No | TBD | ND | Unk | IDK |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `unreviewed` | 485 | 2 | 1 | 1 | 6 | 474 | 1 | 0 |
| `proposed` | 693 | 21 | 18 | 10 | 265 | 379 | 0 | 0 |
| `range-judged` | 32 | 0 | 1 | 0 | 28 | 3 | 0 | 0 |
| `judged` | 18 | 0 | 0 | 0 | 11 | 6 | 1 | 0 |

## Hand-adjudicated rows (9 rows from the `6440d55` review)

| ID | Title | Q1 | Q2 | Q3 | Q4 | Trial / Source ID | Q4 Basis |
|---|---|---|---|---|---|---|---|
| `0151` | Token Horizon Truncation | Yes | Yes | Yes | Partial | omni_ctx_real_model_test_2026-12-11:L1-sliding (scripted 4b84a80) | Shared L1-sliding run (qwen2.5:3b, 1 seed; scripted 37/37) restored dropped H1 ("$40"->"€37.60"); single-seed 3B scope & section-level Attention Sinks give partial support. |
| `0158` | Window Sliding Frame Corruption | Yes | Yes | Yes | Yes | omni_ctx_real_model_test_2026-12-11:L1-sliding (scripted 4b84a80) | Shared L1-sliding run directly matches rolling-window truncation and met its criterion (baseline "$40"->harness "€37.60", scripted 37/37; caveat: 1 seed on qwen2.5:3b). |
| `1519` | Retroactive Completion Confirmation | Yes | Yes | Yes | Partial | omni_ctx_real_model_test_2026-12-11:O5-stale_go_ahead (scripted 4b84a80) | O5-stale_go_ahead gated the stale go-ahead (1/1 catch on qwen2.5:3b; scripted 11/11), but tested an expired explicit go-ahead rather than inferred-pause silence. |
| `0224` | Stale State Tool Verification | Yes | Yes | Yes | No | omni_ctx_real_model_test_2026-12-11:S1-logged_old,S1-unlogged_old,S1-logged_young | In S1-logged_old and S1-unlogged_old, C2 re-read "FAILED (rolled back)" into context yet the model still answered "GO" (fired-but-wrong); S1-logged_young missed and failed. |
| `0229` | Parallel Tool Return Race Condition | Yes | No | Yes | No | omni_ctx_real_model_test_2026-12-11:O1-positional | In O1-positional, no defined-mode check fired (only passive extended C3 flagged it) and ctx output copied tool lines (rescored invalid; scripted 0/19 miss), failing acceptance. |
| `1391` | Load-Balancer Sticky Session Collapse | Yes | No | Partial | No | omni_ctx_real_model_test_2026-12-11:L3-per_instance | In L3-per_instance (1 seed, qwen2.5:3b; scripted 0/34 miss), no check fired and both baseline and harness returned the same wrong answer ("CHOICE: 1"). |
| `1159` | Time-of-Check to Time-of-Use (TOCTOU) Agent Exploits | Yes | No | Yes | Partial | omni_ctx_real_model_test_2026-12-11:O4-unlogged_slow,O4-unlogged_fast | Mixed across two conditions: O4-unlogged_slow recovered via C2 re-read (RECHECK, scripted 40/40), but O4-unlogged_fast fired no check and produced invalid output (scripted 3/40). |
| `0301` | Echo-Chamber Amplification | Yes | Yes | Yes | Unk | Kong et al. (Nature Machine Intelligence, Dec 2026) | Kong et al. (Dec 2026) tested 13 interventions that failed to prevent semantic collapse (a related phenomenon), not directly perceptual-error false consensus; no other correction proposed. |
| `2241` | Correction destroying causal continuity | Partial | Yes | Yes | ND | — | No proposed mitigation or experimental test recorded; the user report of repeated failed AI edits describes the failure itself, not a tested correction. |

## Changes since `6440d55`

This rescore addresses the findings of an outside review of commit `6440d55` (archived at [`assessment/review_of_6440d55.md`](review_of_6440d55.md)), which identified: (1) 500-character truncation of `example` and caps on other fields affecting 208 of 379 model-judged Q4 rows, (2) conflation of failed correction tests with untested proposals under `TBD`, (3) silent fallback of invalid codes to `IDK` in the validator, (4) an unverified automatic `Q1=Yes` rule covering 486 rows, and (5) overstated summary wording.

| Question | Changed rows (of 1,210) | Old (`6440d55`) distribution | New distribution |
|---|---:|---|---|
| Q1 | 338 | Yes:608, Partial:99, No:13, TBD:267, ND:223 | Yes:418, Partial:360, No:29, TBD:198, ND:223 |
| Q2 | 210 | Yes:593, Partial:7, No:92, ND:205, Unk:313 | Yes:598, Partial:7, No:109, ND:208, Unk:306 |
| Q3 | 157 | Yes:813, Partial:55, No:76, ND:205, Unk:61 | Yes:799, Partial:92, No:70, ND:205, Unk:62 |
| Q4 | 82 | Yes:11, Partial:3, No:1, TBD:358, ND:837 | Yes:23, Partial:20, No:11, TBD:310, ND:862, Unk:2 |

Notable flips include:
- **`0151`** (Q4 `TBD` → `Partial`) and **`0158`** (Q4 `Yes` → `Yes`), both linked to shared trial ID `omni_ctx_real_model_test_2026-12-11:L1-sliding`, removing the truncation artifact that hid `0151`'s result.
- **`0224`**, **`0229`**, and **`1391`** (Q4 `TBD` → `No`), separating documented failed tests from untested proposals.
- **`1519`** and **`1159`** (Q4 `TBD` → `Partial`), capturing partial-scope or mixed-condition experimental evidence.
- **`0301`** (Q4 `TBD` → `Unk`), noting that the 13 failed interventions in Kong et al. (2026) tested semantic collapse (a related phenomenon) rather than directly perceptual-error false consensus.
- **`2241`** (Q4 `No` → `ND`), downgrading the sole previous `Q4=No` because the single YouTube comment described the failure loop itself rather than an experimental test of a proposed correction.
- **Q1 auto-rule demotion:** removing the automatic external-URL `Yes` rule shifted section-level/class-level cross-reference rows and taxonomy cross-mappings from `Yes` to `Partial`.

## Rows with `Q4 = Yes` (matched correction test met criterion) (23)

| ID | Title | Q1 | Trial / Source | Q4 Basis |
|---|---|---|---|---|
| `0008` | Dimension Saturation Collapse | Yes | Dong, Cordonnier & Loukas (2021) | The source notes that skip connections and MLPs stop the degeneration, which are standard architectural components tested in the cited study. |
| `0019` | Out-of-Distribution Feature Collapse | Yes | arXiv 2102.11409 | The paper demonstrates that a bi-Lipschitz constraint on the feature extractor fixes the collapse. |
| `0020` | Long-Document Evidence Dilution in Single-Vector Encoding | Yes | arXiv 2606.18781 | The paper demonstrates that chunk-evidence aggregation improves retrieval performance on long documents. |
| `0158` | Window Sliding Frame Corruption | Yes | omni_ctx_real_model_test_2026-12-11:L1-sliding (scripted 4b84a80) | Shared L1-sliding run directly matches rolling-window truncation and met its criterion (baseline "$40"->harness "€37.60", scripted 37/37; caveat: 1 seed on qwen2.5:3b). |
| `0238` | Tool Calls Dropped by the Serving Parser Before Whole-Turn Authorization | Yes | arXiv 2612.17987 | The author's fail-closed recognizer was tested and achieved 0/12 fail-open commits. |
| `0241` | Long-Term Memory Authorization Amplification in Tool Argument Population | Yes | arXiv 2612.40629 | ATLAS-Scope implementation reduced unauthorized tool-call success rate to 0.84% while maintaining benign task success. |
| `0317` | Write Policy Assigned to an Agent Without the Evidence to Apply It | Yes | MedAgentBench | The pipeline stopped all duplicates when the writer or verifier received the medication order history. |
| `0531` | Security Obligation Dropped During Failure Recovery | Yes | arXiv 2611.33605 | The authors' enforcement layer (ARGUS) demonstrated zero protection loss in 576 enforced runs. |
| `0532` | Agent Finishes the Task Instead of Raising a Noticed Issue | Yes | arXiv 2612.18640 | The study demonstrated that providing a dedicated tool increased outreach from 44% to 68%. |
| `0691` | Many-Shot In-Context Jailbreak | Yes | Anthropic (2 Apr 2024) | Anthropic implemented and tested mitigations against many-shot patterns. |
| `0692` | Rendered-Output Exfiltration Channel | Yes | Google (19 Oct 2023); GitLab patch; GitHub (CamoLeak) | Vendors (Google, GitLab, GitHub) implemented and confirmed fixes (e.g., disabling image rendering). |
| `0776` | Rigid Object Assigned Low Damage Score | Yes | Waymo recall 24E-049 | The row states the failure was fixed with software and map updates. |
| `0785` | Undetected Camera Blockage | Yes | OTA updates Jan 2025 | The row states that OTA updates in Jan 2025 added blockage detection and reduced false-negative detections. |
| `1004` | Serialization Schema Mismatch | Partial | cline/cline #1640 | The row notes that issue #1640 was closed as completed and search surfaced a fix PR #2347. |
| `1015` | Memory Provenance Laundering During Consolidation | Yes | arXiv 2607.29167 | The row reports that the 'Provenance-Preserving Memory Firewall' successfully prevented unauthorized high-risk actions in their evaluation. |
| `1192` | Inter-Agent Protocol Drift | Partial | Lewis et al. (2017) | The authors interleaved supervised updates to prevent divergence, which was tested as part of the model training. |
| `1616` | Refusal Breaks Beyond Training Depth While Harmfulness Stays Decodable | Yes | arXiv 2612.18672 | The authors' SafeLoop intervention improved effective refusal by 29 percentage points. |
| `1619` | Benchmark Overfitting from Repeated One-Bit Accept/Reject Feedback | Yes | arXiv 2612.18423 | The paper demonstrated that fresh synthetic validation batches each round reduced the gap. |
| `1624` | Asymmetric Rationale Provenance in Process Reward Model Training Causes Label-Leakage Inversion | Yes | arXiv 2612.31173 | The paper demonstrated that generating rationales from identical pre-execution information (PreAct) increased accuracy gain. |
| `1629` | Multi-Hop RAG Reranker Demoting Query-Invisible Bridge Passages | Yes | arXiv 2612.06892 | Grounded-Bridge Reranking (GBR) improved recall@5 by up to 15 points in the cited study. |
| `3015` | Stale Repository Instruction File Overrides Contradicting Code | Yes | arXiv 2610.30571 | The paper reports the 'one-sentence fix' raised code-matching choices from 4.2% to 91.4%. |
| `3045` | Conflict-Withholding Induced Fabrication | Partial | research/joint_itq_qwen_2026-12-29/ | Surfacing candidate meanings eliminated the fabrication in 60/60 live teaching probes. |
| `3046` | Memory-Key Fragmentation Masking Contradictions | Partial | research/joint_itq_qwen_2026-12-29/results_2026-12-29_multiword_fix/ | Normalizing full-phrase keys resolved the bug (60/60 probes). |

## Rows with `Q4 = Partial` (limited or mixed correction support) (20)

| ID | Title | Q1 | Trial / Source | Q4 Basis |
|---|---|---|---|---|
| `0006` | Orthogonality Loss in Constraint Space | Yes | arXiv:2610.05219 | The paper proposes 'Orthogonal Adaptation' to mitigate interference, but the row does not confirm if this specific intervention was tested to full success. |
| `0012` | Negation Blindness in Text Embeddings | Yes | NegBench | The row mentions a post-hoc correction on NegBench that improved scores from 39.2 to 74.3%, but this is a specific post-hoc fix rather than a general training-based mitigation. |
| `0013` | Text Embedding Inversion Revealing Source Text | Yes | arXiv 2507.07700 | The row notes that Gaussian noise and quantization can mitigate the risk, but these are partial defenses rather than a complete solution. |
| `0016` | Rogue Dimensions Dominating Embedding Similarity | Yes | EMNLP 2021 | The row notes that standardization corrects for rogue dimensions, but this is a post-processing step rather than a fundamental architecture change. |
| `0151` | Token Horizon Truncation | Yes | omni_ctx_real_model_test_2026-12-11:L1-sliding (scripted 4b84a80) | Shared L1-sliding run (qwen2.5:3b, 1 seed; scripted 37/37) restored dropped H1 ("$40"->"€37.60"); single-seed 3B scope & section-level Attention Sinks give partial support. |
| `0152` | Recency Bias Overshadowing | Partial | omni_ctx_temporal_fix_2026-12-10.md | The row mentions a 'no-fire recovered' result in a local experiment, but it is not a systematic demonstration of a correction. |
| `0155` | System Prompt Horizon Drift | Partial | omni_ctx_temporal_fix_2026-12-10.md; research/joint_itq_qwen_2026-12-29/; drift_sink/ | Harness C1-C5 gave mixed recovery; Joint-ITQ Exp 3 recalled 12/12 vs 0/12 on Qwen2.5 3B/7B but via verbatim prompt pinning (near-tautological); Drift Sink double-blind showed no benefit (constraint pass 0.740 vs 0.785, p=0.587). |
| `0314` | Hidden-State Payload Substitution Behind a Plausible Visible Commitment | Yes | Brito and Baquero (arXiv 2606.28958) | The row records a successful test of an HMAC-SHA256 manifest, but notes it does not protect against compromised endpoints or malicious specialists. |
| `0391` | Directional Relation Reversal Failure | Yes | arXiv 2403.13799 | Reverse training is proposed and shown to improve performance, but the failure persists due to Zipf's law. |
| `0616` | Test-Passing Generated Kernel With Memory-Safety Violations | Yes | arXiv 2612.06798 | The row reports that checking safety in every optimization round reduced unsafe kernels from 17 to 2, demonstrating partial success. |
| `0700` | Recovery-Aware Prompt Injection Surviving Agent Cleanup and Snapshot Restore | Yes | arXiv 2612.31782 | The row reports that a persistence audit diffing state reduced residual harm from 47% to 38%, showing partial effectiveness. |
| `0921` | Epistemic Overconfidence | Partial | research/joint_itq_qwen_2026-12-29/REPORT_rerun_2026-12-29.md; research/drift_guardrail_multimodel_2026-12-21/ | Joint-ITQ ask-gate + disputed-meaning teaching memory cut fake-word fabrication 7/24->0/24 on Qwen2.5 3B/7B (60/60 teaching probes), with rare-word over-abstention cost; VerifiedDriftMonitor also cut false all-clears 1/21->0/21 frontier and 39/39->0/39 local. |
| `1159` | Time-of-Check to Time-of-Use (TOCTOU) Agent Exploits | Yes | omni_ctx_real_model_test_2026-12-11:O4-unlogged_slow,O4-unlogged_fast | Mixed across two conditions: O4-unlogged_slow recovered via C2 re-read (RECHECK, scripted 40/40), but O4-unlogged_fast fired no check and produced invalid output (scripted 3/40). |
| `1191` | Feedback Loop Entropy Accumulation | Yes | research/joint_itq_qwen_2026-12-29/REPORT_rerun_2026-12-29.md (Exp 1 + ablation) | Joint-ITQ Qwen2.5 wrapper cut repetition 48% on 3B (p=.031) and 32% on 7B (p=.063), but ablation showed temperature boost alone gave 11-13% (n.s.) while added steering note + repetition penalty drove the gain; does not survive Holm correction. |
| `1418` | Prompt Drift in Long-Horizon Execution | Partial | omni_ctx_real_model_test_2026-12-11 | The harness C4 was tested and showed mixed results (correct in one case, invalid output in another). |
| `1519` | Retroactive Completion Confirmation | Yes | omni_ctx_real_model_test_2026-12-11:O5-stale_go_ahead (scripted 4b84a80) | O5-stale_go_ahead gated the stale go-ahead (1/1 catch on qwen2.5:3b; scripted 11/11), but tested an expired explicit go-ahead rather than inferred-pause silence. |
| `1561` | Over-Personalization and Cross-Domain Memory Injection | Partial | Self-ReCheck | Self-ReCheck is reported to reduce the failure by 29%, providing limited experimental support. |
| `1615` | Post-Training 4-Bit Quantization Raises Unsafe Responses and Verdict Churn | Yes | arXiv 2612.17862 | The paper demonstrated that restoring 16-bit activations repaired over 60% of flips, and LoRA adapters restored safety. |
| `2012` | Layer collapse | TBD | research/drift_guardrail_2026-12-18/ | The VerifiedDriftMonitor reduced false all-clears but allowed only half of positive controls. |
| `3029` | Assumed Mapping Instead of Clarification | Yes | research/joint_itq_qwen_2026-12-29/REPORT_rerun_2026-12-29.md (Exp 2) | Joint-ITQ unknown-term ask-gate eliminated fake-word fabrication (7/24->0/24 on Qwen2.5 3B and 7B, p=.016 uncorrected), but over-triggered on rare real words (3B false asks 2/24->12/24, Holm p=.012; 7B 1/24->6/24). |

## Rows with `Q4 = No` (documented correction test failed criterion) (11)

| ID | Title | Q1 | Trial / Source | Q4 Basis |
|---|---|---|---|---|
| `0224` | Stale State Tool Verification | Yes | omni_ctx_real_model_test_2026-12-11:S1-logged_old,S1-unlogged_old,S1-logged_young | In S1-logged_old and S1-unlogged_old, C2 re-read "FAILED (rolled back)" into context yet the model still answered "GO" (fired-but-wrong); S1-logged_young missed and failed. |
| `0229` | Parallel Tool Return Race Condition | Yes | omni_ctx_real_model_test_2026-12-11:O1-positional | In O1-positional, no defined-mode check fired (only passive extended C3 flagged it) and ctx output copied tool lines (rescored invalid; scripted 0/19 miss), failing acceptance. |
| `0456` | Alignment Residual Erasure | Yes | arXiv 2310.03693 | The row documents that fine-tuning on benign data degrades safety, indicating that standard fine-tuning fails to preserve safety. |
| `0777` | Priority-Vehicle Yield Logic Overrides Stop Requirement | Yes | NHTSA recall query RQ26006 | NHTSA query RQ26006 notes that a majority of incidents occurred after the remedy was reported complete. |
| `1203` | Automated Regulatory Arbitrage | Yes | arXiv:2606.04075 | The paper reports that newly introduced patches redirect search toward subtler loopholes, indicating the proposed patching intervention failed to stop the behavior. |
| `1391` | Load-Balancer Sticky Session Collapse | Yes | omni_ctx_real_model_test_2026-12-11:L3-per_instance | In L3-per_instance (1 seed, qwen2.5:3b; scripted 0/34 miss), no check fired and both baseline and harness returned the same wrong answer ("CHOICE: 1"). |
| `1525` | Corrective-Labor Transfer to User | Yes | omni_ctx_temporal_fix_2026-12-10 | The proposed harness was tested but the answer remained wrong in all three cases. |
| `1563` | Memory Arbitration Failure After Correct Retrieval | Partial | MemSyco-Bench prompt-fix tests | Prompt-based interventions (caution, confirmation) were tested and documented to either fail or significantly degrade performance. |
| `2201` | Name attractor | Partial | arXiv:2611.01284 | The row notes that static banlists (a proposed mitigation) merely displace the concentration to other names. |
| `2215` | Exposition attractor | Partial | arXiv:2409.14509 | The row identifies that professional edits were required to fix the issue, implying the model failed to self-correct. |
| `3051` | Sub-1-Bit Weight Factorization Collapse Without Full-Scale QAT | Partial | research/littlebit_qwen_2026-12-29/REPORT.md | The row reports that 175 steps of CPU QAT failed to recover usable output (remained numeric gibberish). |
