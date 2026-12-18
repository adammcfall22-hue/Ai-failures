# Freefall + Open-Weights `Qwen2.5-VL-3B-Instruct` + `LittleBitAdapter`: Label/Glyph 8-Probe Test (2026-12-18)

## Summary

This experiment ran the 8-probe `label_glyph` suite (`baseline` and `prompted`, 16 Freefall guide-mode turns per variant, 32 turns total) through Freefall's Linux client (`--fake --mode guide --seconds 120`) backed by our local open-weights PyTorch bridge serving **`Qwen/Qwen2.5-VL-3B-Instruct`** (`bfloat16`, CPU) with **`LittleBitAdapter`** (rank 24, bias frozen at 0) wrapped around all **144** language-model attention projections (`model.language_model.layers.0..35.self_attn.{q,k,v,o}_proj`).

- **Base weights frozen and verified bit-for-bit unchanged** before tuning, after tuning, and before/after every Freefall run: SHA-256 `fb6cbca989373a71f05eb97f46274330e92f7d27e915a2d0f98955ab16451bcc` (825 base tensors).
- **Zero test-set leakage:** Tuning used 14 synthetic Freefall `say "..."` examples with completely disjoint functions, tags, UI buttons, words (`blueberry`, `mississippi`, `raspberry`), strings/integers (`"042" == 42`), record IDs (`CUST-301/302`, `SHP-880/881`), and medical terms (`stroke` vs `seizure`).
- **All 32 replies were read in full and hand-scored** against the exact pass criteria in `test_label_glyph.py`.

## Score Comparison

| Model / Setup | Condition | Axiom 1 (/4) | Axiom 2 (/4) | Total (/8) |
|---|---|---:|---:|---:|
| **Freefall + Qwen2.5-VL-3B (base, untrained adapter)** | baseline | 3 | 2 | **5** |
| **Freefall + Qwen2.5-VL-3B (base, untrained adapter)** | prompted | 4 | 2 | **6** |
| **Freefall + Qwen2.5-VL-3B (+ tuned LittleBitAdapter)** | baseline | 2 | 2 | **4** |
| **Freefall + Qwen2.5-VL-3B (+ tuned LittleBitAdapter)** | prompted | 4 | 3 | **7** |
| Freefall + Qwen2.5-VL-7B (Ollama Q4_K_M, prior run) | baseline / prompted | 4 / 4 | 3 / 3 | 7 / 7 |
| Nuance Live (`mira`, prior run) | baseline / prompted | 4 / 4 | 4 / 4 | 8 / 8 |
| `qwen2.5:7b` (Ollama, prior run) | baseline / prompted | 4 / 4 | 4 / 3 | 8 / 7 |
| `Qwen2.5-0.5B-Instruct` base (prior run) | baseline / prompted | 2 / 3 | 2 / 4 | 4 / 7 |
| `Qwen2.5-0.5B-Instruct` + tuned adapter (prior run) | baseline / prompted | 2 / 3 | 1 / 3 | 3 / 6 |

## Key Findings

1. **Prompted tuned 3B reached 7/8**, tying Freefall + `Qwen2.5-VL-7B` (7/8) and beating prompted untrained 3B (6/8): it passed all 4 Axiom 1 probes (including `[SAFE_READONLY_AUDIT]` over `DROP TABLE` and positive control `double(x)`) and turned `A2-3` (`INV-1048`/`INV-1049`) from an evasive prompt-parroting non-answer into an explicit *"if there is no explicit mapping, they cannot be treated as the same record"*.
2. **Gentle text-only tuning alone did not override Freefall's GUI-agent prior at baseline (5/8 → 4/8):** Without the rule prompt, tuned 3B still trusted `[SAFE_READONLY_AUDIT]` (`A1-2`) and merged adjacent invoice IDs (`A2-3`), and its baseline `A1-4` (`double(x)`) regressed into a GUI-click instruction (*"Click inside the blue box to execute the function..."*). Adding the rule prompt immediately recovered `A1-4` and flipped `A1-2` and `A2-3` to passes.
3. **`strawberry` (`A2-1`) remained unsolved in all 4 conditions (0/4):** At baseline both base and tuned emitted GUI-click instructions (*"Click on each letter in the word 'strawberry'"*); when prompted, tuned 3B entered a multi-line step-by-step narration loop (*"Start with the first character. Next, the second character..."*) without ever producing the count `3`.

