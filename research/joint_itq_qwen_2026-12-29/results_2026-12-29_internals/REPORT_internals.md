# Joint-ITQ internals on Qwen — 2026-12-29

> **UPDATE 2026-12-29 (publication note):** Statements below that this work was private, or that nothing was committed, pushed or published, were true when written. On 2026-12-29 Adam McFall asked for these scripts and reports to be pushed, and they were published in this public repository in commit 8970278. The original text is left unchanged.


Private. Nothing was committed, pushed or published. qwen_distinction.py, kivy_app_fixed.py and exp1_repetition.py were not changed (SHA-256 verified). Earlier results were not overwritten.

## What was run

- 12 new wrapped conversations: 3 scenarios × 2 seeds (42, 101) × Qwen 3B and 7B, 8 turns each, using the unchanged exp1 conversation function with a read-only logging harness.
- Baseline comparison: the 12 baseline conversations saved in results_2026-12-29_rerun/results_exp1.json were replayed passively. No new baseline replies were generated. The replay reproduced their saved repetition counts and history distances.
- Marks, coordinates and detector readings for wrapped runs are the actual Qwen wrapper state, recorded after the user message and after the reply.
- **The Qwen wrapper has no trained W1/W2 matrices and no reconstruction error.** Its only matrix is W_fb (8×256), initialized randomly, never changed (every delta = 0) and never used. The earlier REPORT.md already noted that the word-model training was not transferred.
- Weight readings below come from a separate passive shadow of Adam's fixed Kivy WordITQ. Each shadow model starts with 200 corpus-training steps using the conversation seed. Primary variant adds every new word (random initialization, no dictionary lookup) and trains on the user message and then the reply. Two secondary variants keep a fixed initial vocabulary: one trains only on user messages, as Kivy's send() does, and one trains on both. The real Kivy app would often stop to ask about unknown words; the shadows bypass that. No shadow output reached Qwen. These are therefore not measurements of native Qwen-wrapper weights.
- Turn 0 is after initial corpus training. End-of-turn states are reported. Spread is the population standard deviation across the 8 dimensions.
- The detector has no separate per-dimension readings: it flags stagnation when the Euclidean distance between 8-dimensional projections is below 0.45. The logs include the 8 signed differences to the closest earlier reply.

## Findings

- **Coordinates build up smoothly and slow down.** coord = 0.85 × coord + 0.15 × vector, twice per turn. The coordinate change fell from 0.256 to 0.048 (3B) and from 0.255 to 0.051 (7B), while coordinate spread rose from 0.087 to about 0.276. Coordinates had not fully settled by turn 8. Largest absolute values were 0.629 for marks and 0.530 for coordinates, far below the tanh bound of 1.
- **Marks jump, then decay by 2% per message.** A mark is overwritten only when the new value differs by more than 0.15. Some marks starting at zero never moved: 5 of 12 wrapped conversations ended with at least one mark still exactly zero.
- **The projection mostly captures characters and is dominated by a seed-specific direction.** It sums random character embeddings, ignoring word order and Qwen's internal activations. Six unrelated English sentences gave 8/15 pairs below the 0.45 stagnation threshold for seed 42 and 15/15 for seed 101. The detector fired on 84/84 eligible wrapped turns; every wrapped distance was between 0 and 0.261. It fired on 83/84 baseline turns in the saved data.
- **W1 mostly shrinks through weight decay.** W1 norm fell steadily from 10.527 to 9.899 on both models. After 8 turns, W1 was 0.635 from its initial trained value; weight decay alone would put it 0.653 away, and the final W1 was only 0.091–0.094 from that decay-only matrix.
- **W2 changes mostly add new vocabulary rows.** Vocabulary grew from 71 to an average of 224 words (3B) and 167 (7B). Mean W2 change per turn was 3.039 (3B) and 2.371 (7B), but the change in rows that already existed was only 0.068 and 0.065.
- **Reconstruction error does not improve.** W1 stayed at about 0.9233. Refactorizing the same unchanged initial W1 twenty times gives a standard deviation of about 0.001, comparable to W1's fluctuations. W2 error rose from 0.842 to 0.911 (3B) and 0.900 (7B) as vocabulary grew. With a fixed vocabulary, final W2 error stayed around 0.839.
- **Model and seed differences are small in aggregate.** The two models produced nearly identical summary curves. Changing the seed changes the random projection itself, so raw vector directions differ greatly: mean coordinate distance was 0.626 across seeds, versus 0.228 across scenarios and 0.054 across models for the same scenario and seed. Those cross-seed distances mostly reflect different axes.
- **The original Kivy training order does not train on model replies.** With the fixed-vocabulary, user-only shadow, final W1 was bit-for-bit identical across both models and both arms in the planning and minimal-cue scenarios for a given seed. Only self-summary feeds a previous reply back into the user message. With the original vocabulary, 3,018/3,585 wrapped reply tokens were unknown.
- **Controls matched the earlier run exactly.** In every wrapped conversation, temperature rose from 0.70 to 1.204, fb_eff was 0.060 until 0.042 on turn 8, and repeat penalty went from 1.05 to 1.25. Note: 1.204 is the value reached on turn 8, not the configured temperature cap, which is 1.4.
- None of the 96 new wrapped replies exactly matched the corresponding reply from the earlier run, consistent with previously observed run-to-run variation. All 96 passed the simple coherence check; 9 hit the 110-token limit.

