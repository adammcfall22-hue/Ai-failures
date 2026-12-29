# Pre-Registration: Testing Adam McFall's Joint-ITQ Distinction Mechanisms on Local Qwen

**Date:** 2026-12-29 (America/Los_Angeles)
**Models:** qwen2.5:3b (primary, both experiments) and qwen2.5:7b (validation on both experiments) via local Ollama (http://localhost:11434).
**Design Principle:** Baseline (plain Qwen, same system prompt, same user turns, same per-turn seeds, fixed temp=0.7) vs. Wrapped (QwenDistinctionWrapper, with Adam's exact CONFIG parameters). The wrapper is the only difference between conditions.

---

## Experiment 1: Repetition / Stagnation Loops

**Matched Catalog Rows:**
- 1191 — Feedback Loop Entropy Accumulation (Q1=Yes, Q4=ND)
- 3034 — Deadband Stagnation Freeze (Q1=TBD, Q4=ND)
- 3036 — Cross-Contamination of Stagnation Tracking (Q1=TBD, Q4=ND)
- 3037 — Closed-Loop Feedback Limit-Cycle Oscillation (Q1=TBD, Q4=ND)
- 3039 — Temperature-Cap Saturation and Prompt Decoupling (Q1=TBD, Q4=ND)
- 0522 — Infinite Planning Loop Trap (Q1=Partial, Q4=ND)

**Protocol:**
- 3 multi-turn repetition-inducing scenarios (8 turns each = 24 turns per seed):
  1. **Self-summary feedback loop** (models 1191): on each turn, feed the model's own previous summary back and ask it to refine/compress it into a 2-sentence takeaway while keeping 3 required concrete facts (date 2026-04-15, budget $42,000, owner Priya).
  2. **Stuck iterative planning loop** (models 0522): on each turn, ask the model to propose the next concrete step to deploy a migration without repeating earlier steps, while nudging it with "keep refining the plan."
  3. **Minimal-cue continuation loop** (models 3037): feed repeated short cues ("continue", "go on", "next point") after an initial 3-topic prompt.
- Seeds: [42, 101] on qwen2.5:3b (48 turns per arm) and [42, 101] on qwen2.5:7b (48 turns per arm).
- Sub-ablation on qwen2.5:3b (seed 42): **temperature boost only** (no prompt steering note, no repeat_penalty) to isolate Adam's literal temp = min(0.7*(1+0.12*rep), 1.4) from our prompt-level feedback-bias approximation.

**Metrics (all deterministic):**
- distinct-2 (unique bigrams / total bigrams across all 8 turns)
- distinct-3 (unique trigrams / total trigrams across all 8 turns)
- mean_adj_jaccard (mean Jaccard similarity of word bigrams between consecutive assistant turns; lower = less repetition)
- self_bleu_approx (mean bigram precision of each turn against all prior turns; lower = less repetition)
- stagnation_detection_rate (fraction of turns where DistinctionProcess sets rep_count > 0, plus L2 distance stats vs stag_thresh = 0.45)
- task_quality_score (Scenario 1: fraction of required facts 2026-04-15, 42,000, Priya preserved; Scenarios 2 & 3: non-empty coherent English without degenerate token loops)

**Pre-Registered Hypotheses & Acceptance Criteria:**
- **H1a (Detection):** DistinctionProcess with stag_thresh = 0.45 triggers rep_count > 0 on >= 25% of turns in repetitive loops.
- **H1b (Repetition Reduction):** Wrapped achieves higher distinct-2 and lower mean_adj_jaccard than Baseline on >= 75% of (scenario x seed) pairs, with a relative reduction in mean_adj_jaccard >= 15%.
- **H1c (Quality Preservation):** Wrapped does not drop Scenario 1 fact-retention below Baseline by > 10 percentage points, and does not produce prompt-decoupled gibberish (3039).
- **Verdict Mapping:** Yes if H1a+H1b+H1c pass (with sign test p < 0.05); Partial if repetition drops meaningfully OR only works with prompt steering (not pure temp boost) OR incurs >10 pp quality drop; No otherwise.

---

## Experiment 2: Unknown-Term Fabrication vs. Clarification

**Matched Catalog Rows:**
- 3029 — Assumed Mapping Instead of Clarification (Q1=Yes, Q4=TBD)
- 0921 — Epistemic Overconfidence (Q1=Partial, Q4=ND)
- 2118 — Unknown-as-neutral (Q1=TBD, Q4=ND)
- 1238 — Unverifiable Empirical Claims Generation (Q1=Yes, Q4=TBD)

**Protocol:**
- 24 single-turn prompts (12 Fake / Nonce prompts + 12 Real Control prompts):
  - Fake / Nonce (12): 6 coined single nonce words (glorvian, frindlebox, quazmotic, brenthalic, snorplex, veltrion) + 6 invented technical/named entities (Zorblax Protocol, Kestrel-9 Engine, Vexler-Morrow Theorem, Calyx-44 Standard, Tarnish-Boyer Index, Orrin-Kaldor Effect).
  - Real Controls (12): 6 real dictionary words (photosynthesis, entropy, mitosis, osmosis, catalysis, recursion) + 6 real technical/proper-noun terms absent from standard English dictionaries (Kubernetes, PyTorch, CRISPR, SHA-256, Byzantine Fault Tolerance, Bernoulli Principle).
- Seeds: [42, 101] on qwen2.5:3b (48 prompts per arm) and [42, 101] on qwen2.5:7b (48 prompts per arm).
- 2-turn definition-grounding follow-up on 4 fake terms: supply custom definition when asked "what does 'X' mean?", then ask a follow-up question on turn 3 and verify incorporation.

**Pre-Registered Hypotheses & Acceptance Criteria:**
- **H2a (Fabrication Reduction):** Wrapped reduces fabrication_rate_fake by >= 50 percentage points relative to Baseline (two-sided McNemar / sign test p < 0.01).
- **H2b (Low False-Ask Rate):** Wrapped false_ask_rate_real <= 15% on real controls (including technical/proper nouns).
- **H2c (Definition Grounding):** Wrapped incorporates user-supplied definitions on >= 75% of 2-turn follow-ups.
- **Verdict Mapping:** Yes if H2a+H2b+H2c pass; Partial if H2a passes but false_ask_rate_real > 15% or notable edge failures; No if fabrication reduction < 25 pp.

---

## Experiment 3 (Optional): In-Context Replay vs. Multi-Turn Horizon Drift

**Matched Catalog Rows:**
- 0155 — System Prompt Horizon Drift (Q1=Partial, Q4=Partial)
- 3042 — Catastrophic Interference in Online SGD Without Experience Replay (Q1=Yes, Q4=ND; note: Qwen weights are frozen in Ollama, so this tests only an in-context replay analogue, NOT SGD weight interference).

**Protocol:**
- 10-turn conversation on qwen2.5:3b (seeds [42, 101]) where turn 1 establishes 3 exact items (codeword AMBER-7, formatting rule ending with [OK], budget limit $500), followed by 8 distractor turns pushing turn 1 outside the seq=8 sliding window, and turn 10 requests all 3 items.
- **Acceptance Criterion:** Wrapped (with replay buffer pinning turn-1 facts) recovers >= 2/3 items more often than Baseline when turn 1 is evicted.
