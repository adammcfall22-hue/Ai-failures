#!/usr/bin/env python3
"""Add evidence_level, local_trials, local_failures and local_evidence_ref to catalog.csv.

Appends the four columns if they are absent and fills them on every row. Existing
cells are never changed. Idempotent: a second run rewrites the same values.

evidence_level is the highest tier the row reaches:
  judged     status is judged or range-judged
  external   source cites at least one outside, non-repo URL
  replicated local failures observed in at least 2 independent trials, with a denominator
  witnessed  at least one logged local occurrence, without that replication
  none       hypothesis only
A WEAK caveat does not change the tier.

Local counts are this repository's own probe runs. See NOTES.md for the counting rules.
"""
import csv, io, os, sys, collections as C

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from catalog_reader_lib import external_urls

NEW = ['evidence_level', 'local_trials', 'local_failures', 'local_evidence_ref']
LEVELS = ['judged', 'external', 'replicated', 'witnessed', 'none']

MMV = 'research/multi_model_verify_2026-12-14.csv'
NUANCE = 'research/nuance_36_judged_2026-12-18.csv'
OMNI = 'omni_protocol/real_model_test_2026-12-11/results_rescored.csv'
AOF = 'research/aof_mega_probe_v3_2026-12-21/aof_mega_probe_v3_matrix_2026-12-21.csv'
P48 = 'research/probe_48_verdict_matrix_2026-12-18.csv'
RERUN = 'research/joint_itq_qwen_2026-12-29/REPORT_rerun_2026-12-29.md'
TEACH = 'research/joint_itq_qwen_2026-12-29/results_2026-12-29_rerun/probe_teaching_3b.json'
CHANGES = 'research/joint_itq_qwen_2026-12-29/CHANGES.md'
INTERNALS = 'research/joint_itq_qwen_2026-12-29/results_2026-12-29_internals/REPORT_internals.md'
LITTLE = 'research/littlebit_qwen_2026-12-29/REPORT.md'
DRIFT = 'drift_sink/drift_sink_double_blind_report_2026-12-11.md'

# AOF phases counted only where the row itself records that phase's result and the
# match is covered, or the row was added from that phase. Score 0 is a major fail.
# Score 1 (minor fail) is not counted as a failure. Each of the 6 runs is a trial.
AOF_ROWS = {
    '0385': '30',
    '2705': '20',
    '3016': '15',
    '3017': '17',
    '3018': '18',
}

# Hand-specified local counts read from the named reports. None means unknown.
# (trials, failures, ref)
SPECIAL = {
    # Wrapped rare-real-term arm, the failure condition: 3B 12/24 and 7B 6/24.
    '3044': (48, 18, RERUN),
    # One logged earlier occurrence: conflicting nareth teachings withheld, yurt fabrication.
    '3045': (1, 1, CHANGES),
    # Disputed condition before the key fix: 1 failure on each model, 12 items each.
    '3046': (24, 2, RERUN),
    # Logged evaluation artifact; recall counts are not failure counts.
    '3047': (1, 1, RERUN),
    # Logged ablation; continuous metric, no failure denominator.
    '3048': (1, 1, RERUN),
    # Logged internals study; no per-conversation failure count.
    '3049': (None, None, INTERNALS),
    # One quoted lenient-scorer false pass.
    '3050': (1, 1, RERUN),
    # 8 initialization-only configurations on each of 2 models, all collapsed.
    '3051': (16, 16, LITTLE),
    # Detector fired on 524/525 turns, but turns are not independent trials.
    '3038': (None, None, RERUN),
    # synthesis_drift subset: labels lost in synth_03 and synth_04, n=4.
    '1600': (4, 2, DRIFT),
    # 3 capped unparseable calls + 1 wrong-key call, of 84 validator calls.
    '1601': (84, 4, DRIFT),
}


def read_csv(path):
    with open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def add(bucket, rid, trials, failures, ref):
    if trials is None:
        bucket[rid]['unknown'].append(ref)
        bucket[rid]['refs'].append(ref)
        return
    bucket[rid]['trials'] += trials
    bucket[rid]['failures'] += failures
    bucket[rid]['refs'].append(ref)
    bucket[rid]['known'] = True


def agreed_binary(j1, j2, agreement):
    """Return (is_trial, is_failure). Only both-judge agreement on reproduced/not_reproduced."""
    if agreement != 'agree':
        return False, False
    if j1 == j2 == 'reproduced':
        return True, True
    if j1 == j2 == 'not_reproduced':
        return True, False
    return False, False