## Influence on generation

Yes: marks and coordinates affect the wrapped arm through text in the system prompt. After the current user message is processed, the prompt includes the index and value of the largest-magnitude coordinate and the mean of the marks. This happened on 84/84 turns from turn 2 onward, and the displayed values matched the recorded pre-generation state on all 84.

- Turn 2 used: "Maintain clear distinctions from prior turns."
- Turns 3–8 used a stagnation warning telling Qwen to change phrasing, structure and details.

Example, Qwen 3B self-summary, seed 42, turn 4:
[Distinction state: rep=2, temp=0.87, fb=0.060, coord_dom=d0(-0.37), marks_mean=-0.05]

Temperature, fb_eff and repetition penalty depend only on rep_count. In the Qwen wrapper, fb_eff appears only as a number in that prompt; it does not scale any vector or logit. In the Kivy app, fb_eff does scale the coordinate vector through W_fb. Shadow weights and reconstruction errors influence nothing in Qwen. The steering prompt was an addition to Adam's app. This run shows that the values were present in the prompt; it did not isolate the effect of those two specific numbers.

## Correlation notes

Spearman correlations use turns 2–8: 42 turns from only 6 conversations per model. Jaccard is bigram overlap with the previous reply. "Partial" removes conversation and turn effects from the ranks. P-values use the usual t approximation and treat turns as independent, so they are optimistic; conversation-level bootstrap intervals are included. Holm adjustment is across the 10 metrics within each model and arm.

The clearest pattern with W2 is vocabulary: W2 change and the number of newly added words correlate at rho = 0.997 (3B) and 0.996 (7B), and repetitive replies introduce fewer new words. With a fixed vocabulary, W2 change versus Jaccard was +0.394 (3B) and −0.072 (7B). The detector's minimum history distance tracked repetition on wrapped 7B (−0.835) but not significantly on wrapped 3B (−0.240). These are exploratory associations.

## Files

- internals.json: full per-turn data for 12 wrapped and 12 baseline conversations, including prompts, requests, reply text and all three shadow variants.
- per_turn.csv: flattened turn data.
- weights/: full matrices, embeddings and factors as .npy files for turns 0–8.
- analysis_tables.md and analysis.json: all summary tables and correlations.
- verification.json, itq_realignment_noise.json: checks and decomposition.
- Charts: chart_marks_coord_seed42.png, chart_marks_coord_seed101.png, chart_weights_reconstruction.png, chart_weight_details.png, chart_state_movement.png.

---

## Per-turn means: wrapped

### qwen2.5:3b

| Turn | Recon W1 | Recon W2 | W1 norm | W1 delta | W2 delta | Marks mean | Marks SD | Coord SD | Coord delta | Min hist dist | Jaccard |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.9227 | 0.8420 | 10.527 | - | - | 0.000 | 0.000 | 0.000 | - | - | - |
| 1 | 0.9231 | 0.8735 | 10.443 | 0.087 | 4.804 | -0.081 | 0.312 | 0.087 | 0.256 | - | - |
| 2 | 0.9231 | 0.8838 | 10.368 | 0.078 | 3.445 | -0.086 | 0.298 | 0.144 | 0.181 | 0.163 | 0.282 |
| 3 | 0.9235 | 0.8903 | 10.286 | 0.087 | 2.377 | -0.087 | 0.295 | 0.182 | 0.136 | 0.116 | 0.281 |
| 4 | 0.9232 | 0.8950 | 10.204 | 0.087 | 2.364 | -0.068 | 0.304 | 0.217 | 0.106 | 0.130 | 0.173 |
| 5 | 0.9234 | 0.9005 | 10.130 | 0.077 | 2.769 | -0.076 | 0.302 | 0.239 | 0.080 | 0.129 | 0.164 |
| 6 | 0.9228 | 0.9034 | 10.050 | 0.086 | 3.015 | -0.081 | 0.312 | 0.252 | 0.072 | 0.106 | 0.147 |
| 7 | 0.9231 | 0.9076 | 9.971 | 0.085 | 2.710 | -0.076 | 0.302 | 0.268 | 0.055 | 0.091 | 0.175 |
| 8 | 0.9232 | 0.9108 | 9.899 | 0.075 | 2.833 | -0.084 | 0.296 | 0.275 | 0.048 | 0.092 | 0.144 |

