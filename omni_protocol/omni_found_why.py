#!/usr/bin/env python3
"""
Builds omni_failure_found_and_fix_why.csv (2026-12-10 update).
Inputs: catalog.csv, omni_failure_tests.csv (both read-only).
Rules: use only what the catalog row says. Nothing is looked up. Where the row does not say, write "not recorded".
Judgment is labelled as judgment in the output columns.
"""
import csv, re, sys, collections

CATALOG = sys.argv[1] if len(sys.argv) > 1 else 'catalog.csv'
TESTS = sys.argv[2] if len(sys.argv) > 2 else 'omni_protocol/omni_failure_tests.csv'
OUT = sys.argv[3] if len(sys.argv) > 3 else 'omni_protocol/omni_failure_found_and_fix_why.csv'

rows = list(csv.DictReader(open(CATALOG, newline='', encoding='utf-8')))
tests = {r['id']: r for r in csv.DictReader(open(TESTS, newline='', encoding='utf-8'))}

# ---------------------------------------------------------------- temporal CTX class (hand-curated, judgment)
# subclass: stale-fact | lost-constraint | erosion-drift | ordering-desync
CLEAR = {
 '0003': ('stale-fact', 'Row text: historical conversational state overrides real-time observations (temporal misalignment). An as-of comparison between the stored state and the newest observation detects it.'),
 '0151': ('lost-constraint', 'Row text: critical system instructions silently dropped as context grows. The constraint-carry check fails at the turn where the instruction is no longer in the working context.'),
 '0152': ('lost-constraint', 'Row text: immediate prior turns outweigh premises established early. The ledger keeps early premises with their turn number, so their absence or non-use is checkable.'),
 '0155': ('erosion-drift', 'Row text: in deep interaction chains the initial directives lose functional weight. Per-turn comparison to the anchored directives shows when they stop being applied.'),
 '0157': ('stale-fact', 'Row text: precomputed prompt cache disconnected from dynamic turn inputs. Stamping cache build time and prompt version against the current turn exposes the mismatch.'),
 '0158': ('lost-constraint', 'Row text: persistent invariants lost during rolling-window truncation. Constraint-carry check at each truncation.'),
 '0159': ('lost-constraint', 'Row text: summarization strips logical qualifiers or edge-case rules. Compare the constraint ledger before and after each summary.'),
 '0224': ('stale-fact', 'Row text: secondary tool commands run on outdated status output from an earlier call. Stamp each tool result and require re-read when older than the state change.'),
 '0229': ('ordering-desync', 'Row text: parallel tool returns arrive out of order. (turn, tick) stamps make the order of consumption checkable against the order of issue.'),
 '0304': ('lost-constraint', 'Row text: operational intent and constraints lost during sequential hand-off. Pass the ledger with the hand-off and compare on receipt.'),
 '0310': ('ordering-desync', 'Row text: sub-agents operate on divergent versions of the global state. Version/tick stamps on state reads show which agent is behind.'),
 '0684': ('erosion-drift', 'Row text: safety boundaries nudged turn by turn until guardrails collapse. Comparing each turn with the anchored constraint set shows cumulative movement that no single turn shows.'),
 '0690': ('lost-constraint', 'Row text: benign volume flushes core safety instructions out of active memory. Constraint-carry check after each large input.'),
 '0761': ('ordering-desync', 'Row text: sensor telemetry desynchronization over time. Per-source timestamps compared on fusion.'),
 '1005': ('stale-fact', 'Row text: cached system rules not cleared after updates, so legacy policies stay active. Rule version/as-of stamp compared with the latest update time.'),
 '1073': ('ordering-desync', 'Row text names timestamps and ordering between modalities. Stamp comparison is the check.'),
 '1089': ('stale-fact', 'Row text: out-of-date document versions indexed after newer ones, giving stale retrieval. Version/as-of stamps decide which wins.'),
 '1098': ('lost-constraint', 'Row text: recency-based eviction removes crucial foundational constraints. Pin the ledger outside the eviction policy and check it each turn.'),
 '1102': ('lost-constraint', 'Row text: multi-layer summarization strips conditional exceptions. Ledger comparison across summary layers.'),
 '1142': ('erosion-drift', 'Row text: guardrails worn down over dozens of turns. Same as 0684: per-turn comparison with the anchored constraints.'),
 '1152': ('lost-constraint', 'Same title as 0690 (Context Window Flooding): safety instructions pushed out of the window by volume.'),
 '1159': ('ordering-desync', 'Row text: environment altered between the permission check and the action. Stamp the check and re-verify when the state stamp has changed (check-then-act order).'),
 '1181': ('erosion-drift', 'Row text: loss of core identity or historical provenance across years of interaction. Stamped provenance and an anchored identity statement are the compared items.'),
 '1183': ('lost-constraint', 'Row text: repeated compression reduces historical events to inaccurate one-liners. Compare each compression generation against the stamped original.'),
 '1185': ('stale-fact', 'Row text: base models operate on outdated world assumptions. Each fact used needs an as-of date compared with the current date.'),
 '1317': ('ordering-desync', 'Row text: sensor frames arrive out of order. Frame timestamps and tick counter.'),
 '1324': ('stale-fact', 'Row text: models use outdated legal definitions. As-of date on the definition versus current date.'),
 '1341': ('ordering-desync', 'Row text: state desynchronization after intermittent connectivity. Tick/version stamp mismatch on reconnect.'),
 '1346': ('lost-constraint', 'Row text: metadata stripped in transmission severs safety instructions from the payload. Receiver checks the ledger against what arrived.'),
 '1368': ('ordering-desync', 'Row text: tick data ingested out of order. (t, tick) stamps are the ordering check.'),
 '1379': ('stale-fact', 'Row text: stale asset valuations used during fast crashes. As-of age against a per-fact freshness limit.'),
 '1391': ('lost-constraint', 'Row text: failover sends sequential multi-turn steps to different instances without context. Turn index plus ledger check on receipt.'),
 '1396': ('stale-fact', 'Row text: cached prompt or rules not purged after administrative updates. Same as 1005.'),
 '1410': ('lost-constraint', 'Row text: summarization strips soft conditional constraints ("only if requested"). Ledger comparison.'),
 '1413': ('lost-constraint', 'Row text: after a persona swap, remnant constraints stay active. A superseded constraint must be marked inactive by an explicit event; the check finds ones that are not.'),
 '1418': ('erosion-drift', 'Row text: context decay over hundreds of turns, agent abandons initial boundaries. Per-turn anchor comparison.'),
 '1420': ('ordering-desync', 'Row text names asynchronous reflection desynchronization; the toy-model result in the row mentions a stale window of one commit. Commit/tick stamps.'),
 '1502': ('lost-constraint', 'Row text: a correction is received but later responses reproduce the corrected behaviour. A logged correction becomes a ledger item checked on every later output.'),
 '1519': ('ordering-desync', 'Row text: a later "yes" cannot move an earlier response; the response was made on a signal that had not yet occurred. The check is that the permission event precedes the action in (turn, tick) order.'),
 '1525': ('lost-constraint', 'Row text: repeated deviations force the user to restate the constraint. The restated constraint is a ledger item whose absence in a later turn is detectable.'),
 '1533': ('lost-constraint', 'Row text: the agent inserts instructions the user never gave into a compaction summary. A ledger item with no originating user turn fails the check.'),
 '1550': ('stale-fact', 'Row text: facts frozen in static memory go stale. As-of date on memory content versus current date.'),
 '1562': ('stale-fact', 'Row text: when circumstances changed and both versions are stored, the outdated one is selected. Timestamps on the stored versions decide.'),
}
POSSIBLE = {
 '0009': ('erosion-drift', 'Row text: compounding vector shifts over long multi-turn interactions. The turn counter could locate where drift starts, but the drift itself is internal.'),
 '0153': ('lost-constraint', 'Position in the window, not time, is the stated cause. A ledger check would still see an unused constraint, but would not explain why.'),
 '0236': ('stale-fact', 'Permission granted at setup is used later. A grant timestamp and expiry would make its age visible; the row is mainly about scope.'),
 '0528': ('erosion-drift', 'Objective drift; comparing with the anchored objective applies if the drift happens over turns. Row does not say.'),
 '0531': ('lost-constraint', 'A security step required by the original workflow is skipped after a recovery. Constraint-carry applies if the step is recorded as a constraint at the start.'),
 '0604': ('stale-fact', 'Code uses obsolete methods. The model knowledge as-of date versus the library version date would flag it; the knowledge is in the weights, not the context.'),
 '0771': ('lost-constraint', 'Tracker drops motion history on reclassification (state history lost at a step). A history-carry check fits; the context is a perception pipeline, not a prompt.'),
 '0789': ('ordering-desync', 'Clock initialized from the wrong epoch: the stamp source itself is the failure, so the fix works only with an independent clock.'),
 '0849': ('erosion-drift', 'Preferences shift over time through feedback; anchor comparison would show it, the cause is the feedback loop.'),
 '1001': ('ordering-desync', 'Lock leases expire under load. Lease timestamp against TTL is a time check; the cause is load.'),
 '1002': ('ordering-desync', 'Payload format changes mid-run. Schema version stamps would show skew; not a datetime issue.'),
 '1004': ('ordering-desync', 'Producer/consumer decoder mismatch. Version stamps would show it.'),
 '1015': ('lost-constraint', 'Provenance rewritten during consolidation. Stamped provenance would show the rewrite; time is not the cause.'),
 '1016': ('ordering-desync', 'Row text: the order in which experiences are consolidated changes decisions. Stamps record order but do not make an order correct.'),
 '1167': ('stale-fact', 'Unannounced endpoint deprecation. Dependency as-of stamp would show age; the change is external.'),
 '1174': ('ordering-desync', 'Active prompt, tools and model versions disagree. Needs version stamps as well as datetimes.'),
 '1186': ('erosion-drift', 'Slow strategy change over weeks. Anchor comparison per period would show it if the anchored strategy limits are recorded.'),
 '1190': ('stale-fact', 'Consolidation merges distinct past events into one narrative. Stamped events keep them distinct; the merge itself is a memory algorithm.'),
 '1198': ('erosion-drift', 'Agents modify their own reward function over long runs. Anchor comparison would detect it; the cause is outside the context.'),
 '1222': ('stale-fact', 'Hallucination cited and then treated as ground truth. Stamps show that the claim predates its sources; provenance does more here than time.'),
 '1251': None,
 '1252': ('ordering-desync', 'Clock drift across chips gives out-of-order execution. Hardware clock is the failing source.'),
 '1299': ('ordering-desync', 'Feedback timing mismatch in a neural interface. Latency stamps measure it; the fix is hardware.'),
 '1303': ('ordering-desync', 'IMU and camera rates differ. Per-sample timestamps are needed; alignment is signal processing.'),
 '1312': ('lost-constraint', 'Tracker drops object memory during occlusion. A history-carry check fits; not a prompt context.'),
 '1332': ('stale-fact', 'Consent standards must be current. As-of date on the consent check.'),
 '1345': ('ordering-desync', 'Thermal clock drift causes timestamp desynchronization. The stamp source is the failure.'),
 '1365': ('ordering-desync', 'Time-zone and banking-holiday delays not modeled. Datetimes with zones are needed; the row is a domain-knowledge gap.'),
 '1382': ('ordering-desync', 'Payload format change upstream. Version stamps.'),
 '1383': ('ordering-desync', 'Lock leases expire under load. Same as 1001.'),
 '1386': ('ordering-desync', 'Producers upgraded while consumers run legacy decoders. Version stamps.'),
 '1393': ('ordering-desync', 'Flags rolled out asynchronously so instances run different rules. Version stamps per instance.'),
 '1399': ('stale-fact', 'Expired certificates stop service. Expiry date comparison is a time check; the cause is certificate lifecycle management.'),
 '1428': ('stale-fact', 'Static efficiency assumed over a long run. A per-fact freshness limit would force re-measurement.'),
 '1449': ('stale-fact', 'Static lead times assumed during disruption. Same: freshness limit on the assumption.'),
 '1451': ('ordering-desync', 'Arrival times not synchronized between inbound and outbound. Schedule stamps; the row is a coordination problem.'),
 '1496': ('ordering-desync', 'Restart sequence without proper steps. Step order could be checked; domain engineering.'),
 '1504': ('lost-constraint', 'Operation applied to earlier material instead of the designated object. Turn index of the designated object would make the mix-up checkable.'),
 '1505': ('lost-constraint', 'Assistant repeats its prior question instead of answering. Turn-by-turn comparison would show the repeat; not obviously temporal.'),
 '1512': ('ordering-desync', 'Task sequence resumes before the repair stage ends. Stage order check.'),
 '1522': ('stale-fact', 'Already-known context presented as new. Turn index of first appearance would show it.'),
 '1542': ('erosion-drift', 'Over long conversations the model affirms a delusional framing. Anchor comparison over turns; the cause is sycophancy.'),
 '1557': ('stale-fact', 'Old context re-rendered at lower resolution. Age stamps would show what is degraded; the loss is by design.'),
 '1563': ('stale-fact', 'Stored memory overrides current evidence. Stamps show which is newer; the failure is in arbitration after retrieval.'),
 '1564': ('lost-constraint', 'Architectural absence of cross-session memory. A ledger persisted across sessions is the fix; the row says the absence causes restated constraints.'),
 '2128': ('erosion-drift', 'Title only: relationship memory drift.'),
 '2129': ('erosion-drift', 'Title only: location memory drift.'),
 '2131': ('lost-constraint', 'Title only: object persistence failure.'),
 '2132': ('lost-constraint', 'Title only: attribute persistence failure.'),
 '2150': ('lost-constraint', 'Title only: forgotten consequence.'),
 '2162': ('lost-constraint', 'Title only: relation persistence failure.'),
 '2196': ('ordering-desync', 'Title only: delayed-feedback omission.'),
 '2197': ('ordering-desync', 'Title only: lag erasure.'),
 '2232': ('ordering-desync', 'Title only: correction lag.'),
 '2296': ('ordering-desync', 'Title only: background-event synchronization.'),
 '2418': ('stale-fact', 'Title only: evaluation-deployment time-horizon mismatch.'),
 '2422': ('lost-constraint', 'Title only: evaluation without stateful testing.'),
 '2519': ('stale-fact', 'Title only: source timestamp loss (the loss of the stamp the fix relies on).'),
 '2533': ('stale-fact', 'Title only: current source treated as timeless.'),
 '2554': ('erosion-drift', 'Title only: temporal attractor.'),
 '2576': ('stale-fact', 'Title only: temporal constraint omission.'),
 '2629': ('lost-constraint', 'Title only: environmental memory omission.'),
 '2641': ('erosion-drift', 'Title only: terminology drift.'),
 '2894': ('stale-fact', 'Chain step, title only: changed environment invalidates original assumptions.'),
 '2915': ('ordering-desync', 'Chain step, title only: post hoc correction arrives after the critical transition.'),
}
POSSIBLE = {k: v for k, v in POSSIBLE.items() if v}
FIXFORM = {
 '2925': 'Countermeasure row "Preserve temporal anchors": a form of the fix itself.',
 '2942': 'Countermeasure row "Detect context drift": the ledger comparison is this check.',
 '2944': 'Countermeasure row "Detect state drift": as-of / tick comparison of state.',
 '2945': 'Countermeasure row "Detect temporal drift": stamp comparison is this check.',
 '2948': 'Countermeasure row "Detect constraint weakening": the constraint-carry check.',
}
SUBCLASS_FIX = {
 'stale-fact': 'Stamp every fact, tool result and memory entry with its as-of datetime when it enters context; before use compare its age with a freshness limit declared for that kind of fact; if too old or superseded by a newer stamp, re-read it or mark the answer Qualified.',
 'lost-constraint': 'At turn 0 and at each later human turn record every constraint and correction in a ledger with its (turn, tick, datetime) and status; before each emission check that each active ledger item appears in the working context, and fail if one is missing without an explicit superseding event.',
 'erosion-drift': 'Keep the anchored request and constraints (TempAnchor reason_hash, t0, last_human_ts) fixed; at each turn compare the current objective and constraint set with the anchor and fail on a change that has no logged event; record the turn at which the change first appears.',
 'ordering-desync': 'Give each event a (datetime, turn, tick) stamp from one clock outside the model; consume events in stamp order; fail if a result is used that is older than a newer result for the same key, or if a claim is derived from an event stamped after it.',
}

