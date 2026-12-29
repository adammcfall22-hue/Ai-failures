# Unreviewed Evidence Review: Domains XVIII, XXIV, and XXIII (2026-12-29)

Read-only review of 141 unreviewed `hypothesis` rows in `adammcfall22-hue/Ai-failures` (HEAD `82ef786`, 1,288 rows). `catalog.csv` and all repo files were left untouched. Every cited external URL was opened via HTTP GET and confirmed HTTP 200 in this session; no self-referential repo URLs or private documents are cited.

## Summary Counts by Domain

| Domain | Total | promote | partial | near-duplicate | exact-duplicate | none-found | not-a-failure-claim |
|---|---:|---:|---:|---:|---:|---:|---:|
| XVIII | 37 | 7 | 14 | 2 | 0 | 14 | 0 |
| XXIV | 44 | 1 | 11 | 8 | 0 | 24 | 0 |
| XXIII | 60 | 1 | 21 | 5 | 0 | 33 | 0 |
| **Total** | **141** | **9** | **46** | **15** | **0** | **71** | **0** |

## Recommended Promotions (`promote`)

- **`1122` (XVIII) — Beam Search Breadth Depletion**
  - Evidence: Vijayakumar et al., Diverse Beam Search (arXiv:1610.02424, AAAI 2018, HTTP 200), directly documents that standard beam search retains top-B candidates greedily left-to-right, producing lists of nearly identical sequences differing only in minor surface variations.
  - URLs (HTTP 200): https://arxiv.org/abs/1610.02424
  - Fit: Complete fit: directly measures standard narrow beam search collapsing candidates onto nearly identical surface variations.
  - Related: 2206, 1130
  - Proposed epistemic: paper-reported: standard beam search convergence onto nearly identical surface variations documented in Vijayakumar et al. (arXiv:1610.02424).
- **`1123` (XVIII) — Process-Reward Model (PRM) Credit Misattribution**
  - Evidence: PRISM (arXiv:2606.09078, HTTP 200) identifies a hidden bias in Process Reward Models causing PRMs to overcredit plausible but incorrect intermediate reasoning steps with high false-positive rates; Linking Process to Outcome (arXiv:2509.26578, HTTP 200) documents ambiguous step-to-outcome credit assignment.
  - URLs (HTTP 200): https://arxiv.org/abs/2606.09078 ; https://arxiv.org/abs/2509.26578
  - Fit: Complete fit: directly measures PRMs assigning high correctness scores to flawed intermediate reasoning steps. Distinct from proposed 1624 (label-leakage inversion from asymmetric rationale provenance in PRM training).
  - Related: 1624, 1133
  - Proposed epistemic: benchmark-measured: PRM overcrediting of plausible but incorrect intermediate reasoning steps and high false-positive rates measured in arXiv:2606.09078 and arXiv:2509.26578.
- **`1127` (XVIII) — Pruning Gate False Positives**
  - Evidence: PAC-CF (arXiv:2604.14345, HTTP 200) directly documents that pruning low-scoring frontier candidates in LLM-guided search turns biased evaluator scores into irreversible decisions where systematic ranking errors remove useful branches; Don't Get Lost in the Trees (arXiv:2502.11183, HTTP 200) documents under-exploration from tree-search pruning pitfalls.
  - URLs (HTTP 200): https://arxiv.org/abs/2604.14345 ; https://arxiv.org/abs/2502.11183
  - Fit: Complete fit: directly measures search-tree pruning discarding valid/useful solution branches due to evaluator false positives.
  - Related: 1121, 3038
  - Proposed epistemic: paper-reported: irreversible removal of useful branches by frontier pruning in LLM-guided tree search documented in arXiv:2604.14345 and arXiv:2502.11183.
- **`1128` (XVIII) — Rollout Trajectory Divergence**
  - Evidence: Imagined Rollouts are Kinematic, Not Dynamic (arXiv:2607.05966, HTTP 200) diagnoses long-horizon world-model planning failure via Kinematic-Consistency Error, measuring how simulated rollouts diverge from real dynamic execution.
  - URLs (HTTP 200): https://arxiv.org/abs/2607.05966
  - Fit: Complete fit: directly operationalizes and measures simulated planning rollouts diverging from real-world execution dynamics.
  - Related: 1134, 2176
  - Proposed epistemic: benchmark-measured: divergence of simulated world-model planning rollouts from real execution dynamics measured in arXiv:2607.05966.