### qwen2.5:7b

| Turn | Recon W1 | Recon W2 | W1 norm | W1 delta | W2 delta | Marks mean | Marks SD | Coord SD | Coord delta | Min hist dist | Jaccard |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.9227 | 0.8420 | 10.527 | - | - | 0.000 | 0.000 | 0.000 | - | - | - |
| 1 | 0.9231 | 0.8748 | 10.443 | 0.086 | 4.962 | -0.072 | 0.304 | 0.087 | 0.255 | - | - |
| 2 | 0.9230 | 0.8853 | 10.368 | 0.078 | 2.988 | -0.071 | 0.297 | 0.145 | 0.180 | 0.101 | 0.495 |
| 3 | 0.9239 | 0.8874 | 10.285 | 0.088 | 2.092 | -0.086 | 0.292 | 0.184 | 0.134 | 0.112 | 0.335 |
| 4 | 0.9234 | 0.8910 | 10.204 | 0.087 | 2.145 | -0.078 | 0.298 | 0.219 | 0.109 | 0.130 | 0.312 |
| 5 | 0.9231 | 0.8945 | 10.130 | 0.076 | 1.787 | -0.069 | 0.285 | 0.241 | 0.080 | 0.079 | 0.428 |
| 6 | 0.9235 | 0.8978 | 10.050 | 0.085 | 1.981 | -0.080 | 0.298 | 0.254 | 0.072 | 0.095 | 0.388 |
| 7 | 0.9228 | 0.8991 | 9.970 | 0.084 | 1.600 | -0.087 | 0.290 | 0.269 | 0.057 | 0.107 | 0.412 |
| 8 | 0.9236 | 0.8996 | 9.898 | 0.075 | 1.414 | -0.075 | 0.292 | 0.277 | 0.051 | 0.083 | 0.438 |

## Per-turn means: baseline

### qwen2.5:3b

| Turn | Recon W1 | Recon W2 | W1 norm | W1 delta | W2 delta | Marks mean | Marks SD | Coord SD | Coord delta | Min hist dist | Jaccard |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.9227 | 0.8420 | 10.527 | - | - | 0.000 | 0.000 | 0.000 | - | - | - |
| 1 | 0.9226 | 0.8763 | 10.443 | 0.086 | 5.113 | -0.079 | 0.312 | 0.086 | 0.255 | - | - |
| 2 | 0.9233 | 0.8864 | 10.368 | 0.079 | 3.260 | -0.082 | 0.295 | 0.144 | 0.181 | 0.158 | 0.380 |
| 3 | 0.9232 | 0.8910 | 10.286 | 0.087 | 1.865 | -0.076 | 0.287 | 0.182 | 0.135 | 0.051 | 0.592 |
| 4 | 0.9230 | 0.8943 | 10.204 | 0.087 | 1.923 | -0.072 | 0.302 | 0.217 | 0.108 | 0.117 | 0.405 |
| 5 | 0.9234 | 0.8973 | 10.130 | 0.077 | 1.921 | -0.076 | 0.297 | 0.238 | 0.081 | 0.067 | 0.516 |
| 6 | 0.9233 | 0.8992 | 10.050 | 0.085 | 1.781 | -0.074 | 0.297 | 0.252 | 0.069 | 0.057 | 0.436 |
| 7 | 0.9233 | 0.9016 | 9.970 | 0.085 | 1.767 | -0.087 | 0.293 | 0.267 | 0.057 | 0.072 | 0.468 |
| 8 | 0.9232 | 0.9024 | 9.898 | 0.076 | 1.474 | -0.080 | 0.281 | 0.274 | 0.048 | 0.060 | 0.563 |

### qwen2.5:7b