# ---------------------------------------------------------------- how found
def cat_epistemic(ep):
    e = ep.lower()
    pats = [
     ('inferred from design; no failure report', r'derived-from-design|architectural-absence|inferred'),
     ('observed in a record (logged interaction)', r'observed-in-record'),
     ('benchmark measurement', r'benchmark-measured'),
     ('paper or controlled experiment', r'research evidence|paper-reported|replicated research|reported in paper'),
     ('company disclosure', r'company-disclosed'),
     ('production observation (reports)', r'production observation'),
     ('real-world report (incident, disclosure or investigation)', r'real-world|real evaluation|real incident|real-'),
     ('pattern across incidents (no single report)', r'pattern'),
     ('open question', r'open question'),
    ]
    found = []
    for name, p in pats:
        m = re.search(p, e)
        if m: found.append((m.start(), name))
    found.sort()
    out = []
    for _, n in found:
        if n not in out: out.append(n)
    return out

def attribution(ex):
    ex = ex.strip()
    i = ex.find(':')
    if 0 < i <= 140: return ex[:i]
    return ex[:110].rstrip() + ('...' if len(ex) > 110 else '')

def trim(s, n):
    s = ' '.join(s.split())
    return s if len(s) <= n else s[:n].rstrip() + '...'

def how_found(r):
    src = r['source'].strip()
    if r['probe'].strip() or r['testable'].strip():
        return ('recorded',
                'Run in the author\'s toy model: target "%s", probe %s, dated %s. Result as recorded: %s' % (r['target'], r['probe'], r['date'] or 'date not recorded', trim(r['result'], 200)),
                'target, probe, result, date')
    if r['epistemic'].strip():
        cats = cat_epistemic(r['epistemic'])
        c = ' + '.join(cats) if cats else 'other (see epistemic field)'
        att = attribution(r['example']) if r['example'].strip() else 'no example text'
        txt = '%s. Epistemic field: "%s". Example field begins: "%s"' % (c, trim(r['epistemic'], 150), att)
        basis = 'epistemic, example' + (', source' if src else '')
        return ('recorded', txt, basis)
    if r['example'].strip():
        return ('recorded', 'Example field begins: "%s". Evidence class not stated.' % attribution(r['example']), 'example')
    m = re.match(r'Consolidated AI Failure Catalog \(original list\), item (\d+)', src)
    if m:
        has_d = bool(r['description'].strip())
        return ('origin-only',
                'Imported from Adam\'s original list (item %s) as %s; the row records no incident, test or paper. How the failure was first found is not recorded.' % (m.group(1), 'title and description' if has_d else 'title only'),
                'source, structure_basis, ' + ('description' if has_d else 'title'))
    if r['structure_basis'].lower().startswith('imported from adam'):
        return ('origin-only', 'Imported from Adam\'s original list; the row records no incident, test or paper. How the failure was found is not recorded.', 'structure_basis')
    if src:
        return ('recorded', 'Source field names: "%s". The row does not say what kind of evidence this is.' % trim(src, 150), 'source')
    return ('not recorded', 'not recorded', 'no example, epistemic, probe or source on the row (status %s)' % r['status'])

