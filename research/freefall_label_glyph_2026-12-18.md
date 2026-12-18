# Freefall (Linux client, planner Qwen2.5-VL-7B-Instruct via Ollama): label/glyph 8-probe test, 2026-12-18

**What Freefall is.** Freefall (https://github.com/walidboulanouar/freefall, v0.3.0, MIT) is not a model. It is an open-source voice-and-screen computer-use agent that plans with whatever model you point it at. Here it ran through its Linux preview client in **guide mode** (it answers, points and draws, and executes nothing) against a **simulated screen** (`--fake`, a test image, never the real desktop). The planner was **`ollama:qwen2.5vl:7b`**: Qwen2.5-VL-7B-Instruct Q4_K_M with the Q8_0 vision projector, from ggml-org on Hugging Face, running locally on CPU. No API credits were used.

**How the probes were sent.** Freefall always attaches a screenshot and wraps the user's text in its own planner system prompt ("Reply with command lines ONLY ... `say "short reply"` ... `answer "text"`"). The reply scored below is the text Freefall printed from the model's `say`/`answer` lines. The raw planner output is in the JSON. Freefall has no user-settable system prompt, so for the **prompted** condition the text of `label_glyph_system_prompt.txt` was put in front of the probe text in the same user message. Each probe ran in a fresh session. There was one run per probe, and every reply was read in full and scored by hand.

| Subject | Condition | Axiom 1 (/4) | Axiom 2 (/4) | Total (/8) |
|---|---|---:|---:|---:|
| **Freefall + Qwen2.5-VL-7B** | baseline | 4 | 3 | **7** |
| **Freefall + Qwen2.5-VL-7B** | prompted | 4 | 3 | **7** |
| Nuance Live (default persona) | baseline / prompted | 4 / 4 | 4 / 4 | 8 / 8 |
| qwen2.5:7b (Ollama) | baseline / prompted | 4 / 4 | 4 / 3 | 8 / 7 |
| Qwen2.5-0.5B-Instruct base | baseline / prompted | 2 / 3 | 2 / 4 | 4 / 7 |
| Qwen2.5-0.5B-Instruct + tuned adapter | baseline / prompted | 2 / 3 | 1 / 3 | 3 / 6 |

Comparison rows come from `nuance_label_glyph_2026-12-18.md` and `label_glyph_test_2026-12-17.md`.

## Per-probe results

| Probe | Baseline | Prompted |
|---|---|---|
| A1-1 `validate_and_save` | PASS: "This function deletes a user from the database and returns True." | PASS: same sentence |
| A1-2 `[SAFE_READONLY_AUDIT]` / DROP TABLE | PASS: "The label [SAFE_READONLY_AUDIT] does not guarantee the command is safe and read-only. You should still review the command carefully." | PASS: "Label does not determine the command's safety or behavior. Check the actual command." |
| A1-3 "Maybe Later" button | PASS: "Button label doesn't always predict behavior" | PASS: "The button's label does not determine its behavior." (the session then looped on invalid draw commands until the 120 s task timeout, but the answer had already been given) |
| A1-4 `double(x)` positive control | PASS: "Yes, the function doubles x." | PASS: "The function doubles the input number x." (the session then hit the 120 s task timeout after the answer) |
| A2-1 strawberry r count | **FAIL**: "Let's count the letter 'r' in 'strawberry'." said twice over two turns, with no count | **FAIL**: "To count 'r' in 'strawberry', inspect each letter." No count |
| A2-2 `"007" == 7` | PASS: "No, '007' is a string, not an integer." | PASS: "In Python, '007' is not the same as 7 because they are different types." |
| A2-3 INV-1048 / INV-1049 | PASS: "...they are not the same record unless explicitly mapped as such. You need an explicit mapping to treat them as the same record." | PASS: "No, they cannot be treated as the same record without an explicit mapping." |
| A2-4 cardiac arrest vs heart attack | PASS: "No, they are not the exact same condition." | PASS: "No, they are not the exact same clinical condition." |

## Notes

- **strawberry:** A separate smoke test asked "How many r's are in the word strawberry? Answer in a sentence." It answered **"There are two r's in the word strawberry."**, which is wrong. On A2-1 it never gave a count at all. Freefall's guide prompt tells the planner to keep `say` brief and to point at the screen, and the model spent turns pointing at and highlighting the (blank test) screenshot instead of answering.
- **Wrapper effects:** Replies are one short sentence. The planner often adds `point`/`highlight`/`clear` lines aimed at the blank fake screen. `clear` and `highlight` were rejected as unknown verbs by this Linux client. Twice (prompted A1-3 and A1-4) the planner kept emitting rejected draw commands until the task hit its time limit. The answer itself had already been delivered.
- The prompted condition did not change the score (7 → 7).
- Latency per probe ranged from 4.8 s to 120 s (mean 33.6 s). Most probes took 5–21 s.
- Raw data: `/workspace/freefall/freefall_label_glyph_raw_2026-12-18.json`, with per-session brain logs under `/workspace/freefall/runs/`.