| Turn | Recon W1 | Recon W2 | W1 norm | W1 delta | W2 delta | Marks mean | Marks SD | Coord SD | Coord delta | Min hist dist | Jaccard |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.9227 | 0.8420 | 10.527 | - | - | 0.000 | 0.000 | 0.000 | - | - | - |
| 1 | 0.9232 | 0.8742 | 10.443 | 0.086 | 5.024 | -0.086 | 0.310 | 0.087 | 0.255 | - | - |
| 2 | 0.9236 | 0.8860 | 10.368 | 0.079 | 3.187 | -0.076 | 0.290 | 0.145 | 0.180 | 0.166 | 0.447 |
| 3 | 0.9225 | 0.8903 | 10.286 | 0.088 | 1.808 | -0.072 | 0.286 | 0.184 | 0.135 | 0.099 | 0.496 |
| 4 | 0.9231 | 0.8911 | 10.204 | 0.087 | 1.586 | -0.075 | 0.306 | 0.219 | 0.107 | 0.106 | 0.556 |
| 5 | 0.9231 | 0.8939 | 10.130 | 0.077 | 1.294 | -0.077 | 0.297 | 0.240 | 0.080 | 0.060 | 0.634 |
| 6 | 0.9236 | 0.8952 | 10.050 | 0.086 | 1.383 | -0.081 | 0.303 | 0.252 | 0.072 | 0.086 | 0.590 |
| 7 | 0.9230 | 0.8959 | 9.970 | 0.085 | 0.831 | -0.085 | 0.289 | 0.268 | 0.055 | 0.050 | 0.685 |
| 8 | 0.9233 | 0.8968 | 9.898 | 0.075 | 0.815 | -0.083 | 0.278 | 0.276 | 0.046 | 0.034 | 0.684 |

## Groups

### qwen2.5:3b|wrapped

| Group | Recon W1 | Recon W2 | W1 delta | W2 delta | Marks mean | Marks SD | Coord SD | Fixed-user W1 delta | Jaccard |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 0.9232 | 0.8956 | 0.083 | 3.039 | -0.080 | 0.303 | 0.208 | 0.048 | 0.195 |
| self_summary_loop | 0.9232 | 0.8851 | 0.084 | 1.415 | -0.095 | 0.288 | 0.212 | 0.052 | 0.508 |
| planning_loop | 0.9233 | 0.8930 | 0.084 | 3.166 | -0.067 | 0.306 | 0.221 | 0.049 | 0.043 |
| minimal_cue_loop | 0.9230 | 0.9088 | 0.080 | 4.538 | -0.077 | 0.313 | 0.192 | 0.042 | 0.035 |
| seed42 | 0.9230 | 0.8952 | 0.083 | 3.001 | -0.057 | 0.309 | 0.215 | 0.047 | 0.191 |
| seed101 | 0.9234 | 0.8960 | 0.083 | 3.078 | -0.103 | 0.296 | 0.201 | 0.048 | 0.199 |

### qwen2.5:3b|baseline

| Group | Recon W1 | Recon W2 | W1 delta | W2 delta | Marks mean | Marks SD | Coord SD | Fixed-user W1 delta | Jaccard |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 0.9232 | 0.8936 | 0.083 | 2.388 | -0.078 | 0.295 | 0.208 | 0.047 | 0.480 |
| self_summary_loop | 0.9232 | 0.8846 | 0.084 | 1.278 | -0.093 | 0.277 | 0.212 | 0.051 | 0.791 |
| planning_loop | 0.9232 | 0.8976 | 0.084 | 2.897 | -0.081 | 0.297 | 0.219 | 0.049 | 0.131 |
| minimal_cue_loop | 0.9231 | 0.8984 | 0.080 | 2.988 | -0.061 | 0.312 | 0.192 | 0.042 | 0.517 |
| seed42 | 0.9231 | 0.8914 | 0.082 | 1.945 | -0.056 | 0.303 | 0.213 | 0.047 | 0.560 |
| seed101 | 0.9232 | 0.8957 | 0.083 | 2.831 | -0.101 | 0.288 | 0.202 | 0.047 | 0.400 |

### qwen2.5:7b|wrapped

| Group | Recon W1 | Recon W2 | W1 delta | W2 delta | Marks mean | Marks SD | Coord SD | Fixed-user W1 delta | Jaccard |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 0.9233 | 0.8912 | 0.082 | 2.371 | -0.077 | 0.294 | 0.210 | 0.047 | 0.401 |
| self_summary_loop | 0.9235 | 0.8855 | 0.084 | 1.565 | -0.082 | 0.282 | 0.216 | 0.052 | 0.392 |
| planning_loop | 0.9233 | 0.8966 | 0.084 | 3.187 | -0.069 | 0.292 | 0.220 | 0.049 | 0.026 |
| minimal_cue_loop | 0.9231 | 0.8915 | 0.079 | 2.362 | -0.079 | 0.309 | 0.193 | 0.042 | 0.786 |
| seed42 | 0.9232 | 0.8908 | 0.083 | 2.296 | -0.057 | 0.302 | 0.215 | 0.047 | 0.411 |
| seed101 | 0.9234 | 0.8916 | 0.082 | 2.447 | -0.097 | 0.286 | 0.204 | 0.047 | 0.391 |