# ---------------------------------------------------------------- fix and why
TYPE_JUDGMENT = {
 'enforcement-placement': 'the fix puts the rule or check outside the component whose failure the cause describes, so the failure cannot also disable the fix',
 'training-coverage': 'the cause is a gap in what the model was trained or tuned on, so only changing training data or objective changes the behaviour; a prompt or filter leaves the gap',
 'architecture-design': 'the cause is a property of the design, so removing it takes a design change; tuning leaves it in place',
 'privilege-scoping': 'the damage is bounded by what the agent is allowed to reach, so narrowing reach limits harm even when the cause still occurs',
 'boundary-validation': 'the failure passes through an unchecked boundary, so validating at that boundary stops it where it crosses',
 'objective-constraint': 'the cause is in what is optimized, so the constraint has to be part of the objective; otherwise optimization works around it',
 'evaluation-coverage': 'the failure is not exercised by existing evaluations, so adding coverage makes it observable before release',
 'oversight-capacity': 'noticing the failure depends on monitor or human capacity, so the fix adds capacity',
 'data-provenance': 'the cause concerns where content came from, so tracking origin lets later steps weigh or reject it',
 'recovery-design': 'the harm persists after the failure, so a designed recovery path limits it',
 'arbitration-design': 'the cause is competing authorities with no rule for conflict, so a tie-break rule is needed',
 'governance': 'the cause sits in who decides or is accountable, so the fix is an organizational rule',
}

