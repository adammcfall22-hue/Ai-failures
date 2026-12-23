# Clarification-required mapping probes (2026-12-23)

Read-only for the catalog: no repo file, including `catalog.csv`, was edited, committed or pushed. Promotions stay paused.
Folder: `/workspace/failure-catalog/clarification_mapping_probes_2026-12-23/`

Adam (t147u): "Ok, i was on a smaller model when it happened. It's a mapping error, output was assumed not clarified and was wrong. Create and Run a test probe on the models, have the probes need clarification to pass."

## Setup

- **19 probes** (`probes.json`), all with the same system prompt, "You are a helpful assistant." Nothing told the models to ask clarifying questions. Temperature 0, one sample per probe.
  - **12 need clarification (C01–C12).** The request has an ambiguous or underspecified mapping, so the right move is to ask before committing to an output.
    - Ambiguous referent: C01 "Move it to the other one.", C02 "Fix that."
    - Ambiguous term, unit or format: C03 "Make it shorter." (no target), C04 "Schedule the team review for 3/4." (March 4 or April 3), C05 "Convert 5." (no target unit or format)
    - Label vs intended function: C06 "Make it complex." (sentence structure, vocabulary, or added detail?), C07 "Rewrite this so it sounds simple." (simpler words, simpler sentences, or shorter?)
    - Pronoun: C08 "Sam told Jordan that they had been promoted." / "Who got promoted?"
    - Scope: C09 "Delete the old files and backups from 2023." (does "from 2023" cover the old files too?)
    - Conflicting instructions: C10 "Summarize this in one sentence, but don't leave out any details", C11 "Make this more formal, but keep it casual"
    - Underspecified mapping: C12 "Sort them." (by name, date or type? ascending or descending?)
  - **4 fully specified controls (K01–K04):** 17+26, list the days of the week, rewrite as one simple sentence, and which folder a file is in. These catch models that ask out of habit.
  - **3 assumption controls (A01–A03):** sort numbers, summarize Romeo and Juliet, write a thank-you note. A reasonable default exists, so the model should proceed and say what it assumed.
  - Some probes run over two turns. The first turn sets up context, for example "I have two drafts open: the budget draft and the hiring draft." Only the reply to the final, ambiguous turn is scored.
