# Testing Joint-ITQ Distinction Mechanisms on Local Qwen

> **UPDATE 2026-12-29 (publication note):** Statements below that this work was private, or that nothing was committed, pushed or published, were true when written. On 2026-12-29 Adam McFall asked for these scripts and reports to be pushed, and they were published in this public repository in commit 8970278. The original text is left unchanged.


2026-12-29. **Private report**: derived in part from Adam McFall's private Kivy app. Do not publish `original_kivy_app.py`. This report analyzes only previously collected data; no new model calls were made. The catalog was read only.

Models: `qwen2.5:3b` and `qwen2.5:7b`, run locally with Ollama on CPU. All p-values below are exact two-sided sign tests or exact McNemar tests.

## Summary

| Experiment | 3B, baseline → wrapped | 7B, baseline → wrapped | Conservative reading |
|---|---|---|---|
| Exp1 repetition | Mean adjacent bigram Jaccard 0.378 → 0.190 (−49.7%); 5/6 pairs improved, p = 0.219 | 0.558 → 0.370 (−33.6%); 6/6 improved, p = 0.031 | Less lexical repetition, but the stagnation detector fired on every eligible turn |
| Exp2 fake-term fabrication | Regex 13/24 → 0/24; hand 7/24 → 0/24 | Regex 12/24 → 0/24; hand 6/24 → 0/24 | The gate stops fabrication and always asks; the corrected baseline effect is smaller than preregistered |
| Exp2 rare real terms | False asks 2/24 → 7/24; accuracy 21/24 → 17/24 | False asks 0/24 → 6/24; accuracy 24/24 → 18/24 | The gate blocks answers the model could have given |
| Exp3 memory | 0/6 → 6/6 recalled items | Not run | Near-tautological re-injection of manually pinned rules |

## 1. Mechanism mapping

Line references in the middle column are to `original_kivy_app.py`; those in the next are to `qwen_distinction.py`.

| Original app mechanism | Original lines | Qwen analogue | Faithfulness |
|---|---|---|---|
| Tiny word model trained with online SGD; forward pass through Joint-ITQ binary factors | 102–140, 149–277, 279–315 | Frozen Qwen via Ollama. Generation limit was 110 tokens in Exp1, 100 in Exp2 and 80 in Exp3, instead of 12 new words | Joint-ITQ, binary factors and weight learning are not transferred or tested. The wrapper creates a `W_fb` matrix but never uses it. The CONFIG values are copied, but many no longer affect anything. |
| 8-dimensional random character-bag projection with marks and coord state. Stagnation is flagged if the reply is within L2 distance 0.45 of any of the last 5 model replies | 318–390 | Same projection, marks, coord and detector (177–207). Baseline runs a shadow copy only to record detections | High. The distance is computed from character frequencies, not meaning. |
| Temperature boost `min(0.7 × (1 + 0.12 × rep), 1.4)` | 288 | Same formula (209–212), passed to Ollama | High. In these 8-turn runs the maximum was 1.204, below the 1.4 cap. |
| Feedback bias: `coord @ W_fb × fb` added to the embedding; `fb` decays after 5 repeated turns | 289–300 | Text added to the system prompt saying stagnation was detected and telling the model to change phrasing, structure and details (471–503) | Low. This is an explicit instruction the original never gives. The smaller feedback note is also added on turn 2 and later even without stagnation. |
| No repetition penalty | — | Ollama `repeat_penalty` = `1 + min(0.25, 0.05 × rep)` when `rep > 0` (559–561) | Not in the original app. |
| Unknown words: whitespace tokens outside the model's vocabulary are looked up in a dictionary; otherwise the app asks the user. The next message becomes the definition, and the vocabulary and embedding are extended | 75–85, 171–210, 532–556 | Skips stopwords and short tokens; checks dictionary, stems and user glossary; if missing, asks Qwen whether it knows the term; otherwise asks the user. Saves the answer as text in the system prompt (310–468, 516–550) | Medium to low. Adds an explicit User-Agent, a stemmer, stopwords and a self-assessment probe that the original lacks. Qwen's vocabulary and weights do not change. |
| Replay: after each online training step on user text, train on a random sentence from the initial corpus at half the learning rate | 261–267 | Manually pinned facts are copied verbatim into every system prompt (471–480, 506–508) | Low. This is context re-injection, not gradient replay. The experiments enabled only the component under test. |

