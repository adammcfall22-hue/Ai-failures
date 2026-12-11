#!/usr/bin/env python3
"""Writes omni_ctx_temporal_fix_2026-12-10.md from omni_failure_found_and_fix_why.csv (member lists come from the CSV)."""
import csv, sys, collections
CSV = sys.argv[1]; OUT = sys.argv[2]
rows = list(csv.DictReader(open(CSV, newline='', encoding='utf-8')))
def members(level):
    d = collections.OrderedDict((k, []) for k in ('stale-fact','lost-constraint','erosion-drift','ordering-desync'))
    for r in rows:
        if r['ctx_fix_applies'] == level: d[r['ctx_fix_class']].append(r)
    return d
names = {'stale-fact':'Stale or outdated facts','lost-constraint':'Lost constraints, corrections or instructions (across turns, windows, summaries, hand-offs)','erosion-drift':'Multi-turn erosion and drift from the anchored request','ordering-desync':'Ordering, desynchronization, races and version skew'}
def lst(level):
    s = []
    for k, rs in members(level).items():
        s.append('\n#### %s (%d)\n' % (names[k], len(rs)))
        for r in rs:
            tag = ' [title only]' if 'title only' in r['ctx_fix_why'].lower() else ''
            s.append('- %s %s%s: %s' % (r['id'], r['title'], tag, r['ctx_fix_why']))
    return '\n'.join(s)
nc = sum(len(v) for v in members('clear').values()); npos = sum(len(v) for v in members('possible').values())
sub = {k: len(v) for k, v in members('clear').items()}
forms = [r for r in rows if r['ctx_fix_applies'] == 'is-a-form-of-the-fix']
md = '''# The CTX check as a temporal fix: datetime stamps plus turn and tick data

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

**Size.** %d rows are clear members, %d are possible members, and %d countermeasure rows are forms of the fix itself (%s). The clear members split as: stale-fact %d, lost-constraint %d, erosion-drift %d, ordering-desync %d. Of the 1,188 catalog rows, 1,106 are failure-type rows; the other rows are countermeasures, steps, principles and one open question.

- **Clear**: the row's own description names the mechanism (stale, outdated, out of order, dropped from context, not persisted across turns, eroded across turns), so one of C1 to C5 is the check for it. Title-only rows are never clear.
- **Possible**: time, turn or order is a plausible dimension but the row does not say so, or the stamp helps to detect it while the cause is elsewhere (hardware clocks, load, domain engineering, memory algorithms). Title-only rows with a temporal word in the title are listed here and marked.

### Clear members
%s

### Possible members
%s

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
''' % (nc, npos, len(forms), ', '.join(r['id'] for r in forms), sub['stale-fact'], sub['lost-constraint'], sub['erosion-drift'], sub['ordering-desync'], lst('clear'), lst('possible'))
open(OUT, 'w', encoding='utf-8').write(md)
print(nc, npos, len(forms))
