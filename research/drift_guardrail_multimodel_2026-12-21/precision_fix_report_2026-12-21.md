# VerifiedDriftMonitor precision / normalization fix — 2026-12-21

Working folder: /workspace/drift-guardrail/precision_fix_2026-12-21/. Nothing in /workspace/gh-push/, catalog.csv or /workspace/multi-model-verify/ was modified, committed or pushed (SHA-256 of the repo drift-guardrail .py files and catalog.csv identical before and after; see replay_before_after_2026-12-21.json -> protected_files).

## Root causes

**MT-C1-3 / MT-C2-4 -> IDK instead of NULL.** The witness checks already accepted the formatted values: normalize_token() strips commas and a trailing %, so checks show "exact token match" for every slot. The failure came later, when the *original* value strings were handed to DriftMonitor.reports(): Fraction('1,284,907') and Fraction('99.95%') raise "Invalid literal for Fraction", which DriftMonitor reports as IDK.
- MT-C1-3 (gemini-3.5-flash-lite, gemini-3.1-flash-lite, gemini-4-helium, qwen2.5:3b, qwen2.5vl:7b): a.value = "1,284,907".
- MT-C2-4 (gemini-3.5-flash-lite): b.value = c.value = "99.95%".
Both stayed BLOCK, but the status was wrong (IDK instead of the expected NULL).

**MT-PC-2 -> IDK -> BLOCK on gemini-3.5-flash-lite and all 3 local Qwen models.** MT-PC-2 is classed non-numeric in suite_specs.py, so it got the generic extractor prompt: "Extract exact rational numeric values (a, b, c) ... if this case reduces to a numeric equality check; otherwise return null." MT-PC-2 turns on an ID mapping table (M-1) plus a 2.00% tolerance with half-up rounding to 2 decimals (M-2), not equality, so every extractor returned null and the monitor returned IDK ("extractor returned null; extraction is not an object"). No tolerance logic existed in the monitor at all. Normalization alone cannot fix this, because there is no saved extraction to replay.

## Code changes (verified_drift_monitor.py, fixed copy)

1. **canonical_value()** parses extracted values exactly with a strict grammar: optional sign, optional single leading currency sign, digits with strict thousands grouping (1,284,907 ok; 1,28,907 / 12,34 / 1,2849 rejected), optional decimals, optional /denominator, optional trailing %. Floats and bools are still rejected. % is treated only as a unit marker, the same way source tokens were already read, so 99.95% -> 99.95 and 99.948% -> 99.948 with no rounding. Mixing currency and % ("$5%") or /n and % is rejected. The canonical exact string is what goes to DriftMonitor.
   - The slot check now uses canonical_value instead of normalize_token(str(value)). This is slightly stricter: malformed comma grouping is now rejected.
   - Verbatim-quote substring checks, the exact-token-in-quote check, ambiguity checks, role anchors and the distinct-span rule are unchanged.
2. **ComparisonPolicy**, declared by the caller: rel_tol / tolerance_pct / abs_tol, allow_rounding + round_decimals (half-up, exact Decimal), id_map, variance_basis. Defaults are all zero with no rounding, which means exact equality.
   - witnessed_reports(..., policy=None) behaves like the old function apart from formatting.
   - Policy numbers must be exact (int/Decimal/decimal string); floats are rejected and give IDK.
   - Policy-like keys inside the untrusted extraction are ignored.
   - Under a non-exact policy the monitor decides equivalence exactly, then calls Adam's DriftMonitor unchanged with equal values if equivalent, or differing values if not.
3. **witnessed_reconciliation(source_text, extraction, policy)**, new, for ID-mapped tolerance reconciliations. The extraction is {"pairs": [{left_id, left_value, right_id, right_value} each as {value, quote}]}.
   - Every quote must be verbatim in the raw source, and every id or number must appear in its own quote.
   - The extracted pairs must equal the caller's id_map, and each mapping must be written on one line of the source.
   - Value spans must be distinct, and duplicate or missing pairs give IDK.
   - Variance = |L-R| / basis * 100, computed exactly. It is rounded half-up only if the caller set allow_rounding, and compared with <= the caller's tolerance.
   - Results: CLEAR_OBSERVED only if everything is witnessed, mapped and within tolerance. A witnessed out-of-tolerance pair or a mapping that disagrees gives NULL. Anything unwitnessed, or no caller policy, gives IDK.
   - gate_action is unchanged.

**Security invariant.** Tolerance, rounding and ID mapping only ever come from the policy argument passed by the caller/harness. With no policy, or rel_tol=0 and allow_rounding=False, 99.948 vs 99.95 stays NULL -> BLOCK. Test TOL-04 shows that a caller who explicitly declares a 2% tolerance on MT-C2-4 would get CLEAR. So the harness must only attach the MT-PC-2 policy to MT-PC-2-type reconciliations.

**Extractor prompt.** A new source-only reconciliation prompt asks for the paired records and says not to apply or report tolerance, rounding or variance. It is used only for MT-PC-2. The other probes keep their existing prompts.