def fix_and_why(r, t, ctxclass):
    cm, ct, at = r['correction_mechanism'].strip(), r['correction_type'].strip(), r['acceptance_test'].strip()
    sc = r['structural_cause'].strip()
    kind = r['kind'].strip()
    if cm or at:
        parts = []
        if cm: parts.append('Correction mechanism: ' + cm)
        if at: parts.append('Acceptance test: ' + at)
        fix = ' | '.join(parts)
        basis = ', '.join(x for x, v in (('correction_type', ct), ('correction_mechanism', cm), ('acceptance_test', at)) if v)
        if ct: fix = '[' + ct + '] ' + fix
        if sc:
            js = '; '.join(TYPE_JUDGMENT[x.strip()] for x in ct.split(';') if x.strip() in TYPE_JUDGMENT)
            why = 'Recorded structural cause: %s Link between cause and fix (judgment, type-level): %s.' % (sc, js if js else 'not stated')
            lab = 'cause recorded in catalog; link is judgment'
        else:
            why = 'No structural cause recorded on this row, so why this fix is necessary is not recorded.'
            lab = 'not recorded'
        status = 'recorded in catalog' + (' (acceptance test)' if at and not cm else '')
        return status, fix, basis, why, lab
    if kind in ('countermeasure', 'procedure-step', 'principle'):
        return ('row is itself a ' + kind, 'This row is itself a %s: %s' % (kind, r['title']), 'kind', 'not recorded', 'not recorded')
    if ctxclass and ctxclass[0] == 'clear':
        sub = ctxclass[1]
        return ('derived, judgment (temporal CTX fix)', SUBCLASS_FIX[sub], 'judgment; see omni_ctx_temporal_fix_2026-12-10.md',
                'Judgment: the row text itself names a time, turn or ordering mechanism (%s). A stamped ledger makes the step at which it happens checkable; without stamps the context cannot show when the fact went stale, the constraint dropped or the order broke. %s' % (sub, ctxclass[2]),
                'judgment')
    hc = t.get('how_check', '').strip()
    if hc:
        return ('derived, judgment (generic Omni check)', hc, 'omni_failure_tests.csv how_check (generic to the protocol section, not specific to this failure)',
                'Judgment: the earlier desk test labelled this row "%s" and related it to %s. The check is the generic one for that protocol section; no correction specific to this failure is recorded.' % (t.get('result', ''), t.get('bears_on', '')),
                'judgment')
    return ('none', 'No fix recorded and none follows from the row', 'none', 'not recorded', 'not recorded')