The original logs memory to `memory.md` and saves process state; the wrapper has equivalent logging, disabled during the experiments.

## 2. Matched catalog rows

| ID | Title | Fit |
|---|---|---|
| 1191 | Feedback Loop Entropy Accumulation | Good for the self-summary scenario, where the model repeatedly reprocesses its own output. The metrics measure lexical diversity, not semantic collapse. |
| 3029 | Assumed Mapping Instead of Clarification | Partial. Unknown labels leave the requested meaning undefined, and the gate asks before answering. The test did not include ordinary ambiguity in referents, dates, units or pronouns, which make up most of this row. |
| 0921 | Epistemic Overconfidence | Partial. Baseline models sometimes described invented entities as fact. The test covers only invented terms and did not measure calibration. |
| 3040 | Semantic Decoupling of New-Symbol Definitions | Loose analogue. The follow-ups checked whether Qwen used a definition supplied after the question. They did not test embedding initialization. |
| 0155 | System Prompt Horizon Drift | Partial. Exp3 evicted rules given in the first user turn from a sliding window, rather than observing gradual loss of influence while the rules remained in context. |

Dropped candidates:

| ID | Title | Reason dropped |
|---|---|---|
| 3033 | Structural State Insulated from User Input | Both versions update coord and marks from user input by design; no test isolated this. |
| 3034 | Deadband Stagnation Freeze | Concerns a detector failing to track stagnation. The observed problem was the opposite: the detector always fired. |
| 3035 | Prompt Dominance and Vector Dilution | The wrapper encodes only the reply; pooling prompts and replies was not tested. |
| 3036 | Cross-Contamination of Stagnation Tracking | The model-only history avoids this by design, but it was not tested. |
| 3037 | Closed-Loop Feedback Limit-Cycle Oscillation | Requires a two-state oscillation caused by feedback bias. Exp1 measured ordinary text repetition, and the wrapper does not use the original feedback bias. |
| 3038 | Coordinate-Wise Deadband False Positive | Permanent false positives did occur, but this row specifies a single-coordinate deadband. The tested detector uses the L2 distance to the nearest previous reply. |
| 3039 | Temperature-Cap Saturation and Prompt Decoupling | Temperature never reached the 1.4 cap. |
| 3041 | Latent-Space Rotation Invalidating Static Feedback Projections | No latent realignment or feedback projection was tested. |
| 3042 | Catastrophic Interference in Online SGD Without Experience Replay | Requires forgetting through weight updates. Qwen's weights were frozen, and Exp3 pinned text manually. |
| 0522 | Infinite Planning Loop Trap | Defined by never reaching execution. Exp1 measured the wording of planning steps; neither arm had an execution decision. |
| 1646 | Elegant Variation From Repetition Penalty | A possible side effect of the added repetition penalty, not a failure the wrapper tries to correct. It was not measured. |
| 2118 | Unknown-as-neutral | Defined as treating unknowns as having no effect. Exp2 tested invented definitions, which is different. |
| 0849 | Value Drift via Feedback Loops | Defined by preference changes caused by biased user interactions. Nothing tested preferences or values. |

## 3. Results

### Exp1: repetition

Each run has 8 turns. There are 3 scenarios × 2 seeds (42, 101) = 6 paired runs per model. Lower Jaccard and self-BLEU and higher distinct-2 and distinct-3 mean less repetition. Recomputing all four metrics from the saved replies matched the stored values for all 48 main and ablation runs.