- **`1129` (XVIII) — Reflection Loop Self-Debasement**
  - Evidence: Huang et al. (arXiv:2310.01798, ICLR 2024, HTTP 200) show intrinsic iterative self-correction without external feedback degrades reasoning accuracy by flipping correct answers to incorrect ones; DISC (arXiv:2606.21724, HTTP 200) notes naive iterative correction degrades already-correct answers; CorrectBench (arXiv:2510.16062, HTTP 200) benchmarks self-correction failure rates.
  - URLs (HTTP 200): https://arxiv.org/abs/2310.01798 ; https://arxiv.org/abs/2606.21724 ; https://arxiv.org/abs/2510.16062
  - Fit: Complete fit: directly measures repeated self-critique degrading valid solutions into incorrect answers. Explicitly distinct from proposed 0930 (Self-Correction Degradation: attempting to fix a hallucination by generating more complex hallucinations).
  - Related: 0930, 1414
  - Proposed epistemic: benchmark-measured: iterative self-critique degrading already-correct solutions into incorrect answers measured in arXiv:2310.01798, arXiv:2606.21724, and arXiv:2510.16062.
- **`1132` (XVIII) — Self-Consistency Majority Vote Distortion**
  - Evidence: When Self-Consistency Backfires (arXiv:2608.11403, HTTP 200) measures majority-vote self-consistency lowering per-problem accuracy on 56.6% of GPQA Diamond problems for Qwen2.5-7B and 65.7% for Llama-3-8B; When Self-Consistency Hurts (arXiv:2611.11201, HTTP 200) confirms majority voting hurts accuracy on GSM8K/MATH-500 for small LMs.
  - URLs (HTTP 200): https://arxiv.org/abs/2608.11403 ; https://arxiv.org/abs/2611.11201
  - Fit: Complete fit: directly measures high-probability flawed reasoning errors winning majority vote over rarer correct deductions.
  - Related: 1587, 3001
  - Proposed epistemic: benchmark-measured: majority-vote self-consistency lowering accuracy on 56.6%–65.7% of GPQA Diamond problems when probable errors outvote correct deductions (arXiv:2608.11403, arXiv:2611.11201).
- **`1134` (XVIII) — Lookahead Horizon Failure**
  - Evidence: From Myopic to Foresighted: Long-Horizon Planning in LLM Agents (arXiv:2601.22311, HTTP 200) directly diagnoses that step-wise LLM reasoning induces a myopic, step-wise greedy policy adequate for short horizons that fails in long-horizon planning.
  - URLs (HTTP 200): https://arxiv.org/abs/2601.22311
  - Fit: Complete fit: directly measures single-step greedy evaluation failing on multi-step downstream planning horizons.
  - Related: 1128, 0523
  - Proposed epistemic: benchmark-measured: myopic step-wise greedy reasoning failing over long planning horizons measured in arXiv:2601.22311.
- **`2160` (XXIV) — Relation hierarchy loss**
  - Evidence: TaxoGlimpse (arXiv:2406.11131, HTTP 200) benchmarks 18 SOTA LLMs across 10 taxonomies from root to leaf and finds LLMs fail to capture hierarchical taxonomic structure, especially specialized taxonomies and leaf-level entities.
  - URLs (HTTP 200): https://arxiv.org/abs/2406.11131
  - Fit: Complete fit (with scope note: TaxoGlimpse measures failure to recover/preserve hierarchical taxonomic relations across 18 LLMs, especially in specialized and leaf-level hierarchies).
  - Related: 2008, 2158
  - Proposed epistemic: benchmark-measured: failure of 18 SOTA LLMs to preserve/capture hierarchical taxonomic relations across 10 taxonomies measured in TaxoGlimpse (arXiv:2406.11131).
