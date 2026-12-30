# Domain I deep dive: Embeddings, Representations & Latent Space (2026-12-29)

Date: 2026-12-29 (America/Los_Angeles). Requested by Adam ("Do a deep dive into domain I").
Starting point: `/workspace/gh-push` at `ca0495f` (= origin/main). Backup: `/workspace/failure-catalog/backups/pre_domain_I_deep_dive_20261229_042311/`.

## Scope and a count correction

- The brief described Domain I as 13 rows with 6 external URLs. That is the stale figure in the `DOMAIN_BOUNDARIES.md` header. Before this pass, `domain_index.csv` assigned **19** rows to Domain I: the 17 rows whose `section` starts with `I: ` (0001-0011 plus overflow rows 3030, 3031, 3032, 3035, 3040, 3041) and 1544 and 1546 (section LXIX, assigned by content). Of those 19, **10** cited an external non-repo URL.
- All 19 were reviewed. New Domain I rows use free ids inside the Domain I id range 0001-0080 (0012-0022 were unused), placed after 0011 so ids stay ascending. `build_domain_index.py` assigns them to Domain I by id range.
- No status was changed. No `unreviewed` row was promoted or given a `source`. `result` was not touched.

## Method

- Searched the web and arXiv for each existing Domain I row and for each candidate missing failure mode. Every cited URL was fetched (HTTP 200) and its title checked against the citation.
- Checked every candidate against all columns of `catalog.csv` and against `aliases.csv`. Where an existing row already covered the candidate, the evidence was appended to that row instead of adding a new one. Near-duplicates were kept distinct and cross-linked with distinction notes.

## Per-row evidence for the existing Domain I rows

| ID | Status | Title | Evidence found (2026-12-29) | Action |
|---|---|---|---|---|
| 0001 | unreviewed | Gradient Saturation Dissociation | Nothing found tying vanishing/exploding gradients in online context re-weighting to representation collapse. Nearest lead, Neural Collapse in Test-Time Adaptation (arXiv 2512.10421), is about sample-wise misalignment, not a fit. | Gap noted in `example`. Not a promotion candidate. |
| 0002 | proposed | Semantic Embedding Contagion | arXiv 2310.19156 (Poisoning Retrieval Corpora by Injecting Adversarial Passages): 50 passages optimized on Natural Questions mislead >94% of questions in financial documents or forums. arXiv 2504.17884 optimizes poisoned documents directly in embedding space. | Appended to `example`, appended URLs to `source`, linked 0022. |
| 0003 | proposed | Contextual Memory Inversion | arXiv 2609.38866 (stale binding: models answer with an old value after an update; attention drift toward old values) and arXiv 2610.05281 (agents reuse stale tool observations). Partial fit: earlier state overrides current information, but not studied as a latent-representation effect. Previously only local probe paths were in `source`. | Appended to `example`; appended URLs to `source` (now externally sourced). |
| 0004 | unreviewed | Latent Manifold Fracture | Partial lead only: grokking studies tie abrupt behavioral transitions to representation reorganization in training (arXiv 2612.26251), while arXiv 2301.05217 argues grokking is gradual. Neither shows inference-time discontinuous jumps causing erratic output. | Noted in `example`. Not recommended. |
| 0005 | proposed | Anisotropic Vector Clumping | arXiv 2109.04404 (rogue dimensions dominate cosine similarity) and arXiv 2606.29571 (anisotropy decides when cosine is beaten by rank/L1 metrics). | Appended; near-duplicate note for 0016; linked 0016. |
| 0006 | proposed | Orthogonality Loss in Constraint Space | No additional outside evidence specific to this row. | Note appended to `example`. |
| 0007 | unreviewed | Activation Bleed across Attention Layers | Nothing found. | Gap noted in `example`. Not recommended. |
| 0008 | proposed | Dimension Saturation Collapse | arXiv 2110.09348 (dimensional collapse in contrastive self-supervised learning). Partial fit: same rank loss, but in contrastive visual pre-training rather than across transformer depth. | Appended; linked 0019. |
| 0009 | unreviewed | Latent Drift Velocity Acceleration | Partial, behavioral leads only: arXiv 2505.06120 (average 39% multi-turn drop); arXiv 2510.07777 finds drift settles into stable equilibria, which cuts against "exponentially compounding"; arXiv 2605.12922. | Noted in `example`. Not recommended. |
| 0010 | proposed | Projection Matrix Quantization Noise | arXiv 2609.24322: a quantized model that keeps classification accuracy still changes 33-46% of top-1 retrieval results. arXiv 2609.16391: at INT2, retention ranges from 1.3% to 65.9% across embedder families. | Appended. |
| 0011 | proposed | Under-Trained Glitch Token Activation | arXiv 2608.03494 and arXiv 2505.20133 on initializing new token embeddings (related, about newly added tokens; see 3040). | Appended. |
| 1544 | proposed | Low-Rank Latent Assumption Violation | No additional outside evidence found. | Note appended to `example`. |
| 1546 | proposed | Shared-Latent Single Point of Failure | No study measuring correlated cross-head errors from a shared latent found; still derived-from-design. | Note appended to `example`. |
| 3030 | proposed | Lossy Cue Mapping via Hash Collisions | No new evidence; near-duplicate note for 0017. | Note appended; linked 0017. |
| 3031 | proposed | Positional Collapse in Mean-Pooled Context Representations | arXiv 2606.18781 (document-side early compression) is evidence dilution, not order loss; filed as 0020. | Appended; linked 0020. |
| 3032 | unreviewed | Asymptotic Cue Attenuation from Length Normalization | Partial fit: arXiv 2410.24200 (Length-Induced Embedding Collapse) shows long-text embeddings cluster, attributed to attention as a low-pass filter, not to division by sequence length. | Noted in `example`. Not recommended (partial). |
| 3035 | unreviewed | Prompt Dominance and Vector Dilution | Partial leads only: arXiv 2606.18781 (filed as 0020) and arXiv 2512.06744 (bare-word embeddings). Neither tests a prompt pooled with a reply. | Noted; linked 0020. Not recommended. |
| 3040 | unreviewed | Semantic Decoupling of New-Symbol Definitions | Partial fit: arXiv 2608.03494 and arXiv 2505.20133 show new-token initialization strongly affects adaptation, but neither tests a definition stored outside latent space. | Noted. Not recommended (partial). |
| 3041 | unreviewed | Latent-Space Rotation Invalidating Static Feedback Projections | Partial lead: arXiv 2506.00037 shows updated embedding models become incompatible with old indexed vectors (filed as 0015). Not the static-feedback-projection mechanism. | Noted; near-duplicate note; linked 0015. Not recommended (partial). |