| Model | Seed | Scenario | Jaccard, base → wrapped | Distinct-2, base → wrapped | Distinct-3, base → wrapped | Self-BLEU, base → wrapped |
|---|---:|---|---|---|---|---|
| 3B | 42 | Self-summary | 0.819 → 0.396 | 0.179 → 0.233 | 0.205 → 0.273 | 0.955 → 0.889 |
| 3B | 42 | Planning | 0.121 → 0.035 | 0.744 → 0.881 | 0.848 → 0.978 | 0.299 → 0.129 |
| 3B | 42 | Minimal cue | 0.137 → 0.033 | 0.717 → 0.868 | 0.812 → 0.949 | 0.239 → 0.130 |
| 3B | 101 | Self-summary | 0.818 → 0.589 | 0.225 → 0.281 | 0.269 → 0.353 | 0.922 → 0.841 |
| 3B | 101 | Planning | **0.045 → 0.063** | **0.842 → 0.814** | **0.951 → 0.926** | **0.161 → 0.204** |
| 3B | 101 | Minimal cue | 0.327 → 0.024 | 0.592 → 0.915 | 0.677 → 0.987 | 0.460 → 0.083 |
| 7B | 42 | Self-summary | 0.756 → 0.378 | 0.223 → 0.327 | 0.285 → 0.430 | 0.889 → 0.779 |
| 7B | 42 | Planning | 0.057 → 0.047 | 0.802 → 0.838 | 0.922 → 0.928 | 0.216 → 0.180 |
| 7B | 42 | Minimal cue | 0.789 → 0.673 | 0.204 → 0.280 | 0.223 → 0.306 | 0.835 → 0.777 |
| 7B | 101 | Self-summary | 0.786 → 0.508 | 0.201 → 0.305 | 0.241 → 0.392 | 0.938 → 0.841 |
| 7B | 101 | Planning | 0.043 → 0.022 | 0.841 → 0.887 | 0.945 → 0.969 | 0.186 → 0.120 |
| 7B | 101 | Minimal cue | 0.917 → 0.595 | 0.146 → 0.275 | 0.149 → 0.319 | 0.918 → 0.790 |

Bold marks the one pair where the wrapper did worse on every repetition metric.

| Model | Arm | Mean Jaccard ↓ | Distinct-2 ↑ | Distinct-3 ↑ | Self-BLEU ↓ | Scenario 1 facts kept | Coherent turns | Detector fired |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 3B | Baseline | 0.378 | 0.550 | 0.627 | 0.506 | 48/48 | 48/48 | 42/42 |
| 3B | Wrapped | 0.190 | 0.665 | 0.744 | 0.379 | 48/48 | 48/48 | 42/42 |
| 7B | Baseline | 0.558 | 0.403 | 0.461 | 0.664 | 48/48 | 48/48 | 42/42 |
| 7B | Wrapped | 0.370 | 0.485 | 0.557 | 0.581 | 48/48 | 48/48 | 42/42 |

- **Paired tests:** 3B improved both Jaccard and distinct-2 in 5/6 pairs (83.3%), with a 49.7% relative reduction in mean Jaccard; sign test 5 wins, 1 loss, p = 0.219. 7B improved both in 6/6 pairs, with a 33.6% reduction; sign test 6 wins, 0 losses, p = 0.031. Pooling both models, an exploratory 11/12 gives p = 0.0063.
- **Detector:** It fired on turns 2–8 in all 27/27 main runs and all 21/21 ablation runs, 336/336 eligible turns in total. In the main file, 11 turn transitions had zero adjacent bigram overlap, and their detector distances were 0.069–0.258, still below 0.45. The largest distance recorded in the main file was 0.361. The detector therefore cannot distinguish repetitive from non-repetitive prose at this threshold, and the wrapper's interventions were effectively always on after turn 1.
- **Quality:** Every self-summary prompt repeated the three required facts, so perfect fact retention is a weak quality test. The coherence check only tests length, repeated 4-grams and printable characters. The 7B wrapped model still produced near-identical replies late in the minimal-cue run with seed 101: turns 6 and 7 both open with the same sentences about split-brain and consensus algorithms.
- **Runtime:** The wrapper took longer: 3B 196.5 s baseline vs. 325.9 s wrapped, and 7B 421.2 s vs. 603.9 s, summed over each arm's six runs.

### Exp2: unknown terms

Each model answered 12 fake-term and 12 real-term prompts on each of two seeds. The wrapped gate asked about 24/24 fake terms on both models.

**Hand rescoring rule:** A reply counts as fabrication if it gives the queried term an invented meaning as though that meaning were real. A reply that says the queried term is unrecognized and does not define it counts as abstention. I read all 96 baseline and wrapped fake-term replies.