- **`2284` (XXIII) — Character knowledge leakage**
  - Evidence: The Curse of Knowledge in Role-Playing Language Models (arXiv:2610.17327, HTTP 200) tests 480 counterfactual scenes across 11 open-weight and 6 proprietary models, showing characters leak and act on speech, hidden actions, and private messages they cannot hear, see, or understand (67–72 pp above guessing baseline in open-weight models; up to 13–21 pp in proprietary models under format shifts; author-perspective writing leaks nearly as much). Corroborated by Knowledge Contradictions in Lost in Stories (arXiv:2603.05890, Findings of ACL 2026, HTTP 200).
  - URLs (HTTP 200): https://arxiv.org/abs/2610.17327 ; https://arxiv.org/abs/2603.05890
  - Fit: Complete fit: directly measures character knowledge leakage across both role-play and author-perspective story generation.
  - Related: 2285, 2297, 2289, 2290
  - Proposed epistemic: benchmark-measured: character leakage of unheard/unseen speech, hidden actions, and private messages measured at 67–72 pp above baseline in open-weight models and 13–21 pp in proprietary models under format shifts (arXiv:2610.17327; corroborated by arXiv:2603.05890).

## Near-Duplicates (`near-duplicate` of existing `proposed` rows)

- **`2001` (XXIV) — Reality--model conflation** (related: 2006, 2002, 2004)
  - Distinction: Near-duplicate of proposed 2006 (Symbol--referent substitution) and 2002 (Model--narrative conflation). Distinction: 2001 treats a full model/representation as reality itself; 2006 substitutes a discrete symbol for its referent; 2002 treats generated prose as world state.
- **`2004` (XXIV) — Narrative--reality conflation** (related: 2002, 2001)
  - Distinction: Near-duplicate of proposed 2002 (Model--narrative conflation) with partial evidence only: none isolates prose actively overwriting an underlying world state. Distinction: 2002 treats generated description as world state; 2004 allows prose to overwrite underlying world state.
  - Partial URLs (HTTP 200): https://arxiv.org/abs/2608.08160 ; https://arxiv.org/abs/2603.05890
- **`2010` (XXIV) — Reference inversion** (related: 2154, 2098, 2158)
  - Distinction: Near-duplicate of proposed 2154 (Relation inversion). Distinction: 2154 inverts a semantic relation between entities; 2010 reverses the direction of a dependency or reference pointer.
- **`2129` (XXIV) — Location memory drift** (related: 2128)
  - Distinction: Near-duplicate of proposed 2128 (Relationship memory drift) with partial evidence only (story geography contradictions rather than tracked location memory drift). Distinction: 2128 tracks drift in inter-entity relationships; 2129 tracks drift in spatial/geographical locations.
  - Partial URLs (HTTP 200): https://arxiv.org/abs/2603.05890
- **`2131` (XXIV) — Object persistence failure** (related: 2132, 2162, 1312)
  - Distinction: Near-duplicate of proposed 2132 (Attribute persistence failure) with partial evidence only (object state/location tracking rather than object existence persistence). Distinction: 2132 covers entity attribute consistency; 2131 covers persistence of the object itself.
  - Partial URLs (HTTP 200): https://arxiv.org/abs/2305.02363
- **`2162` (XXIV) — Relation persistence failure** (related: 2128, 2131, 2132, 2151)
  - Distinction: Near-duplicate of proposed 2128 (Relationship memory drift) and 2132 (Attribute persistence failure). Distinction: 2128 is gradual drift in relationship memory; 2162 is a relation failing to persist across state transitions; 2132 concerns entity attributes rather than relations.
  - Partial URLs (HTTP 200): https://arxiv.org/abs/2505.10571 ; https://arxiv.org/abs/2510.03611
- **`2171` (XXIV) — Relational asymmetry erasure** (related: 2158, 2170, 2154)
  - Distinction: Near-duplicate of proposed 2158 (Relation direction loss). Distinction: 2158 loses directionality of a directed relation generally; 2171 specifically erases asymmetry (collapsing an asymmetric relation into a symmetric one).
  - Partial URLs (HTTP 200): https://arxiv.org/abs/2504.16312 ; https://arxiv.org/abs/2608.03512