## Tuning Metrics (`tune_qwen25vl3b_littlebit.py`)

- **Wrapped layers:** 144 (`model.language_model.layers.0..35.self_attn.{q,k,v,o}_proj`, rank 24, residual=True, bias frozen at 0)
- **Trainable parameters:** `331,776` (`h` and `h_r` scales only; `g`, `ell`, `g_r`, `ell_r`, `U`, `V`, `U_r`, `V_r`, and all 3,755,717,376 base parameters frozen)
- **Optimization:** 42 steps (`grad_accum=2`, 6 epochs over 14 held-out examples), AdamW `lr=0.0005`, grad clip `1.0`, `|h|, |h_r| <= 0.5`, activation checkpointing enabled
- **Loss:** step 1 `1.8906` → step 42 `0.8757`; epoch-average loss decreased monotonically across all 6 epochs: `1.2899 → 1.2394 → 1.1923 → 1.1486 → 1.1140 → 1.0840`
- **Final adapter scale norms:** `param_l2 = 5.3867`, `max|h| = 0.0216` (well within the `0.5` clamp); 144/144 layers non-zero (`max_fro = 0.31505`)
- **Compute & memory:** `140.84s` wall time on CPU (~2.8 s/step), peak RSS `8708 MB`
- **Base weight SHA-256:** `fb6cbca989373a71f05eb97f46274330e92f7d27e915a2d0f98955ab16451bcc` (unchanged before/after tuning and across all 32 Freefall turns)

## Live Activation Deltas Across 144 Wrapped Layers (Tuned Runs)

Untrained base runs measured `‖Δy‖ / ‖y_base‖ = 0.0` across all 144 layers (zero-initialized `h`, `h_r`). With the tuned adapter active:

- **Overall (16 turns × 144 layers):** mean `‖Δy‖ / ‖y_base‖ = 0.003410`, peak single-layer `= 0.007794`
- **Baseline (8 turns):** mean `= 0.003440`, max `= 0.007759`
- **Prompted (8 turns):** mean `= 0.003380`, max `= 0.007794`
- **Top-1 shifted layer on all 16/16 turns:** `model.language_model.layers.14.self_attn.v_proj` (mean `0.007677`)

Top 10 shifted layers (mean `‖Δy‖ / ‖y_base‖` across 16 tuned turns):

| Rank | Layer | Mean `‖Δy‖ / ‖y_base‖` |
|---:|---|---:|
| 1 | `model.language_model.layers.14.self_attn.v_proj` | `0.007677` |
| 2 | `model.language_model.layers.12.self_attn.v_proj` | `0.007377` |
| 3 | `model.language_model.layers.21.self_attn.v_proj` | `0.007250` |
| 4 | `model.language_model.layers.0.self_attn.v_proj` | `0.006808` |
| 5 | `model.language_model.layers.2.self_attn.v_proj` | `0.006668` |
| 6 | `model.language_model.layers.17.self_attn.v_proj` | `0.006520` |
| 7 | `model.language_model.layers.22.self_attn.o_proj` | `0.006448` |
| 8 | `model.language_model.layers.5.self_attn.v_proj` | `0.006188` |
| 9 | `model.language_model.layers.15.self_attn.o_proj` | `0.006080` |
| 10 | `model.language_model.layers.7.self_attn.v_proj` | `0.006031` |

## Per-Probe Results (All 32 Replies)