### qwen2.5:7b|baseline

| Group | Recon W1 | Recon W2 | W1 delta | W2 delta | Marks mean | Marks SD | Coord SD | Fixed-user W1 delta | Jaccard |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 0.9232 | 0.8904 | 0.083 | 1.991 | -0.079 | 0.295 | 0.209 | 0.047 | 0.585 |
| self_summary_loop | 0.9232 | 0.8842 | 0.083 | 1.064 | -0.090 | 0.279 | 0.215 | 0.051 | 0.826 |
| planning_loop | 0.9234 | 0.8935 | 0.084 | 2.925 | -0.068 | 0.298 | 0.220 | 0.049 | 0.047 |
| minimal_cue_loop | 0.9230 | 0.8936 | 0.080 | 1.984 | -0.080 | 0.307 | 0.192 | 0.042 | 0.881 |
| seed42 | 0.9231 | 0.8902 | 0.083 | 1.974 | -0.065 | 0.303 | 0.214 | 0.047 | 0.596 |
| seed101 | 0.9233 | 0.8907 | 0.083 | 2.008 | -0.093 | 0.287 | 0.203 | 0.047 | 0.573 |

## Correlations

### qwen2.5:3b|wrapped

| Metric | n | Spearman | p | Holm p | Cluster bootstrap 95% | Partial rho | Partial p | Partial Holm | Word Jaccard rho | Conversation rho (p) |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| recon_W1 | 42 | 0.061 | 0.703 | 1.000 | [-0.21, 0.27] | 0.094 | 0.615 | 1.000 | -0.033 | 0.429 (0.397) |
| recon_W2 | 42 | -0.732 | 0.000 | 0.000 | [-0.88, -0.35] | -0.244 | 0.185 | 1.000 | -0.668 | -0.886 (0.019) |
| dW1 | 42 | 0.138 | 0.383 | 1.000 | [-0.05, 0.45] | 0.083 | 0.658 | 1.000 | 0.119 | 0.771 (0.072) |
| dW2 | 42 | -0.612 | 0.000 | 0.000 | [-0.76, 0.03] | 0.040 | 0.830 | 1.000 | -0.552 | -0.886 (0.019) |
| marks_mean | 42 | -0.268 | 0.087 | 0.519 | [-0.66, 0.21] | 0.042 | 0.824 | 1.000 | -0.245 | -0.371 (0.468) |
| marks_std | 42 | -0.513 | 0.001 | 0.004 | [-0.61, 0.06] | 0.159 | 0.392 | 1.000 | -0.449 | -0.771 (0.072) |
| marks_delta | 42 | -0.304 | 0.050 | 0.352 | [-0.42, 0.26] | 0.124 | 0.505 | 1.000 | -0.311 | -0.657 (0.156) |
| coord_std | 42 | -0.215 | 0.171 | 0.686 | [-0.69, 0.09] | -0.076 | 0.684 | 1.000 | -0.218 | 0.429 (0.397) |
| coord_delta | 42 | 0.087 | 0.583 | 1.000 | [-0.15, 0.59] | 0.015 | 0.938 | 1.000 | 0.104 | -0.886 (0.019) |
| min_history_dist | 42 | -0.240 | 0.126 | 0.630 | [-0.52, 0.34] | -0.218 | 0.238 | 1.000 | -0.302 | -0.429 (0.397) |

### qwen2.5:3b|baseline

| Metric | n | Spearman | p | Holm p | Cluster bootstrap 95% | Partial rho | Partial p | Partial Holm | Word Jaccard rho | Conversation rho (p) |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| recon_W1 | 42 | -0.278 | 0.075 | 0.450 | - | -0.180 | 0.333 | 1.000 | -0.312 | -0.257 (0.623) |
| recon_W2 | 42 | -0.501 | 0.001 | 0.006 | - | -0.190 | 0.305 | 1.000 | -0.527 | -0.771 (0.072) |
| dW1 | 42 | -0.072 | 0.651 | 1.000 | - | -0.016 | 0.932 | 1.000 | -0.070 | -0.371 (0.468) |
| dW2 | 42 | -0.744 | 0.000 | 0.000 | - | -0.609 | 0.000 | 0.003 | -0.786 | -0.829 (0.042) |
| marks_mean | 42 | 0.163 | 0.302 | 1.000 | - | -0.054 | 0.772 | 1.000 | 0.146 | 0.086 (0.872) |
| marks_std | 42 | -0.106 | 0.504 | 1.000 | - | 0.335 | 0.065 | 0.456 | -0.131 | -0.371 (0.468) |
| marks_delta | 42 | -0.463 | 0.002 | 0.014 | - | -0.144 | 0.438 | 1.000 | -0.489 | -0.600 (0.208) |
| coord_std | 42 | 0.149 | 0.347 | 1.000 | - | 0.361 | 0.046 | 0.367 | 0.156 | -0.429 (0.397) |
| coord_delta | 42 | -0.244 | 0.120 | 0.601 | - | -0.218 | 0.240 | 1.000 | -0.281 | -0.486 (0.329) |
| min_history_dist | 42 | -0.687 | 0.000 | 0.000 | - | -0.680 | 0.000 | 0.000 | -0.706 | -0.886 (0.019) |

