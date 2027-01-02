#!/usr/bin/env python3
"""Validate dataset/ against catalog.csv. Writes dataset/VALIDATION.md."""
import csv, json, os, sys, collections as C

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'dataset')
sys.path.insert(0, HERE)

results = []

def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    print(('PASS' if ok else 'FAIL'), name, detail)

def read_csv(path):
    with open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

def read_jsonl(path):
    rows = []
    with open(path, encoding='utf-8') as f:
        for i, line in enumerate(f, 1):
            rows.append(json.loads(line))
    return rows

catalog = read_csv(os.path.join(HERE, 'catalog.csv'))
by_id = {r['id']: r for r in catalog}
ids = [r['id'] for r in catalog]

failures = read_csv(os.path.join(OUT, 'failures.csv'))
failures_j = read_jsonl(os.path.join(OUT, 'failures.jsonl'))
narr = read_csv(os.path.join(OUT, 'narratives.csv'))
narr_j = read_jsonl(os.path.join(OUT, 'narratives.jsonl'))
sources = read_csv(os.path.join(OUT, 'sources.csv'))
sources_j = read_jsonl(os.path.join(OUT, 'sources.jsonl'))
relations = read_csv(os.path.join(OUT, 'relations.csv'))
relations_j = read_jsonl(os.path.join(OUT, 'relations.jsonl'))
ingest = read_csv(os.path.join(OUT, 'ingest_default.csv'))
ingest_j = read_jsonl(os.path.join(OUT, 'ingest_default.jsonl'))

check('failures.csv row count', len(failures) == len(catalog) == 1339, str(len(failures)))
check('failures ids unique', len({r['id'] for r in failures}) == len(failures))
check('failures ids match catalog order', [r['id'] for r in failures] == ids)
check('failures.jsonl matches csv ids', [r['id'] for r in failures_j] == ids)
_bool_cols = ['testable', 'weak_flag', 'is_cluster_representative', 'in_core_catalog']
_bad_null = [f"{c}:{a['id']}" for a, b in zip(failures, failures_j) for c in _bool_cols
             if (a[c] == '') != (b[c] is None)]
check('boolean blanks in csv are null in jsonl (unknown is not false)', not _bad_null, ', '.join(_bad_null[:10]))

enums = {
    'status': {'unreviewed', 'proposed', 'range-judged', 'judged', 'not-applicable'},
    'kind': {'failure', 'hypothesis', 'meta-failure', 'chain-step', 'countermeasure', 'procedure-step', 'principle', 'open-question', 'absence-consequence'},
    'is_ai': {'yes', 'no-analogy', 'mixed'},
    'epistemic_class': {'real-world', 'paper-reported', 'benchmark-measured', 'company-disclosed', 'observed-in-record', 'derived-from-design', 'research-evidence', 'local-probe', 'hypothesis', 'analogy', 'unknown'},
    'source_status': {'', 'live', 'partial-blocked', 'unverified', 'partial-dead', 'dead', 'no_urls', 'partial'},
}
for col, allowed in enums.items():
    bad = sorted({r[col] for r in failures} - allowed)
    check(f'enum {col}', not bad, ', '.join(bad))


levels = {'judged', 'external', 'replicated', 'witnessed', 'none'}
bad = sorted({r.get('evidence_level', '') for r in failures} - levels)
check('enum evidence_level', not bad, ', '.join(bad))
bad_int = []
bad_order = []
for r in failures:
    for k in ('local_trials', 'local_failures'):
        v = r.get(k, '')
        if v != '' and not str(v).isdigit():
            bad_int.append(r['id'] + ':' + k)
    t, f_ = r.get('local_trials', ''), r.get('local_failures', '')
    if t != '' and f_ != '' and str(t).isdigit() and str(f_).isdigit() and int(f_) > int(t):
        bad_order.append(r['id'])
    if (t == '') != (f_ == ''):
        bad_order.append(r['id'] + ':one-blank')
check('local_trials and local_failures are integers or blank', not bad_int, ', '.join(bad_int[:10]))
check('local_failures <= local_trials', not bad_order, ', '.join(bad_order[:10]))
bad_j = []
for a, b in zip(failures, failures_j):
    for k in ('local_trials', 'local_failures'):
        if (a.get(k, '') == '') != (b.get(k) is None):
            bad_j.append(a['id'] + ':' + k)
check('blank local counts are null in jsonl', not bad_j, ', '.join(bad_j[:10]))

check('status carried unchanged', all(r['status'] == by_id[r['id']]['status'] for r in failures))
check('kind carried unchanged', all(r['kind'] == by_id[r['id']]['kind'] for r in failures))

