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

## Running

Scripts target a local Ollama server with `qwen2.5:3b` and `qwen2.5:7b` and Python 3 with `numpy` / `scipy` (and `kivy` for `test_kivy_app_fixed.py`). Some helper scripts under `results_2026-12-29_*` contain hardcoded `/workspace/joint-itq-qwen` paths from the original test box.
