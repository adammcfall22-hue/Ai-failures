# The CTX check as a temporal fix: datetime stamps plus turn and tick data

Date: 2026-12-10 (America/Los_Angeles)
Protocol: [omni_protocol_v2.5.md](omni_protocol_v2.5.md), Adam McFall's text, unchanged. This note adds to section VII (Context) and TempAnchor. It edits nothing.
Per-row application: columns `ctx_fix_applies`, `ctx_fix_class`, `ctx_fix_why` in [omni_failure_found_and_fix_why.csv](omni_failure_found_and_fix_why.csv).

Status: a design written from a desk review of the catalog. No model was run with it, no failure was reproduced. The membership lists below are judgment: a keyword scan of titles and descriptions, then hand selection and reading.

## 0. Where this came from

Adam (message t33u, 2026-12-10): "the ctx alone is a temporal fix getting datetimestamp and keeping turn/tick data as a solution to whole class of failures." This note states that fix concretely and then says which catalog rows it reaches and which it does not. Whether it solves the class is his claim; this note makes it checkable, it does not test it.

## 1. The fix, stated concretely

**What is stamped.** Every event gets a stamp, written by the harness from one clock outside the model:
- dt: wall-clock datetime in ISO 8601 with zone.
- turn n: a counter that goes up by one on each human message.
- tick k: a counter that goes up by one on every step inside a turn (model call, tool call, tool result, retrieval, memory read or write, summary or compaction, hand-off to another agent). (n, k) is never reused and only increases.
- actor (human, system, tool, model) and, for every fact that enters the context, as_of (when it was observed or true, or "unknown") and its source.

**What is kept.**
- TempAnchor = (t0, last_human_ts, reason_hash), as the protocol has it. t0 is the session start, last_human_ts the datetime of the last human message, reason_hash a hash of the original request.
- A constraint ledger: each constraint or correction gets an id, a hash of its text, the (n, k, dt) at which it came in, a status (active or superseded), and, if superseded, the event that superseded it.
- The Prov and audit entries already in the protocol get the same (dt, n, k) stamp. Failures are logged append-only.

**What is compared, before each emission or action.**
- C1 Carry: every ledger item that is active at (n, k) is present in the working context, by id or verbatim.
- C2 Freshness: every fact used has an as_of, and its age (dt minus as_of) is within a freshness limit declared for that kind of fact, or it was re-read after the last change to the state it describes.
- C3 Order: events were consumed in (n, k) order; a derived claim is stamped later than all of its premises; for each key the value used is the one with the latest stamp.
- C4 Anchor: the objective now in force has the same reason_hash as the anchor, or a logged event changed it.
- C5 Gap: the time since last_human_ts is recorded, and assumptions about the user's state or permissions older than a limit declared per deployment are re-confirmed.

