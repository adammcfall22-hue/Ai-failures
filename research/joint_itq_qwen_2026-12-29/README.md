# Joint-ITQ + Qwen2.5 Research Scripts & Results (2026-12-29)

This directory contains the adapted and fixed Joint-ITQ app code, Qwen2.5 wrapper, experiment harnesses, unit/live tests, statistical analyses, and internal-state logging scripts run on 2026-12-29 against local Qwen2.5 3B and 7B (via Ollama).

## Contents

- **App & Wrapper Code (originals + fixed/adapted for reviewable diffs):**
  - `original_kivy_app.py`, `kivy_app_fixed.py` — Kivy Joint-ITQ app (original and bug-fixed)
  - `teaching_memory_original.py`, `teaching_memory.py` — Persistent teaching memory with dictionary-always-wins precedence, disputed-meaning presentation, and multi-word key normalization
  - `qwen_distinction.py` — Qwen2.5 wrapper integrating unknown-term ask-gate, teaching memory, repetition/stagnation monitoring, and ITQ state tracking
- **Experiment Harnesses & Scorers:**
  - `exp1_repetition.py`, `exp1_ablation.py` — Repetition reduction and temperature-vs-scaffolding ablation
  - `exp2_unknown_terms.py`, `exp2_rare_controls.py`, `exp2_scorer.py` — Fake-word fabrication and rare-real-word over-abstention tradeoff
  - `exp3_memory_drift.py`, `exp_io.py` — Multi-turn memory retention check
- **Tests:** `test_kivy_app_fixed.py`, `test_teaching_memory.py`, `test_qwen_teaching.py`
- **Reports & Preregistration:** `PREREGISTRATION.md`, `CHANGES.md`, `REPORT.md`, `REPORT_rerun_2026-12-29.md`
- **Result Subfolders:**
  - `results_2026-12-29_rerun/` — Full rerun scripts, stats (`stats_final.py`), teaching probes, and JSON results
  - `results_2026-12-29_multiword_fix/` — Post-multiword-fix verification (60/60 teaching probes passing on 3B and 7B)
  - `results_2026-12-29_internals/` — Per-turn ITQ marks/coordinates/weights analysis, passive Kivy shadow run, `REPORT_internals.md`, `per_turn.csv`, and PNG charts (raw `.npy` weight dumps and 4.3 MB `internals.json` omitted to keep the repo light)

## Key Results & Caveats

- **Repetition (Exp 1):** Wrapper lowered repetition on 3B (0.48 → 0.25, -48%, *p* = .031) and 7B (0.59 → 0.40, -32%, *p* = .063), but ablations show temperature boost alone gave only 11–13% (non-significant); most of the gain came from the added steering note and repetition penalty.
- **Fake vs. Rare Real Words (Exp 2):** Fake-word fabrication dropped 7/24 → 0/24 on both 3B and 7B (*p* = .016 uncorrected), at the cost of over-abstaining on rare real words (3B false asks 2/24 → 12/24, *p* = .002, *p* = .012 Holm-corrected; accuracy 22/24 → 12/24; 7B false asks 1/24 → 6/24).
- **Memory Drift (Exp 3):** 12/12 vs. 0/12 recall is an evaluation artifact because facts are pinned directly into the prompt.
- **Stagnation Detector:** Fired on 524/525 turns, acting as an uninformative always-on trigger.
- **ITQ Internals:** In `qwen_distinction.py`, `W_fb` is random and unused; ITQ state reaches Qwen only as prompt text. In the passive Kivy shadow run, reconstruction error stayed flat (~0.923), `W1` movement tracked weight decay, and user-only training yielded identical final `W1` across models/arms in 2 of 3 scenarios.
- **Teaching Memory:** After fixing disputed-meaning withholding and multi-word key fragmentation, all 60/60 teaching probes passed on both 3B and 7B.

## Final findings and catalog rows (2026-12-29)

The reports in this folder are authoritative where an interim progress note differs. Catalog rows are `unreviewed` hypotheses from these own experiments; the repository paths are pointers, not outside evidence.

