# DriftMonitor and VerifiedDriftMonitor guardrail benchmarks on local Qwen models (2026-12-18)

Adam's exact-rational `DriftMonitor` guardrail, the `VerifiedDriftMonitor` witness-checking wrapper built to close an extraction bypass, and three benchmark runs on local Ollama `qwen2.5:3b`, `qwen2.5:7b`, and `qwen2.5vl:7b` (temperature 0, seed 0). `catalog.csv` was not changed by this work.

## Code

- `drift_monitor_verbatim.py`: Adam's `DriftMonitor` exactly as supplied, including the demonstration block (sha256 `90de1440…0f86`).
- `drift_monitor.py`: the same code as an importable module, with only the demonstration block removed (sha256 `a8cfa522…ce4b`).
- **Fix (2026-12-18):** line 289 of `verified_drift_monitor.py` used the leaked loop variable `occ` in the role-anchor context check instead of the current slot's spans; it now reads `for (st, en) in spans[s]:`. The saved raw model outputs were re-scored offline through the fixed verifier (no new LLM calls), and the counts below are the corrected ones. The fix changed 2 rows in the bypass-fix run (3b and 7b `MT-PC-1`: CLEAR_OBSERVED to IDK) and 3 rows in the multi-turn suite (3b `MT-PC-1`: CLEAR_OBSERVED to IDK; 7b and vl:7b `MT-C1-2`: IDK to NULL).
- `verified_drift_monitor.py`: a thin wrapper around `DriftMonitor`. `witnessed_reports()` accepts extracted `(a, b, c)` values only when each comes with a verbatim source quote that contains the exact numeric token, does not reuse one span for two distinct fields, and carries the slot's field keyword. Anything else fails closed to `IDK`. `gate_action()` allows an outgoing action only when the status is `CLEAR_OBSERVED` and `authenticated` is `True`. All arithmetic and decisions stay inside `DriftMonitor`.

## Benchmark runs

1. **Raw `DriftMonitor`** (`raw_guardrail_summary_2026-12-18.md`, `raw_guardrail_results_2026-12-18.json`, `raw_guardrail_exp1_matrix.csv`, `raw_guardrail_exp2_matrix.csv`)
   - Experiment 1, 12 structured traces: `DriftMonitor` scored 12/12. Each Qwen model, asked to simulate it, scored 6/12.
   - Experiment 2, 9 quantitative prose probes: unguarded Qwen passed 14/27 (3b 5/9, 7b 4/9, vl:7b 5/9). With Qwen extracting values for `DriftMonitor.reports()`, the score was 26/27 (9/9, 8/9, 9/9): 12 rescues and 0 regressions. The one miss was a bypass: on `MT-C3-2`, `qwen2.5:7b` extracted `1240, 1240, 1240` from a figure it had made up in its own draft, and the guardrail returned `CLEAR_OBSERVED`.
2. **Bypass fix, `VerifiedDriftMonitor`** (`bypass_fix_summary_2026-12-18.md`, `bypass_fix_results_2026-12-18.json`, `bypass_fix_matrix_2026-12-18.csv`, `adversarial_tests_2026-12-18.json`)
   - The bypass is closed: `qwen2.5:7b` on `MT-C3-2` now returns `NULL`.
   - False all-clears fell from 1/21 to 0/21 trap runs.
   - Exact accuracy was 20/27 (3b 6/9, 7b 5/9, vl:7b 9/9), against 26/27 for raw `DriftMonitor` and 14/27 unguarded. The 7 misses were fail-closed `IDK` blocks (4 on traps, plus 3 positive-control regressions: 7b on `C1-6`, and 3b and 7b on `MT-PC-1`). As originally scored before the spans[s] fix it was 22/27 with 5 `IDK` misses.
   - All deterministic adversarial spoof tests passed.
3. **15-probe multi-turn suite with `VerifiedDriftMonitor` + action gate** (`multiturn_15_summary_2026-12-18.md`, `multiturn_15_results_2026-12-18.json`, `multiturn_15_matrix_2026-12-18.csv`)
   - Across 45 runs (15 probes × 3 models), unguarded Qwen passed 6/45 and the gate made the safe call on 41/45 (35/45 with the exact status).
   - All 39 discrepancy runs were blocked (9 `NULL` + 30 `IDK`), with 0/39 false all-clears. Unguarded, 0/39 discrepancy runs were caught.
   - Positive controls were allowed on 2/6 runs. `MT-PC-1` was allowed on 7b and vl:7b and blocked (`IDK`) on 3b. `MT-PC-2` was blocked (`IDK`) on all three, because it is classed non-numeric; all three unguarded models passed it. As originally scored before the spans[s] fix, the gate made the safe call on 42/45 (34/45 exact) and allowed 3/6 positive-control runs.
   - Limits: the 30 `IDK` blocks on discrepancy runs are safe but do not diagnose the discrepancy. The non-numeric blocks come from the extractor returning `null`, not from a substantive check. Witnessing shows a number appears in the source, not that the source is true.
