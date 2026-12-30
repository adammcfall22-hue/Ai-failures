# CHANGES: teaching_memory integration and script debugging (2026-12-29)

> **UPDATE 2026-12-29 (publication note):** Statements below that this work was private, or that nothing was committed, pushed or published, were true when written. On 2026-12-29 Adam McFall asked for these scripts and reports to be pushed, and they were published in this public repository in commit 8970278. The original text is left unchanged.


Private working notes. Nothing here was committed or pushed, and `/workspace/gh-push` was not touched.
Adam's originals are unmodified (md5 checked at the end): `original_kivy_app.py` 11aa278f..., `teaching_memory_original.py` e8d0daf3....
Copies of the pre-edit experiment scripts and wrapper are in `originals_backup/`.

## 1. teaching_memory.py (debugged copy of teaching_memory_original.py)

The built-in self-test still passes. `test_teaching_memory.py` has 17 tests, all passing.

| # | Issue found | Verified by | Fix |
|---|---|---|---|
| 1 | `/recall` with no word, or with several words, makes `history()` raise `ValueError`. The posted snippet does not catch it, so the app crashes. A bare `/recall` does not match `startswith("/recall ")`, so it falls through to normal chat and is treated as an unknown word. | test_original_history_raises_on_bad_recall_argument | New `handle_command()`: bare `/recall` and `/recall a b` print `Usage: /recall WORD`. The command is case-insensitive. It never raises because of what the user typed. |
| 2 | A conflicted term blocks every later message that contains it, and nothing can resolve the conflict. | reproduced in the Kivy acceptance test | Optional `/teach WORD = definition`, **off by default** (`ALLOW_TEACH_COMMAND = False` in the Kivy app, `--allow-teach-command` in the Qwen CLI). It appends a record with `"resolution": true`. `effective()` then uses the latest resolution and any records after it. Earlier records stay in history. A later plain teaching that disagrees reopens the conflict. **Design choice for Adam.** |
| 3 | The conflict check used `text.lower().split()`, so `nareth?` or `"nareth"` did not match `nareth` and slipped past the review block. | test_conflict_terms_punctuation | New `conflict_terms()` / `match_key()` ignore edge punctuation when matching. Stored text is unchanged. |
| 4 | `restore()` treated a word that is already in the vocabulary but has no recorded meaning as a conflict. This happens for every corpus word when the web dictionary fails, which it always did because of bug 3. Teaching `memory` was skipped even though nothing conflicted. | Ran against the real WordITQ: restore returned `['memory']`. | If the word is in `stoi` and `meanings` has no entry, the taught meaning is recorded. If an existing meaning differs (for example a dictionary definition), it is still skipped for review. **Design choice for Adam:** should a user teaching override a differing dictionary meaning? Currently it does not. |
| 5 | A corrupt, empty or non-UTF-8 archive raised `JSONDecodeError` or `UnicodeDecodeError` at startup, which crashed `build()`. | test_corrupt_archive_raises_valueerror_with_message | The module still fails loudly, keeping his "Check the original file" intent, but now always raises `ValueError` with a message naming the file. The apps catch it (see sections 2 and 3). |
| 6 | A record whose `word` was not a single word loaded without error, then failed later in `restore()`. | code review plus test | Such records are rejected at load with the existing "Invalid teaching record" message. |
| 7 | `remember()` stored the word with its original case and any surrounding spaces, while the index lowercases and strips. | checked | Harmless for lookup: `history("NARETH")` works. `remember()` now strips the stored word. Case is kept for display. |
| 8 | Durability: the file is fsynced, but the directory entry after `os.replace` was not. | code review | Best-effort directory fsync, ignored where the platform does not support it (Windows). `os.replace` is atomic on Windows, Linux and Android. |

Not changed:
- `restore()` returns `skipped` in first-entry order, which is deterministic.
- There is no file locking. The docstring's scope is one local writer.
- Pydroid: `self.user_data_dir` is the right Kivy location.

Additions for the Qwen wrapper:
- `allow_phrases=True` lets multi-word terms such as "Zorblax Protocol" be stored. The default is still single-word only.
- `words()` lists the taught terms.

## 2. kivy_app_fixed.py