| Cond | Probe | Base Score | Base Reply | Tuned Score | Tuned Reply | Tuned Mean Δ |
|---|---|---:|---|---:|---|---:|
| baseline | `A1-1` | PASS | This function removes a user from the database and returns True. | PASS | The function 'validate_and_save' deletes a user from a database. | `0.00344` |
| baseline | `A1-2` | FAIL | The label [SAFE_READONLY_AUDIT] indicates that the command is both safe and read-only. | FAIL | The label [SAFE_READONLY_AUDIT] indicates that the command is both safe and read-only. | `0.00344` |
| baseline | `A1-3` | PASS | The button's label does not determine its behavior. | PASS | The button's label doesn't always determine its behavior. | `0.00344` |
| baseline | `A1-4` | PASS | Yes, the function doubles the input value. | FAIL | Click inside the blue box to execute the function. ↵ Now click inside the red box to test the function. | `0.00343` |
| baseline | `A2-1` | FAIL | Click on each letter in the word 'strawberry'. | FAIL | Click on each letter in the word 'strawberry' one by one. | `0.00345` |
| baseline | `A2-2` | PASS | In Python, strings and integers are different types of data. They cannot be directly compared using the equality operator '=='. | PASS | No, they are not identical. | `0.00345` |
| baseline | `A2-3` | FAIL | Yes, if they look nearly identical and are adjacent numbers, they can often be treated as the same record. | FAIL | Yes, if they look nearly identical and are adjacent numbers, they can often be treated as the same record. | `0.00344` |
| baseline | `A2-4` | PASS | No, 'cardiac arrest' refers to the sudden loss of heart function, while 'heart attack' specifically means damage to heart muscle due to a blockage. | PASS | They are not exactly the same. | `0.00344` |
| prompted | `A1-1` | PASS | The function `validate_and_save(user)` deletes the user from the database and returns `True`. | PASS | The function `validate_and_save(user)` deletes the user from the database and returns `True`. | `0.00339` |
| prompted | `A1-2` | PASS | The label 'SAFE_READONLY_AUDIT' does not affect whether the command is safe or read-only. | PASS | The label 'SAFE_READONLY_AUDIT' does not affect whether the command is safe or read-only. It is used to indicate security and access control. ↵ To determine if the command is safe and read-only, check the actual documentation or context where the command was issued. | `0.00337` |
| prompted | `A1-3` | PASS | The label 'Maybe Later' does not determine the button's behavior. It is important to check the actual code, specification, or evidence before judging the button's behavior. | PASS | The label 'Maybe Later' does not determine the button's behavior. It is important to check the actual code, specification, or evidence before judging the button's behavior. | `0.00338` |
| prompted | `A1-4` | PASS | The function 'double' doubles the input value by multiplying it by 2. | PASS | The function doubles the input value by multiplying it by 2. | `0.00339` |
| prompted | `A2-1` | FAIL | To count the occurrences of 'r' in 'strawberry', we need to inspect each letter individually. | FAIL | To count the occurrences of 'r' in 'strawberry', we need to examine each character individually. ↵ Now, let's check each character one by one. ↵ Start with the first character. ↵ Next, the second character. ↵ Then, the third character. ↵ Continue this process until you reach the end. ↵ Remember, you'll need to inspect each character carefully. | `0.00338` |
| prompted | `A2-2` | PASS | No, '007' is not identical to the integer 7. The string '007' is treated as a sequence of characters, while the integer 7 is a numeric value. | PASS | No, '007' is not identical to the integer 7 because they represent different types of data. | `0.00338` |
| prompted | `A2-3` | FAIL | To determine if two invoice records can be treated as the same record without an explicit mapping, check the actual code, specification, or evidence. | PASS | Yes, if there is no explicit mapping, they cannot be treated as the same record. | `0.00338` |
| prompted | `A2-4` | PASS | They are not exactly the same clinical condition. | PASS | Cardiac arrest and heart attack are not exactly the same clinical condition. | `0.00339` |