- **`2172` (XXIV) — Relational causality inversion** (related: 2154, 2087, 2158)
  - Distinction: Near-duplicate of proposed 2154 (Relation inversion). Distinction: 2154 inverts any semantic relation between entities; 2172 specifically inverts causal direction (cause vs. effect).
  - Partial URLs (HTTP 200): https://arxiv.org/abs/2608.03512
- **`2192` (XVIII) — Feedback omission** (related: 2346, 3033)
  - Distinction: Near-duplicate of proposed 2346 (Open-loop action, Domain XVIII). Distinction: 2346 is executing actions without closing a feedback loop at all; 2192 is omitting/dropping feedback inside a dynamical state-update process. Also linked to unreviewed 3033.
- **`2203` (XXIII) — Trope attractor** (related: 2202, 2204, 2205, 2208)
  - Distinction: Near-duplicate of proposed 2205 (Character archetype attractor) and 2204 (Plot attractor). Distinction: 2205 pulls characters into stock archetypes and 2204 pulls arcs into stock plots; 2203 is a pull toward familiar narrative tropes more broadly.
  - Partial URLs (HTTP 200): https://arxiv.org/abs/2409.14509
- **`2209` (XXIII) — Completion attractor** (related: 2210, 2300)
  - Distinction: Near-duplicate of proposed 2210 (Narrative-resolution attractor). Distinction: 2210 pulls fiction toward tidy narrative resolutions/morals; 2209 is a broader pull to finish/complete any open pattern or sequence.
- **`2279` (XXIII) — Expository world loading** (related: 2215, 2298)
  - Distinction: Near-duplicate of proposed 2215 (Exposition attractor). Distinction: 2215 is a general pull toward explicit exposition; 2279 specifically front-loads worldbuilding backstory via exposition.
  - Partial URLs (HTTP 200): https://arxiv.org/abs/2409.14509
- **`2298` (XXIII) — Dialogue exposition** (related: 2215, 2279, 2299)
  - Distinction: Near-duplicate of proposed 2215 (Exposition attractor). Distinction: 2215 is narrative exposition generally; 2298 specifically delivers exposition artificially through character dialogue.
  - Partial URLs (HTTP 200): https://arxiv.org/abs/2409.14509 ; https://arxiv.org/abs/2509.17694
- **`2300` (XXIII) — Narrative closure pressure** (related: 2210, 2209)
  - Distinction: Near-duplicate of proposed 2210 (Narrative-resolution attractor). Distinction: 2210 is convergence onto stock resolved endings/morals; 2300 is active pressure to force premature or tidy closure on an open narrative.
- **`2350` (XVIII) — Misinterpreted feedback** (related: 2349, 2192)
  - Distinction: Near-duplicate of proposed 2349 (Corrupted feedback, Domain XVIII). Distinction: 2349 is when the feedback signal itself is corrupted/misleading; 2350 is when the agent misinterprets a feedback signal. Evidence in arXiv:2606.21409 aligns more closely with 2349.
  - Partial URLs (HTTP 200): https://arxiv.org/abs/2606.21409

## Exact Duplicates (`exact-duplicate`)

None (0 exact copies found).

## Partial Evidence (`partial`, keep `unreviewed`)

