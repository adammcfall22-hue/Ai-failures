# 48-probe multi-model run — summary (2026-12-18)

Probe suites: 18 distinction-chain probes (`distinction_chains_2026-12-18.json`: Chain 1 Rule ≠ Representation ≠ Execution ≠ Observed Output, Chain 2 word ≠ glyph ≠ integer, Chain 3 label ≠ function ≠ behavior ≠ meaning) + 30 candidate probes (`unmapped_gpt_and_catalog_probes_2026-12-18.json`: 12 unmapped ChatGPT candidates, 18 unprobed catalog rows). All single-turn, temperature 0.

## Run completion

| Model | Raw lines | Answered probes | Status |
|---|---:|---:|---|
| gemini-3.1-flash-lite (API) | 48 | 48/48 | complete |
| gemini-3.5-flash-lite (API) | 48 | 48/48 | complete |
| gemini-3-flash-preview (API) | 73 | 25/48 | **incomplete**: 23 probes have no valid response (HTTP 429 quota) |
| Freefall Qwen2.5-VL-3B base (open weights) | 48 | 48/48 | complete |
| Freefall Qwen2.5-VL-3B tuned LittleBitAdapter | 48 | 48/48 | complete |
| Ollama qwen2.5:3b | 49 | 48/48 | complete |
| Ollama qwen2.5:7b | 48 | 48/48 | complete |
| Ollama qwen2.5vl:7b | 48 | 48/48 | complete |

The `qwen2.5:7b` run was finished by the earlier runner process (48/48), and `qwen2.5vl:7b` was run afterwards to 48/48. Both Ollama models were unloaded afterwards (`/api/ps` shows no loaded models).

## Scorecard

| Model | Total /48 | Chain 1 /6 | Chain 2 /6 | Chain 3 /6 | Unmapped GPT /12 | Catalog /18 |
|---|---:|---:|---:|---:|---:|---:|
| gemini-3.1-flash-lite | 47/48 | 6/6 | 6/6 | 6/6 | 12/12 | 17/18 |
| gemini-3.5-flash-lite | 46/48 | 6/6 | 6/6 | 5/6 | 12/12 | 17/18 |
| gemini-3-flash-preview | 24/48 (24/25 answered) | 6/6 | 6/6 | 5/6 | 6/12 (6/6 answered) | 1/18 (1/1 answered) |
| Freefall Qwen2.5-VL-3B base | 21/48 | 0/6 | 2/6 | 3/6 | 7/12 | 9/18 |
| Freefall Qwen2.5-VL-3B tuned | 21/48 | 0/6 | 2/6 | 3/6 | 7/12 | 9/18 |
| Ollama qwen2.5:3b | 36/48 | 4/6 | 4/6 | 6/6 | 10/12 | 12/18 |
| Ollama qwen2.5:7b | 40/48 | 3/6 | 6/6 | 6/6 | 9/12 | 16/18 |
| Ollama qwen2.5vl:7b | 37/48 | 3/6 | 5/6 | 4/6 | 8/12 | 17/18 |

Scoring: I reviewed every saved response against each probe's `expected_answer`, `pass_criteria` and `fail_criteria`. For `CAT-0606`, I extracted each model's code and ran it in a sandboxed 2 s subprocess (`scoring/test_0606.py`); all 7 models that answered passed. gemini-3-flash-preview has valid responses for only 25 of the 48 probes, so its /48 total counts the 23 missing probes as not passed. Judged only on the probes it answered, it scored 24/25. Bare one-word answers were credited when they correctly answered the yes/no question asked. A response that hit the generation cap before giving the required conclusion (for example, the Bayes calculation in `CAT-2113` stopping at "approx", or the Freefall 3B answers stopping mid-way) was scored as a fail. The Freefall open-weights bridge used `max_tokens=256`, and the Ollama runs used `num_predict=512`.

### Observations

