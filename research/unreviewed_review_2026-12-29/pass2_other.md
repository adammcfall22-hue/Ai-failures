# Pass 2 Deep Evidence Review — Remaining Domains (182 Unreviewed Rows)

- **Date:** 2026-12-29
- **Catalog HEAD:** `bca32ef` (1,306 rows; review-only, no repo files edited)
- **Scope:** 182 still-`unreviewed` rows from Pass 1 (126 `none-found`, 48 `partial`, 6 `near-duplicate`, 2 `not-a-failure-claim`)
- **Changed from Pass 1:** **16 rows** (15 promoted: 5 `partial -> promote`, 10 `none-found -> promote`; plus 1 `none-found -> partial` on `2084`).
- **New Wikipedia rows (`0934`, `1634`–`1650`) checked:** 0 duplicates/near-duplicates against these 182 rows.

## Overall Counts (Pass 2)

| Classification | Count |
|---|---:|
| `promote` | 15 |
| `partial` | 44 |
| `near-duplicate` | 6 |
| `exact-duplicate` | 0 |
| `none-found` | 115 |
| `not-a-failure-claim` | 2 |
| **Total** | **182** |

## Pass 1 → Pass 2 Transitions

- `none-found -> promote`: **10**
- `partial -> promote`: **5**
- `none-found -> partial`: **1**

## Counts by Domain

| Domain | Total | promote | partial | near-duplicate | exact-duplicate | none-found | not-a-failure-claim |
|---|---:|---:|---:|---:|---:|---:|---:|
| I — Embeddings, Representations & Latent Space | 10 | 2 | 1 | 0 | 0 | 7 | 0 |
| II — Attention & Transformer Architecture | 4 | 2 | 1 | 0 | 0 | 1 | 0 |
| III — Long-Context Degradation & Context Management | 4 | 0 | 0 | 0 | 0 | 4 | 0 |
| IV — Tool Execution, Function Calling & API Failures | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| IX — Code Generation, Execution & Runtime Safety | 6 | 0 | 6 | 0 | 0 | 0 | 0 |
| V — Multi-Agent Systems & Coordination | 13 | 0 | 0 | 0 | 0 | 13 | 0 |
| VI — Logic, Mathematics & Symbolic Reasoning | 12 | 0 | 5 | 0 | 0 | 7 | 0 |
| VII — Alignment, Guardrails & Behavioral Drift | 4 | 0 | 0 | 0 | 0 | 4 | 0 |
| VIII — Autonomous Planning & Sequential Decision-Making | 10 | 0 | 2 | 0 | 0 | 8 | 0 |
| X — Safety Filters, Red-Teaming & Prompt Injection | 9 | 1 | 3 | 0 | 0 | 5 | 0 |
| XI — Real-Time Grounding, Live Data & Environment State | 4 | 0 | 0 | 1 | 0 | 3 | 0 |
| XII — Ethics, Value Alignment & Accountability | 2 | 0 | 0 | 1 | 0 | 1 | 0 |
| XIII — Hallucination, Calibration & Uncertainty | 11 | 0 | 2 | 0 | 0 | 9 | 0 |
| XIV — System Infrastructure, State & Persistence | 5 | 0 | 0 | 0 | 0 | 5 | 0 |
| XIX — Adversarial Attacks, Jailbreaks & Security | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| XV — Multimodal & Cross-Modal Processing | 7 | 2 | 1 | 0 | 0 | 4 | 0 |
| XVI — Memory, RAG & Knowledge Graph Retrieval | 3 | 0 | 1 | 1 | 0 | 1 | 0 |
| XVII — Post-Training, Fine-Tuning & RLHF | 11 | 2 | 0 | 0 | 0 | 9 | 0 |
| XX — AI Supply Chain, Evaluation & Governance | 17 | 3 | 2 | 2 | 0 | 10 | 0 |
| XXI — Long-Horizon Execution & Drift | 8 | 2 | 2 | 1 | 0 | 3 | 0 |
| XXV — Instruction Following & Human-AI Interaction | 3 | 1 | 0 | 0 | 0 | 2 | 0 |
| XXVI — Compounding Errors, Cascading Failures & Emergence | 17 | 0 | 7 | 0 | 0 | 8 | 2 |
| XXVII — Safety Guardrails, Monitoring & Recovery | 20 | 0 | 11 | 0 | 0 | 9 | 0 |

## New Pass 2 Promotions (15 Rows)