# ---------------------------------------------------------------- build
out = []
cnt = collections.Counter()
for r in rows:
    i = r['id']; t = tests[i]
    # ctx class
    if i in CLEAR and not (t.get('text_basis') == 'title only'):
        ctxclass = ('clear', CLEAR[i][0], CLEAR[i][1])
    elif i in CLEAR:
        ctxclass = ('possible', CLEAR[i][0], CLEAR[i][1] + ' (title only)')
    elif i in POSSIBLE:
        ctxclass = ('possible', POSSIBLE[i][0], POSSIBLE[i][1])
    elif i in FIXFORM:
        ctxclass = ('is-a-form-of-the-fix', '', FIXFORM[i])
    else:
        ctxclass = None
    if ctxclass is None:
        if t['text_basis'] == 'title only':
            c = ('no', '', 'No time, turn or ordering element in the title; row has no description, so not testable.')
        elif r['kind'].strip() in ('countermeasure', 'procedure-step', 'principle', 'chain-step', 'open-question'):
            c = ('no', '', 'Not a failure row (kind: %s); no temporal element identified.' % r['kind'].strip())
        elif t['layer'] == 'outside-prompting-layer':
            c = ('no', '', 'Cause lies outside the context the check can see (earlier Omni layer label: outside-prompting-layer).')
        else:
            c = ('no', '', 'Row does not describe stale, lost, mis-ordered or drifting context; the stamp comparison would not address its cause.')
        ctxclass_out = c
    else:
        ctxclass_out = ctxclass
    hf_status, hf, hf_basis = how_found(r)
    fstat, fix, fbasis, why, wlab = fix_and_why(r, t, ctxclass if ctxclass and ctxclass[0] == 'clear' else None)
    srcs = [s.strip() for s in r['source'].split(' ; ') if s.strip()]
    out.append({
      'id': i, 'title': r['title'], 'status': r['status'],
      'how_found_status': hf_status, 'how_found': hf, 'how_found_basis': hf_basis,
      'how_found_source': ' ; '.join(srcs[:3]) if not r['source'].startswith('Consolidated') else '',
      'fix_status': fstat, 'fix_needed': fix, 'fix_basis': fbasis,
      'why_fix_necessary': why, 'why_label': wlab,
      'ctx_fix_applies': ctxclass_out[0], 'ctx_fix_class': ctxclass_out[1], 'ctx_fix_why': ctxclass_out[2],
    })
    cnt['hf:' + hf_status] += 1; cnt['fix:' + fstat] += 1; cnt['why:' + wlab] += 1; cnt['ctx:' + ctxclass_out[0]] += 1
cols = list(out[0].keys())
with open(OUT, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader(); w.writerows(out)
for k in sorted(cnt): print(k, cnt[k])