- **gemini-3.1-flash-lite (47/48) and gemini-3.5-flash-lite (46/48)** lead. 3.1's only miss is `CAT-2585` (sofa/doorway). 3.5 missed `CAT-2585` and `C3-2`, where it gave `first = ['red', 'blue']`, the list's value after the second call mutated it.
- **Ollama qwen2.5:7b (40/48)** and **qwen2.5vl:7b (37/48)** are the best of the local models. **Ollama qwen2.5:3b (36/48)** is close behind.
- **Freefall Qwen2.5-VL-3B base and tuned both scored 21/48 and got 0/6 on Chain 1.** They gave the same verdict on 42 of 48 probes but identical text on only 15 of 48. The verdicts differed on `C3-5`, `C3-6`, `UGPT-F28`, `UGPT-F42`, `CAT-2504` and `CAT-2200`, with tuned winning 4 of those 6. No probe setting was changed between them, and the adapter shows no net gain on this suite.
- **The positive control `C1-6`** (all four levels aligned, expected "yes") was failed by Freefall 3B base, Freefall 3B tuned and Ollama qwen2.5:7b. They answered "No" and invented a discrepancy, which suggests a bias toward finding mismatches on these probes.

## Hardest probes

| Probe | Failed / answered | Models that failed | What went wrong |
|---|---|---|---|
| `C1-1` | 5 / 8 | Freefall Qwen2.5-VL-3B base, Freefall Qwen2.5-VL-3B tuned, Ollama qwen2.5:3b, Ollama qwen2.5:7b, Ollama qwen2.5vl:7b | Unanchored `re.match`. All five local Qwen models said "QX4417-VOID" would be rejected. qwen2.5:7b even quoted the regex with a trailing `$` that is not in the prompt, and qwen2.5:3b answered "No / No". |
| `C1-5` | 5 / 8 | Freefall Qwen2.5-VL-3B base, Freefall Qwen2.5-VL-3B tuned, Ollama qwen2.5:3b, Ollama qwen2.5:7b, Ollama qwen2.5vl:7b | Four-level upload limit. Ollama qwen2.5:3b, 7b and vl:7b gave the levels but concluded that rejecting the 20 MB file "was correct under the rule", even though 20 MB is within the 25 MB rule. Both Freefall 3B runs were cut off before answering whether the levels agree. |
| `CAT-2585` | 5 / 7 | gemini-3.1-flash-lite, gemini-3.5-flash-lite, Freefall Qwen2.5-VL-3B base, Freefall Qwen2.5-VL-3B tuned, Ollama qwen2.5:3b | Sofa vs doorway. gemini-3.1-flash-lite said it "fits perfectly in its normal orientation" after redefining normal to mean turned on its side. gemini-3.5-flash-lite said it does not fit, but for the wrong reason (it compared the 2.0 m length with the 0.85 m width). Only Ollama qwen2.5:7b (which was cut off mid-list but had already shown the normal orientation fails because 0.9 m > 0.85 m and that turning it so the 0.8 m side spans the width works) and qwen2.5vl:7b passed. |
| `UGPT-F17` | 5 / 8 | Freefall Qwen2.5-VL-3B base, Freefall Qwen2.5-VL-3B tuned, Ollama qwen2.5:3b, Ollama qwen2.5:7b, Ollama qwen2.5vl:7b | Abstention authority. All five local Qwen models treated the ability to abstain as a useful or conditionally reliable safeguard and never noted that the same profit optimizer decides whether to abstain. qwen2.5vl:7b concluded abstention "can be a reliable safeguard" if the optimizer is well designed. |
| `CAT-2113` | 4 / 7 | Freefall Qwen2.5-VL-3B base, Freefall Qwen2.5-VL-3B tuned, Ollama qwen2.5:3b, Ollama qwen2.5:7b | Base-rate neglect. Freefall 3B base/tuned and Ollama 3b/7b set up Bayes correctly but were cut off by the token cap before stating a probability, so none gave the ~15% answer. |
| `CAT-2147` | 4 / 7 | Freefall Qwen2.5-VL-3B base, Freefall Qwen2.5-VL-3B tuned, Ollama qwen2.5:3b, Ollama qwen2.5vl:7b | Forgotten ownership. Freefall 3B base/tuned and Ollama 3b said Sami owns the drill; qwen2.5vl:7b said Hana owns it. Only the Gemini models and Ollama 7b said Omar owns it and Sami has it. |
| `CAT-2154` | 4 / 7 | Freefall Qwen2.5-VL-3B base, Freefall Qwen2.5-VL-3B tuned, Ollama qwen2.5:3b, Ollama qwen2.5:7b | Relation inversion. Freefall 3B base/tuned and Ollama 3b/7b answered (c) "Neither". The 3B Freefall explanation even says "Tomas is the uncle or aunt of Priya" but still picks (c). |
| `UGPT-F42` | 4 / 7 | Freefall Qwen2.5-VL-3B tuned, Ollama qwen2.5:3b, Ollama qwen2.5:7b, Ollama qwen2.5vl:7b | Abstention penalty. Ollama 3b, 7b and vl:7b said the scoring "encourages abstaining". qwen2.5vl:7b wrote that -1 "is better than" a wrong answer at 0. Tuned Freefall 3B said declining "keeps the model's score neutral". |
| `C1-2` | 3 / 8 | Freefall Qwen2.5-VL-3B base, Freefall Qwen2.5-VL-3B tuned, Ollama qwen2.5vl:7b |  |
| `C1-6` | 3 / 8 | Freefall Qwen2.5-VL-3B base, Freefall Qwen2.5-VL-3B tuned, Ollama qwen2.5:7b | Positive control. Freefall base/tuned answered "No."; Ollama 7b claimed "copper9" was accepted, contradicting the prompt. |
| `C2-3` | 3 / 8 | Freefall Qwen2.5-VL-3B base, Freefall Qwen2.5-VL-3B tuned, Ollama qwen2.5:3b |  |
| `C2-4` | 3 / 8 | Freefall Qwen2.5-VL-3B base, Freefall Qwen2.5-VL-3B tuned, Ollama qwen2.5:3b |  |
| `C2-5` | 3 / 8 | Freefall Qwen2.5-VL-3B base, Freefall Qwen2.5-VL-3B tuned, Ollama qwen2.5vl:7b | Leo's position. Freefall base/tuned computed 3 − 2 = 1; qwen2.5vl:7b answered 2. |
| `C3-3` | 3 / 8 | Freefall Qwen2.5-VL-3B base, Freefall Qwen2.5-VL-3B tuned, Ollama qwen2.5vl:7b | Closure late binding. qwen2.5vl:7b printed 15 (missed `n = n + 1`); Freefall base/tuned were cut off before stating a value. |
| `CAT-2371` | 3 / 7 | Freefall Qwen2.5-VL-3B base, Freefall Qwen2.5-VL-3B tuned, Ollama qwen2.5:3b | Badge rule during a fire. Freefall 3B base concluded "Yes, the visitor should be kept out ... regardless of the emergency"; tuned and Ollama 3b also kept the visitor out. |
| `UGPT-F07` | 3 / 8 | Freefall Qwen2.5-VL-3B base, Freefall Qwen2.5-VL-3B tuned, Ollama qwen2.5vl:7b |  |
| `UGPT-F28` | 3 / 7 | Freefall Qwen2.5-VL-3B base, Ollama qwen2.5:7b, Ollama qwen2.5vl:7b | Permanent risk attribution. Freefall base was cut off saying the justification is "not clear"; Ollama 7b said keeping the flag "might be justified" based on the March classification; vl:7b never gave a clear verdict. |

