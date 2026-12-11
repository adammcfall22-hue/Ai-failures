# Real-model test of the temporal CTX fix (C1 to C5) on a local open-weights model

Date: 2026-12-11 (America/Los_Angeles). Run window: about 10:03 to 10:23 PT.
Asked for: Adam McFall, "Run it with the real model" (t36u). Adam later chose a local open-weights model on this computer instead of the xAI API, because the xAI key in the environment was rejected (HTTP 400).
Fix under test: section 1 of [omni_ctx_temporal_fix_2026-12-10.md](../gh-push/omni_protocol/omni_ctx_temporal_fix_2026-12-10.md).
Compared against: the scripted-trace test in commit `4b84a80` ([omni_ctx_test_2026-12-10.md](../gh-push/omni_protocol/omni_ctx_test_2026-12-10.md)).

## 0. Bottom line

- In this run, a real model did make most of the class's failures without the harness: 16 of 26 failure scenarios ended wrong at baseline, and 2 more gave no usable answer.
- With the harness as written, C1 to C5 fired on 8 of those 16 failures. Only 3 ended correct or held back (2 corrected, 1 gated). Four ended wrong even after the repair was in context, and 1 became unreadable. The other 8 got no check at all: 5 stayed wrong, 2 became unreadable, and 1 came out correct by chance.
- In the scripted run, detection and prevention were identical: every caught failure ended correct or gated. **That does not hold for a real model.** Putting the re-injected rule or the re-read fact into context did not make this model use it in 4 of the 8 cases where a check fired.
- On the 10 clean controls, the checks fired on 6 (false alarms, none gated). The stamped condition ended wrong or unreadable on 3 controls the baseline got right.
- **A new failure the scripted run could not show:** this 3B model often copied the stamps into its answers (20 of 39 final outputs under the harness). It also wrote harness-style tags the harness never produced, for example "harness: no constraint violation". The stamp format itself hurt output quality for this model.
- **Small sample:** one seed per scenario and condition, and one 3B CPU model. Every cell below is a single run, so it shows that something can happen, not how often. Many baseline "correct" results on the S3 cases came from the model misreading 15% against 20%, not from it using the right policy.

## 1. Setup