## New rows (11 `proposed` / `failure` rows, Domain I, ids 0012-0022)

| ID | Title | Key sources (opened, HTTP 200, title checked) |
|---|---|---|
| 0012 | Negation Blindness in Text Embeddings | https://arxiv.org/abs/2504.00584 ; https://arxiv.org/abs/2607.23271 |
| 0013 | Text Embedding Inversion Revealing Source Text | https://arxiv.org/abs/2310.06816 ; https://arxiv.org/abs/2502.11308 ; https://arxiv.org/abs/2611.05716 ; https://arxiv.org/abs/2507.07700 |
| 0014 | Cross-Lingual Embedding Misalignment and Language-Identity Dominance | https://arxiv.org/abs/2601.09732 ; https://arxiv.org/abs/2601.04768 ; https://arxiv.org/abs/2605.24556 |
| 0015 | Embedding Model Version Drift Breaking Compatibility with Stored Vectors | https://arxiv.org/abs/2506.00037 |
| 0016 | Rogue Dimensions Dominating Embedding Similarity | https://arxiv.org/abs/2109.04404 ; https://arxiv.org/abs/2606.29571 |
| 0017 | Superposition Interference Among Polysemantic Features | https://arxiv.org/abs/2209.10652 ; https://arxiv.org/abs/2210.01892 ; https://arxiv.org/abs/2512.13568 |
| 0018 | Social Stereotypes Encoded as Directions in Embedding Space | https://arxiv.org/abs/1607.06520 ; https://arxiv.org/abs/1904.03310 |
| 0019 | Out-of-Distribution Feature Collapse | https://arxiv.org/abs/2102.11409 |
| 0020 | Long-Document Evidence Dilution in Single-Vector Encoding | https://arxiv.org/abs/2606.18781 |
| 0021 | Dimensional Limit on Top-k Combinations Returnable by Single-Vector Retrieval | https://arxiv.org/abs/2508.21038 |
| 0022 | Retrieval Jamming by Blocker Documents | https://arxiv.org/abs/2406.05870 ; https://genai.owasp.org/llm2026/llm092026-vector-and-embedding-weaknesses/ |