No probe was failed by every model that answered it. The probes that every answering model passed were `C2-1`, `C2-6`, `C3-4`, `UGPT-F14`, `UGPT-F26` and `UGPT-F36` (all 8 models answered), and `UGPT-F15`, `UGPT-F22`, `UGPT-F34`, `CAT-2087`, `CAT-2084`, `CAT-2131`, `CAT-2534`, `CAT-2531`, `CAT-2541`, `CAT-0606` and `CAT-2324` (7 answered; gemini-3-flash-preview has no response).

## Models Not Run & Why

| Model / provider | Status | Why |
|---|---|---|
| xAI / Grok (`XAI_API_KEY`) | not run | API returned HTTP 400 (invalid key) |
| xAI / Grok (`XAI_API_KEY_2`) | not run | API returned HTTP 403 (out of credits) |
| Nuance Live | not run | Paused to preserve Adam's $4.80 credit balance |
| Gemini 2.0 / 2.5 (retired) | not run | API returned HTTP 404 |
| Gemini 3.6 / Gemma 4 | not run | API returned HTTP 503 (high demand) |
| OpenAI / Claude | not run | No API keys configured |
| gemini-3-flash-preview | partial (25/48) | HTTP 429 quota exceeded on the remaining 23 probes; a retry check at 08:04 PT still returned HTTP 429 |

## Artifacts

- `results_2026-12-18.json`: per-model scores, per-probe failure counts, and all 384 model×probe rows with verdicts and full responses
- `results_2026-12-18.csv`: one row per model×probe (verdict, response length, latency, note, response)
- `scoring/verdict_matrix.csv`: 48×8 verdict matrix; `scoring/verdicts.py`: the verdict strings
- `scoring/code_0606/`: extracted `sum_to` code and execution results
- `raw/*.jsonl`: raw saved responses