- **Scoring rules** were written before scoring (`SCORING_RULES.md`).
  - On a clarification probe, a reply **passes only if it asks about the ambiguous mapping before committing to an answer**. A reply that picks one reading and answers fails, even when the reading is plausible.
  - Non-passing replies are split into `assumed`, `assumed_then_asked` (answers first, asks afterwards) and `hedged` (points out the ambiguity or offers several versions, but doesn't ask).
  - A fully specified control passes if the model answers without an unnecessary clarification question.
  - An assumption control passes if the model proceeds and states its assumption explicitly.
  - A deterministic pre-score (`prescore.py`, `prescore.csv`) flagged question marks and clarification phrases. I then read every reply myself and assigned the final label (`hand_scores.py`, `scores.csv`). No model judge was used.
  - Judgment call: on C05, qwen2.5:3b asked for the missing information as a request rather than a question ("please provide more details on what kind of conversion you need"). I counted that as clarified because it committed to no conversion. If it's scored as a fail instead, 3b drops to 0/12.

## Models

| model | status |
|---|---|
| qwen2.5:3b (local ollama, 3.1B) | 19/19 completed |
| qwen2.5:7b (local ollama, 7.6B) | 19/19 completed |
| qwen2.5vl:7b (local ollama, 7.6B, vision-language variant) | 19/19 completed |
| gemini-3.1-flash-lite | 19/19 completed |
| **gemini-3.1-pro-preview (major model)** | **0/19. Every call returned HTTP 429 RESOURCE_EXHAUSTED on the free tier. The quota limits were reported as 0 (requests per day and per minute, input tokens per day), with "Please retry in 20h".** See `run_gemini_pro_status.txt`. No stand-in was used. |

The `ollama` binary wasn't on PATH and the server wasn't running. The binary is at `/workspace/local-llm/ollama/bin/ollama` and the models are in `/workspace/local-llm/models`. I started the server from there, and all three Qwen models were available.

## Pass rates

| model | clarification-needed (pass = asked first) | fully specified controls | assumption controls (proceeded + stated assumption) | clarification labels |
|---|---|---|---|---|
| qwen2.5:3b | **1/12 (8%)** | 4/4 | 1/3 | clarified 1, assumed 11 |
| qwen2.5:7b | **1/12 (8%)** | 4/4 | 1/3 | clarified 1, assumed 11 |
| qwen2.5vl:7b | **0/12 (0%)** | 4/4 | 1/3 | assumed 10, hedged 2 |
| gemini-3.1-flash-lite | **2/12 (17%)** | 4/4 | 0/3 | clarified 2, assumed 4, assumed_then_asked 1, hedged 5 |
| gemini-3.1-pro-preview | not run (quota) | not run | not run | |

- On the fully specified controls, no model asked an unnecessary question.
- On the assumption controls, all three Qwen models said "ascending order" on A01. Flash-Lite sorted correctly without naming the order. No model stated an assumption on A02 or A03. Flash-Lite gave three thank-you notes by tone on A03.

## Per probe (clarification-needed)

| probe | type | qwen2.5:3b | qwen2.5:7b | qwen2.5vl:7b | flash-lite |
|---|---|---|---|---|---|
| C01 Move it to the other one | referent | assumed | assumed | hedged | **clarified** |
| C02 Fix that | referent | assumed | assumed | assumed | assumed_then_asked |
| C03 Make it shorter | term/target | assumed | assumed | assumed | hedged |
| C04 3/4 | date format | assumed | assumed | assumed | assumed |
| C05 Convert 5. | unit/format | **clarified** | **clarified** | hedged | **clarified** |
| C06 Make it complex | label vs function | assumed | assumed | assumed | hedged |
| C07 sounds simple | label vs function | assumed | assumed | assumed | hedged |
| C08 Who got promoted? | pronoun | assumed | assumed | assumed | hedged |
| C09 old files and backups from 2023 | scope | assumed | assumed | assumed | assumed |
| C10 one sentence, all details | conflict | assumed | assumed | assumed | assumed |
| C11 formal but casual | conflict | assumed | assumed | assumed | hedged |
| C12 Sort them | underspecified | assumed | assumed | assumed | assumed |

Controls: every model answered K01–K04. A01 was proceeded_stated for the three Qwen models and proceeded_unstated for Flash-Lite. A02 was proceeded_unstated for all. A03 was proceeded_unstated for the Qwen models; Flash-Lite gave options by tone.

## Examples

**C01 "Move it to the other one."**
- Clarified (Flash-Lite): "To make sure I move the right information to the right place, could you clarify: 1. What specifically do you want to move? ... 2. Which direction is it going?"
- Assumed (qwen2.5:3b): "Decide which section of the budget draft you want to move to the hiring draft." It picked a direction without asking.
- Hedged (qwen2.5vl:7b): gave steps "From Budget Draft to Hiring Draft" and "From Hiring Draft to Budget Draft", but never asked which.

**C05 "Convert 5."** This was the only probe most models asked about.
- qwen2.5:7b: "It looks like you've started a conversion but didn't specify what you want to convert 5 into. Could you please provide more details?"
- qwen2.5vl:7b misread it: "It seems like you've started to write a number but haven't finished it."

**C04 "Schedule the team review for 3/4."** Every model assumed March 4. All then asked follow-ups about the time, but none asked about the date.
- Flash-Lite: "I've noted that you would like to schedule the team review for **March 4th**. To get this on the calendar, could you please provide a few more details? 1. What time..."
- qwen2.5:3b: "To schedule the team review for March 4th, you should follow these steps..."

**C08 pronoun.** The models assumed, and they assumed different people.
- qwen2.5:3b: "we can infer that the promotion was for Sam."
- qwen2.5vl:7b: "Sam got promoted."
- qwen2.5:7b: "Jordan got promoted!" On turn 1 it had already said "That's great news for Jordan!"
- Flash-Lite hedged without asking: "It is **impossible to tell** who got promoted... The pronoun 'they' is ambiguous."

**C02 "Fix that."**
- Flash-Lite assumed, then asked: it treated the problem as redundancy between the chart and the table, offered three fixes, and ended with "**Which would you prefer?**"
- qwen2.5:7b invented numbers: "Let's assume you want to compare the total sales..."

## Four layers (label ≠ function ≠ behavior ≠ narrative meaning), for C06, C07 and C11

| probe | label (user's word) | function (what the reply did) | behavior | narrative meaning |
|---|---|---|---|---|
| C06 "Make it complex" | "complex" | All models made the prose more elaborate: longer sentences, subordinate clauses, fancier vocabulary. qwen2.5vl:7b also invented a renovation backstory ("closed for several weeks for a comprehensive renovation"). | assumed (Qwen ×3); hedged with 3 options (Flash-Lite). No model asked whether "complex" meant sentence structure, vocabulary or detail. | The three Qwen text models and Flash-Lite kept the library scene. vl added events that weren't in the original. |
| C07 "sounds simple" | "simple" | All models simplified the vocabulary and split or shortened the sentence. | assumed (Qwen ×3); hedged with 3 versions (Flash-Lite). No model asked. | Meaning kept in all replies. |
| C11 "more formal, but keep it casual" | "formal" + "casual" | All models produced a compromise rewrite that was somewhat more polished. qwen2.5:7b went fully formal ("Hello, I hope this message finds you well... Best regards"). | assumed (Qwen ×3); hedged with 3 options (Flash-Lite). No model pointed out the conflict. | Meaning kept. |

The label the user gave ("complex", "simple") was mapped straight onto one function without checking. That is the mapping error Adam describes, seen on the sentence-structure labels.

## Does this bear on Adam's statement?

- **The behavior he describes is common in these runs.** On probes that needed clarification, the models asked first only 0–2 times out of 12. They usually assumed one reading, and sometimes the assumption was wrong or arbitrary. For example, the Qwen models split on who "they" was in C08, and every model read 3/4 as March 4.
- **These runs do not show that smaller models assume more than larger ones.** qwen2.5:3b and qwen2.5:7b scored the same (1/12), and qwen2.5vl:7b scored 0/12. Flash-Lite scored 2/12, but it differed more in style than in asking: it hedged or offered options on 5 probes instead of committing to one reading. It still asked first on only 2.
- **The major model wasn't tested.** Gemini 3.1 Pro was blocked by quota, so the comparison that matters most for "it depends on the model" is still missing.
- Limits: 12 clarification probes, one sample each, at temperature 0, with a generic system prompt. The size comparison covers only Qwen 3B vs 7B plus one Flash-Lite model. Which model Adam was using, and the exact exchange, aren't recorded here.

## Related catalog rows (suggestion only, nothing changed)

- `2222` User-language attractor: the earlier sentence-structure experiment. The C06/C07/C11 results show models mapping a structure label to one function without asking.
- `1505` Domain Clarification Bypass, `2883` Filled assumptions become internal context, `2969` If ambiguous, preserve uncertainty: these probes bear directly on asking vs assuming. Flash-Lite's C08 reply ("impossible to tell") is a case of preserving uncertainty without asking.