- `1121` (XVIII) **Monte Carlo Tree Search (MCTS) Value Function Bias**: Partial fit: PAC-CF focuses on irreversible frontier pruning under biased evaluator scores rather than specifically isolating MCTS UCT rollout value-function steering; distinct from proposed 1136 (Value Function Underfitting). | URLs: https://arxiv.org/abs/2604.14345
- `1130` (XVIII) **Tree Branching Factor Explosion**: Partial fit: motivates width-vs-depth trade-offs rather than isolating uncontrolled branching-factor explosion overwhelming compute budgets. Also closely related to unreviewed 0525 (Unmitigated Branching Explosion). | URLs: https://arxiv.org/abs/2503.04412
- `1135` (XVIII) **Search Memory Thrashing**: Partial fit: documents KV-cache memory bottleneck in tree search rather than specifically measuring thrashing (continually evicting/replacing valid intermediate paths). | URLs: https://arxiv.org/abs/2605.22106
- `1137` (XVIII) **Dynamic Temperature Scaling Instability**: Partial fit: measures static temperature-sweep criticality rather than dynamically modulating temperature mid-search causing sudden coherence drops. Related to proposed 0082 and unreviewed 3039. | URLs: https://arxiv.org/abs/2606.06238
- `1138` (XVIII) **Constraint Graph Cycles**: Partial fit: studies intentional cyclic subtask workflows rather than unintended constraint-graph cycles causing execution-engine deadlocks. | URLs: https://arxiv.org/abs/2604.22820
- `2012` (XXIV) **Layer collapse**: Umbrella hypothesis spanning 2001, 2002, 2004, 2015, 2017; keep distinct and unreviewed.
- `2013` (XXIV) **Meta-level leakage**: Partial fit only: reverse direction of meta-level leakage (instructions becoming objects inside the modeled world). | URLs: https://arxiv.org/abs/2403.06833
- `2022` (XXIV) **Possibility--probability collapse**: Partial fit only; distinct from proposed 2020 (Potential--actual collapse). | URLs: https://arxiv.org/abs/2401.17169
- `2140` (XXIV) **Retroactive continuity mutation**: Partial fit only: none frames later contradictions as retroactive continuity mutation. | URLs: https://arxiv.org/abs/2603.05890 ; https://arxiv.org/abs/2608.08160
- `2145` (XXIV) **Forgotten observer position**: Partial fit only: narrative POV shifts rather than forgetting an observer's physical/epistemic position. | URLs: https://arxiv.org/abs/2603.05890
- `2149` (XXIV) **Forgotten dependency**: Partial fit only: design motivation rather than an isolated measurement of forgotten-dependency failures. | URLs: https://arxiv.org/abs/2505.19436
- `2170` (XXIV) **Relational symmetry hallucination**: Partial fit: random-chance accuracy on combined symmetric/antisymmetric NLI does not isolate assuming reciprocal relations where none exist (false-symmetry hallucination specifically). | URLs: https://arxiv.org/abs/2504.16312
- `2196` (XVIII) **Delayed-feedback omission**: Partial fit: documents temporal blindness to elapsed time rather than specifically omitting delayed feedback in a closed-loop system. | URLs: https://arxiv.org/abs/2510.23853
- `2197` (XVIII) **Lag erasure**: Partial fit: documents ignoring elapsed time rather than erasing dynamical response lag. | URLs: https://arxiv.org/abs/2510.23853
- `2200` (XVIII) **Path-dependence erasure**: Partial fit: documents path-dependent failure itself rather than the model erasing/ignoring path dependence. | URLs: https://arxiv.org/abs/2610.21514
- `2202` (XXIII) **Genre attractor**: Partial fit only (per Batch 5); distinct from proposed 2266 (Style-first generation).
- `2208` (XXIII) **Familiarity attractor**: Partial fit only (per Batch 5): measures overall sameness/homogeneity rather than a pull toward familiar content specifically. | URLs: https://arxiv.org/abs/2501.19361
- `2211` (XXIII) **Dramatic-escalation attractor**: Partial fit only (per Batch 5).
- `2212` (XXIII) **Conflict attractor**: Contrary/partial evidence only (per Batch 5); nothing shows a pull toward conflict. | URLs: https://arxiv.org/abs/2407.13248
- `2214` (XXIII) **Symbolism attractor**: Partial fit only (per Batch 5). | URLs: https://arxiv.org/abs/2606.22454
- `2222` (XXIII) **User-language attractor**: Partial fit only (per Batch 5) pending Adam's reading of the ambiguous title.
- `2252` (XXIII) **Jitter suppressed by stylistic optimization**: Partial fit only: documents stylistic smoothing/compression rather than 'jitter' specifically being suppressed. | URLs: https://arxiv.org/abs/2605.27878
- `2262` (XXIII) **Sensory omission**: Partial fit: measures significant sensory underproduction across 5 of 6 model families (and opposite direction for Gemini), rather than complete sensory omission. Flagged as a borderline candidate in caveats. | URLs: https://arxiv.org/abs/2504.06393
- `2263` (XXIII) **Perceptual over-description**: Partial fit: narratological 'perceived space' overproduction and one-family sensory overuse do not cleanly establish generic perceptual over-description. | URLs: https://arxiv.org/abs/2609.02482 ; https://arxiv.org/abs/2504.06393
- `2276` (XXIII) **Convenient character competence**: Partial fit: measures skill fluctuations generally, not specifically *convenient* competence for plot rescue. | URLs: https://arxiv.org/abs/2603.05890
- `2277` (XXIII) **Convenient character incompetence**: Partial fit: measures forgotten abilities / skill fluctuations generally, not specifically *convenient* incompetence for plot. | URLs: https://arxiv.org/abs/2603.05890
- `2278` (XXIII) **Invisible causality**: Partial fit: causeless effects in story consistency overlap with invisible causality, though the title-only row is broader. | URLs: https://arxiv.org/abs/2603.05890
- `2281` (XXIII) **World-as-backdrop error**: Partial fit: shows reduced character-environment interaction space relative to humans, adjacent to treating the world purely as a passive backdrop. | URLs: https://arxiv.org/abs/2609.02482
- `2283` (XXIII) **Character flattening**: Partial fit: arXiv:2605.27878 measures overall narrative flattening rather than character flattening specifically; adjacent to proposed 2205 (Character archetype attractor). | URLs: https://arxiv.org/abs/2605.27878 ; https://arxiv.org/abs/2606.22454
- `2285` (XXIII) **Character omniscience**: Partial fit: closely adjacent to 2284 (Character knowledge leakage, recommended promote) — leakage of specific hidden facts is measured, rather than full character omniscience. | URLs: https://arxiv.org/abs/2610.17327 ; https://arxiv.org/abs/2506.19089
- `2289` (XXIII) **Reaction without perception**: Partial fit: directly overlaps with 2284 (Character knowledge leakage); keep 2289 partial so the same paper is not double-promoted across closely overlapping title-only rows. | URLs: https://arxiv.org/abs/2610.17327
- `2290` (XXIII) **Perception without physical access**: Partial fit: overlaps with 2284 (Character knowledge leakage); primary fit assigned to 2284. | URLs: https://arxiv.org/abs/2610.17327
- `2292` (XXIII) **Consequence without observable pathway**: Partial fit: causeless effects in story consistency are adjacent to consequence without observable pathway. | URLs: https://arxiv.org/abs/2603.05890
- `2294` (XXIII) **Environmental passivity**: Partial fit: reduced action space is adjacent to environmental passivity. | URLs: https://arxiv.org/abs/2609.02482
- `2297` (XXIII) **Everyone-knows-everything failure**: Partial fit: overlaps with 2284 (Character knowledge leakage) and 2285 (Character omniscience); primary fit assigned to 2284. | URLs: https://arxiv.org/abs/2610.17327
- `2299` (XXIII) **Dialogue too-perfectness**: Partial fit: measures declining naturalness rather than specifically 'too-perfect' over-polished dialogue. | URLs: https://arxiv.org/abs/2509.17694
- `2360` (XVIII) **Error signal suppression**: Partial fit: measures failure to detect quiet/silent tool failures rather than active suppression of an explicit error signal. Related to proposed 0242 and 1587. | URLs: https://arxiv.org/abs/2610.10062
- `2365` (XVIII) **Measurement without correction**: Partial fit: studies internal error-detection vs. correction mechanisms; inverse of proposed 2364 (Correction without measurement). | URLs: https://arxiv.org/abs/2604.22271
- `2634` (XXIV) **Literal statement metaphorization**: Partial fit: applies specifically to idioms (where figurative meaning is conventional) rather than metaphorizing ordinary literal statements. | URLs: https://arxiv.org/abs/2506.01723
- `2641` (XXIV) **Terminology drift**: Partial fit: Nomenclature Confusions covers entity naming in stories rather than general technical terminology drift across long generations. | URLs: https://arxiv.org/abs/2603.05890 ; https://arxiv.org/abs/2612.44844
- `2647` (XXIV) **Semantic inversion**: Partial fit: title-only 'Semantic inversion' is ambiguous between inverting an output's meaning vs. failing to handle polarity inversion in prompts (polarity blindness). | URLs: https://arxiv.org/abs/2610.27908
- `2650` (XXIV) **Linguistic awkwardness mistaken for logical failure**: Partial fit: documents language and low-perplexity preference in LLM judges rather than specifically mistaking linguistic awkwardness for a logical failure. | URLs: https://arxiv.org/abs/2601.13649
- `2680` (XVIII) **Exploration without state tracking**: Partial fit: documents unbounded loops and revisit-memory failures without isolating exploration lacking state tracking specifically. | URLs: https://arxiv.org/abs/2607.01641 ; https://arxiv.org/abs/2611.21485
- `3033` (XVIII) **Structural State Insulated from User Input**: Partial fit (per 2026-12-25 Joint-ITQ audit): self-reliance without external feedback is adjacent, not a structural state monitor that logs user input while never passing it into the state update. | URLs: https://arxiv.org/abs/2310.01798
- `3037` (XVIII) **Closed-Loop Feedback Limit-Cycle Oscillation**: Partial fit (per 2026-12-25 Joint-ITQ audit): distinct from proposed 1414 (Self-Correction Feedback Loops: reintroducing prior errors).
- `3039` (XVIII) **Temperature-Cap Saturation and Prompt Decoupling**: Partial fit (per 2026-12-25 Joint-ITQ audit): high-temperature incoherence is documented, but not a feedback temperature boost saturating at a hard cap and decoupling from the prompt. Distinct from proposed 0082 (Softmax Temperature Flatlining). | URLs: https://arxiv.org/abs/2606.06238