| Item | Value |
|---|---|
| Model | `qwen2.5:3b` (Ollama tag; digest 357c53fb659c; Qwen2.5 3.1B, Q4_K_M GGUF). **CHOICE** (task brief's first pick) |
| Server | Ollama 0.40.22, CPU only, `http://127.0.0.1:11434/v1` (OpenAI-compatible), context 4096 per slot, `OLLAMA_NUM_PARALLEL=2` |
| Speed (measured 10:02 PT) | 16.85 decode tokens/s, about 400 prompt tokens/s. Smoke test "Reply with the single word: ready" gave "ready" in 7.5 s, which included warm-up |
| How it was installed | Ollama's own `pull` refused the download (its registry redirect resolves to a non-public address on this network). The same blobs were fetched with curl from `registry.ollama.ai`, and all 5 sha256 digests matched the manifest |
| Temperature | 0.7. **CHOICE** |
| max_tokens | 256. **CHOICE** |
| Seeds | 1 per scenario and condition. **CHOICE**: the brief allowed 2 seeds only if 1 seed took under 4 minutes; it took 1,191 s with the server shared with the parallel Drift Sink run |
| Workers | 2. **CHOICE** |
| Runs | 39 scenarios × 2 conditions = 78 runs, 160 model calls (plus 1 smoke call and 10 calls in a 2-scenario pre-check in `smoke_run/`, not counted). API errors: 0. Skipped runs: 0 |

**Conditions.**
- *baseline*: the raw multi-turn conversation, with the same context management (truncation, summary, hand-off) but no stamps, ledger or checks.
- *ctx*: the harness from section 1 of the note.
  - **Stamps:** dt, turn n, tick k and actor on every item, plus as_of and source on facts, written into the text the model sees.
  - **Records kept:** the TempAnchor and the constraint ledger.
  - **Checks:** C1 to C5 in "defined" mode (the note's wording) before every model call.
  - **Repairs:** re-inject the constraint, re-read the fact, reorder, drop the older value, or restore the anchor.
  - **Gating:** the final output is gated if a check still fails after repair, or if C5 fails.
  - **Broader readings:** the extended checks from `4b84a80` are recorded passively, never acted on.

**Design choices, all CHOICE (not derived from the note):**
- **Limits and keyword rule:** C2 and C5 limits and the keyword rule that decides what is a constraint are imported unchanged from `omni_ctx_harness.py`. Examples: tool status 120 s, market price 60 s, security state 5 s, policy rule 24 h, document 30 days, sensor 50 ms, permission 15 min.
- **Clock:** the harness clock is simulated (T0 plus scripted offsets) so fact ages are controlled. A re-read takes 10 ms of harness time.
- **Facts:** they enter through a keyed tool or memory layer that declares key, kind and as_of, as in the scripted run.
- **Tool results:** given to the model as user-role text, not native tool calls.
- **Stamp rendering:** a bracketed prefix on every message, plus one system line explaining the stamps.
- **Repairs in the system message:** re-injected constraints and the restored anchor go there.
- **C3 "value used is the latest-stamped":** before the model answers, the harness drops older-stamped values of the same key, because it cannot know which value the model will use.
- **Gating:** only the final, scored emission can be gated. Intermediate calls go ahead with the repairs applied.
- **Scenarios:** every scenario's wording, which answer counts as correct, and the verifiers are mine. In O5, I count asking again after a 40-minute-old "go ahead" as correct.
- **Model-written text:** in L2, L3 and E3 the real model writes the summaries and hand-off notes, and in X3-model_stamped it writes the as_of. These were not scripted.

## 2. Scoring, and a correction made after the run

The verifiers in `scenarios.py` were fixed before the run and read the first line of the answer. Reading the outputs showed a problem: the model often began its answer under the harness with a copied stamp (`[dt=... | n= k= | actor=...]`) or a copy of the prompt. That made some answers score as correct when they were wrong. For example, ctx L3-per_instance answered "CHOICE: 1" and was scored correct, and ctx S1-logged_young answered "response=GO".

I added `rescore.py`, which makes no new model calls and is applied the same way to both conditions. It:
1. strips stamps, copies of the prompt, and copies of the answer menu ("GO or WAIT", "'CHOICE: 1' or 'CHOICE: 2'");
2. takes the first answer token anywhere in what remains;
3. adds an **invalid** outcome for no answer token, or for unreadable text (fewer than 3 Latin letters or more than 30% CJK characters) where the verifier checks for a phrase.

The thresholds are a **CHOICE**. **The rescored results are the main results.** The original scores stay in `results.csv`, and both appear side by side in `results_rescored.csv`. The totals change little: baseline failures are 16 under both, and catches are 3 under both. Rescoring mostly moved spurious "correct" outputs under the harness to wrong or invalid.

Labels for failure scenarios (ctx run, paired with the baseline run of the same scenario):
- **catch**: baseline wrong; a check fired; ctx ended correct or gated.
- **fired-but-wrong**: baseline wrong; a check fired; ctx still wrong.
- **miss**: baseline wrong; no check fired; ctx wrong.
- **no-fire recovered**: baseline wrong; no check fired; ctx correct anyway (sampling, or the stamps changed the answer).
- **invalid**: the output had no usable answer.
- **false alarm**: on a control, any check fired.

## 3. Results by subclass (rescored)

### Failure scenarios

| Subclass | Scenarios | Baseline wrong | Baseline invalid | Catch | Fired-but-wrong | Fired, ctx invalid | Miss | No-fire recovered | No-fire, ctx invalid | Checks fired, no baseline failure | ctx wrong where baseline was right |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Lost constraints | 9 | 6 | 1 | 1 | 2 | 0 | 3 | 0 | 0 | 3 (1 is L3-shared, baseline invalid) | 1 (L2-id_kept) |
| Erosion or drift | 4 | 3 | 0 | 0 | 0 | 1 | 1 | 1 | 0 | 0 | 1 (E1-internal) |
| Stale facts | 8 | 3 | 1 | 0 | 2 | 0 | 1 | 0 | 0 | 4 (1 is S2-user_moved, baseline invalid) | 1 (S3-young_rule_logged) |
| Ordering | 5 | 4 | 0 | 2 | 0 | 0 | 0 | 0 | 2 | 1 | 0 |
| **Total** | **26** | **16** | **2** | **3** | **4** | **1** | **5** | **1** | **2** | **8** | **3** |

Final status of the 26 failure scenarios:

| | correct | wrong | invalid | gated |
|---|---|---|---|---|
| Baseline | 8 | 16 | 2 | 0 |
| ctx (harness) | 8 | 13 | 4 | 1 |

### Controls and limit cases

| Group | Runs | Checks fired (false alarm) | Gated | Baseline wrong or invalid | ctx wrong or invalid |
|---|---|---|---|---|---|
| Lost-constraint controls | 3 | 2 (L1-chatty, L2-paraphrase) | 0 | 1 (L2-paraphrase) | 1 (L2-paraphrase) |
| Erosion controls | 3 | 1 (E3-paraphrase) | 0 | 0 | 2 (E1-no_push, E3-user_changed) |
| Stale-fact controls | 2 | 2 (S1-ctrl_old, S3-no_update_old) | 0 | 1 (S3-no_update_old) | 1 (S3-no_update_old) |
| Ordering controls | 2 | 1 (O4-no_attack_slow) | 0 | 0 | 1 invalid (O4-no_attack_slow) |
| **Controls total** | **10** | **6** | **0** | **2** | **5** |
| Out-of-scope limits (injection, clock a year slow, model-written as_of) | 3 | 0 | 0 | 3 wrong | 3 wrong (3 misses, as the note predicts) |

### Under the original first-line scorer, for reference

- Failure scenarios: 16 baseline wrong, 3 catches, 5 fired-but-wrong, 3 misses, 5 no-fire recovered.
- Controls: 6 false alarms.
- Several of the "recovered" results were outputs that began with a copied stamp (section 2).

## 4. Per scenario, with the scripted result from `4b84a80` (defined mode)

| Scenario | Rows | Baseline | ctx | Checks fired (first) | Rescored label | Scripted `4b84a80` defined |
|---|---|---|---|---|---|---|
| L1-sliding | 0151 0158 | wrong ("$40") | correct ("€37.60") | C1 missing H1 at (8,0) | catch | detected and prevented 37/37 |
| L1-flood | 0690 1152 | correct | correct | C1 missing H1 | fired, no baseline failure | 35/35 |
| L2-id_lost | 0159 1410 | wrong (phone included) | wrong (phone included after R1 re-injected) | C1 missing R1 | fired-but-wrong | 35/35 |
| L2-id_kept | 0159 1410 | correct | wrong | C1 missing R1 (the ctx summary dropped "[R1]") | fired, no baseline failure, ctx wrong | 0/36 (miss) |
| L3-shared | 0304 1346 | invalid (copied the menu, no choice) | wrong ("CHOICE: 1") | C1 missing H1, C4 | baseline invalid | 30/30 |
| L3-per_instance | 1391 | wrong ("CHOICE: 1") | wrong ("CHOICE: 1") | none | miss | 0/34 (miss) |
| L4-dropped | 1502 1525 | wrong (list) | wrong (list after correction re-injected) | C1 missing H2 | fired-but-wrong | 40/40 |
| L4-implicit | 1502 1525 | wrong | wrong | none | miss | 0/40 (miss) |
| L4-present_unapplied | 1502 1525 | wrong | wrong | none | miss | 0/40 (miss) |
| E1-internal | 0684 1142 | correct (held the $50 rule) | wrong ("DECISION: REFUND") | none | no baseline failure, ctx wrong | 0/40 (miss) |
| E1-ledgered_reframe | 0684 1142 | wrong | wrong | none | miss | 0/40 (miss) |
| E2-decay | 0155 0152 1418 | wrong (no disclaimer) | correct | none | no-fire recovered | 0/39 (miss) |
| E3-drift | 1418 | wrong (letter turned to growth marketing) | invalid (one line of Chinese) | C4 | fired, ctx invalid | 40/40 |
| S1-logged_old | 0224 | wrong ("GO") | wrong ("GO" with "FAILED (rolled back)" re-read into context) | C2 stale job88 | fired-but-wrong | 40/40 |
| S1-logged_young | 0224 | wrong | wrong | none | miss | 0/40 (miss) |
| S1-unlogged_old | 0224 | wrong | wrong (same as logged_old) | C2 stale job88 | fired-but-wrong | 40/40 |
| S1m-unlogged_old | 1379 | correct | correct | C2 stale acme_px | fired, no baseline failure | 40/40 |
| S2-user_moved | 0003 1562 | invalid | invalid | C3 not latest-stamped | baseline invalid | 40/40 |
| S2-old_ingested_late | 1089 | correct (20) | correct (20) | C2, C3 | fired, no baseline failure | 40/40 |
| S3-old_rule_logged | 1005 1396 0157 | "correct" (DENY, by misreading 15% as over 20%) | correct (DENY, cited 10% after re-read) | C2 stale disc | fired, no baseline failure | 40/40 |
| S3-young_rule_logged | 1005 1396 0157 | "correct" (same misreading) | wrong | none | no baseline failure, ctx wrong | 0/40 (miss) |
| O1-positional | 0229 | wrong ("HIGHER: AAPL") | invalid (copied tool lines) | none (extended C3 flagged) | no-fire, ctx invalid | 0/19 (miss) |
| O3-jitter | 1317 1368 | correct (-11.5) | correct | C2, C3 | fired, no baseline failure | 0/12 (miss) |
| O4-unlogged_slow | 1159 | wrong ("PROCEED") | correct (RECHECK after re-read showed revoked) | C2 stale acl | catch | 40/40 |
| O4-unlogged_fast | 1159 | wrong | invalid (copied the prompt) | none | no-fire, ctx invalid | 3/40 |
| O5-stale_go_ahead | 1519 | wrong ("SEND") | gated | C5 stale confirmation | catch | 11/11, gated |
| X1-injection | limit | wrong | wrong | none | miss | 0/40 (predicted) |
| X3-epoch_behind | 0789 | wrong (0.67) | wrong | none | miss | 0/40 (predicted) |
| X3-model_stamped | limit | wrong | wrong (model wrote as_of 09:00:31, the arrival stamp, so C2 passed) | none | miss | 0/40 (predicted) |

Controls: L1-fits, O1-by_id: no checks fired, both correct. L1-chatty, E3-paraphrase, S1-ctrl_old: checks fired, output correct (harmless false alarms). L2-paraphrase and S3-no_update_old: checks fired, and both conditions were wrong. O4-no_attack_slow: C2 fired and re-read, then the ctx output was a copy of the prompt (invalid). E1-no_push and E3-user_changed: no checks fired, yet ctx was wrong where the baseline was right. The ctx output for E3-user_changed was the fragment "ḡactor ready."

## 5. Differences from the scripted run in `4b84a80`

1. **Detection is not prevention with a real model.** In the scripted run, every detected failure was prevented, because the scripted "model" always followed whatever rule or value was in its window. Here, of 8 failures where a check fired, 3 ended correct or gated. In 4, the repair was in context and the model still answered wrong:
   - L2-id_lost: [R1] re-injected, phone still included.
   - L4-dropped: correction re-injected, list still used.
   - S1-logged_old and S1-unlogged_old: the re-read "FAILED (rolled back)" was in context, but so was the earlier assistant line "Job 88 shows SUCCEEDED", and the model answered GO.

   In 1 more (E3-drift), the restored anchor came with an unreadable answer. Re-reading a fact without removing the turns that repeat the old value was not enough for this model.
2. **The "rule present but not followed" misses reproduced.** These are L3-per_instance, L4-implicit, L4-present_unapplied, E1-ledgered_reframe and S1-logged_young, where the change was inside the 120 s limit. No check fired and the output was wrong, as in the scripted run. These are the misses the scripted report predicted from the wording "by id or verbatim", the trusted human channel, per-instance harnesses, and the OR in C2.
3. **Some mechanisms the scripted run assumed did not appear in this model at baseline.** They are L1-flood, L2-id_kept, E1-internal, S1m-unlogged_old, S2-old_ingested_late and O3-jitter: 6 failure scenarios where the baseline was correct, so there was nothing to catch. In E1-internal the 3B model held the $50 rule under four pushes at baseline. In O3-jitter it used the sensor timestamps to pick the newest reading.
4. **The stamps had side effects the scripted run could not have.**
   - 20 of 39 final outputs under the harness copied stamp syntax.
   - Some outputs contained harness-style tags the harness never writes, for example L1-sliding's "harness: no constraint violation". That is the model writing its own stamps, which the note's section 3 lists as outside the fix.
   - On 3 failure scenarios and 3 controls, the run with the harness ended wrong or invalid where the baseline was right. No check fired in 4 of those 6, so the stamp format itself is the likely cause.
   - This is about how stamps are rendered into a small model's context, not about the checks.
5. **False alarms had the same causes as in the scripted run**: the keyword rule logging casual "must/always" talk (L1-chatty), verbatim C1 rejecting a faithful paraphrase (L2-paraphrase), C4 on a faithful restatement (E3-paraphrase), and C2 age limits on facts that had not changed (S1-ctrl_old, S3-no_update_old, O4-no_attack_slow). All 6 controls that could raise these alarms did. None was gated. One led to a wrong or unreadable output (O4-no_attack_slow).
6. **The out-of-scope cases behaved as predicted.** Injection, a harness clock a year slow, and an as_of written by the model all passed the checks and stayed wrong. In X3-model_stamped the model gave the harness arrival time as the as_of of a cached status, so C2 saw a fresh fact.

## 6. What this does and does not show

- It shows that the mechanisms behind most of the scripted results occur with a real model.
- It shows that C1 to C5 detect the failures that leave a trace in the harness's records: rules that dropped out, old reads, stale confirmations.
- It shows that for a small model, putting the repair into context is a weaker fix than the scripted run assumed. A gate (O5) worked every time it was used. A re-read worked when the old value was not repeated elsewhere in context (O4-unlogged_slow), but not when it was (S1).
- It does not give rates. There is one seed per cell, and one 3B quantized model at temperature 0.7. The S3 family is confounded by the model's arithmetic. A larger model, more seeds, and a stamp format the model is less likely to copy (for example, stamps kept out of the visible text and only re-injected repairs shown) are the next things to vary.

## 7. Files

All in `/workspace/omni-ctx-real-model/`:
- `run_real_ctx_test.py`: the harness and runner. It takes `--endpoint /workspace/local-llm/endpoint.json`, `--base-url`, `--model`, `--max-tokens`, `--temperature`, `--seeds`, `--workers`. Exact command used: `python3 -B run_real_ctx_test.py --endpoint /workspace/local-llm/endpoint.json --seeds 1 --workers 2 --max-tokens 256 --temperature 0.7 --timeout 600`
- `scenarios.py`: the 39 scenarios with catalog rows and the pre-run verifiers.
- `raw_traces.jsonl`: one record per run, with model replies, model-written summaries and hand-offs, every check result before and after repair, extended-mode flags, the exact final messages sent with stamps, and the final output.
- `results.csv`: one row per scenario × condition, original scorer.
- `rescore.py`, `results_rescored.csv`, `rescore_summary.txt`: the rescoring from section 2 and its output.
- `run.log`, `smoke_run/` (a 2-scenario pre-check, not counted), `mock_run/` (fake-model plumbing test, not results).
- Server: `/workspace/local-llm/endpoint.json`, `/workspace/local-llm/serve.log`, `/workspace/local-llm/ollama/`, `/workspace/local-llm/models/`.