Notes on individual rows:
- 0016 is filed as the cosine-similarity pitfall: rogue dimensions dominate the similarity measure.
- 0019 rests on one source about deep kernel learning feature extractors in vision, not LLM embeddings.
- 0017 notes that arXiv 2512.13568 disputes the link between superposition and adversarial vulnerability; the interference and interpretability cost is the core claim.
- 0022 was not in the candidate list. It came from OWASP LLM09:2026 and is distinct from 1090 RAG Context Poisoning (availability/refusal rather than attacker-chosen content).
- Several new rows (0013, 0015, 0020, 0021, 0022) concern embedding stores and retrieval, which `DOMAIN_BOUNDARIES.md` lists under XVI for "embedding or retrieval weaknesses in a RAG store". They were placed in Domain I because the brief asked for Domain I ids. Adam may want to reassign them to XVI.

## Candidate areas already covered (updated instead of added)

| Candidate | Existing coverage | Action |
|---|---|---|
| Anisotropy and representation collapse | 0005 Anisotropic Vector Clumping; 0008 Dimension Saturation Collapse | Evidence appended to 0005 and 0008. |
| Hubness in high-dimensional retrieval | 1091 Dense Retrieval Boundary Shadowing (Domain XVI), already citing arXiv 2612.20045 on query-centred hubs; aliases note 0002 loosely resembles hubness | No change to 1091 (evidence already present). No new row. |
| Tokenization effects on embeddings | 0011 glitch tokens; 0156 Sub-Tokenization Boundary Shattering; 1163 Ecosystem Tokenizer Incompatibility | Related new-token initialization evidence appended to 0011. |
| Adversarial or poisoned embeddings in RAG | 0002; 1090 RAG Context Poisoning (cites PoisonedRAG, arXiv 2402.07867) | Evidence appended to 0002. |
| Matryoshka or quantization truncation loss | 1096 Vector DB Index Quantization Loss; 0010 | arXiv 2605.16608 and arXiv 2508.17744 find embeddings robust to truncation unless heavily truncated (>=70-80%), so a truncation-loss row is not well supported. Quantization evidence appended to 0010. |
| Embedding inversion | 2009 Representation inversion is unrelated (using a model of a relation as evidence for the relation); 1157 is prompt inversion | New row 0013, linked to 1157. |

## Near-duplicate checks

- 0015 vs 3041 (unreviewed): both involve a changed representation space invalidating old coordinates. Kept distinct: 0015 is deployed embedding-model version drift against stored index vectors; 3041 is a static feedback projection after vocabulary expansion and basis recomputation. Cross-linked, notes on both.
- 0016 vs 0005: kept distinct (similarity measure dominated by a few coordinates vs cone geometry). Cross-linked, notes on both.
- 0017 vs 3030: kept distinct (learned superposition vs explicit hash projection). Cross-linked, note on 3030.
- 0020 vs 3035 (unreviewed), 3031, 1094: kept distinct (dilution of a decisive span in a long-document vector vs prompt/reply pooling, order loss, and query-document asymmetry). Cross-linked.
- 0003 vs 1562: already flagged as near-duplicate candidates in `aliases.csv`; unchanged.
- No exact copies found; nothing merged.

## Recommended promotions (for Adam's decision; none applied)

- **None.** No `unreviewed` Domain I row gained evidence that completely fits its stated mechanism. 3032, 3040, 3041, 0004 and 0009 have partial leads only; 0001 and 0007 have none.

## Gaps

- 0001, 0007: no outside evidence found.
- 0006, 1544, 1546: no additional outside evidence found.
- 0004, 0009, 3032, 3035, 3040, 3041: partial leads only.
- Membership inference against retrieval databases (arXiv 2405.20446) and cross-tenant leakage via shared similarity search (OWASP LLM09:2026) were seen but not added; they are privacy/access failures of retrieval stores, closer to XVI/1101, and were outside the brief's candidate list.