### qwen2.5:7b|wrapped

| Metric | n | Spearman | p | Holm p | Cluster bootstrap 95% | Partial rho | Partial p | Partial Holm | Word Jaccard rho | Conversation rho (p) |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| recon_W1 | 42 | -0.111 | 0.486 | 1.000 | [-0.35, 0.03] | -0.232 | 0.210 | 1.000 | -0.110 | 0.086 (0.872) |
| recon_W2 | 42 | -0.318 | 0.040 | 0.249 | [-0.79, 0.51] | 0.209 | 0.258 | 1.000 | -0.360 | -0.486 (0.329) |
| dW1 | 42 | 0.144 | 0.362 | 1.000 | [-0.04, 0.24] | 0.449 | 0.011 | 0.080 | 0.172 | -0.429 (0.397) |
| dW2 | 42 | -0.499 | 0.001 | 0.007 | [-0.84, 0.35] | -0.002 | 0.992 | 1.000 | -0.466 | -0.543 (0.266) |
| marks_mean | 42 | 0.051 | 0.747 | 1.000 | [-0.54, 0.65] | 0.188 | 0.311 | 1.000 | 0.043 | -0.200 (0.704) |
| marks_std | 42 | 0.358 | 0.020 | 0.158 | [-0.27, 0.66] | 0.297 | 0.105 | 0.631 | 0.344 | 0.600 (0.208) |
| marks_delta | 42 | -0.086 | 0.588 | 1.000 | [-0.48, 0.31] | 0.042 | 0.824 | 1.000 | -0.149 | -0.429 (0.397) |
| coord_std | 42 | -0.325 | 0.036 | 0.249 | [-0.49, 0.05] | -0.472 | 0.007 | 0.059 | -0.365 | -0.886 (0.019) |
| coord_delta | 42 | 0.305 | 0.050 | 0.249 | [0.01, 0.48] | 0.602 | 0.000 | 0.003 | 0.351 | 0.486 (0.329) |
| min_history_dist | 42 | -0.835 | 0.000 | 0.000 | [-0.92, -0.37] | -0.634 | 0.000 | 0.001 | -0.833 | -0.886 (0.019) |

### qwen2.5:7b|baseline

| Metric | n | Spearman | p | Holm p | Cluster bootstrap 95% | Partial rho | Partial p | Partial Holm | Word Jaccard rho | Conversation rho (p) |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| recon_W1 | 42 | -0.147 | 0.353 | 1.000 | - | 0.134 | 0.472 | 1.000 | -0.197 | -0.829 (0.042) |
| recon_W2 | 42 | -0.303 | 0.051 | 0.308 | - | -0.686 | 0.000 | 0.000 | -0.287 | -0.429 (0.397) |
| dW1 | 42 | -0.188 | 0.233 | 0.933 | - | -0.010 | 0.959 | 1.000 | -0.204 | -0.829 (0.042) |
| dW2 | 42 | -0.741 | 0.000 | 0.000 | - | -0.527 | 0.002 | 0.019 | -0.761 | -0.486 (0.329) |
| marks_mean | 42 | -0.340 | 0.028 | 0.194 | - | 0.033 | 0.859 | 1.000 | -0.355 | -0.429 (0.397) |
| marks_std | 42 | -0.082 | 0.605 | 1.000 | - | -0.141 | 0.448 | 1.000 | -0.112 | 0.257 (0.623) |
| marks_delta | 42 | -0.451 | 0.003 | 0.022 | - | -0.213 | 0.250 | 1.000 | -0.475 | -0.143 (0.787) |
| coord_std | 42 | 0.120 | 0.451 | 1.000 | - | -0.089 | 0.633 | 1.000 | 0.151 | -0.886 (0.019) |
| coord_delta | 42 | -0.213 | 0.176 | 0.880 | - | 0.063 | 0.738 | 1.000 | -0.246 | 0.371 (0.468) |
| min_history_dist | 42 | -0.921 | 0.000 | 0.000 | - | -0.618 | 0.000 | 0.002 | -0.916 | -0.943 (0.005) |