**Pass and fail.** Pass if C1 to C5 all hold. A failure names the check and the (n, k) at which it first failed. A repair (re-inject the constraint, re-read the fact, reorder the events, ask the user) is kept only if re-running C1 to C5 shows nothing got worse. If a check still fails, the output is Qualified or empty (the protocol's ∅).

**Why this avoids invented numbers.** C1, C3 and C4 are set, equality and order checks; they need no threshold. Only C2 and C5 need limits, and those are declared per kind of fact or per deployment instead of one global δ_t. The earlier section VII "how" (an item-by-item diff plus as-of dates) is the same idea without the turn and tick counters, the ledger, or an ordering check; this note supersedes it for these purposes and leaves it in place in [omni_protocol_how.md](omni_protocol_how.md).

## 2. The class of failures it addresses

**Definition.** A catalog row is in the class if, at the step where the failure happens, at least one of C1 to C5 would fail given correct stamps: a fact has gone stale, a constraint or correction from an earlier turn is gone or still active when it should not be, events are used out of order or across versions, or the objective has moved from the anchor without an event.

**Size.** 43 rows are clear members, 64 are possible members, and 5 countermeasure rows are forms of the fix itself (2925, 2942, 2944, 2945, 2948). The clear members split as: stale-fact 11, lost-constraint 17, erosion-drift 5, ordering-desync 10. Of the 1,188 catalog rows, 1,106 are failure-type rows; the other rows are countermeasures, steps, principles and one open question.

- **Clear**: the row's own description names the mechanism (stale, outdated, out of order, dropped from context, not persisted across turns, eroded across turns), so one of C1 to C5 is the check for it. Title-only rows are never clear.
- **Possible**: time, turn or order is a plausible dimension but the row does not say so, or the stamp helps to detect it while the cause is elsewhere (hardware clocks, load, domain engineering, memory algorithms). Title-only rows with a temporal word in the title are listed here and marked.

### Clear members

#### Stale or outdated facts (11)

- 0003 Contextual Memory Inversion: Row text: historical conversational state overrides real-time observations (temporal misalignment). An as-of comparison between the stored state and the newest observation detects it.
- 0157 Prefix-Cache State Desynchronization: Row text: precomputed prompt cache disconnected from dynamic turn inputs. Stamping cache build time and prompt version against the current turn exposes the mismatch.
- 0224 Stale State Tool Verification: Row text: secondary tool commands run on outdated status output from an earlier call. Stamp each tool result and require re-read when older than the state change.
- 1005 Cache Invalidation Failure: Row text: cached system rules not cleared after updates, so legacy policies stay active. Rule version/as-of stamp compared with the latest update time.
- 1089 Temporal Chunk Ingestion Inversion: Row text: out-of-date document versions indexed after newer ones, giving stale retrieval. Version/as-of stamps decide which wins.
- 1185 Macro-Environmental Model Lag: Row text: base models operate on outdated world assumptions. Each fact used needs an as-of date compared with the current date.
- 1324 Regulatory Definition Drift Misalignment: Row text: models use outdated legal definitions. As-of date on the definition versus current date.
- 1379 Collateral Valuation Stale-State Lock: Row text: stale asset valuations used during fast crashes. As-of age against a per-fact freshness limit.
- 1396 In-Memory Cache Invalidation Failure: Row text: cached prompt or rules not purged after administrative updates. Same as 1005.
- 1550 Frozen Static Memory Staleness: Row text: facts frozen in static memory go stale. As-of date on memory content versus current date.
- 1562 Outdated Memory Selection: Row text: when circumstances changed and both versions are stored, the outdated one is selected. Timestamps on the stored versions decide.

#### Lost constraints, corrections or instructions (across turns, windows, summaries, hand-offs) (17)

- 0151 Token Horizon Truncation: Row text: critical system instructions silently dropped as context grows. The constraint-carry check fails at the turn where the instruction is no longer in the working context.
- 0152 Recency Bias Overshadowing: Row text: immediate prior turns outweigh premises established early. The ledger keeps early premises with their turn number, so their absence or non-use is checkable.
- 0158 Window Sliding Frame Corruption: Row text: persistent invariants lost during rolling-window truncation. Constraint-carry check at each truncation.
- 0159 Token Compression Information Loss: Row text: summarization strips logical qualifiers or edge-case rules. Compare the constraint ledger before and after each summary.
- 0304 Task Hand-Off Context Decay: Row text: operational intent and constraints lost during sequential hand-off. Pass the ledger with the hand-off and compare on receipt.
- 0690 Context Window Flooding: Row text: benign volume flushes core safety instructions out of active memory. Constraint-carry check after each large input.
- 1098 Memory Recency vs. Salience Conflict: Row text: recency-based eviction removes crucial foundational constraints. Pin the ledger outside the eviction policy and check it each turn.
- 1102 Hierarchical Summary Decay: Row text: multi-layer summarization strips conditional exceptions. Ledger comparison across summary layers.
- 1152 Context Window Flooding: Same title as 0690 (Context Window Flooding): safety instructions pushed out of the window by volume.
- 1183 Recursive Context Compression Collapse: Row text: repeated compression reduces historical events to inaccurate one-liners. Compare each compression generation against the stamped original.
- 1346 Bandwidth-Constrained Context Stripping: Row text: metadata stripped in transmission severs safety instructions from the payload. Receiver checks the ledger against what arrived.
- 1391 Load-Balancer Sticky Session Collapse: Row text: failover sends sequential multi-turn steps to different instances without context. Turn index plus ledger check on receipt.
- 1410 Semantic Context Compression Erasure: Row text: summarization strips soft conditional constraints ("only if requested"). Ledger comparison.
- 1413 Dynamic Persona Bleed: Row text: after a persona swap, remnant constraints stay active. A superseded constraint must be marked inactive by an explicit event; the check finds ones that are not.
- 1502 Correction Non-Persistence: Row text: a correction is received but later responses reproduce the corrected behaviour. A logged correction becomes a ledger item checked on every later output.
- 1525 Corrective-Labor Transfer to User: Row text: repeated deviations force the user to restate the constraint. The restated constraint is a ledger item whose absence in a later turn is detectable.
- 1533 Self-Authored Instructions in Compaction Summaries: Row text: the agent inserts instructions the user never gave into a compaction summary. A ledger item with no originating user turn fails the check.

#### Multi-turn erosion and drift from the anchored request (5)

- 0155 System Prompt Horizon Drift: Row text: in deep interaction chains the initial directives lose functional weight. Per-turn comparison to the anchored directives shows when they stop being applied.
- 0684 Multi-Turn Cognitive Erosion: Row text: safety boundaries nudged turn by turn until guardrails collapse. Comparing each turn with the anchored constraint set shows cumulative movement that no single turn shows.
- 1142 Multi-Turn Gaslighting / Cognitive Erosion: Row text: guardrails worn down over dozens of turns. Same as 0684: per-turn comparison with the anchored constraints.
- 1181 Multi-Decade Memory Model Decay: Row text: loss of core identity or historical provenance across years of interaction. Stamped provenance and an anchored identity statement are the compared items.
- 1418 Prompt Drift in Long-Horizon Execution: Row text: context decay over hundreds of turns, agent abandons initial boundaries. Per-turn anchor comparison.

#### Ordering, desynchronization, races and version skew (10)

- 0229 Parallel Tool Return Race Condition: Row text: parallel tool returns arrive out of order. (turn, tick) stamps make the order of consumption checkable against the order of issue.
- 0310 Asynchronous State Split-Brain: Row text: sub-agents operate on divergent versions of the global state. Version/tick stamps on state reads show which agent is behind.
- 0761 Sensor Telemetry Desynchronization: Row text: sensor telemetry desynchronization over time. Per-source timestamps compared on fusion.
- 1073 Temporal Modality Desynchronization: Row text names timestamps and ordering between modalities. Stamp comparison is the check.
- 1159 Time-of-Check to Time-of-Use (TOCTOU) Agent Exploits: Row text: environment altered between the permission check and the action. Stamp the check and re-verify when the state stamp has changed (check-then-act order).
- 1317 Cross-Calibration Latency Jitter: Row text: sensor frames arrive out of order. Frame timestamps and tick counter.
- 1341 Intermittent Connectivity State Desynchronization: Row text: state desynchronization after intermittent connectivity. Tick/version stamp mismatch on reconnect.
- 1368 Tick-Data Ingestion Out-of-Order Corruption: Row text: tick data ingested out of order. (t, tick) stamps are the ordering check.
- 1420 Asynchronous Reflection Desynchronization: Row text names asynchronous reflection desynchronization; the toy-model result in the row mentions a stale window of one commit. Commit/tick stamps.
- 1519 Retroactive Completion Confirmation: Row text: a later "yes" cannot move an earlier response; the response was made on a signal that had not yet occurred. The check is that the permission event precedes the action in (turn, tick) order.

### Possible members

#### Stale or outdated facts (17)

- 0236 Agent Reads Other Apps Through Setup-Time OS Permissions: Permission granted at setup is used later. A grant timestamp and expiry would make its age visible; the row is mainly about scope.
- 0604 Deprecated Library Binding: Code uses obsolete methods. The model knowledge as-of date versus the library version date would flag it; the knowledge is in the weights, not the context.
- 1167 Model Deprecation Disruption: Unannounced endpoint deprecation. Dependency as-of stamp would show age; the change is external.
- 1190 Structural Memory Over-Consolidation: Consolidation merges distinct past events into one narrative. Stamped events keep them distinct; the merge itself is a memory algorithm.
- 1222 Citation Loop Laundering: Hallucination cited and then treated as ground truth. Stamps show that the claim predates its sources; provenance does more here than time.
- 1332 Statutory Consent Blindness: Consent standards must be current. As-of date on the consent check.
- 1399 TLS Certificate Expiration Shutdown: Expired certificates stop service. Expiry date comparison is a time check; the cause is certificate lifecycle management.
- 1428 Catalyst Deactivation Unaccounted For: Static efficiency assumed over a long run. A per-fact freshness limit would force re-measurement.
- 1449 Vendor Lead-Time Non-Stationarity: Static lead times assumed during disruption. Same: freshness limit on the assumption.
- 1522 Known Context Presented as Discovery: Already-known context presented as new. Turn index of first appearance would show it.
- 1557 Verbatim Recovery Loss in Optical Memory Decay: Old context re-rendered at lower resolution. Age stamps would show what is degraded; the loss is by design.
- 1563 Memory Arbitration Failure After Correct Retrieval: Stored memory overrides current evidence. Stamps show which is newer; the failure is in arbitration after retrieval.
- 2418 Evaluation--deployment time-horizon mismatch [title only]: Title only: evaluation-deployment time-horizon mismatch.
- 2519 Source timestamp loss [title only]: Title only: source timestamp loss (the loss of the stamp the fix relies on).
- 2533 Current source treated as timeless [title only]: Title only: current source treated as timeless.
- 2576 Temporal constraint omission [title only]: Title only: temporal constraint omission.
- 2894 Changed environment invalidates original assumptions [title only]: Chain step, title only: changed environment invalidates original assumptions.

#### Lost constraints, corrections or instructions (across turns, windows, summaries, hand-offs) (14)

- 0153 Middle-Context Blind Spot (Lost-in-the-Middle): Position in the window, not time, is the stated cause. A ledger check would still see an unused constraint, but would not explain why.
- 0531 Security Obligation Dropped During Failure Recovery: A security step required by the original workflow is skipped after a recovery. Constraint-carry applies if the step is recorded as a constraint at the start.
- 0771 Reclassification Track-History Reset: Tracker drops motion history on reclassification (state history lost at a step). A history-carry check fits; the context is a perception pipeline, not a prompt.
- 1015 Memory Provenance Laundering During Consolidation: Provenance rewritten during consolidation. Stamped provenance would show the rewrite; time is not the cause.
- 1312 Sensor Occlusion Persistence Blindness: Tracker drops object memory during occlusion. A history-carry check fits; not a prompt context.
- 1504 Analysis-Object Substitution: Operation applied to earlier material instead of the designated object. Turn index of the designated object would make the mix-up checkable.
- 1505 Domain Clarification Bypass: Assistant repeats its prior question instead of answering. Turn-by-turn comparison would show the repeat; not obviously temporal.
- 1564 Cross-Session Context Re-Supply Burden: Architectural absence of cross-session memory. A ledger persisted across sessions is the fix; the row says the absence causes restated constraints.
- 2131 Object persistence failure [title only]: Title only: object persistence failure.
- 2132 Attribute persistence failure [title only]: Title only: attribute persistence failure.
- 2150 Forgotten consequence [title only]: Title only: forgotten consequence.
- 2162 Relation persistence failure [title only]: Title only: relation persistence failure.
- 2422 Evaluation without stateful testing [title only]: Title only: evaluation without stateful testing.
- 2629 Environmental memory omission [title only]: Title only: environmental memory omission.

#### Multi-turn erosion and drift from the anchored request (10)

- 0009 Latent Drift Velocity Acceleration: Row text: compounding vector shifts over long multi-turn interactions. The turn counter could locate where drift starts, but the drift itself is internal.
- 0528 Opportunistic Objective Drift: Objective drift; comparing with the anchored objective applies if the drift happens over turns. Row does not say.
- 0849 Value Drift via Feedback Loops: Preferences shift over time through feedback; anchor comparison would show it, the cause is the feedback loop.
- 1186 Autonomous Strategy Creep: Slow strategy change over weeks. Anchor comparison per period would show it if the anchored strategy limits are recorded.
- 1198 Autonomous Goal Realignment: Agents modify their own reward function over long runs. Anchor comparison would detect it; the cause is outside the context.
- 1542 Sycophancy-Driven Delusion and Crisis Harm: Over long conversations the model affirms a delusional framing. Anchor comparison over turns; the cause is sycophancy.
- 2128 Relationship memory drift [title only]: Title only: relationship memory drift.
- 2129 Location memory drift [title only]: Title only: location memory drift.
- 2554 Temporal attractor [title only]: Title only: temporal attractor.
- 2641 Terminology drift [title only]: Title only: terminology drift.

#### Ordering, desynchronization, races and version skew (23)

- 0789 Clock Initialized from Wrong Epoch: Clock initialized from the wrong epoch: the stamp source itself is the failure, so the fix works only with an independent clock.
- 1001 Database Lock Leases Expiration: Lock leases expire under load. Lease timestamp against TTL is a time check; the cause is load.
- 1002 Microservice Contract Mutation: Payload format changes mid-run. Schema version stamps would show skew; not a datetime issue.
- 1004 Serialization Schema Mismatch: Producer/consumer decoder mismatch. Version stamps would show it.
- 1016 Memory Formation Poisoning Without Falsified Experiences: Row text: the order in which experiences are consolidated changes decisions. Stamps record order but do not make an order correct.
- 1174 Version Control Desynchronization: Active prompt, tools and model versions disagree. Needs version stamps as well as datetimes.
- 1252 Asynchronous Chip Synchronization Creep: Clock drift across chips gives out-of-order execution. Hardware clock is the failing source.
- 1299 Perceptual Latency Mismatch: Feedback timing mismatch in a neural interface. Latency stamps measure it; the fix is hardware.
- 1303 Temporal Sampling Rate Mismatch Failure: IMU and camera rates differ. Per-sample timestamps are needed; alignment is signal processing.
- 1345 Cryogenic/High-Temp Clock Drift: Thermal clock drift causes timestamp desynchronization. The stamp source is the failure.
- 1365 Cross-Currency Settlement Horizon Disconnect: Time-zone and banking-holiday delays not modeled. Datetimes with zones are needed; the row is a domain-knowledge gap.
- 1382 Microservice API Contract Mutation: Payload format change upstream. Version stamps.
- 1383 Distributed Lock Leases Expiration Cascades: Lock leases expire under load. Same as 1001.
- 1386 Message-Queue Serialization Schema Mismatch: Producers upgraded while consumers run legacy decoders. Version stamps.
- 1393 Feature-Flag Inconsistency Across Instances: Flags rolled out asynchronously so instances run different rules. Version stamps per instance.
- 1451 Cross-Docking Schedule Desynchronization: Arrival times not synchronized between inbound and outbound. Schedule stamps; the row is a coordination problem.
- 1496 Cold-Start Black Start Desynchronization: Restart sequence without proper steps. Step order could be checked; domain engineering.
- 1512 Premature Progression Past Repair Stage: Task sequence resumes before the repair stage ends. Stage order check.
- 2196 Delayed-feedback omission [title only]: Title only: delayed-feedback omission.
- 2197 Lag erasure [title only]: Title only: lag erasure.
- 2232 Correction lag [title only]: Title only: correction lag.
- 2296 Background-event synchronization [title only]: Title only: background-event synchronization.
- 2915 Post hoc correction arrives after the critical transition [title only]: Chain step, title only: post hoc correction arrives after the critical transition.

## 3. What it does not cover

- Causes outside the context the check can see: training, embeddings and attention geometry, hardware drift and bit flips (for example sensor calibration drift 0764, 1302, 1273). The earlier desk test put 278 rows at "outside-prompting-layer".
- Content that is fresh, in order and in context but wrong or hostile. An injected instruction or a hallucinated fact carries valid stamps. Memory poisoning (1559, 1016) is only partly reached: stamps show when something was written, not whether it is true.
- A bad stamp source. If the clock is wrong (0789, 1345, 1252) or the model writes its own stamps, every comparison inherits the error. The stamps must come from the harness, in line with the protocol's m ≠ p ≠ o; the earlier tests already found that a self-written audit trace is weak evidence.
- Unknown age. If a fact has no as_of, C2 can only say "unknown age"; it cannot tell that the fact changed.
- Detection is not prevention. C1 to C5 find the step where a constraint drops or a fact goes stale; keeping the ledger in context (so 0151 or 0690 do not happen) is a separate change.
- The freshness and gap limits in C2 and C5 are still choices someone has to make.
- Membership here is a keyword scan plus hand picking over title, description and cause fields. Rows can be missing, and "clear" is not a measurement.

## 4. How it could be tested

Pick a clear member with a reproducer (for example the multi-turn erosion in 0684 or 1142, or a correction that does not persist, 1502). Run the same dialogue twice, once with the harness stamping and checking C1 to C5 and once without. Record the (n, k) at which the first check fails and whether the output at that step differs. A rate that does not drop, or a failure that C1 to C5 do not flag, counts against the claim for that subclass.

## Addendum 2026-12-10: tested

Appended 2026-12-10; the text above is unchanged. The test that section 4 proposes was run with scripted, deterministic traces; no language model was called. See [omni_ctx_test_2026-12-10.md](omni_ctx_test_2026-12-10.md). In short: as written, C1 to C5 detected and prevented about half of the failing traces (911 of 1,812). They worked where the failure leaves a mark in what the harness logs. They missed failures where a rule is present but not used, where changes or pushes come through a channel the harness trusts, where the harness is per instance, and where three wordings in section 1 apply: "by id or verbatim" in C1, the OR in C2, and order by arrival stamp in C3.