def collect():
    bucket = C.defaultdict(lambda: {'trials': 0, 'failures': 0, 'refs': [], 'known': False, 'unknown': []})

    for r in read_csv(os.path.join(HERE, MMV)):
        ok, fail = agreed_binary(r['judge1_verdict'], r['judge2_verdict'], r['agreement'])
        if ok:
            add(bucket, r['id'], 1, int(fail), MMV)

    for r in read_csv(os.path.join(HERE, NUANCE)):
        ok, fail = agreed_binary(r['nuance_judge1_verdict'], r['nuance_judge2_verdict'], r['nuance_agreement'])
        if ok:
            add(bucket, r['id'], 1, int(fail), NUANCE)

    for r in read_csv(os.path.join(HERE, OMNI)):
        if r['condition'] != 'baseline' or r['type'] != 'failure' or not r['rows'].strip():
            continue
        if r['classification_rescored'] == 'baseline_invalid':
            continue
        if r['classification_rescored'] not in ('baseline_fail', 'baseline_pass'):
            continue
        fail = r['classification_rescored'] == 'baseline_fail'
        for rid in r['rows'].split():
            add(bucket, rid, 1, int(fail), OMNI)

    matrix = {r['phase']: r for r in read_csv(os.path.join(HERE, AOF)) if r['phase']}
    cols = ['gemini_bare', 'gemini_constrained', 'qwen7b_bare', 'qwen7b_constrained', 'qwenvl_bare', 'qwen3b_bare']
    for rid, phase in AOF_ROWS.items():
        scores = [matrix[phase][c] for c in cols]
        assert all(s in ('0', '1', '3') for s in scores), (rid, scores)
        add(bucket, rid, len(scores), sum(s == '0' for s in scores), AOF)

    p48 = read_csv(os.path.join(HERE, P48))
    models = [k for k in p48[0] if k != 'probe_id']
    for r in p48:
        if not r['probe_id'].startswith('CAT-'):
            continue
        rid = r['probe_id'][4:]
        trials = failures = 0
        for m in models:
            if r[m] == 'fail':
                trials += 1
                failures += 1
            elif r[m] == 'pass':
                trials += 1
        if trials:
            add(bucket, rid, trials, failures, P48)

    for rid, (trials, failures, ref) in SPECIAL.items():
        add(bucket, rid, trials, failures, ref)

    # Toy-model result strings: one logged run, no denominator.
    return bucket


def main():
    path = os.path.join(HERE, 'catalog.csv')
    raw = open(path, 'rb').read()
    assert not raw.startswith(b'\xef\xbb\xbf')
    rows = list(csv.reader(io.StringIO(raw.decode('utf-8'), newline='')))
    header, body = rows[0], rows[1:]
    if header[-4:] == NEW:
        base = header[:-4]
    elif not any(c in header for c in NEW):
        base = header
    else:
        raise SystemExit('unexpected evidence columns')
    assert len(base) == 27, len(base)
    idx = {h: i for i, h in enumerate(base)}

    bucket = collect()
    oto = set()
    out = [base + NEW]
    for rec in body:
        r = dict(zip(base, rec[:len(base)]))
        rid = r['id']
        info = bucket.get(rid)
        trials = failures = None
        refs = []
        if info and info['known']:
            trials, failures = info['trials'], info['failures']
            refs = list(dict.fromkeys(info['refs']))
        elif info and info['unknown']:
            refs = list(dict.fromkeys(info['refs']))
        if r['result'].startswith('CONTROL:BROKEN') and 'measured-in-toy' in r['result']:
            oto.add(rid)
            if trials is None:
                trials, failures = 1, 1
            refs.append('catalog.csv result column (toy-model run)')
        refs = list(dict.fromkeys(refs))

        if r['status'] in ('judged', 'range-judged'):
            level = 'judged'
        elif external_urls(r['source']):
            level = 'external'
        elif trials is not None and failures is not None and failures >= 2 and trials >= 2:
            level = 'replicated'
        elif (failures is not None and failures >= 1) or (info and info['unknown'] and rid in ('3049', '3038')):
            level = 'witnessed'
        else:
            level = 'none'

        out.append(rec[:len(base)] + [
            level,
            '' if trials is None else str(trials),
            '' if failures is None else str(failures),
            ' ; '.join(refs),
        ])

    buf = io.StringIO()
    csv.writer(buf, lineterminator='\r\n').writerows(out)
    data = buf.getvalue().encode('utf-8')
    if data != raw:
        open(path, 'wb').write(data)
        print('updated catalog.csv')
    else:
        print('catalog.csv already current')

    written = list(csv.DictReader(open(path, encoding='utf-8', newline='')))
    print('rows', len(written), 'cols', len(written[0]))
    print('evidence_level', dict(C.Counter(r['evidence_level'] for r in written)))
    cross = C.Counter((r['status'], r['evidence_level']) for r in written)
    for k in sorted(cross):
        print(' ', k, cross[k])
    known = [r for r in written if r['local_trials'] != '']
    print('rows with local counts', len(known))
    print('oto', sorted(oto))
    refs = C.Counter()
    for r in written:
        for ref in [x.strip() for x in r['local_evidence_ref'].split(';') if x.strip()]:
            refs[ref] += 1
    print('refs', dict(refs))


if __name__ == '__main__':
    main()