# narratives round trip
fields = ['description', 'example', 'provenance_notes', 'epistemic', 'acceptance_test', 'probe', 'result', 'target', 'structural_cause', 'correction_mechanism', 'structure_basis', 'source']
nmap = {(r['id'], r['field']): r['text'] for r in narr}
mismatch = 0
for r in catalog:
    for f in fields:
        if nmap.get((r['id'], f), '') != r[f]:
            mismatch += 1
    if r['date'] and not __import__('re').fullmatch(r'\d{4}-\d{2}-\d{2}', r['date']):
        if nmap.get((r['id'], 'date'), '') != r['date']:
            mismatch += 1
check('narratives round-trip every stored cell', mismatch == 0, f'mismatches={mismatch}; narrative rows={len(narr)}')
check('narratives csv and jsonl agree', [(r['id'], r['field'], r['text']) for r in narr] == [(r['id'], r['field'], r['text']) for r in narr_j])

fids = {r['id'] for r in failures}
check('narratives FK', all(r['id'] in fids for r in narr))
check('sources FK', all(r['id'] in fids for r in sources))
check('relations FK', all(r['id'] in fids for r in relations))
check('related targets exist', all((r['related_id'] in fids) for r in relations if r['edge_type'] == 'related'))
check('ingest subset of failures', all(r['id'] in fids for r in ingest))
check('ingest rules', all(r['is_ai'] == 'yes' and r['kind'] == 'failure' and r['is_cluster_representative'] == 'true' for r in ingest))
check('ingest csv/jsonl count', len(ingest) == len(ingest_j), str(len(ingest)))
check('dangling flags consistent', all(r['dangling'] == 'false' for r in relations), f"dangling={sum(r['dangling']=='true' for r in relations)}")

# source urls join
link_path = '/workspace/failure-catalog/link_check_2026-12-30/urls.csv'
if os.path.exists(link_path):
    link = {u['url'] for u in read_csv(link_path)}
    missing = [r['url'] for r in sources if r['record_type'] == 'url' and r['url'] not in link]
    check('every source URL is in the link check', not missing, f'missing={len(missing)}')
check('internal URLs are not external evidence', all(r['counts_as_external_evidence'] == 'false' for r in sources if r['is_internal'] == 'true'))

# parse checks
for name in ['failures.csv', 'narratives.csv', 'sources.csv', 'relations.csv', 'ingest_default.csv']:
    rows = read_csv(os.path.join(OUT, name))
    check(f'csv parse {name}', len(rows) > 0, str(len(rows)))
for name in ['failures.jsonl', 'narratives.jsonl', 'sources.jsonl', 'relations.jsonl', 'ingest_default.jsonl']:
    rows = read_jsonl(os.path.join(OUT, name))
    check(f'jsonl parse {name}', len(rows) > 0, str(len(rows)))

try:
    import pandas as pd
    for name in ['failures.csv', 'narratives.csv', 'sources.csv', 'relations.csv', 'ingest_default.csv']:
        df = pd.read_csv(os.path.join(OUT, name), dtype=str, keep_default_na=False)
        check(f'pandas parse {name}', len(df) > 0, str(len(df)))
except ImportError:
    check('pandas available', False, 'pandas not installed')

pq = os.path.join(OUT, 'failures.parquet')
if os.path.exists(pq):
    try:
        import pyarrow.parquet as pqmod
    except ImportError:
        sys.path.insert(0, '/tmp/pyarrow_pkg')
        import pyarrow.parquet as pqmod
    t = pqmod.read_table(pq)
    check('parquet parse failures.parquet', t.num_rows == len(failures), str(t.num_rows))
else:
    check('parquet present', False, 'not written')

# line endings and BOM
for name in os.listdir(OUT):
    if name.endswith(('.csv', '.jsonl', '.md', '.json')):
        b = open(os.path.join(OUT, name), 'rb').read()
        check(f'format {name}', not b.startswith(b'\xef\xbb\xbf') and b'\r\n' not in b, 'UTF-8 no BOM, LF')

failed = [n for n, ok, _ in results if not ok]
lines = ['# Dataset validation', '', f'Checks: {len(results)}. Failed: {len(failed)}.', '']
for n, ok, detail in results:
    lines.append(f"- {'PASS' if ok else 'FAIL'}: {n}" + (f' ({detail})' if detail else ''))
lines.append('')
with open(os.path.join(OUT, 'VALIDATION.md'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join(lines))
print('failed', len(failed))
sys.exit(1 if failed else 0)