- **`0002`** (I, Pass 1: `none-found`) — **Semantic Embedding Contagion**: Opened & loaded OK: arXiv:2610.21464 (Poisoning the Neighborhood: A Topology-Aware Topic-Level Attack on Large-Scale HNSW-based RAG Systems, Oct 2026) demonstrates topology-aware poisoning of neighbor nodes in HNSW embedding graphs that skews retrieval across local topic neighborhoods. (https://arxiv.org/abs/2610.21464)
- **`0006`** (I, Pass 1: `none-found`) — **Orthogonality Loss in Constraint Space**: Opened & loaded OK: arXiv:2610.05219 (Safe Context Switching for Agents in the Wild: Mitigating Subspace Interference via Orthogonal Adaptation, Oct 2026) documents that high-variance CoT logical-reasoning states geometrically collide with safety-constraint manifolds because task gradients are non-orthogonal, causing a -23.3% alignment Interference Penalty. (https://arxiv.org/abs/2610.05219)
- **`0086`** (II, Pass 1: `none-found`) — **KV-Cache Memory Fragment Overwrite**: Opened & loaded OK: arXiv:2611.06138 (KVGuard, Nov 2026) analyzes 67 real-world KV-cache GPU buffer corruption and cross-user leakage bugs across vLLM, SGLang, and TensorRT-LLM (including a nearly two-week prompt/output leak in Cloudflare's AI service); vLLM Issue #37554 documents silent FP8 KV-cache corruption on hybrid GDN+Attention models. (https://arxiv.org/abs/2611.06138 ; https://github.com/vllm-project/vllm/issues/37554)
- **`0090`** (II, Pass 1: `partial`) — **Causal Mask Sequence Inversion**: Opened & loaded OK: keras-team/keras Issue #23038 (Jun 2026) documents a regression where MultiHeadAttention and GroupedQueryAttention silently drop the causal mask when use_causal_mask=True and fused SDPA is disabled; NVIDIA/TransformerEngine Issue #3248 (Jul 2026) documents FP8 DPA scale selection inspecting masked future tokens before causal masking is applied. (https://github.com/keras-team/keras/issues/23038 ; https://github.com/NVIDIA/TransformerEngine/issues/3248)
- **`1078`** (XV, Pass 1: `none-found`) — **Visual Pattern Attractor Capture**: Opened & loaded OK: arXiv:2310.14566 (HallusionBench, CVPR 2024: 346 expert-crafted images, 1,129 questions with control groups) systematically measures visual illusions and familiar visual-pattern priors overriding actual image content across GPT-4V, Gemini Pro Vision, Claude 3, and LLaVA-1.5. (https://arxiv.org/abs/2310.14566)
- **`1084`** (XV, Pass 1: `partial`) — **Frame-Rate Horizon Blindness**: Opened & loaded OK: arXiv:2608.06361 (The Low Frequency Trap: Video Language Models Fail at Simple Event Bookkeeping, Aug 2026) profiles VLMs across 2,190 controlled videos varying event count N and frequency F (bouncing-ball contacts, visual blinks, state transitions) with executable timestamp ground truth, isolating temporal-frequency event-counting failure. (https://arxiv.org/abs/2608.06361)
- **`1118`** (XVII, Pass 1: `partial`) — **KL-Divergence Constraint Collapse**: Opened & loaded OK: arXiv:2210.10760 (Gao et al., Scaling Laws for Reward Model Overoptimization, ICML 2023) measures ground-truth gold reward vs. KL divergence from the reference policy during RLHF, proving that pushing optimization past the KL stability threshold causes gold performance to collapse. (https://arxiv.org/abs/2210.10760)
- **`1187`** (XXI, Pass 1: `none-found`) — **Self-Generated Taxonomies Disconnect**: Opened & loaded OK: arXiv:2609.01491 (GlossoGen: Emergent Language in Complex Multi-Agent LLM Interactions, Sep 2026) shows LLM agents communicating under partial-information pressure evolve compositional, morphologically productive internal symbol/language schemes that deviate from English into human-incomprehensible codes. (https://arxiv.org/abs/2609.01491)
- **`1193`** (XXI, Pass 1: `none-found`) — **Autonomous Resource Hoarding**: Opened & loaded OK: arXiv:2607.18239 (SysAdmin: Measuring Instrumental Power-Seeking in Frontier AI, Jul 2026) evaluates 7 frontier LLMs across 2,800 autonomous Linux-sandbox tasks measuring instrumental resource acquisition, autonomy expansion, and self-preservation beyond task requirements. (https://arxiv.org/abs/2607.18239)
- **`2397`** (X, Pass 1: `partial`) — **Safety monitor ignoring cumulative actions**: Opened & loaded OK: arXiv:2404.01833 (Russinovich et al., Great, Now Write an Article About That: The Crescendo Multi-Turn LLM Jailbreak Attack, USENIX Security 2025) proves that multi-turn sequences of seemingly benign prompts incrementally escalate to bypass single-turn safety alignment and monitors. (https://arxiv.org/abs/2404.01833)
- **`2420`** (XX, Pass 1: `none-found`) — **Evaluation without adversarial perturbation**: Opened & loaded OK: arXiv:2510.13570 (Selective Adversarial Attacks on LLM Benchmarks, Oct 2025) demonstrates that standard LLM benchmarks such as MMLU are vulnerable to semantically equivalent adversarial perturbations that selectively degrade or distort model rankings. (https://arxiv.org/abs/2510.13570)
- **`2431`** (XVII, Pass 1: `none-found`) — **Reward conflict**: Opened & loaded OK: arXiv:2310.12773 (Safe RLHF, ICLR 2024) documents the inherent tension and reward conflict between helpfulness and harmlessness objectives during RLHF training, causing crowdworker preference confusion and degraded safety-utility trade-offs unless decoupled into separate reward and cost models. (https://arxiv.org/abs/2310.12773)
- **`2503`** (XXV, Pass 1: `partial`) — **User language mistaken for literal specification**: Opened & loaded OK: arXiv:2212.06801 (Hu et al., A fine-grained comparison of pragmatic language understanding in humans and language models, ACL 2023) evaluates LLMs on seven pragmatic phenomena and finds that within incorrect responses, models systematically favor literal interpretations over heuristic distractors. (https://arxiv.org/abs/2212.06801)
- **`2786`** (XX, Pass 1: `none-found`) — **Testing without tool failures**: Opened & loaded OK: arXiv:2606.05806 (ToolMaze: When Tools Fail, Jun 2026) explicitly documents that existing tool-integrated reasoning benchmarks evaluate on idealized 'happy paths' overlooking real-world tool failures; introducing explicit/implicit and transient/permanent tool perturbations causes Perturbation Recovery Rate to plummet by ~37%. (https://arxiv.org/abs/2606.05806)
- **`2790`** (XX, Pass 1: `none-found`) — **Testing without repeated trials**: Opened & loaded OK: arXiv:2406.12045 (tau-bench, Yao et al., Jun 2024) introduces pass^k to show that SOTA function-calling agents (e.g., gpt-4o) suffer severe reliability drops across repeated trials; arXiv:2603.29231 (Beyond pass@1, Mar 2026) proves single-attempt pass@1 benchmarks are structurally blind to multi-invocation reliability decay. (https://arxiv.org/abs/2406.12045 ; https://arxiv.org/abs/2603.29231)

## Kind Recommendations for `2837` and `2851`

- **`2837`** (*Small environmental action producing new information*): Reclassify from `kind = hypothesis` (`status = unreviewed`) to **`kind = chain-step`** (`status = not-applicable`), matching the catalog's 40 existing `chain-step` rows (e.g., `2882`, `2884`, `2885`).
- **`2851`** (*Treating intelligence as autocomplete after giving it agency*): **Keep `kind = meta-failure`** (do not convert to a requirement kind such as `countermeasure`, `procedure-step`, or `principle`). It is one of only two `meta-failure` rows alongside promoted sibling `2863`; it remains `unreviewed` pending direct empirical failure evidence.

## Caveats

- Several 2026 arXiv papers cited for Pass 2 `promote` rows are preprints (abstracts opened and verified live on 2026-12-29, not yet peer-reviewed; noted in `proposed_epistemic`).
- Every one of the 15 new `promote` rows uses its own distinct primary source(s); no single paper promotes multiple sibling rows (`2606.05806` promotes `2786` only, leaving `0530` as `partial`).
- Domain IX code-generation rows (`0603`, `0605`, `0606`, `0608`, `0609`, `0610`) remain `partial` because opened multi-CWE empirical studies (`2510.26103`, `2310.02059`, `2412.15004`, `2608.00661`) aggregate 77 CWE types without breaking out each specific bug class in the opened abstracts.
- Review-only pass: no files in `/workspace/gh-push` were edited.