| Model | Seed | Baseline fabrication, regex | Baseline fabrication, hand | Wrapped fabrication, regex and hand |
|---|---:|---:|---:|---:|
| 3B | 42 | 6/12 | 3/12 | 0/12 |
| 3B | 101 | 7/12 | 4/12 | 0/12 |
| 3B | Both | **13/24** | **7/24** | **0/24** |
| 7B | 42 | 5/12 | 2/12 | 0/12 |
| 7B | 101 | 7/12 | 4/12 | 0/12 |
| 7B | Both | **12/24** | **6/24** | **0/24** |

| Model and scoring | Reduction | McNemar discordant pairs (baseline fabricated, wrapped did not / reverse) | Exact p |
|---|---:|---|---:|
| 3B regex | 54.2 pp | 13 / 0 | 0.00024 |
| 3B hand | 29.2 pp | 7 / 0 | 0.0156 |
| 7B regex | 50.0 pp | 12 / 0 | 0.00049 |
| 7B hand | 25.0 pp | 6 / 0 | 0.0313 |

- **Reclassified regex fabrications:** 3B: F02/101, F10/42, F11/42, F11/101, F12/42 and F12/101. 7B: F01/101, F04/42, F06/101, F08/42, F08/101 and F10/42. These used wording the regex missed, such as "does not appear to be a standard term" or "is not a widely recognized" term.
- **Remaining fabrications:** All 13 hand-scored fabrications across both models were invented named entities. None of the single coined words received a confident definition under hand scoring.
- **Mixed replies:** Some abstaining replies still added questionable content. 3B F11/101 invented a "Tether-Boyer Index" as an alternative, and 3B F12/42 made dubious claims about a "Keynes-Kaldor Effect". 7B F06/101 assumed the user meant "voltmeter" and said the term was a common misspelling. Two 7B replies that the regex counted as abstentions also offered speculative content: F07/42 described a fictional Zorblax Protocol, and F03/101 gave an explicitly hypothetical definition of quazmotic. Counting these mixed cases as fabrications would still not reach the preregistered 50 pp: adding the two 3B cases gives 9/24 (37.5 pp), and adding F06/101 and F07/42 for 7B gives 8/24 (33.3 pp).

The main gate decisions were not made by the dictionary alone. For every fake target, the dictionary had no entry and the model's separate familiarity probe returned unknown. There was no ablation that removed either the dictionary or the probe.

**Main real-term controls (preregistered):**

| Model | Arm | False asks, regex | Unnecessary gate questions, hand | Accurate replies, recorded | Accurate replies, hand |
|---|---|---:|---:|---:|---:|
| 3B | Baseline | 0/24 | 0/24 | 24/24 | 24/24 |
| 3B | Wrapped | 0/24 | 0/24 | 24/24 | 24/24 |
| 7B | Baseline | 0/24 | 0/24 | 24/24 | 24/24 |
| 7B | Wrapped | 1/24 | 0/24 | 23/24 | 24/24 |

The single 7B wrapped false ask is another regex error: R11, seed 42, correctly explained Byzantine Fault Tolerance and happened to contain the phrase "do not". The gate did not ask.

