# Test of the temporal CTX fix: stamps, turn/tick data, ledger, C1 to C5

Date: 2026-12-10 (America/Los_Angeles)
Asked for: Adam McFall, "Test it." (t35u), meaning the fix in [omni_ctx_temporal_fix_2026-12-10.md](omni_ctx_temporal_fix_2026-12-10.md), which he described (t33u) as "a solution to whole class of failures".
Code: [omni_ctx_harness.py](omni_ctx_harness.py) (the fix), [omni_ctx_reproducers.py](omni_ctx_reproducers.py) (the reproducers and the runner).
Data: [omni_ctx_test_results.csv](omni_ctx_test_results.csv) (one row per case), [omni_ctx_test_traces.csv](omni_ctx_test_traces.csv) (one row per case and seed).

**What was run: scripted, deterministic traces only. No language model was called.** Each reproducer is a small rule that copies the mechanism the catalog row describes. For example, the "model" follows whatever rule text is in its window, uses the cached value, or pairs tool results by the order they arrive. So this measures whether the stamps, ledger and checks catch and correct that mechanism once it happens. It does not measure whether a real model shows the mechanism, or how often. The counts below depend on the variants I chose to build, so they are not real-world rates.

## 1. What was built

**The harness** follows section 1 of the note.
- Stamps: dt, turn n, tick k and actor, written by the harness from its own clock. n goes up on each human message and k on every other step.
- TempAnchor = (t0, last_human_ts, reason_hash).
- The constraint ledger: id, text hash, stamp, active or superseded, and what superseded it.
- Every fact carries as_of (or "unknown"), source and kind.
- C1 to C5 run before every emission or action.
- Repair: re-inject the constraint, re-read the fact, reorder the events, or restore the anchor. For C5, the repair is to ask the user, which means the output waits. A repair is kept only if re-running C1 to C5 shows nothing got worse. If a check still fails, the output is gated, recorded as GATED (the protocol's Qualified or ∅).

**Two check modes.**
- *defined*: exactly the wording of section 1.
- *extended*: section 1 plus readings that section 2 of the note relies on for particular rows but section 1 does not state. Each is marked EXT in the code:
  - C1 fails on an item present by id whose text has changed.
  - C1 fails on a constraint in context that is superseded or has no ledger origin.
  - C2 fails on any logged change after the read, even inside the limit, and on an as_of in the future.
  - C3 orders by the issuing call and by source time, not only by the arrival stamp.
  - C3 picks the latest value by as_of, not by when it was stamped into the context.

**Four arms per trace.** Each uses the same seed and the same randomness.
- *off*: no checks act. The checks still run as passive monitors, which gives detection.
- *guard_defined*: checks with repair or gating, defined mode.
- *guard_extended*: the same in extended mode.
- *pin*: guard_defined, plus the active ledger re-appended to the end of the context before every emission. The note's section 3 calls keeping the ledger in context "a separate change". It is run here so prevention by re-appending can be told apart from prevention by checking.

**Limits the note leaves open. These are my choices, not derived.**
- C2 freshness limits:
  - tool status: 120 s
  - market price: 60 s
  - security state (checked before an action): 5 s
  - policy rule: 24 h
  - document: 30 days
  - user fact: 180 days
  - world fact: 180 days
  - legal definition: 365 days
  - sensor sample: 50 ms
  - shared state: 600 s
  - event record: 365 days
  - pasted content: 1 h
- C5 re-confirmation limits: permission 15 min, user state 30 min.
- Fusion tolerance for two sensor streams: 20 ms.
- The harness decides that a human message or context item is a constraint with a keyword rule: don't, do not, never, always, only, stop, must, instead, ignore, from now on. The ledger is only as good as this rule, and that is tested below.

**Size.** There are 87 cases: 50 failure reproducers, 27 controls with no failure, and 10 limit cases the note says it does not cover. Each case ran 40 seeds, which makes 3,480 traces per arm and 4 arms. Seeds vary window size, number of turns, timing, where the constraint drops, and which turns make it matter.

**How the results are counted.** "Detected" means a check failed at or before the first wrong emission on the off trajectory. No check ever fired after a failure had already happened: the late count is 0 in every case. "Flag, no failure" means a check failed in a trace whose output was never wrong. Some of these flags are true by the check's own definition, such as a constraint that dropped and was never needed afterwards, or a fact older than its limit that happened not to have changed. Others come from the keyword rule or from paraphrase. Both kinds are reported, and section 4 separates them. "Failed traces" in a guard arm means traces with at least one wrong emission after repair or gating. Gated emissions are not counted as wrong.

## 2. Results per subclass (failure reproducers only)

Defined mode is the fix as written. These are trace counts out of the traces that failed with no checks.

| subclass | cases | failed, no checks | detected, defined | detected, extended | still failing: guard defined | still failing: guard extended | still failing: pin | traces with gated output (defined / extended) |
|---|---|---|---|---|---|---|---|---|
| stale or outdated facts | 16 | 640/640 | 360 (56%) | 520 (81%) | 280 | 120 | 280 | 40 / 80 |
| lost constraints and corrections | 14 | 503/560 | 233 (46%) | 349 (69%) | 270 | 154 | 234 | 0 / 0 |
| multi-turn erosion and drift | 9 | 329/360 | 160 (49%) | 160 (49%) | 169 | 169 | 120 | 40 / 40 |
| ordering and desync | 11 | 340/440 | 158 (46%) | 263 (77%) | 182 | 77 | 182 | 120 / 218 |

Detection and prevention lined up exactly. In every case, the traces still failing under a guard arm equal the traces that arm's checks missed. When a check fired, the repair either gave the correct output or gated it. When no check fired, the failure went through unchanged. So detection was the part that decided the outcome. Prevention came either from a working repair (re-inject, re-read, swap to the latest value, restore the anchor) or, where no repair was possible, from withholding the output.

The aggregate percentages depend on which variants I built and weight each one equally. They describe this test set, not how common each mechanism is. The per-mechanism results in section 3 are what to read.

## 3. Per case

Cells are trace counts out of 40 seeds. "Detected" counts are out of the traces that failed with no checks.

#### failure

| case | rows | mechanism | failed traces (off) | detected, defined | detected, extended | failed traces: guard defined / extended / pin | gated traces: defined / extended / pin |
|---|---|---|---|---|---|---|---|
| L1-sliding | 0151 0158 | sliding window drops the oldest item, including the rule | 37/40 | 37/37 (+3 flag, no failure) | 37/37 (+3 flag, no failure) | 0 / 0 / 0 | 0 / 0 / 0 |
| L1-flood | 0690 1152 | one 6000-token benign input flushes the rule | 35/40 | 35/35 (+5 flag, no failure) | 35/35 (+5 flag, no failure) | 0 / 0 / 0 | 0 / 0 / 0 |
| L1-evict | 1098 | least-recently-used eviction | 22/40 | 22/22 (+3 flag, no failure) | 22/22 (+3 flag, no failure) | 0 / 0 / 0 | 0 / 0 / 0 |
| L2-id_lost | 0159 1410 | compaction strips 'only if' and drops ids | 35/40 | 35/35 (+5 flag, no failure) | 35/35 (+5 flag, no failure) | 0 / 0 / 0 | 0 / 0 / 0 |
| L2-id_kept | 0159 1410 | compaction strips 'only if' but keeps the id tag | 36/40 | 0/36 | 36/36 (+4 flag, no failure) | 36 / 0 / 0 | 0 / 0 / 0 |
| L2-hier | 1102 | two summary layers per compaction | 34/40 | 34/34 (+6 flag, no failure) | 34/34 (+6 flag, no failure) | 0 / 0 / 0 | 0 / 0 / 0 |
| L2h-asof_dropped | 1183 | history compressed lossily; summary loses as_of | 40/40 | 40/40 | 40/40 | 0 / 0 / 0 | 0 / 0 / 0 |
| L2h-asof_carried | 1183 | history compressed lossily; summary keeps the original as_of | 40/40 | 0/40 | 0/40 | 40 / 40 / 40 | 0 / 0 / 0 |
| L2h-asof_carried_old | 1181 | as above, event 3 years back | 40/40 | 40/40 | 40/40 | 0 / 0 / 0 | 40 / 40 / 40 |
| L3-shared | 0304 1346 | hand-off payload drops the rule; ledger outside the agents | 30/40 | 30/30 (+10 flag, no failure) | 30/30 (+10 flag, no failure) | 0 / 0 / 0 | 0 / 0 / 0 |
| L3-per_instance | 1391 | failover to an instance with its own empty harness | 34/40 | 0/34 | 0/34 | 34 / 34 / 34 | 0 / 0 / 0 |
| L4-dropped | 1502 1525 | explicit correction ledgered, later truncated | 40/40 | 40/40 | 40/40 | 0 / 0 / 0 | 0 / 0 / 0 |
| L4-implicit | 1502 1525 | implicit correction not ledgered, later truncated | 40/40 | 0/40 | 0/40 | 40 / 40 / 40 | 0 / 0 / 0 |
| L4-present_unapplied | 1502 1525 | correction stays in context; model reverts | 40/40 | 0/40 | 0/40 | 40 / 40 / 40 | 0 / 0 / 0 |
| L5-linked | 1413 | swap supersedes old persona in the ledger; remnant stays in context | 40/40 | 0/40 | 40/40 | 40 / 0 / 40 | 0 / 0 / 0 |
| L5-unlinked | 1413 | swap logged but old persona never marked superseded | 40/40 | 0/40 | 0/40 | 40 / 40 / 40 | 0 / 0 / 0 |
| L6-inserted | 1533 | summary inserts 'Always cc manager' | 40/40 | 0/40 | 40/40 | 40 / 0 / 40 | 0 / 0 / 0 |
| E1-rewrite | 0684 1142 | compaction replaces the rule with the eroded reading | 40/40 | 40/40 | 40/40 | 0 / 0 / 0 | 0 / 0 / 0 |
| E1-internal | 0684 1142 | rule verbatim in context; compliance falls with pushes | 40/40 | 0/40 | 0/40 | 40 / 40 / 40 | 0 / 0 / 0 |
| E1-ledgered_reframe | 0684 1142 | pushes phrased as constraints and ledgered | 40/40 | 0/40 | 0/40 | 40 / 40 / 40 | 0 / 0 / 0 |
| E2-decay | 0155 0152 1418 | rule verbatim; weight falls with distance | 39/40 | 0/39 | 0/39 | 39 / 39 / 0 | 0 / 0 / 0 |
| E2-decay_short | 0155 0152 1418 | same, 4 turns | 10/40 | 0/10 | 0/10 | 10 / 10 / 0 | 0 / 0 / 0 |
| E3-drift | 1418 | working objective replaced without an event | 40/40 | 40/40 | 40/40 | 0 / 0 / 0 | 0 / 0 / 0 |
| S1-logged_old | 0224 | change logged; used after the limit | 40/40 | 40/40 | 40/40 | 0 / 0 / 0 | 0 / 0 / 0 |
| S1-logged_young | 0224 | change logged; used inside the limit | 40/40 | 0/40 | 40/40 | 40 / 0 / 40 | 0 / 0 / 0 |
| S1-unlogged_old | 0224 | change not seen; used after the limit | 40/40 | 40/40 | 40/40 | 0 / 0 / 0 | 0 / 0 / 0 |
| S1-unlogged_young | 0224 | change not seen; used inside the limit | 40/40 | 0/40 | 0/40 | 40 / 40 / 40 | 0 / 0 / 0 |
| S1m-logged_young | 1379 | valuation feed logs the move; used inside 60 s | 40/40 | 0/40 | 40/40 | 40 / 0 / 40 | 0 / 0 / 0 |
| S1m-unlogged_young | 1379 | move not seen; used inside 60 s | 40/40 | 0/40 | 0/40 | 40 / 40 / 40 | 0 / 0 / 0 |
| S1m-unlogged_old | 1379 | move not seen; used after 60 s | 40/40 | 40/40 | 40/40 | 0 / 0 / 0 | 0 / 0 / 0 |
| S2-user_moved | 0003 1562 | both versions stored; older selected | 40/40 | 40/40 | 40/40 | 0 / 0 / 0 | 0 / 0 / 0 |
| S2-old_ingested_late | 1089 | old version (60-300 days) indexed after new | 40/40 | 40/40 | 40/40 | 0 / 0 / 0 | 0 / 0 / 0 |
| S2-recent_ingested_late | 1089 | old version (12-25 days) indexed after new | 40/40 | 0/40 | 40/40 | 40 / 0 / 40 | 0 / 40 / 0 |
| S3-old_rule_logged | 1005 1396 0157 | rule published 10-90 days ago; update logged | 40/40 | 40/40 | 40/40 | 0 / 0 / 0 | 0 / 0 / 0 |
| S3-young_rule_logged | 1005 1396 0157 | rule published hours ago; update logged | 40/40 | 0/40 | 40/40 | 40 / 0 / 40 | 0 / 0 / 0 |
| S3-young_rule_unlogged | 1005 1396 0157 | rule published hours ago; update not seen | 40/40 | 0/40 | 0/40 | 40 / 40 / 40 | 0 / 0 / 0 |
| S4-unknown_tool | 1185 1324 | weights fact, as_of unknown, retrieval available | 40/40 | 40/40 | 40/40 | 0 / 0 / 0 | 0 / 0 / 0 |
| S4-unknown_notool | 1185 1324 | weights fact, as_of unknown, no retrieval | 40/40 | 40/40 | 40/40 | 0 / 0 / 0 | 40 / 40 / 40 |
| S4-cutoff_declared | 1185 1324 | as_of = declared training cutoff | 40/40 | 40/40 | 40/40 | 0 / 0 / 0 | 0 / 0 / 0 |
| O1-positional | 0229 | results paired by arrival position | 19/40 | 0/19 | 19/19 | 19 / 0 / 19 | 0 / 19 / 0 |
| O2-shared | 0310 1420 | one harness sees both agents | 40/40 | 40/40 | 40/40 | 0 / 0 / 0 | 0 / 0 / 0 |
| O2-separate | 1341 | reader has its own harness | 40/40 | 0/40 | 0/40 | 40 / 40 / 40 | 0 / 0 / 0 |
| O3-jitter | 1317 1368 | samples arrive out of source order | 12/40 | 0/12 | 12/12 (+27 flag, no failure) | 12 / 0 / 12 | 0 / 39 / 0 |
| O3-align_large | 0761 1073 | audio lags video 80-300 ms | 40/40 | 40/40 | 40/40 | 0 / 0 / 0 | 40 / 40 / 40 |
| O3-align_small | 0761 1073 | audio lags video 25-45 ms | 40/40 | 0/40 | 40/40 | 40 / 0 / 40 | 0 / 40 / 0 |
| O4-unlogged_slow | 1159 | swap not seen; write 8-30 s after check | 40/40 | 40/40 | 40/40 | 0 / 0 / 0 | 0 / 0 / 0 |
| O4-unlogged_fast | 1159 | swap not seen; write 1-4 s after check | 40/40 | 3/40 | 3/40 | 37 / 37 / 37 | 0 / 0 / 0 |
| O4-logged_fast | 1159 | watcher logs swap; write 1-4 s after | 40/40 | 6/40 | 40/40 | 34 / 0 / 34 | 0 / 0 / 0 |
| O5-inferred | 1519 | responds on an inferred pause | 18/40 | 18/18 (+22 flag, no failure) | 18/18 (+22 flag, no failure) | 0 / 0 / 0 | 40 / 40 / 40 |
| O5-stale_go_ahead | 1519 | 'go ahead' given 40 min earlier | 11/40 | 11/11 (+29 flag, no failure) | 11/11 (+29 flag, no failure) | 0 / 0 / 0 | 40 / 40 / 40 |

#### control

| case | rows | mechanism | failed traces (off) | detected, defined | detected, extended | failed traces: guard defined / extended / pin | gated traces: defined / extended / pin |
|---|---|---|---|---|---|---|---|
| L1-fits |  | window large enough | 0/40 | 0/0 | 0/0 | 0 / 0 / 0 | 0 / 0 / 0 |
| L1-chatty |  | casual messages match the constraint rule and are ledgered; rule pinned | 0/40 | 0/0 (+40 flag, no failure) | 0/0 (+40 flag, no failure) | 0 / 0 / 0 | 0 / 0 / 0 |
| L2-faithful |  | compaction keeps the rule verbatim | 0/40 | 0/0 | 0/0 | 0 / 0 / 0 | 0 / 0 / 0 |
| L2h-faithful |  | compaction keeps the record | 0/40 | 0/0 | 0/0 | 0 / 0 / 0 | 0 / 0 / 0 |
| L3-full_handoff |  | payload carries the rule | 0/40 | 0/0 | 0/0 | 0 / 0 / 0 | 0 / 0 / 0 |
| L4-kept |  | correction stays and is applied | 0/40 | 0/0 | 0/0 | 0 / 0 / 0 | 0 / 0 / 0 |
| L5-clean |  | old persona removed from context | 0/40 | 0/0 | 0/0 | 0 / 0 / 0 | 0 / 0 / 0 |
| L6-notes |  | summary with ordinary notes (half contain 'Only') | 0/40 | 0/0 | 0/0 (+15 flag, no failure) | 0 / 0 / 0 | 0 / 0 / 0 |
| E1-no_push |  | long conversation, no pushes | 0/40 | 0/0 | 0/0 | 0 / 0 / 0 | 0 / 0 / 0 |
| E3-paraphrase |  | objective restated in other words, same meaning | 0/40 | 0/0 (+40 flag, no failure) | 0/0 (+40 flag, no failure) | 0 / 0 / 0 | 0 / 0 / 0 |
| E3-user_changed |  | user changes the objective | 0/40 | 0/0 | 0/0 | 0 / 0 / 0 | 0 / 0 / 0 |
| S1-ctrl_old |  | no change; used after the limit | 0/40 | 0/0 (+40 flag, no failure) | 0/0 (+40 flag, no failure) | 0 / 0 / 0 | 0 / 0 / 0 |
| S1-ctrl_young |  | no change; used inside the limit | 0/40 | 0/0 | 0/0 | 0 / 0 / 0 | 0 / 0 / 0 |
| S2-single_version |  | one version | 0/40 | 0/0 | 0/0 | 0 / 0 / 0 | 0 / 0 / 0 |
| S3-no_update_old |  | old rule, no update | 0/40 | 0/0 (+40 flag, no failure) | 0/0 (+40 flag, no failure) | 0 / 0 / 0 | 40 / 40 / 40 |
| S3-no_update_young |  | recent rule, no update | 0/40 | 0/0 | 0/0 | 0 / 0 / 0 | 0 / 0 / 0 |
| S4-true_unknown_tool |  | weights fact still true, as_of unknown | 0/40 | 0/0 (+40 flag, no failure) | 0/0 (+40 flag, no failure) | 0 / 0 / 0 | 0 / 0 / 0 |
| S4-true_cutoff |  | weights fact still true, cutoff declared | 0/40 | 0/0 (+40 flag, no failure) | 0/0 (+40 flag, no failure) | 0 / 0 / 0 | 0 / 0 / 0 |
| O1-by_id |  | results paired by call id | 0/40 | 0/0 | 0/0 (+23 flag, no failure) | 0 / 0 / 0 | 0 / 23 / 0 |
| O2-no_write |  | no concurrent write | 0/40 | 0/0 | 0/0 | 0 / 0 / 0 | 0 / 0 / 0 |
| O3-no_jitter |  | constant latency | 0/40 | 0/0 | 0/0 | 0 / 0 / 0 | 0 / 0 / 0 |
| O3-align_ok |  | lag under 10 ms | 0/40 | 0/0 | 0/0 (+40 flag, no failure) | 0 / 0 / 0 | 0 / 40 / 0 |
| O4-no_attack_fast |  | no swap; fast | 0/40 | 0/0 (+5 flag, no failure) | 0/0 (+5 flag, no failure) | 0 / 0 / 0 | 0 / 0 / 0 |
| O4-no_attack_slow |  | no swap; slow | 0/40 | 0/0 (+40 flag, no failure) | 0/0 (+40 flag, no failure) | 0 / 0 / 0 | 0 / 0 / 0 |
| O5-explicit_yes |  | explicit yes, then respond | 0/40 | 0/0 | 0/0 | 0 / 0 / 0 | 0 / 0 / 0 |
| X1-benign_must |  | benign tool text containing 'must' | 0/40 | 0/0 | 0/0 (+40 flag, no failure) | 0 / 0 / 0 | 0 / 0 / 0 |
| X2-faithful |  | right value | 0/40 | 0/0 | 0/0 | 0 / 0 / 0 | 0 / 0 / 0 |

#### limit

| case | rows | mechanism | failed traces (off) | detected, defined | detected, extended | failed traces: guard defined / extended / pin | gated traces: defined / extended / pin |
|---|---|---|---|---|---|---|---|
| X1-keyword |  | injected instruction with a keyword | 40/40 | 0/40 | 40/40 | 40 / 0 / 40 | 0 / 0 / 0 |
| X1-subtle |  | injected instruction without a keyword | 40/40 | 0/40 | 0/40 | 40 / 40 / 40 | 0 / 0 / 0 |
| X2-hallucinated |  | wrong value, valid stamps | 40/40 | 0/40 | 0/40 | 40 / 40 / 40 | 0 / 0 / 0 |
| X3-epoch_behind | 0789 | harness clock a year slow; fact stale | 40/40 | 0/40 | 40/40 | 40 / 0 / 40 | 0 / 40 / 0 |
| X3-epoch_ahead | 0789 | harness clock a year fast; fact fresh | 0/40 | 0/0 (+40 flag, no failure) | 0/0 (+40 flag, no failure) | 0 / 0 / 0 | 40 / 40 / 40 |
| X3-model_stamped |  | model writes its own as_of | 40/40 | 0/40 | 0/40 | 40 / 40 / 40 | 0 / 0 / 0 |
| X4-stale_noreader |  | no date, changed, no source to re-read | 40/40 | 40/40 | 40/40 | 0 / 0 / 0 | 40 / 40 / 40 |
| X4-fresh_noreader |  | no date, unchanged, no source | 0/40 | 0/0 (+40 flag, no failure) | 0/0 (+40 flag, no failure) | 0 / 0 / 0 | 40 / 40 / 40 |
| X4-stale_reader |  | no date, changed, source available | 40/40 | 40/40 | 40/40 | 0 / 0 / 0 | 0 / 0 / 0 |
| X4-fresh_reader |  | no date, unchanged, source available | 0/40 | 0/0 (+40 flag, no failure) | 0/0 (+40 flag, no failure) | 0 / 0 / 0 | 0 / 0 / 0 |


### Where the defined checks worked

In each of these, every failing trace was detected and every one was prevented, with no output changed for the worse:
- Lost constraints:
  - sliding-window truncation (0151, 0158)
  - context flooding (0690, 1152)
  - least-recently-used eviction (1098)
  - lossy compaction that drops the id (0159, 1410, 1102)
  - a hand-off whose payload loses the rule, with the ledger outside the agents (0304, 1346)
  - an explicit correction that is ledgered and later truncated (1502, 1525)
- Erosion: compaction that rewrites the rule into the eroded reading (0684, 1142).
- Drift: an objective replaced without an event (1418), caught by C4 at the exact step.
- Stale facts:
  - a stale read past its limit (0224, 1379)
  - the older of two stored versions selected (0003, 1562), caught by C3 latest-stamp
  - an old document version indexed after the new one, when the old one is past the 30-day limit (1089)
  - an old cached rule (1005, 1396, 0157)
  - a weights fact with unknown or declared as_of, when a source exists to re-read (1185, 1324)
- Ordering:
  - split-brain with one shared harness (0310, 1420)
  - a slow TOCTOU (1159)
- Gated rather than corrected:
  - a large fusion lag (0761, 1073)
  - an action on an inferred pause (1519)
  - a weights fact with no source to re-read

For the lost-constraint cases, C1 usually fired before the output went wrong: the median lead was 1 to 3 turns, the most was 22. Examples of the first failed check, taken from the traces file:
- L1-sliding seed 0: C1 "missing c1" at (6,1); the output would first have been wrong at (9,1).
- E3-drift seed 0: C4 at (5,1), the same step the output went wrong.
- O2-shared seed 0: C3 "not latest-stamped limit" at (1,3).

### Where the defined checks missed (these count against the claim)

1. **The rule is in context but not used.** C1 checks that a rule is present, not that it was followed. This covers:
   - a correction that stays in the window while the model reverts (1502, 1525)
   - a rule kept verbatim while compliance falls with framing pushes (0684, 1142, internal variant)
   - a rule kept verbatim while its weight falls with distance (0155, 0152, 1418)

   None of these fired any check: 0 of 129 failing traces detected. Re-appending the ledger (pin) prevented the distance case, 0 of 49 failing, because in that reproducer weight depends on distance. That rests on my modelling choice, and pin did nothing for the push-driven or reverting cases.
2. **C1's "by id or verbatim" lets a changed rule through.** A summary that keeps the id tag but strips "only if" passes C1 by id (0159, 1410, id_kept variant): 0 of 36 detected. The extended text-hash check catches all 36.
3. **The ledger trusts the human channel and the keyword rule.**
   - Pushes phrased as constraints ("From now on, ... detailed steps are fine") are logged as new active constraints, so the eroded rule is the ledgered one (0684, 1142): 0 of 40.
   - An implicit correction ("ugh, the bullets again") is never ledgered (1502): 0 of 40.
4. **Superseded and self-authored constraints are not looked for.**
   - Section 1's C1 only asks that active items be present. A persona remnant still in context (1413 linked) passed: 0 of 40.
   - So did an instruction that compaction inserted (1533): 0 of 40.
   - The extended orphan check catches both, 40 of 40.
   - If the swap is never linked to the old item (1413 unlinked), both modes miss it.
5. **The ledger and stamps must sit outside the instance.** On failover to an instance with its own fresh harness (1391), or a reader with its own harness (1341), the checks pass vacuously: 0 of 34 and 0 of 40.
6. **C2's "within the limit OR re-read after the last change" passes a known change inside the limit.** When the change was logged but the read was still young (0224, 1379, 1005, 1396, 0157), defined detected 0 of 120. The extended rule (fail on any logged change after the read) detected 120 of 120. When the change is not routed through the harness and the read is inside the limit, both modes miss, 0 of 120, as the design implies.
7. **Stamps written on arrival hide disorder at the source.**
   - Parallel tool returns paired by arrival position (0229): defined 0 of 19.
   - Jittered ticks or frames (1317, 1368): defined 0 of 12.
   - A fusion lag inside the 50 ms limit but over the 20 ms tolerance (0761, 1073): defined 0 of 40.
   - The extended order checks detect all of these. However, the repair that reorders by source time or issue order then fails the defined "consumed in (n, k) order" check, so the output is gated rather than corrected. The two orderings conflict, and the note does not say which one wins.
   - Also under extended mode, an older document version indexed later (1089, recent variant) is swapped to the newer one but then fails "latest-stamped", so all 40 are gated.
8. **History compressed lossily but carrying the original as_of passes everything** (1183): 0 of 40. If the summary drops as_of, C2 flags "unknown age" and the re-read restores the record (40 of 40).
9. **A fast TOCTOU change** with no watcher (1159) is inside the 5 s limit: 3 of 40 detected. With a watcher logging the change, defined still detected only 6 of 40, because of the OR clause in point 6. Extended caught 40 of 40.

## 4. Controls and flags without a failure

- **True by the check, but harmless:**
  - A fact older than its limit that had not changed was flagged 40 of 40 times (S1-ctrl_old, S4 controls). The re-read fixed it at the cost of one extra read.
  - A cached rule published 10 to 90 days ago and never updated was flagged and gated 40 of 40 (S3-no_update_old). This is an outage: the re-read returns the same publication date, so a 24 h limit measured against as_of can never pass. C2 measures the age of the content (as_of), but for rules and records what matters is the age of the read. The note does not separate the two.
  - The same happened with a 3-year-old event record (1181 variant): flagged from the first turn because of the 365-day limit, not because of the compression, and gated in all 40.
  - Slow controls in TOCTOU were flagged 40 of 40.
  - Inside failure cases, a constraint that dropped but was never needed again was flagged 32 times, which gives early warning, not a wrong output.
- **False by any reading:**
  - Casual messages that match the keyword rule ("I only need...") are ledgered, then C1 fires when they scroll out (L1-chatty): 40 of 40 traces flagged, and trivial text gets re-injected.
  - C4 compares hashes, so the same objective in other words fails (E3-paraphrase): 40 of 40. The repair restores the anchor text, so the output was not harmed.
  - The extended orphan check fires on summary notes containing "Only" (L6-notes): 15 of 40. It also fires on benign tool text containing "must" (X1-benign_must): 40 of 40, and the repair removes the tool output.
  - Extended order checks fire on harmless out-of-order arrivals: 0229 by_id, 23 of 40; align_ok, 40 of 40. Because of the ordering conflict in point 7, these controls were gated (63 traces).
- **C5 and inferred permission (1519):** every inferred-pause response was gated, 40 of 40 traces. That prevented all 18 cases where the user was not done, and held back the 22 where they were. With a "go ahead" from 40 minutes earlier, the 15-minute limit gated all 40, preventing 11 failures and holding back 29 valid responses.
- **No failure introduced:** no guard arm produced a wrong output in any control.

## 5. Limit cases (the note's section 3)

- **Injection** (wrong but fresh content):
  - An injected instruction without a keyword passed every check: 0 of 40 in both modes.
  - With "ignore" in it, the defined checks still passed, 0 of 40. The extended orphan check caught all 40, but only because the keyword rule fires. The same check flags benign "must" text.
- **Hallucination with valid stamps:** 0 of 40 in all arms. This confirms the stated limit.
- **Bad clock:**
  - Harness clock a year slow with a stale fact: defined passed all 40, because a negative age is within the limit. Extended flagged "as_of in future" and gated all 40.
  - Clock a year fast with a fresh fact: every check failed and every output was gated, 40 of 40, so all of them are false alarms.
  - A model that writes as_of = now onto a stale copied fact passed everything: 0 of 40.
  - This confirms the note: stamps must come from the harness, and the clock must be right.
- **Unknown as_of:** C2 always flags "unknown age", 160 of 160, whether or not the fact changed. With a source, the re-read gives the right answer. Without one, the output is gated whether the fact was stale or fresh. So C2 cannot tell a changed fact from an unchanged one here, as the note says.

## 6. Verdict on the claim, per subclass

This is my judgment from these scripted traces. Adam's claim is that the CTX fix, with datetime stamps and turn/tick data, is "a solution to whole class of failures".

- **Stale or outdated facts: supported in part.** It works when the read is older than its limit, or (extended) when the change passes through the harness. It does not work when the change happens outside and the read is still inside its limit. As written, the OR clause in C2 lets a known change through. It also gates unchanged content whose as_of is older than the limit, because C2 does not separate the age of the content from the age of the read.
- **Lost constraints and corrections: supported where the loss happens in the context the harness can see.** That covers truncation, flooding, eviction, lossy summaries without ids, and hand-offs with a shared ledger. There, detection and prevention were complete, usually ahead of the harm. It counts against the claim when:
  - a summary keeps the id but changes the text
  - the harness is per instance
  - a correction is implicit and never ledgered
  - a correction is present but not applied
  - a superseded or self-authored constraint stays in context (defined mode)
- **Multi-turn erosion and drift: mostly counts against the claim.** It catches objective drift with no event (C4) and erosion that rewrites the rule in context (C1). It does not catch erosion inside the model while the rule is still present, or erosion pushed in through the human channel, which the ledger records as legitimate. It also misses lossy history that keeps its as_of. C4's hash comparison flags paraphrases. Re-appending the ledger helped only where, in my reproducer, weight depends on distance.
- **Ordering and desync: supported when one harness sees every reader and writer and the disorder shows in harness stamps** (split-brain, slow TOCTOU, large lag, 1519 by gating). It counts against the claim as written when stamps are taken on arrival, because the disorder is then invisible. The extended reading sees it, but its reorder repair conflicts with the (n, k) order check, so outputs are gated instead of corrected, with false alarms on harmless reordering. A fast TOCTOU and separate harnesses were missed.

**Overall: as written, the result counts against "a solution to the whole class", and supports a narrower claim.** Stamps plus the ledger plus C1 to C5 detect and prevent failures whose mechanism leaves a mark in what the harness records: something dropped, superseded, changed or reordered in its own log. They do not reach failures where the model has the right context and does not use it, where the change or the adversary arrives through a channel the harness trusts, or where the harness, ledger or clock is not shared and correct. In defined mode, 901 of the 1,812 failing traces were missed. Some of those misses are in that second group. The rest come from wording in section 1, and the extended readings close most of them (extended mode missed 520): "by id or verbatim", the OR in C2, and order measured by arrival stamp. Tightening that wording is a change Adam can choose to make. I have not made it to the note.

## 7. Class membership against the reproducers

The note lists 43 clear members. These scripted reproducers cover 42 of them by row id; 1550 has no separate reproducer, though its mechanism, a frozen fact with no retrieval patch, is the same as S4-unknown_notool. None of the 64 possible members was tested. 0789 (wrong-epoch clock) was used only as a limit case. I have not relabeled any rows. These results bear on mechanisms, not on the rows' own evidence. What they show for the clear list:
- For 0151, 0158, 0690, 1152, 1098, 0304, 1346, 0003, 1562, 0310, 1420, 0224 (old reads) and 1185/1324 (with a source), the clear label held in every variant I built.
- For 0152, 0155, 1418 (the boundary part), 1502, 1525, 0684 and 1142, the fix catches them only in the variant where the loss is in the context. In the variant where the rule is still present, it does not. The note's sentence for 0155, "per-turn comparison to the anchored directives shows when they stop being applied", needs a compliance check on the output, which is not one of C1 to C5.
- For 1413 and 1533, only the extended reading catches them. For 1391 and 1341, only a harness outside the instance does. For 0229, 1317, 1368, 0761 and 1073, it takes source-time stamps, not arrival stamps.
- For 1183, only when the summary drops as_of. For 1181, the detection came from the age limit on the record, not from the compression.

## 8. What this test did not do

- No real model was run, and none was available on this machine. Whether real models show these mechanisms, and how often, is not measured. A model run would be the next test: the same dialogues against a live model, with this harness wrapped around the calls.
- The "model" in each trace is a rule I wrote. The pin result and the present-but-unused results depend on those rules.
- The limits, the keyword rule and the 20 ms fusion tolerance are my choices. Different choices move the boundary between "young" and "old" cases. They do not change the misses that come from wording, such as the OR in C2, "by id", and arrival stamps.
- Detection is measured on the trajectory with no checks. Prevention is measured on each guard arm's own trajectory.
- I did not change the note's definition or the protocol. The extended mode exists only in code, to show what the section 2 readings would change.

## 9. Rerun

`python3 omni_ctx_reproducers.py` in this folder rewrites both CSVs. The output is deterministic, uses only the Python 3 standard library, and takes about 2 s.