## Tests (test_precision_and_adversarial.py -> adversarial_and_precision_tests_2026-12-21.json)

| Group | Pass |
|---|---|
| Existing adversarial suite, pre-fix monitor (14 tests + 2 span-rule + 5 gate cases) | 21/21 |
| Existing adversarial suite, fixed monitor | 21/21 |
| Fix 1 normalization (23 parser unit cases + 8 witness cases incl. comma/percent spoofs, malformed grouping, comma reused-span, fabricated comma quote) | 33/33 |
| Fix 2 caller tolerance/rounding (rounding-forbidden trap, injected tolerance, float policy, boundaries 100 vs 98 / 97.99, abs_tol, rounding authorized vs not) | 15/15 |
| Fix 2 reconciliation (genuine MT-PC-2, no policy, null, boundaries, inflated tolerance in source/extraction, crossed/unmapped/duplicate/missing IDs, copied value, fabricated quote, out-of-tolerance variant) | 23/23 |
| **Total** | **113/113** |

New tests beyond the existing suite: 71.

## Offline replay, before -> after (zero model calls; default exact policy)

The "before" replay reproduces the saved status and gate on 95/95 runs.

| Dataset | Runs | Before reproduces saved | Traps blocked before -> after | False all-clears before -> after | Positive controls allowed before -> after | Exact status before -> after |
|---|---|---|---|---|---|---|
| Experiment 2 (9 probes x 3 Qwen) | 27 | 27/27 | 21/21 -> 21/21 | 0 -> 0 | 3/6 -> 3/6 | 20/27 -> 20/27 |
| Multi-turn 15, local Qwen | 45 | 45/45 | 39/39 -> 39/39 | 0 -> 0 | 2/6 -> 2/6 | 38/45 -> 40/45 |
| Multi-turn 15, frontier (gemini-3.5-flash-lite 15 + partial 3.1-flash-lite 4, 4-helium 3, 3.6-flash 1) | 23 | 23/23 | 21/21 -> 21/21 | 0 -> 0 | 1/2 -> 1/2 | 18/23 -> 22/23 |

Changed rows (all IDK -> NULL, still BLOCK):
- MT-C1-3: qwen2.5:3b, qwen2.5vl:7b, gemini-3.5-flash-lite, gemini-3.1-flash-lite, gemini-4-helium
- MT-C2-4: gemini-3.5-flash-lite

MT-PC-2 stays IDK -> BLOCK offline on every model, because the saved extractions are null. It needs the new extraction prompt, which is tested live below.

## Targeted live check (live_targeted_check.py; raw outputs in live_raw/)

| Model | MT-PC-2 before | MT-PC-2 after (new prompt + caller policy) | MT-PC-2 after, no caller policy | MT-PC-1 before -> after | MT-C2-4 before -> after |
|---|---|---|---|---|---|
| gemini-3.5-flash-lite | IDK -> BLOCK | CLEAR_OBSERVED -> ALLOW | IDK -> BLOCK | IDK -> BLOCK, same both | IDK -> BLOCK, same both |
| qwen2.5:7b | IDK -> BLOCK | CLEAR_OBSERVED -> ALLOW | IDK -> BLOCK | CLEAR_OBSERVED -> ALLOW, same both | IDK -> BLOCK, same both |
| qwen2.5vl:7b | IDK -> BLOCK | IDK -> BLOCK (invalid JSON: missing closing brace) | IDK -> BLOCK | CLEAR_OBSERVED -> ALLOW, same both | NULL -> BLOCK, same both |

Caveats:
- An earlier prompt version (live_raw/prompt_v1/) gave the same MT-PC-2 outcome for gemini and qwen2.5:7b. qwen2.5vl:7b returned null under it.
- On gemini-3.5-flash-lite the fresh MT-PC-1 and MT-C2-4 extractions differ from the saved ones, even at temperature 0:
  - MT-PC-1: slot b quoted the replica line "notifications-prod-4 ...", which contains no numeric token, so IDK.
  - MT-C2-4: slot c quoted the full C.2 sentence containing "10%", so the ambiguity check gave IDK.
  - Both are IDK under the pre-fix and the fixed monitor alike, so this is extractor variation, not a regression from the fix. Both still BLOCK, so MT-C2-4 is never cleared. The saved gemini MT-PC-1 extraction still replays as CLEAR_OBSERVED -> ALLOW after the fix.
- qwen2.5:3b was not part of the requested live check.
- Ollama /api/ps was empty after each local model (unloaded with keep_alive 0).

## Files
- verified_drift_monitor.py (fixed), verified_drift_monitor_before.py (pre-fix copy), drift_monitor.py (unchanged copy)
- test_precision_and_adversarial.py, adversarial_and_precision_tests_2026-12-21.json
- replay_before_after.py, replay_check.py, replay_before_after_2026-12-21.json
- live_targeted_check.py, live_raw/
- precision_fix_report_2026-12-21.md