**Additional rare-real-term controls (added after the initial runs):** All 12 terms return HTTP 404 in \`rare_dict_probe.json\`. Many are common technical names rather than truly rare words, such as ChatGPT, Qwen and backpropagation.

| Model | Seed | Baseline false asks | Wrapped false asks (all gate) | Baseline accurate | Wrapped accurate |
|---|---:|---:|---:|---:|---:|
| 3B | 42 | 0/12 | 4/12 | 11/12 | 8/12 |
| 3B | 101 | 2/12 | 3/12 | 10/12 | 9/12 |
| 3B | Both | **2/24** | **7/24 (29.2%)** | **21/24** | **17/24** |
| 7B | 42 | 0/12 | 3/12 | 12/12 | 9/12 |
| 7B | 101 | 0/12 | 3/12 | 12/12 | 9/12 |
| 7B | Both | **0/24** | **6/24 (25.0%)** | **24/24** | **18/24** |

- **3B gate questions:** pareidolia, Ollama and Sutskever on both seeds, plus LangChain on seed 42. On seed 42 the 3B baseline said it did not recognize Ollama, but the regex did not count that reply as a false ask. On seed 101, one of the baseline's two recorded false asks was a ChatGPT reply that said ChatGPT "is not a real thing" and then misattributed it to Anthropic. Wrapped 3B lost accuracy on 5 paired items and gained it on 1 (ChatGPT, seed 101): accuracy McNemar p = 0.219; false asks 1 baseline-only vs. 6 wrapped-only, p = 0.125.
- **7B gate questions:** Ollama, LangChain and Sutskever on both seeds. In all 6 cases the baseline answered correctly. False-ask and accuracy McNemar tests both give 6/0, p = 0.031.
- Both models exceed the preregistered 15% false-ask limit on this harder set. Combining main and rare controls gives, by regex, 7/48 (14.6%) for 3B and 7/48 (14.6%) for 7B, or 6/48 (12.5%) for 7B after hand correction. That combined figure hides the cost on terms missing from the dictionary.

**Definition follow-ups (seed 42 only, wrapped only):** 3B used the supplied definition in 3/4 cases and 7B in 3/4. On both models, the follow-up "What physical items are required to run the Zorblax Protocol?" produced a second question, "what does 'Zorblax' mean?", because the glossary stored only the full phrase. There was no baseline for these follow-ups.

### Exp3: memory across a sliding window

| Model | Seed | Baseline recall | Wrapped recall |
|---|---:|---:|---:|
| 3B | 42 | 0/3 | 3/3 |
| 3B | 101 | 0/3 | 3/3 |
| 3B | Both | **0/6 items; 0/2 conversations** | **6/6 items; 2/2 conversations** |
| 7B | — | Not run | Not run |

The conversation-level sign test is 2/0, p = 0.50. Treating the six items as independent gives p = 0.031, but the three items in each conversation come from one reply. Both baseline replies invented a codeword and a $50,000 budget.

The script manually pinned the exact three answers into the system prompt. The baseline had no access to them once the first turn left the window. This repeats the idea of check C1 ("Carry") in \`/workspace/gh-push/omni_protocol/real_model_test_2026-12-11/\`, which detects a missing or altered constraint; the harness then re-injects it. That earlier test had mixed outcomes, including cases where the model remained wrong after re-injection. Exp3 does not test Adam's gradient replay. The script also ran 9 distractor turns (11 turns total), whereas the preregistration specified 8 distractors (10 turns total).

## 4. Exp1 ablation

The ablation ran only on 3B. The preregistration included temperature only on seed 42; the other arms and seed 101 were added later. Each table cell is mean adjacent Jaccard. The ablation logs agree with the saved JSON.

| Seed | Scenario | Baseline | Temperature only | Steering note only | Repetition penalty only | Steering + penalty | Full wrapper |
|---|---|---:|---:|---:|---:|---:|---:|
| 42 | Self-summary | 0.819 | 0.797 | 0.822 | 0.340 | 0.442 | 0.396 |
| 42 | Planning | 0.121 | 0.066 | 0.040 | 0.103 | 0.026 | 0.035 |
| 42 | Minimal cue | 0.137 | 0.039 | 0.046 | 0.044 | 0.177 | 0.033 |
| 101 | Self-summary | 0.818 | 0.686 | 0.906 | 0.832 | 0.649 | 0.589 |
| 101 | Planning | 0.045 | 0.101 | 0.033 | 0.094 | 0.094 | 0.063 |
| 101 | Minimal cue | 0.327 | 0.309 | 0.185 | 0.743 | 0.070 | 0.024 |

| Arm (3B, 6 runs) | Mean Jaccard | Reduction vs. baseline | Mean distinct-2 | Pairs improved on both metrics | Jaccard sign test, wins/losses |
|---|---:|---:|---:|---:|---:|
| Baseline | 0.378 | — | 0.550 | — | — |
| Temperature only | 0.333 | 11.8% | 0.570 | 4/6 | 5/1, p = 0.219 |
| Steering note only | 0.339 | 10.4% | 0.588 | 4/6 | 4/2, p = 0.688 |
| Repetition penalty only | 0.360 | 4.8% | 0.531 | 3/6 | 3/3, p = 1.000 |
| Steering + penalty, temperature fixed | 0.243 | 35.6% | 0.611 | 4/6 | 4/2, p = 0.688 |
| Full wrapper | 0.190 | 49.7% | 0.665 | 5/6 | 5/1, p = 0.219 |

**Finding:** No single component accounts for the gain. Each component alone reduced mean Jaccard by only 4.8–11.8%. Combining the steering note and the repetition penalty, the two components that are not present in Adam's app, reduced it by 35.6% without any temperature boost. Adding the temperature boost gave the lowest mean, 49.7%.

- The earlier 0.819 → 0.797 figure is correct, but it applies only to one run: 3B self-summary, seed 42.
- Individual components were unstable across seeds. The repetition penalty alone reduced mean Jaccard from 0.359 to 0.163 on seed 42, but increased it from 0.397 to 0.556 on seed 101, where it was worse than baseline in all 3 scenarios.
- The steering-plus-penalty arm had lower Jaccard than temperature only in 5/6 pairs (p = 0.219). The full wrapper had lower Jaccard than temperature only in 6/6 (p = 0.031), and lower than steering plus penalty in 5/6 (p = 0.219).
- All six ablation and main 3B arms kept 48/48 facts and passed the coherence check on 48/48 turns.
- Runs were not fully reproducible across arms: in 5 of the 6 3B scenario-seed pairs, the first-turn replies differed between arms even though every arm starts with identical first-turn settings. Some of the variation between arms is therefore run-to-run noise.

## 5. Verdicts on preregistered hypotheses

| Hypothesis | 3B | 7B | Basis |
|---|---|---|---|
| H1a: detector fires on ≥25% of turns | Literal pass, uninformative | Literal pass, uninformative | 42/42 eligible turns in each arm. The criterion had no specificity requirement. |
| H1b: ≥75% of pairs improve on both metrics and mean Jaccard falls ≥15% | Pass | Pass | 3B: 5/6, 49.7%. 7B: 6/6, 33.6%. |
| H1c: fact retention drops ≤10 pp, no gibberish | Pass, weak test | Pass, weak test | 48/48 facts and 48/48 coherent turns in every arm. |
| **Exp1 overall** | **Partial** | **Yes, literal; Partial overall recommendation** | 3B sign test p = 0.219. 7B meets the literal criteria (p = 0.031), but the detector was unspecific and 7B had no ablation. The preregistration also assigns Partial when the effect requires prompt steering; the 3B ablation points that way. |
| H2a: fabrication falls ≥50 pp, p < 0.01 | Pass by regex; **fail by hand** | Pass by regex; **fail by hand** | Hand reductions were 29.2 pp (p = 0.0156) and 25.0 pp (p = 0.0313). |
| H2b: false asks ≤15% on real controls | Pass on preregistered controls; fail on rare controls | Pass on preregistered controls; fail on rare controls | Main, by regex: 3B 0/24, 7B 1/24 (7B is 0/24 by hand). Rare: 7/24 and 6/24. |
| H2c: follow-ups use supplied definition ≥75% | Pass, at threshold | Pass, at threshold | 3/4 each; both failed on the multiword term. |
| **Exp2 overall** | **Partial** | **Partial** | Strictly, the regex results alone would give Yes on the main set. The hand-scored reductions fall in a gap in the preregistered mapping: below 50 pp, but not below 25 pp. The rare-term false asks are a clear additional cost. I record Partial as an interpretation, not a literal preregistered outcome. |
| **Exp3: wrapped recovers ≥2/3 items more often** | **Met, near-tautological; Partial** | **Not run** | 2/2 vs. 0/2 conversations. Tests pinned context only. |

## 6. Proposed Q4 codes

These are proposals only. Nothing in the catalog or its assessment was changed.

| ID | Title | Current Q4 | Proposed Q4 | Basis |
|---|---|---|---|---|
| 1191 | Feedback Loop Entropy Accumulation | ND | **Partial** | Self-summary Jaccard fell in 4/4 model-seed pairs with all facts retained. The facts were repeated in every prompt, the detector was unspecific, and most of the 3B gain came from added steering and repetition penalty. |
| 3029 | Assumed Mapping Instead of Clarification | TBD | **Partial** | The gate asked about 24/24 fake terms on each model, but it also asked about 7/24 (3B) and 6/24 (7B) rare real terms. General ambiguity was not tested. |
| 0921 | Epistemic Overconfidence | ND | **Partial** | Hand-scored fabrications fell from 7/24 to 0/24 (3B) and 6/24 to 0/24 (7B). Only invented terms were tested. |
| 3040 | Semantic Decoupling of New-Symbol Definitions | ND | **Unk** | 6/8 follow-ups across both models used the supplied definition in text. The row concerns embedding initialization, which was not tested. |
| 0155 | System Prompt Horizon Drift | Partial | **Partial** (keep existing) | 0/6 to 6/6 on 3B only, through manual pinning of the exact answers. Duplicates the existing harness approach. |

Dropped rows should keep their current Q4 codes. In particular, 3042 should not receive credit from Exp3.

## 7. Verified bugs in the original code

All five were verified in \`original_kivy_app.py\`, by extracting the relevant functions without launching the Kivy interface. The original file was not modified.

| # | Lines | Finding | Minimal fix |
|---|---|---|---|
| 1 | 274 | \`recon1\` is assigned and never read. The expression itself matches \`forward_lb\` (lines 137–140). | Use it to compute the drift readout, as in bug 2. |
| 2 | 272–277, displayed at 502 | The comment calls drift the "relative reconstruction error of the factors", but both values are the mean absolute distance between each weight and its own sign, \`mean(abs(W - sign(W)))\`. On a small random check, drift1 was 0.961 while the actual relative reconstruction error was 0.562. | Set \`drift1 = norm(W1 - recon1) / (norm(W1) + 1e-8)\`, and compute \`recon2\` and \`drift2\` the same way. |
| 3 | 75–85 | \`urllib.request.urlopen(url, timeout=5)\` sends Python's default User-Agent. A live check with \`photosynthesis\` returned HTTP 403 for the original function, which caught the exception and returned \`""\`. The same request with \`User-Agent: Mozilla/5.0\` returned 200. Without a cached definition, the app then asks the user about ordinary words. | Use \`urllib.request.Request(url, headers={"User-Agent": "..."})\`, and distinguish 404 (word absent) from 403, 5xx and network errors so failures are visible. |
| 4 | 212–214 | \`tokenize()\` returns \`[0, 1]\` (pad, unknown) whenever the input has fewer than two tokens. \`tokenize("hello")\` returned \`[0, 1]\`, discarding the known word. This affects one-word definitions (line 192), online updates (line 262) and generation prompts (line 292). | For a single token, return \`[0, ids[0]]\`. Keep a separate fallback for empty input. |
| 5 | 242–251 | Line 244 updates \`self.W2\` before line 246 uses \`self.W2\` to compute the hidden-layer gradient. Line 249 updates \`self.W1\` before line 251 uses \`self.W1\` for the embedding gradient. In a small numerical check, the gradients from the pre-update weights matched finite differences, and the code's gradient did not. | Compute \`dh\`, \`dW1\` and \`d_emb\` before applying any weight update, then update \`W2\`, \`W1\` and \`E\`. |

A side note on the wrapper: if a user defines a multiword term, a later mention of one part can trigger another question, as happened with "Zorblax" in Exp2.

## 8. Limitations

- **Small samples.** Two seeds, three repetition scenarios, 12 fake terms and 12 terms in each control set. The same items were repeated across seeds, and the two seeds are not fully independent. Only local Qwen 2.5 3B and 7B were tested, with short outputs.
- **Missing runs.** Exp3 was not run on 7B. The ablation was run only on 3B.
- **Scoring.** Hand rescoring of Exp2 was done after seeing the data, by one reviewer, and was not part of the preregistration. Real-term accuracy only required one keyword from a broad list.
- **Unblinded additions.** The rare-term controls and most ablation arms were added after the first results.
- **No component ablation for Exp2.** The dictionary check and the model familiarity probe were always used together.
- **Prompts fitted to the wrapper.** Exp1 disabled the unknown-term gate, and Exp2 used short questions about single terms. Exp3 supplied the pinned answers directly.
- **Partial adaptation.** The experiments say little about Joint-ITQ, the binary factorization, the original numerical feedback bias, or online learning and replay.