- **Rerun statistics** ([`REPORT_rerun_2026-12-29.md`](REPORT_rerun_2026-12-29.md)). Mean adjacent bigram Jaccard, baseline → wrapped: 3B 0.480 → 0.250 (−47.9%, sign p = .031); 7B 0.585 → 0.396 (−32.2%, sign p = .219, Wilcoxon p = .0625). Fake-term fabrication, hand-scored: 7/24 → 0/24 on both 3B and 7B (McNemar p = .0156). Rare real terms, false asks: 3B 2/24 → 12/24 (p = .0020), 7B 1/24 → 6/24 (p = .0625); accurate answers: 3B 22/24 → 12/24, 7B 22/24 → 18/24. After Holm correction across the six primary tests, only the 3B rare-term false-ask increase stays below .05 (adjusted p = .012). → [`3044`](../../catalog.csv) over-abstention on rare real terms.
- **Ablation attribution.** Adam's temperature boost alone reduced repetition by 13.2% on 3B and 10.6% on 7B, neither significant. On 3B the repetition penalty alone gave −50.5% and steering + penalty −54.5%; on 7B neither addition worked alone, but steering + penalty together gave −36.6% (p = .031). The full wrapper was slightly worse than steering + penalty on both models (not significant). The gains therefore come mostly from the added steering note and repetition penalty, not from the ITQ state. → [`3048`](../../catalog.csv) scaffolding-confounded attribution.
- **Stagnation detector.** Fired on 524 of 525 eligible turns (99.8%), so the interventions are effectively always on after turn 1. → dated note on [`3038`](../../catalog.csv).
- **Memory drift.** Baseline 0/12 items, wrapped 12/12 by hand, but the script pins the three answers into the system prompt, so this measures re-injection, not memory. → [`3047`](../../catalog.csv).
- **Scoring.** The keyword accuracy check is lenient (for example it accepted a "ChatGPT ... created by Anthropic" answer). Hand scoring agreed with the automatic scores on 94/96 fake-term replies and 96/96 rare-term replies. → [`3050`](../../catalog.csv).
- **Teaching memory** ([`CHANGES.md`](CHANGES.md), [`results_2026-12-29_multiword_fix/`](results_2026-12-29_multiword_fix/)). Adam's decisions: `/teach` is on by default and settles conflicts between user teachings; the dictionary wins over every user teaching; conflicts warn but the conversation continues. In an earlier version, a disputed meaning was withheld from the prompt, and Qwen then invented one (the Mongolian yurt case) → [`3045`](../../catalog.csv). The rerun passed 58/60 per model; the one failure was "brindleox charm", whose two teachings were saved under `brindleox` and `brindleox charm`, so the conflict was never detected. After the multi-word key fix (which also stopped "Explain Quelmar Basket" being saved with "explain" in the key), the probes passed 60/60 on both 3B and 7B, and all 24 disputed replies were checked by hand. Offline tests: 38/38 teaching memory, 43/43 Kivy app (including the `nareth` acceptance test); live Qwen tests 48/48 per model. Tradeoff: in older archives a taught single word is grouped with a taught phrase containing it. → [`3046`](../../catalog.csv) memory-key fragmentation.
- **Internals** ([`results_2026-12-29_internals/REPORT_internals.md`](results_2026-12-29_internals/REPORT_internals.md)). The Qwen wrapper has no trained W1/W2 and no reconstruction error; its only matrix, `W_fb` (8×256), is random, never changes and is never used. Weight readings come from a passive shadow of the fixed Kivy model, whose output never reached Qwen. In that shadow, reconstruction error for W1 stayed at about 0.923; W1's norm fell from 10.527 to 9.899, mostly weight decay (final W1 was 0.091–0.094 from the decay-only matrix); W2 changes were mostly new vocabulary rows. The Kivy training order trains on user messages, not model replies: with the fixed-vocabulary user-only shadow, final W1 was identical across both models and both arms in the planning and minimal-cue scenarios. → [`3049`](../../catalog.csv).
- **How ITQ state reaches Qwen.** Only as text: from turn 2 the system prompt includes the dominant coordinate and the mean mark, and from turn 3 a stagnation warning. `fb_eff` appears only as a printed number in the Qwen prompt. Whether that prompt line changes Qwen's output has not been tested. Temperature rose from 0.70 to 1.204 by turn 8; 1.204 is the turn-8 value, not the cap, which is 1.4.

## Running

Scripts target a local Ollama server with `qwen2.5:3b` and `qwen2.5:7b` and Python 3 with `numpy` / `scipy` (and `kivy` for `test_kivy_app_fixed.py`). Some helper scripts under `results_2026-12-29_*` contain hardcoded `/workspace/joint-itq-qwen` paths from the original test box.