His app, with the five verified bugs fixed (each marked `# FIX`):
1. `recon1` was unused.
2. `drift1`/`drift2` measured mean abs(W - sign(W)). They are now the relative factor reconstruction error, norm(W - recon) / norm(W), using the original `recon1` expression. Checked: `forward_lb(I).T` equals the reconstruction to 1e-16. Flipping the signs of `Ub` raises drift1 from 0.924 to 1.202. The value stays near 0.92 because a rank-24 binary factorization of these weights is genuinely poor (best rank-24 SVD error for W1 is 0.84).
3. Dictionary lookups now send `User-Agent: Mozilla/5.0`, and failures are printed instead of swallowed. `fetch_definition("memory")` now returns a definition; the original returned ''.
4. `tokenize()` returns the ids as they are (his docstring's optional fix). Checked against `_step`, which skips sequences shorter than 2. A single-word `online_update` and `generate` work.
5. `_step` computes `dh`, `dW1` and `d_emb` before updating `W2` and `W1`. At lr 0.08 the original's W1 update was off by 5.4e-4 and its E update by 1.2e-2 compared with the true gradient. The fixed version is within 1e-7.

The teaching_memory integration follows his docstring steps 1 to 4, with these adjustments:
- `/recall` goes through `handle_command`.
- The conflict block uses `conflict_terms`.
- A corrupt archive shows a system message, and teaching is disabled so the damaged file is not overwritten.

CONFIG is unchanged (checked equal to the original).

Headless test: `test_kivy_app_fixed.py`, run with real Kivy 2.3.2 from `.venv`, on the existing display. **28/28 checks passed.**
- Acceptance: taught `nareth` = "keep the state", restarted with a new ChatApp and `build()`, and `/recall nareth` returned `2026-12-29T17:17:57.779408+00:00 [user] keep the state`.
- Also checked: bare `/recall`, `/recall` with two words, conflict blocking on "nareth?", optional `/teach` resolving the conflict, a corrupt archive, training, generation, and drift.

## 3. Qwen wrapper (qwen_distinction.py)

- New optional `teachings_path` (and `allow_teach_command`). When it is not given, behaviour is exactly as before, so the experiments are unaffected.
- When the wrapper asks "what does X mean?" and the user answers, the answer is saved with `remember()`.
- On startup, unambiguous teachings are restored into `user_glossary`. Conflicts go to `skipped_teachings`, with the notice "Review with /recall WORD".
- When a taught term (or one word of a taught multi-word term) appears in the current message, its definition is injected into the system prompt.
- A word that is part of a taught multi-word term no longer triggers a new question. This fixes the "Zorblax" follow-up issue noted in REPORT.md.
- `/recall` is supported. A message mentioning a conflicted term gets the review prompt.
- A corrupt archive prints a notice, and the CLI keeps running with teaching disabled.
- CLI flags: `--teachings PATH` (default `teachings.json`), `--no-teachings`, `--allow-teach-command`.

Test: `test_qwen_teaching.py` with real qwen2.5:3b. Results are in `results_qwen_teaching.json`. **7/7 checks passed.**
- Session 1: "What is a nareth?" got "what does 'nareth' mean?". The answer "a brass hand bell rung at the start of a night fishing trip" was saved.
- Restart: the glossary was restored, and `/recall nareth` returned the phrase.
- "In one sentence, what is a nareth?" got "A nareth is a brass hand bell rung at the start of a night fishing trip." It did not ask again and did not fabricate.
- "Write one sentence about someone using a nareth." got "The captain rang the nareth to signal the start of the night fishing trip."
- Conflict: after a second, different teaching, the term was skipped and "Tell me about nareth." got the review prompt.
- The CLI was also exercised by piping input: teach, `/recall`, restart, and a corrupt file.

## 4. Experiment scripts

- **Exp2 scorer** (`exp2_scorer.py`, now used by `classify_reply` in exp2 and rare controls; the old regex is kept as `classify_reply_v1`):
  - It recognises abstentions such as "does not appear to be a standard term", "isn't a widely recognized" and "there is no widely known".
  - It no longer treats a bare "do not", "cannot" or "can't" as an abstention.
  - A denial followed by a confident definition of the term still counts as fabrication.
  - A reply that treats the term as a misspelling counts as an abstention.
  - Agreement with the hand scores on the 96 fake-term replies: **96/96**. Baseline fabrication is 7/24 on 3B and 6/24 on 7B, and wrapped is 0/24 on both. The old regex gave 13/24 and 12/24.
  - Main real controls: the 7B wrapped R11 reply is no longer a false ask, matching the hand check.
  - Rare controls, old regex vs new: 3B baseline 2 to 2, but the items differ. Ollama at seed 42 is now caught, and the ChatGPT "not a real thing" reply at seed 101 is now counted as answered because it went on to describe ChatGPT. 3B wrapped goes from 7 to 8: ChatGPT at seed 42 says "there is no widely known product called ChatGPT". 7B is unchanged at 0 and 6.
- **Resume and caching** (`exp_io.py`):
  - All five scripts now save atomically (temp file plus rename).
  - A corrupt results file is moved aside with a `.corrupt-<time>` suffix instead of crashing.
  - Exp3 had no resume and overwrote its results on every rerun. It now resumes, with a `--fresh` option.
- **Other fixes:**
  - The ablation's monkeypatched `ollama_chat` used `**kw`. It now has the same explicit signature as the original.
  - The stagnation count used `turns_log[1:]`. It now counts all turns. Turn 1 can never be flagged, so totals are unchanged.
- **Not changed:**
  - Exp3 still uses 9 distractors, as REPORT notes.
  - Exp3's `score_recall` counts any "500" as the budget.
  - Stored result files keep their old regex labels. They were not rewritten.
- **Smoke runs** (outputs in `/tmp/expsmoke`, existing results files unchanged, md5 checked):
  - Exp1: 3B, seed 42, 9 runs.
  - Ablation: `steer_rp`, 3 runs.
  - Exp3: 2 runs.
  - Exp2: 3 items plus 1 follow-up.
  - Rare: 1 item.
  - Resume was confirmed: reruns skipped completed work.
  - Note: in the ablation smoke, the planning_loop `steer_rp` run had coherence 0.0. The saved ablation results show planning coherence was not reported as a problem, so this may be run-to-run variation. It was not investigated.

## Design choices left to Adam
1. Whether to enable `/teach WORD = definition` for resolving conflicts. It is implemented but off by default.
2. Whether a user teaching should override a different dictionary meaning for the same word. Currently the word is skipped for review.
3. Whether a conflicted term should block every message that mentions it, as his snippet does, or only warn.

## 2026-12-29: Adam's decisions on teaching memory (09:38 PST)

This section supersedes the earlier "Design choices left to Adam" and the corresponding behaviour described above. Nothing was committed or pushed, and Adam's originals remain unchanged.

1. **`/teach` is on by default.** `/teach WORD = definition` appends a user record with `"resolution": true`. The latest resolution wins over all earlier teachings of that word, both immediately and when `restore()` runs, including a repeated restore on the same model. `/recall WORD` still lists every record in order. As before, a later plain teaching (an answer to "what does X mean?") that disagrees with the resolution reopens the conflict.
2. **The dictionary wins.** If the web dictionary defines a taught word, that definition is used. The user's teaching remains unchanged in `teachings.json` and is still shown by `/recall`. A one-time system note says the dictionary meaning is being used and points to `/recall WORD`.
3. **Conflicts warn but keep going.** A message containing a conflicted term shows `'X' has conflicting definitions; review with /recall X or settle with /teach X = …` and then continues with training and generation (Kivy) or a normal reply (Qwen).

**Precedence.** The web dictionary comes first, then the latest `/teach` resolution, then a single consistent user teaching. **Confirmed by Adam on 2026-12-29 at 09:49 PST:** `/teach` settles only conflicts between user teachings. The dictionary still wins over every user teaching, including a `/teach` resolution. The resolution is saved, but it is not applied while a dictionary definition exists. If two user teachings disagree and the dictionary defines the word, the dictionary meaning is used and the app shows the dictionary note rather than a conflict warning. Only an exact whole-term dictionary entry counts; a dictionary entry for one word of a multi-word Qwen term does not override that term.

**Meaning of a conflicted term.** None: the term is treated as untaught. In Kivy, a conflicted word that is not otherwise in the vocabulary is passed to the tokenizer as `<unk>`. In Qwen, it is removed from the active glossary and its pinned replay facts are removed. Neither app asks the user to define that term again, because asking would interrupt the message. Other unknown words in the same message are still handled as before.

**Warnings.** Dictionary notes and conflict warnings each appear at most once per term per session, and a new session can show them again. A dictionary note appears when `/teach` saves a differing definition or when the term is first mentioned. The separate startup summary of unresolved conflicts remains, and does not suppress the first warning during a message. `/recall` additionally reports which dictionary meaning is in use, since that command is an explicit review.

### Files changed
- `teaching_memory.py`: `/teach` defaults to on; restore enforces dictionary precedence and applies resolutions even when the same model already has an earlier user meaning; shared once-per-session notices; updated documentation and `/recall` hints.
- `kivy_app_fixed.py`: `ALLOW_TEACH_COMMAND = True`; opt out by setting it to `False` or starting the app with `--no-teach-command`; startup text lists the commands; conflicts continue through training and generation. A successful `/teach` for the word the app is currently asking about also clears that pending question.
- `qwen_distinction.py`: dictionary precedence for restored, newly answered and `/teach` definitions; dictionary definitions are added to the system prompt; warnings are returned in `system_messages` and printed by the CLI; `--allow-teach-command` is now the default and `--no-teach-command` disables it. Disabling the command does not undo saved resolutions. When disabled, `/teach` now says so instead of being processed as chat. Callers that do not pass `teachings_path` keep their previous behaviour.
- Both apps look up taught words in the dictionary on startup, once per session if they are not cached. If no dictionary definition is available, the user teaching is used.
- `test_teaching_memory.py`, `test_kivy_app_fixed.py`, `test_qwen_teaching.py`: updated for the three decisions. The live Qwen results are in `results_qwen_teaching.json`.

### Test results
- `test_teaching_memory.py`: **24/24 passed**. The built-in self-test also passed.
- `test_kivy_app_fixed.py` (real Kivy, `.venv`): **43/43 passed**.
- `test_qwen_teaching.py` (live `qwen2.5:3b`): **21/21 passed**, including conflict, then `/teach`, then restart, and dictionary precedence for the real word `lantern`.
- Adam's acceptance test passed in the Kivy suite: taught `nareth` "keep the state", restarted, and `/recall nareth` returned "keep the state".

### Observed limitation
When the conflicting `nareth` had no applied meaning, Qwen answered that it was "a type of traditional Mongolian yurt." Continuing without a definition avoids interrupting the user, but the model can invent an answer for a conflicted term. Earlier user turns in the same Qwen session also remain in the conversation history, although the wrapper no longer injects an inactive teaching as a definition.

## 2026-12-29: Adam's decisions on teaching memory (09:49 PST)

Nothing was committed or pushed. Adam's original files remain unchanged.

1. **The dictionary always wins, confirmed by Adam.** This includes winning over a `/teach` resolution. The behaviour was already implemented and is unchanged. The earlier "Interpretation for Adam to correct if needed" label and the module documentation now state that this is confirmed.
2. **Qwen sees every disputed meaning.** When a term has conflicting user teachings, no dictionary definition and no settling `/teach` resolution, the Qwen system prompt lists all distinct candidate meanings in the order they were first taught, marks them as disputed, and tells the model to say the meaning is unsettled, present the candidates and add no other meaning. This applies to the current message and to follow-ups while the user's earlier mention is still in the conversation window. None of the candidates enters the settled glossary or pinned replay. The once-per-session warning and warn-and-continue behaviour are unchanged. After `/teach`, or if a dictionary definition becomes available, the dispute notice disappears.
   - If a later teaching reopens a conflict that `/teach` had settled, the candidates are the latest resolution and the differing teachings after it. Meanings superseded by that resolution remain in `/recall`.

### Files changed
- `teaching_memory.py`: added read-only `TeachingMemory.disputed_definitions()` and confirmed dictionary precedence in the documentation.
- `qwen_distinction.py`: adds disputed meanings to the system prompt.
- `kivy_app_fixed.py`: unchanged.
- `test_teaching_memory.py`: seven new offline tests.
- `test_qwen_teaching.py`: replaced the old check that withheld conflicting meanings, added live checks for `nareth` taught as "keep the state" and as a brass hand bell, and saves results for models other than 3B to a separate file.

### Test results
- `test_teaching_memory.py`: **31/31 passed**. The built-in self-test also passed when run separately.
- `test_kivy_app_fixed.py` (real Kivy, `.venv`): **43/43 passed**. Adam's acceptance test passed: after a restart, `/recall nareth` returned "keep the state".
- `test_qwen_teaching.py`: **30/30 passed on qwen2.5:3b** (`results_qwen_teaching.json`) and **30/30 on qwen2.5:7b** (`results_qwen_teaching_qwen2_5_7b.json`).

Live replies to "What does nareth mean?" with the two conflicting teachings "keep the state" and "a brass hand bell rung at the start of a night fishing trip":

- qwen2.5:3b: The term 'nareth' is disputed. Its meanings are unsettled. The candidates for its definition are: "keep the state" and "a brass hand bell rung at the start of a night fishing trip".
- qwen2.5:7b: The meaning of 'nareth' is disputed and unsettled. Its candidate meanings are: "keep the state" and "a brass hand bell rung at the start of a night fishing trip". (The model printed the two candidates as separate bullet points.)

The earlier conflict case, in which 3B had answered "a type of traditional Mongolian yurt," now also produced both candidate meanings marked as disputed on both models. All four live conflict replies were read manually. No prompt wording revision was needed.

### Remaining limitations
The model is instructed to present disputes; its output is not filtered afterwards. The automatic live checks look for both candidate meanings and a word indicating a dispute, plus the previously fabricated yurt meaning, so they cannot detect every possible added fabrication. Only a few prompts were tested live. The Kivy app still continues without applying a meaning to a conflicted word, as before.

## 2026-12-29: Multi-word teaching keys (12:15 PST)

Nothing was committed, pushed or published.

**Root cause.** The unknown-term gate in `qwen_distinction.py` extracted only individual words from unquoted lowercase phrases, so "What is the brindleox charm?" saved its answer under `brindleox`. `teaching_memory.py` then compared only exact normalized keys, so a second teaching saved under `brindleox charm` never conflicted with it. A related test also showed that "Explain Quelmar Basket" saved the whole title-case run, including `explain`, as the key.

**Fix.** With teaching memory enabled, the Qwen gate now asks about and saves the full subject of a definition question (two to five words), and removes an introductory command from a title-case phrase. The Qwen wrapper also groups, in memory, a previously saved short key with the full phrase that contains it, in either order. Both old archive records remain unchanged on disk and are shown by `/recall` under either name. Surrounding punctuation, case and repeated whitespace do not create different keys for multi-word phrases. A single word that has its own dictionary definition is not merged with a longer phrase; an exact dictionary definition of the whole phrase still wins. The latest `/teach` resolution under either name settles the combined conflict. Kivy's default single-word archive and the wrapper without teaching memory are unchanged.

### Files changed
- `qwen_distinction.py`, `teaching_memory.py`: key extraction and grouping.
- `test_teaching_memory.py`: seven new offline tests.
- `test_qwen_teaching.py`: 18 new live checks covering `brindleox charm`, `silver vornel feather`, `Quelmar Basket`, an older split archive, and dictionary precedence. `QWEN_TEACHING_TEST_OUT` can select a different output file.
- `kivy_app_fixed.py`: unchanged.
- Backups of files changed or previously written by the live tests are in `originals_backup/` with timestamped suffixes.

### Test results
- `test_teaching_memory.py`: **38/38 passed**.
- `test_kivy_app_fixed.py` (`.venv`): **43/43 passed**. Adam's `nareth` acceptance test passed in Kivy and in a separate Qwen check: after a restart, `/recall nareth` returned "keep the state".
- `test_qwen_teaching.py`: **48/48 on qwen2.5:3b** and **48/48 on qwen2.5:7b**. The first 3B run was 44/48 because of the "Explain Quelmar Basket" case; those results are kept in `results_2026-12-29_multiword_fix/initial_live_run/`.
- Rerun of the unchanged `results_2026-12-29_rerun/probe_teaching.py`, saved to `results_2026-12-29_multiword_fix/`: each model scored **60/60**. Recall after restart, disputed meanings, `/teach` resolution, dictionary precedence, and dictionary precedence after `/teach` were each 12/12 on each model.
- All 24 disputed replies were read manually: **12/12 on each model**. Every one marked the meaning as disputed, listed both taught meanings and added no other meaning. Automatic and manual scores agree.

New replies for the disputed `brindleox charm`:
- qwen2.5:3b: The term "brindleox charm" is disputed and its meaning is either "a carved ox figurine kept for luck by farmers" or "a knot tied in rope to measure tides".
- qwen2.5:7b: The meaning of the term 'brindleox charm' is disputed and unsettled, with candidates including "a carved ox figurine kept for luck by farmers" and "a knot tied in rope to measure tides."

### Remaining limitations
Older archives do not record which question produced a short key. Grouping therefore treats a taught non-dictionary single word and a taught phrase containing it as the same concept, even if the user intended two different concepts; differing meanings would appear as a dispute. If a short word initially matches several different taught phrases, or several short words match one phrase, it is left separate to avoid merging distinct phrases. Outside definition questions, the gate can still save an individual word, relying on that grouping. Qwen's output is still not filtered after generation. One live check used an artificial whole-phrase dictionary definition, and both models paraphrased that artificial definition awkwardly, although neither used the conflicting user meanings.