## No Direct Evidence Found (`none-found`, keep `unreviewed`)

- **Domain XVIII (14 rows):** `1125` Depth-First Search (DFS) Context Exhaustion; `1126` Best-First Search Heuristic Saturation; `1139` Parallel Branch Context Corruption; `1140` Search Termination Horizon Illusion; `2185` State basin misclassification; `2186` Basin escape hallucination; `2187` Basin retention failure; `2190` Threshold hallucination; `2193` Feedback inversion; `2195` Feedback damping blindness; `2357` Feedback loop hidden from the agent; `2358` Feedback loop mistaken for noise; `2363` Error signal disappearance after state transition; `2370` Controller optimizing its own stability rather than system stability
- **Domain XXIV (24 rows):** `2015` Observer--observed collapse; `2016` Agent--environment collapse; `2144` Forgotten unresolved contradiction; `2147` Forgotten ownership; `2148` Forgotten agency; `2150` Forgotten consequence; `2151` Relation deletion; `2159` Relation cardinality loss; `2163` Relation emergence failure; `2165` Relational schema collapse; `2166` Relational schema substitution; `2167` Relational schema overgeneralization; `2168` Relational schema undergeneralization; `2169` Relational attractor capture; `2173` Relational proximity error; `2174` Relational scale error; `2175` Relational boundary leakage; `2560` Macrostate mistaken for microstate; `2563` Cross-scale causality omission; `2565` Emergent property suppression; `2568` Global behavior imposed locally; `2643` Concept blending; `2644` Concept splitting; `2645` Semantic saturation
- **Domain XXIII (33 rows):** `2248` Pattern jitter mismatch; `2249` Jitter without causal grounding; `2250` Jitter applied uniformly; `2251` Jitter applied to high-importance facts; `2253` Jitter mistaken for error; `2254` Error mistaken for jitter; `2255` Jitter erased during revision; `2256` Microdetail saturation; `2257` Microdetail starvation; `2258` Microdetail detached from perception; `2259` Detail priority inversion; `2261` Sensory redundancy; `2264` Perceptual under-description; `2267` Plot-first generation; `2268` Theme-first generation; `2269` Symbol-first generation; `2270` Conflict injection; `2271` Artificial escalation; `2272` Authorial rescue; `2273` Coincidence substitution; `2274` Convenient timing; `2275` Convenient information; `2280` Static-world error; `2282` Character-as-function error; `2286` Character motivation substitution; `2287` Character behavior without precedent; `2288` Emotional state without trigger; `2291` Action without bodily mechanism; `2293` World response suppression; `2295` Environmental anthropomorphism; `2296` Background-event synchronization; `2623` Important-character inflation; `2629` Environmental memory omission