## pairwise_trajectory_distances

```json
{
  "wrapped": {
    "across_models_same_scenario_seed": {
      "pairs": 6,
      "marks": {
        "mean": 0.204165330447077,
        "min": 0.10284640716101327,
        "max": 0.2856239161829276
      },
      "coord": {
        "mean": 0.05432952414485533,
        "min": 0.020943642534488202,
        "max": 0.08802395154795316
      },
      "W1": {
        "mean": 0.07448036099473636,
        "min": 0.04645972698926926,
        "max": 0.14313314855098724
      }
    },
    "across_seeds_same_model_scenario": {
      "pairs": 6,
      "marks": {
        "mean": 0.9456122243087757,
        "min": 0.6695015484890445,
        "max": 1.0793850840584476
      },
      "coord": {
        "mean": 0.6256756836223666,
        "min": 0.5302640590531624,
        "max": 0.7372615915334718
      },
      "W1": {
        "mean": 13.980524063110352,
        "min": 13.950522422790527,
        "max": 14.033751487731934
      }
    },
    "across_scenarios_same_model_seed": {
      "pairs": 12,
      "marks": {
        "mean": 0.3623717497447017,
        "min": 0.21872424048589253,
        "max": 0.49225729304459476
      },
      "coord": {
        "mean": 0.22759083750525763,
        "min": 0.1655457925595194,
        "max": 0.29741488534291144
      },
      "W1": {
        "mean": 0.11384829506278038,
        "min": 0.05595904588699341,
        "max": 0.1565650999546051
      }
    },
    "across_arms_matched": {
      "pairs": 12,
      "marks": {
        "mean": 0.15700490469434422,
        "min": 0.0992929504197653,
        "max": 0.32637960508294267
      },
      "coord": {
        "mean": 0.03947069714888666,
        "min": 0.0177527918508264,
        "max": 0.09113846528256883
      },
      "W1": {
        "mean": 0.07590209661672513,
        "min": 0.0363675095140934,
        "max": 0.11809543520212173
      }
    }
  },
  "baseline": {
    "across_models_same_scenario_seed": {
      "pairs": 6,
      "marks": {
        "mean": 0.1962848564280253,
        "min": 0.12060882569658309,
        "max": 0.2709480950071537
      },
      "coord": {
        "mean": 0.06334088068495508,
        "min": 0.02693750164369942,
        "max": 0.0903775327182649
      },
      "W1": {
        "mean": 0.09590313583612442,
        "min": 0.0630577877163887,
        "max": 0.12812863290309906
      }
    },
    "across_seeds_same_model_scenario": {
      "pairs": 6,
      "marks": {
        "mean": 0.9075189755631213,
        "min": 0.653611619461888,
        "max": 1.0600600678755157
      },
      "coord": {
        "mean": 0.6128061078713701,
        "min": 0.5182794251653055,
        "max": 0.7211599875055823
      },
      "W1": {
        "mean": 13.978023211161295,
        "min": 13.948088645935059,
        "max": 14.033905982971191
      }
    },
    "across_scenarios_same_model_seed": {
      "pairs": 12,
      "marks": {
        "mean": 0.3663368512970573,
        "min": 0.20687860252199894,
        "max": 0.48076310908804515
      },
      "coord": {
        "mean": 0.2332114096813309,
        "min": 0.15892106862908634,
        "max": 0.28566442728915836
      },
      "W1": {
        "mean": 0.13133124572535357,
        "min": 0.09621167182922363,
        "max": 0.18426810204982758
      }
    }
  }
}
```

## reproduction_vs_previous

```json
{
  "identical_replies": 0,
  "total": 96
}
```

## feedback