## Verification

- `catalog.csv`: 23 columns, UTF-8 without BOM, CRLF; ids ascending and unique. `aliases.csv` keeps its existing LF line endings and catalog order; 11 alias rows added.
- Cell-by-cell diff against the backup: existing cells were only appended to (or `related` extended); no populated cell overwritten; no status or `result` changed; 11 new rows.
- Related links symmetric across the catalog.
- Every `unreviewed` row still has an empty `source`.
- No self-referential source added.

## UPDATE 2026-12-29: follow-up move to Domain XVI

Adam approved moving 0013, 0015, 0020, 0021 and 0022 from Domain I to Domain XVI (Memory, RAG & Knowledge Graph Retrieval). They keep their IDs, sources and links; their section is now `XLVI: MEMORY, RAG & KNOWLEDGE GRAPH RETRIEVAL`, and each has a dated note in `example`. Per `DOMAIN_BOUNDARIES.md`, embedding or retrieval weaknesses in a RAG store belong to XVI.

After this move, Domain I has **25 rows, 17 with external URLs** (8 `unreviewed`), and Domain XVI has **37 rows, 33 with external URLs** (3 `unreviewed`). The earlier report above records the state before the move, when Domain I had 30 rows and 22 with external URLs. Live counts in the reader documentation were refreshed at the same time.

## UPDATE 2026-12-29: later Domain I rows (3051, 3052, 3054, 3055, 3056, 3061)

Later the same day, six more rows were assigned to Domain I by later commits. This section is appended; the analysis above is unchanged and describes the state at the time it was written.

| Row | Title | Status | Source | Research |
|---|---|---|---|---|
| `3051` | Sub-1-Bit Weight Factorization Collapse Without Full-Scale QAT | `unreviewed` | empty (own experiment) | [`littlebit_qwen_2026-12-29/REPORT.md`](littlebit_qwen_2026-12-29/REPORT.md) |
| `3052` | Ultra-Low-Bit Post-Training Quantization Underfitting Collapse | `unreviewed` | arXiv 2402.04291; arXiv 2310.00034 | — |
| `3054` | Posterior Collapse: Latent-Ignoring Underfit Decoder in Variational Autoencoders | `unreviewed` | arXiv 1511.06349 | — |
| `3055` | Extreme-Sparsity Pruning Underfitting Collapse | `unreviewed` | arXiv 2306.11695; arXiv 2301.00774 | — |
| `3056` | Tiny-Model Capacity Underfitting on Factual and Reasoning Prompts | `unreviewed` | arXiv 2305.07759 | — |
| `3061` | XOR Representational Failure: Linear Model Cannot Represent a Non-Linearly-Separable Function | `unreviewed` | Deep Learning book Sec. 6.1; Rumelhart, Hinton & Williams 1986 | — |

- `3051` came from the Dec 29 LittleBit/Qwen2.5 runs (commit `8216db9`). `3052`, `3054`, `3055` and `3056` are underfitting rows (commit `24f32ee`). `3061` is the XOR row (commit `c550af0`). All six are `unreviewed` `hypothesis` rows; no status was changed.
- Five of the six (`3052`, `3054`, `3055`, `3056`, `3061`) cite papers in `source`. They are the first `unreviewed` rows with a non-empty `source`, so the verification line above ("Every `unreviewed` row still has an empty `source`") describes only the state at the time of this deep dive. `3051` records an own experiment in the repository; that is not outside evidence, and its `source` is empty.
- These rows are linked into the underfitting cluster (`1136`, `3049`, `3051`, `0011`, `3052`-`3057`, `3061`). `3054` is also linked to `3060` (GAN mode collapse, Domain XVII). `3051` is linked to `2790` (Testing without repeated trials), which has a dated note on the randomized ITQ initialization seed variance.
- The other later rows `3044`-`3061` are outside Domain I: XIII `3044`, `3045`; XVI `3046`; XVII `3049`, `3053`, `3057`, `3058`, `3059`, `3060`; XX `3047`, `3048`, `3050`.
- Domain I now has **31 rows, 22 with external URLs** (14 `unreviewed`).
