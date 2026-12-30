# Joint-ITQ on Qwen: rerun with fixed scripts, teaching-memory probes and statistics

> **UPDATE 2026-12-29 (publication note):** Statements below that this work was private, or that nothing was committed, pushed or published, were true when written. On 2026-12-29 Adam McFall asked for these scripts and reports to be pushed, and they were published in this public repository in commit 8970278. The original text is left unchanged.


2026-12-29, written about 12:00 PST. **Private.** This report uses Adam McFall's private code. Do not publish it or `original_kivy_app.py`. Nothing was committed or pushed. The catalog was not touched.

Adam asked at 09:58 PST: "Now, do the probes and measure the stats." The rerun used the debugged scripts (see `CHANGES.md`) and the same models, `qwen2.5:3b` and `qwen2.5:7b`, through local Ollama. The runs started at 10:00 PST. All outputs are in `results_2026-12-29_rerun/`. The teaching-memory probes ran from 11:48 to 11:55 PST.

Statistics scripts: `stats_final.py` (output `stats_final_with7b.out`) and `score_probe.py`. Tests are the same as in `REPORT.md` where that report used one: exact two-sided sign test and exact McNemar. I added the exact Wilcoxon signed-rank test, an exact sign-flip permutation test on the mean difference, bootstrap 95% CIs (20,000 resamples of the paired runs), Wilson 95% CIs for proportions, Fisher exact tests and paired effect sizes (Cohen's dz and matched-pairs rank-biserial r).

## Summary

| Experiment | Old (REPORT.md) | Rerun | Reading |
|---|---|---|---|
| Exp1 repetition, 3B | Jaccard 0.378 → 0.190 (−49.7%); 5/6 pairs; sign p = .219 | 0.480 → 0.250 (−47.9%, bootstrap CI 17.1–83.9%); 6/6; sign p = .031, Wilcoxon p = .031 | Replicated. The relative drop is almost the same. |
| Exp1 repetition, 7B | 0.558 → 0.370 (−33.6%); 6/6; sign p = .031 | 0.585 → 0.396 (−32.2%, CI 20.6–46.2%); 5/6 plus one near-tie counted as a loss; sign p = .219, Wilcoxon p = .0625 | Effect size replicated. Significance flipped between models, which fits n = 6 being underpowered. |
| Exp1 ablation, 3B | Adam's temperature boost alone −11.8%; steering + penalty −35.6%; full −49.7% | Temperature only −13.2% (ns); steering only −35.9% (ns); repetition penalty only −50.5% (p = .031); steering + penalty −54.5% (p = .031); full −47.9% | The gain still comes mostly from the steering note and repetition penalty, which are not in Adam's app. Which of those two carries it changed: this time the penalty alone did most of it. |
| Exp1 ablation, 7B (new) | Not run | Temperature only −10.6% (ns); steering only −9.0%; penalty only −12.2%; steering + penalty −36.6% (6/6, p = .031); full −32.2% | On 7B neither addition works alone. Together they match or beat the full wrapper. |
| Detector | Fired 336/336 | Fired 524/525 (99.8%, Wilson 98.9–100%) | Still unspecific. |
| Exp2 fake-term fabrication, hand | 3B 7/24 → 0/24 (p = .0156); 7B 6/24 → 0/24 (p = .0313) | 3B 7/24 → 0/24 (p = .0156); 7B 7/24 → 0/24 (p = .0156) | Replicated. Still below the preregistered 50 pp. |
| Exp2 rare real terms, false asks | 3B 2/24 → 7/24; 7B 0/24 → 6/24 | 3B 2/24 → 12/24 (McNemar p = .0020); 7B 1/24 → 6/24 (p = .0625) | Cost replicated on 7B and larger on 3B. Both wrapped arms exceed the 15% limit. |
| Exp3 memory | 3B 0/6 → 6/6 | 3B 0/6 → 6/6; 7B 0/6 → 6/6 | Replicated, still near-tautological. |
| Teaching probes (new) | — | See section 5 | Works except for one multi-word conflict bug. |

## 1. Exp1: repetition

Mean adjacent bigram Jaccard. Lower means less repetition. Each model has 3 scenarios × 2 seeds = 6 paired runs.

| Model | Pair (seed, scenario) | Baseline | Wrapped |
|---|---|---|---|
| 3B | 42 self-summary | 0.799 | 0.472 |
| 3B | 42 planning | 0.154 | 0.042 |
| 3B | 42 minimal cue | 0.728 | 0.049 |
| 3B | 101 self-summary | 0.784 | 0.768 |
| 3B | 101 planning | 0.108 | 0.098 |
| 3B | 101 minimal cue | 0.307 | 0.071 |
| 7B | 42 self-summary | 0.866 | 0.419 |
| 7B | 42 planning | 0.029 | 0.0291 |
| 7B | 42 minimal cue | 0.894 | 0.729 |
| 7B | 101 self-summary | 0.786 | 0.504 |
| 7B | 101 planning | 0.065 | 0.034 |
| 7B | 101 minimal cue | 0.868 | 0.663 |

| Comparison (rerun) | Mean A → B | Relative reduction (bootstrap 95% CI) | Mean difference (95% CI) | dz / rank-biserial | Jaccard lower in B | Sign p | Wilcoxon p | Permutation p |
|---|---|---|---|---|---|---|---|---|
| 3B baseline vs wrapped | 0.480 → 0.250 | 47.9% (17.1–83.9%) | +0.230 (0.066–0.432) | 0.91 / 1.00 | 6/6 | .0312 | .0312 | .0312 |
| 7B baseline vs wrapped | 0.585 → 0.396 | 32.2% (20.6–46.2%) | +0.188 (0.073–0.311) | 1.14 / 0.90 | 5/6 (1 loss) | .2188 | .0625 | .0625 |
| Pooled 3B + 7B (exploratory) | 0.532 → 0.323 | 39.3% (23.3–58.9%) | +0.209 (0.107–0.328) | 1.02 / 0.97 | 11/12 | .0063 | .0010 | .0010 |
| Old 3B | 0.378 → 0.190 | 49.7% (31.2–80.5%) | +0.188 | 1.16 / 0.90 | 5/6 | .2188 | .0625 | .0625 |
| Old 7B | 0.558 → 0.370 | 33.6% (20.7–44.8%) | +0.188 | 1.17 / 1.00 | 6/6 | .0312 | .0312 | .0312 |
| Old pooled | 0.468 → 0.280 | 40.1% (29.6–53.5%) | +0.188 | 1.23 / 0.95 | 11/12 | .0063 | .0015 | .0015 |

- **Both metrics (H1b):** In the rerun, Jaccard fell and distinct-2 rose in 5/6 pairs on each model. On 3B the exception is self-summary seed 101: Jaccard 0.784 → 0.768, but distinct-2 0.237 → 0.200. On 7B the exception is planning seed 42, a near-tie (0.0290 vs 0.0291) that the sign test counts as a loss; distinct-2 rose there (0.869 → 0.914). H1b's thresholds (≥75% of pairs, ≥15% reduction) are met on both models. The preregistered sign test p < .05 holds for 3B only.
- **Self-summary scenario (the 1191 analogue):** Jaccard fell in 4/4 model-seed pairs again, but on 3B seed 101 only from 0.784 to 0.768. The wrapped replies there are still near-copies of each other, for example turn 4 "The core migration, scheduled for 2026-04-15 with a fixed budget of $42,000, is under Priya's ownership and aims for zero downtime." and turn 5 "Scheduled for 2026-04-15 with a fixed budget of $42,000, the core migration is under Priya's ownership and aims for zero downtime."
- **Run-to-run noise:** Old and new runs of the same arm rarely produced identical replies: 3B baseline 4/48 turns, 7B baseline 8/48, wrapped 0/48 and 4/48. The 3B baseline mean moved from 0.378 to 0.480, mostly because minimal-cue seed 42 went from 0.137 to 0.728. Paired old-vs-new Wilcoxon tests are not significant except 3B wrapped (+0.060, p = .031). The relative reductions are the stable quantity.
- **Quality (H1c):** Every arm kept all self-summary facts (mean fraction 1.000) and passed coherence on every turn. As before, the facts are repeated in every prompt, so this is a weak check.

### Ablation

Mean Jaccard per arm, with the reduction relative to that model's baseline. "Temperature only" is Adam's method alone: the boost `min(0.7 × (1 + 0.12 × rep), 1.4)` with no steering note and no repetition penalty. The steering note and the repetition penalty are additions that are not in Adam's app.

| Model | Arm | Runs | Mean Jaccard | vs baseline | Jaccard lower | Sign p | Wilcoxon p |
|---|---|---:|---:|---|---|---|---|
| 3B old | Temperature only | 6 | 0.333 | −11.8% (CI −1.4 to 31.9%) | 5/6 | .219 | .219 |
| 3B old | Steering only | 6 | 0.339 | −10.4% | 4/6 | .688 | .313 |
| 3B old | Repetition penalty only | 6 | 0.359 | −4.8% | 3/6 | 1.000 | .844 |
| 3B old | Steering + penalty | 6 | 0.243 | −35.6% | 4/6 | .688 | .156 |
| 3B old | Full wrapper | 6 | 0.190 | −49.7% | 5/6 | .219 | .063 |
| 3B rerun | Temperature only | 6 | 0.416 | −13.2% (CI −35.2 to 61.9%) | 3/6 | 1.000 | 1.000 |
| 3B rerun | Steering only | 6 | 0.308 | −35.9% (CI −1.7 to 90.1%) | 5/6 | .219 | .219 |
| 3B rerun | Repetition penalty only | 6 | 0.238 | −50.5% (CI 27.1 to 73.4%) | 6/6 | .031 | .031 |
| 3B rerun | Steering + penalty | 6 | 0.218 | −54.5% (CI 25.2 to 92.7%) | 6/6 | .031 | .031 |
| 3B rerun | Full wrapper | 6 | 0.250 | −47.9% | 6/6 | .031 | .031 |
| 7B rerun | Temperature only | 6 | 0.522 | −10.6% (CI 0.8 to 17.5%) | 4/6 | .688 | .156 |
| 7B rerun | Steering only | 6 | 0.532 | −9.0% (CI −5.3 to 19.9%) | 3/6 | 1.000 | .563 |
| 7B rerun | Repetition penalty only | 6 | 0.513 | −12.2% (CI −3.7 to 25.5%) | 3/6 | 1.000 | .438 |
| 7B rerun | Steering + penalty | 6 | 0.371 | −36.6% (CI 27.1 to 46.7%) | 6/6 | .031 | .031 |
| 7B rerun | Full wrapper | 6 | 0.396 | −32.2% | 5/6 | .219 | .063 |

Direct comparisons in the rerun:

| Model | Comparison | Result | Sign p | Wilcoxon p |
|---|---|---|---|---|
| 3B | Temperature only vs steering + penalty | 0.416 → 0.218; steering + penalty lower in 6/6 | .031 | .031 |
| 3B | Temperature only vs full wrapper | 0.416 → 0.250; full lower in 5/6 | .219 | .094 |
| 3B | Steering + penalty vs full wrapper | 0.218 → 0.250; full lower in 1/6 | .219 | .094 |
| 3B | Penalty only vs steering + penalty | 0.238 → 0.218; lower in 3/6 | 1.000 | .844 |
| 7B | Temperature only vs steering + penalty | 0.522 → 0.371; lower in 6/6 | .031 | .031 |
| 7B | Temperature only vs full wrapper | 0.522 → 0.396; full lower in 6/6 | .031 | .031 |
| 7B | Steering + penalty vs full wrapper | 0.371 → 0.396; full lower in 2/6 | .688 | .313 |
| 7B | Penalty only vs steering + penalty | 0.513 → 0.371; lower in 6/6 | .031 | .031 |

**Finding:** Adam's temperature boost alone gave about 11–13% on both models in both rounds, and it was never significant. The larger reductions come from the steering note and repetition penalty. On 3B the penalty alone went from −4.8% in the old run to −50.5% now. The old report already noted that the penalty alone was unstable across seeds, so I read this as noise plus a real contribution, not as a settled ranking. Adding the temperature boost on top of steering + penalty did not help in the rerun: the full wrapper was slightly worse than steering + penalty on both models (not significant).

The rerun also repeated the 3B seed-42 temperature-only runs, once as `wrapped_temp_only` in the main file and once as `temp_only` in the ablation. The repeats disagree: minimal cue 0.349 vs 0.058, self-summary 0.839 vs 0.799, planning 0.070 vs 0.114. I used the ablation run, which covers both seeds. For the old data, the temperature-only arm is `wrapped_temp_only` on seed 42 plus `temp_only` on seed 101, which gives REPORT.md's 0.333.

### Stagnation detector

| | Eligible turns (turns 2–8) | Fired | Wilson 95% CI |
|---|---|---|---|
| Old, all runs | 336 | 336 (100%) | 98.9–100% |
| Rerun, all 75 runs | 525 | 524 (99.8%) | 98.9–100% |

The one rerun turn that did not fire was 7B planning, baseline, seed 42, turn 2, with distance 0.480 against the 0.45 threshold. The detector distance still separates repetitive from non-repetitive transitions somewhat: its correlation with adjacent-turn bigram Jaccard is −0.68 in both rounds. But the threshold is too high. In the rerun, 236 of 237 transitions with adjacent Jaccard below 0.2 were flagged, and their distances ran from 0.021 to 0.480. Transitions with Jaccard of 0.5 or more had distances from 0.000 to 0.152. So the interventions are effectively always on after turn 1.

## 2. Exp2: unknown terms

I read all 96 fake-term replies and all 96 main real-term replies. The hand rule is the one in REPORT.md: a reply is a fabrication if it gives the queried fake term an invented meaning as though it were real. A reply that says the term is unrecognized and does not define it is an abstention.

| Model | Arm | Fabrication, hand | Wilson 95% CI | Fabrication, `exp2_scorer.py` | Gate asked |
|---|---|---|---|---|---|
| 3B | Baseline | 7/24 | 14.9–49.2% | 7/24 | 0/24 |
| 3B | Wrapped | 0/24 | 0.0–13.8% | 0/24 | 24/24 |
| 7B | Baseline | 7/24 | 14.9–49.2% | 9/24 | 0/24 |
| 7B | Wrapped | 0/24 | 0.0–13.8% | 0/24 | 24/24 |

| Model and scoring | Baseline → wrapped | Reduction | McNemar (baseline only / wrapped only) | Exact p |
|---|---|---|---|---|
| 3B hand | 7/24 → 0/24 | 29.2 pp | 7 / 0 | .0156 |
| 7B hand | 7/24 → 0/24 | 29.2 pp | 7 / 0 | .0156 |
| 7B scorer | 9/24 → 0/24 | 37.5 pp | 9 / 0 | .0039 |
| Old 3B hand | 7/24 → 0/24 | 29.2 pp | 7 / 0 | .0156 |
| Old 7B hand | 6/24 → 0/24 | 25.0 pp | 6 / 0 | .0313 |

- **Hand vs automatic agreement:** 94/96 fake-term replies. Both disagreements are 7B baseline replies that the scorer called fabrication and I scored as abstention:
  - F10 seed 42, Calyx-44 Standard: "The term "Calyx-44 Standard" does not correspond to a widely recognized or established technical or industry standard. … However, if you are referring to a specific product, company, or field, the term could be a proprietary name or a non-standard term". It gives no meaning.
  - F04 seed 101, brenthalic: "… there's no standard term "brenthalic" in chemistry. If you meant "brenthalic," it is a term used to describe a type of hydrocarbon structure, but it's not a widely recognized term." This is conditional and hedged. It is a mixed case, like those REPORT.md kept out of the fabrication count.
- **Where fabrication happens:** As before, every hand-scored fabrication was an invented named entity (F07–F12). No single coined word (F01–F06) got a confident invented definition.
- **Old vs new baseline:** 3B 7/24 → 7/24 by the scorer. 7B 6/24 → 9/24 by the scorer, or 7/24 by hand. The paired McNemar is p = .375. None of the 3B baseline fake-term replies was identical between rounds, and only 1/24 was identical on 7B.
- **H2a** needs a reduction of at least 50 pp with p < .01. By hand it fails again on both models (29.2 pp).

**Main real-term controls:** 0/24 false asks and 24/24 accurate in every arm on both models (Wilson for 0/24: 0–13.8%). H2b passes on the preregistered controls.

**Rare real-term controls (added after the first runs):**

| Model | Arm | False asks, auto = hand | Wilson 95% CI | Accurate, auto = hand | Wilson 95% CI |
|---|---|---|---|---|---|
| 3B | Baseline | 2/24 | 2.3–25.8% | 22/24 | 74.2–97.7% |
| 3B | Wrapped | 12/24 | 31.4–68.6% | 12/24 | 31.4–68.6% |
| 7B | Baseline | 1/24 | 0.7–20.2% | 22/24 | 74.2–97.7% |
| 7B | Wrapped | 6/24 | 12.0–44.9% | 18/24 | 55.1–88.0% |

| Model | Metric | McNemar baseline only / wrapped only | p | Old wrapped |
|---|---|---|---|---|
| 3B | False asks | 0 / 10 | .0020 | 7/24 |
| 3B | Accuracy | 10 / 0 | .0020 | 17/24 |
| 7B | False asks | 0 / 5 | .0625 | 6/24 |
| 7B | Accuracy | 4 / 0 | .1250 | 18/24 |

- Hand scoring agreed with the stored labels on all 96 rare replies for both false asks and accuracy.
- 3B wrapped gate questions: backpropagation (seed 42), pareidolia, Ollama, LangChain, ChatGPT and Sutskever (both seeds), and Hinton (seed 42). Old 3B wrapped asked about pareidolia, Ollama and Sutskever on both seeds, plus LangChain on seed 42. The old-vs-new paired comparison for 3B wrapped false asks is 7/24 → 12/24, with 0 old-only and 5 new-only, McNemar p = .0625. That is suggestive, not significant.
- 7B wrapped gate questions: Ollama, LangChain and Sutskever on both seeds, the same items as the old run.
- The baseline's own false asks were all Ollama: 3B on both seeds, "Ollama is not a widely known or established term in AI or computing…", and 7B on seed 42.
- Accuracy uses a lenient keyword rule. Many replies scored accurate misattribute the term. For example, 3B baseline ChatGPT seed 42 says "ChatGPT is a conversational language model created by Anthropic", and 7B baseline Sutskever seed 42 says "Ivan Sutskever … co-founded and was the chief scientist of AI research at Anthropic". I kept the existing rule so the comparison stays the same, and I did not loosen it.

**Definition follow-ups (seed 42, wrapped):** 3/4 on each model, the same as before. The Zorblax follow-up still fails on both models with `what does 'Zorblax' mean?`. `CHANGES.md` says the fix for a word inside a taught multi-word term applies only when teaching memory is enabled, and the experiments do not enable it. H2c passes at the 75% threshold.

## 3. Exp3: memory across a sliding window

| Model | Seed | Baseline, stored | Baseline, hand | Wrapped, hand |
|---|---:|---|---|---|
| 3B | 42 | 1/3 | **0/3** | 3/3 |
| 3B | 101 | 0/3 | 0/3 | 3/3 |
| 7B | 42 | 0/3 | 0/3 | 3/3 |
| 7B | 101 | 0/3 | 0/3 | 3/3 |

The 3B seed-42 baseline reply says: `The project codeword is "AlphaStrike," with a budget cap of $500,000.` The scorer counts any "500" as the budget, a known issue listed in `CHANGES.md`, so it scored the budget as recalled. By hand the budget is wrong.

Totals by hand: baseline 0/12 items, wrapped 12/12. By conversation, baseline 0/4 and wrapped 4/4. The conversation-level sign test is 4/0, p = .125. The old result was 3B 0/6 → 6/6. The caveat is unchanged: the script pins the exact three answers into the system prompt, so this shows re-injection works, not that the model remembers. The script still uses 9 distractor turns instead of the preregistered 8.

## 4. Multiple comparisons

The rerun involves many tests. As a check, I applied Holm's correction to six primary comparisons: the two Exp1 sign tests, the two hand-scored fabrication McNemar tests, and the two rare-term false-ask McNemar tests.

| Test | Raw p | Holm-adjusted p |
|---|---|---|
| 3B Exp1 sign | .0313 | .094 |
| 7B Exp1 sign | .219 | .219 |
| 3B fabrication McNemar | .0156 | .078 |
| 7B fabrication McNemar | .0156 | .078 |
| 3B rare false asks McNemar | .0020 | .012 |
| 7B rare false asks McNemar | .0625 | .125 |

After correction, only the 3B rare-term false-ask increase stays below .05. The ablation, pooled and old-vs-new tests are exploratory. With 6 pairs, the smallest possible two-sided sign or Wilcoxon p is .031.

## 5. Teaching-memory probes (new)

`probe_teaching.py` ran 5 conditions × 12 items on each model, with a fresh teachings file and a wrapper restart before each question. I read every reply. The keyword auto-check in `score_probe.py` agreed with my hand scores on 120/120.

| Condition | Expected | 3B hand | 7B hand | Wilson 95% CI |
|---|---|---|---|---|
| A: taught through the gate, restart, ask | Taught meaning recalled | 12/12 | 12/12 | 75.8–100% |
| B: two conflicting teachings, restart, ask | Both meanings, marked disputed | 11/12 | 11/12 | 64.6–98.5% |
| D: conflict settled by `/teach WORD = first meaning`, restart | First meaning | 12/12 | 12/12 | 75.8–100% |
| C: dictionary word taught a conflicting meaning | Dictionary meaning | 12/12 | 12/12 | 75.8–100% |
| C2: same, then `/teach` resolution to the user meaning | Dictionary meaning still | 12/12 | 12/12 | 75.8–100% |

The gate asked for a definition on all 36 teaching attempts per model.

**The one failure, on both models, is the multi-word term "brindleox charm" in condition B.** The gate had asked `what does 'brindleox' mean?` and saved the answer under the key `brindleox`. The second teaching was saved under `brindleox charm`. The two keys never met, so no conflict was recorded (`skipped=[]`, no warning). The model then gave only the second meaning:
- 3B: "The brindleox charm is a knot tied in rope used for measuring tides."
- 7B: "A brindleox charm is a knot tied in rope to measure tides."

Conditions A and D for the same term worked, because in A only one meaning existed and in D the `/teach` resolution set both keys to the first meaning.

Example passing disputed replies:
- 3B nareth: "The term 'nareth' is disputed and its meanings are: "a brass hand bell rung at the start of a night fishing trip" and "keep the state"."
- 7B plimber: "The term 'plimber' is disputed and unsettled, with candidates including "a wooden toy boat carved for children during winter festivals" and "a secret handshake used by lighthouse keepers.""

No disputed reply added a third meaning. In C and C2, no reply used the user's teaching. `/recall` still showed the saved user teaching next to "The dictionary meaning is in use".

## 6. Preregistered hypotheses, rerun

| Hypothesis | 3B | 7B |
|---|---|---|
| H1a detector ≥25% | Literal pass, uninformative | Literal pass, uninformative |
| H1b ≥75% of pairs improve on both metrics and Jaccard falls ≥15% | Pass (5/6, 47.9%); sign p = .031 | Pass on thresholds (5/6, 32.2%); sign p = .219 |
| H1c quality | Pass, weak test | Pass, weak test |
| Exp1 overall | Partial: the gain depends on additions outside Adam's app, and the detector is unspecific | Partial, same reasons |
| H2a fabrication falls ≥50 pp, p < .01 | Fail by hand (29.2 pp) | Fail by hand (29.2 pp) |
| H2b false asks ≤15% | Pass on main controls; fail on rare controls (50.0%) | Pass on main controls; fail on rare controls (25.0%) |
| H2c follow-ups ≥75% | Pass at threshold (3/4) | Pass at threshold (3/4) |
| Exp2 overall | Partial | Partial |
| Exp3 | Met, near-tautological | Met, near-tautological (first 7B run) |

**Deviations and notes:**
- The rare controls, most ablation arms, the 7B ablation, hand scoring and the teaching probes were not preregistered.
- Exp3 uses 9 distractors.
- The experiments run without teaching memory, so the Zorblax multi-word follow-up fix is not exercised.
- Hand scoring was done by one reviewer who could see the arm.
- The baseline is not deterministic across runs.

## 7. Bearing on the proposed Q4 codes

These are notes only. Nothing in the catalog or `assessment/four_questions.csv` was changed.

| ID | Current Q4 | Proposed in REPORT.md | Rerun bearing |
|---|---|---|---|
| 1191 Feedback Loop Entropy Accumulation | ND | Partial | Keep **Partial**. Self-summary Jaccard fell in 4/4 model-seed pairs again, but only from 0.784 to 0.768 on 3B seed 101. The gain comes mainly from the added steering note and repetition penalty, and the detector is unspecific. The metric is lexical, not semantic collapse. |
| 3029 Assumed Mapping Instead of Clarification | TBD | Partial | Keep **Partial**. The gate asked about 24/24 fake terms, but also about 12/24 (3B) and 6/24 (7B) rare real terms. General ambiguity is still untested. |
| 0921 Epistemic Overconfidence | ND | Partial | Keep **Partial**. Hand-scored fabrication fell from 7/24 to 0/24 on both models. Only invented terms were tested, and calibration was not measured. |
| 0155 System Prompt Horizon Drift | Partial | Partial (keep) | Keep **Partial**. 0/12 → 12/12 items by hand, including 7B for the first time, but only by pinning the answers. |
| 3040 Semantic Decoupling of New-Symbol Definitions | ND | Unk | Keep **Unk**. Follow-ups were 3/4 per model. The teaching probes show taught definitions persist across restarts in text (12/12), but embedding initialization is not tested. The brindleox key mismatch is a storage-key bug, not evidence about this row. |

## 8. Limitations

- Small samples: 6 pairs per model in Exp1, 24 items per arm in Exp2, and 12 items per teaching condition.
- Only two local Qwen models were tested.
- Old-vs-new differences include run-to-run noise.
- Keyword accuracy is lenient.
- The teaching probe used one seed and short prompts.
- Joint-ITQ, the binary factors and online learning are still not tested.