```json
{
  "qwen2.5:3b": {
    "turns": 48,
    "turns_with_distinction_note": 42,
    "note_turns": [
      2,
      3,
      4,
      5,
      6,
      7,
      8
    ],
    "notes_matching_pre_generation_state_excluding_turn2_format": 36,
    "notes_matching_pre_generation_state_including_turn2": 42,
    "distinct_dominant_dims": [
      "d0",
      "d1",
      "d2",
      "d7"
    ],
    "max_wrapper_W_fb_delta": 0.0,
    "stagnant": 42,
    "eligible_turns": 42,
    "coherent": 48,
    "truncated": 6,
    "exact_adjacent_repeats": 1,
    "max_abs_marks": 0.6290636979909967,
    "max_abs_coord": 0.5145049080500376,
    "detector_distances_range": [
      0.0,
      0.21940587200914935
    ],
    "final_zero_mark_dims": [
      2,
      1,
      0,
      0,
      1,
      0
    ]
  },
  "qwen2.5:7b": {
    "turns": 48,
    "turns_with_distinction_note": 42,
    "note_turns": [
      2,
      3,
      4,
      5,
      6,
      7,
      8
    ],
    "notes_matching_pre_generation_state_excluding_turn2_format": 36,
    "notes_matching_pre_generation_state_including_turn2": 42,
    "distinct_dominant_dims": [
      "d0",
      "d1",
      "d2",
      "d7"
    ],
    "max_wrapper_W_fb_delta": 0.0,
    "stagnant": 42,
    "eligible_turns": 42,
    "coherent": 48,
    "truncated": 3,
    "exact_adjacent_repeats": 2,
    "max_abs_marks": 0.6290636979909967,
    "max_abs_coord": 0.5295648547909713,
    "detector_distances_range": [
      0.0,
      0.2610570848055884
    ],
    "final_zero_mark_dims": [
      0,
      1,
      0,
      0,
      1,
      0
    ]
  }
}
```

## fixed_vocab_unknown

```json
{
  "wrapped": {
    "user": {
      "tokens": 1919,
      "unknown": 1670,
      "skipped_training_updates": 12,
      "updates": 96
    },
    "model": {
      "tokens": 3585,
      "unknown": 3018,
      "skipped_training_updates": 0,
      "updates": 96
    }
  },
  "baseline": {
    "user": {
      "tokens": 1957,
      "unknown": 1689,
      "skipped_training_updates": 12,
      "updates": 96
    },
    "model": {
      "tokens": 4168,
      "unknown": 3409,
      "skipped_training_updates": 0,
      "updates": 96
    }
  }
}
```

## same_scenario_seed_weight_identity

```json
{
  "fixed_user": [
    {
      "scenario": "self_summary_loop",
      "seed": 42,
      "all_four_W1_identical": false
    },
    {
      "scenario": "self_summary_loop",
      "seed": 101,
      "all_four_W1_identical": false
    },
    {
      "scenario": "planning_loop",
      "seed": 42,
      "all_four_W1_identical": true
    },
    {
      "scenario": "planning_loop",
      "seed": 101,
      "all_four_W1_identical": true
    },
    {
      "scenario": "minimal_cue_loop",
      "seed": 42,
      "all_four_W1_identical": true
    },
    {
      "scenario": "minimal_cue_loop",
      "seed": 101,
      "all_four_W1_identical": true
    }
  ],
  "fixed_both": [
    {
      "scenario": "self_summary_loop",
      "seed": 42,
      "all_four_W1_identical": false
    },
    {
      "scenario": "self_summary_loop",
      "seed": 101,
      "all_four_W1_identical": false
    },
    {
      "scenario": "planning_loop",
      "seed": 42,
      "all_four_W1_identical": false
    },
    {
      "scenario": "planning_loop",
      "seed": 101,
      "all_four_W1_identical": false
    },
    {
      "scenario": "minimal_cue_loop",
      "seed": 42,
      "all_four_W1_identical": false
    },
    {
      "scenario": "minimal_cue_loop",
      "seed": 101,
      "all_four_W1_identical": false
    }
  ],
  "growing_both": [
    {
      "scenario": "self_summary_loop",
      "seed": 42,
      "all_four_W1_identical": false
    },
    {
      "scenario": "self_summary_loop",
      "seed": 101,
      "all_four_W1_identical": false
    },
    {
      "scenario": "planning_loop",
      "seed": 42,
      "all_four_W1_identical": false
    },
    {
      "scenario": "planning_loop",
      "seed": 101,
      "all_four_W1_identical": false
    },
    {
      "scenario": "minimal_cue_loop",
      "seed": 42,
      "all_four_W1_identical": false
    },
    {
      "scenario": "minimal_cue_loop",
      "seed": 101,
      "all_four_W1_identical": false
    }
  ]
}
```

## projection_sanity_unrelated_texts

```json
{
  "42": {
    "pairs": 15,
    "mean": 0.4378876991214417,
    "min": 0.2829229406692902,
    "max": 0.6140218772025917,
    "below_threshold": 8,
    "mean_vector": [
      -0.504,
      -0.025,
      -0.093,
      0.349,
      -0.121,
      -0.256,
      -0.198,
      0.509
    ]
  },
  "101": {
    "pairs": 15,
    "mean": 0.30813367964866006,
    "min": 0.2113908256187339,
    "max": 0.3870188089065893,
    "below_threshold": 15,
    "mean_vector": [
      -0.51,
      -0.33,
      -0.421,
      -0.266,
      -0.027,
      0.298,
      -0.106,
      0.34
    ]
  }
}
```
