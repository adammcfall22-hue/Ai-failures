#!/usr/bin/env python3
"""Build the derived, ready-to-ingest dataset in dataset/.

Read-only with respect to catalog.csv, domain files and the assessment.
Run from the repository root after the other builds:

    python3 -B build_dataset.py

Dataset text files are UTF-8 without BOM and use LF line endings.
"""
import csv, io, json, os, re, sys, collections as C
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'dataset')
LINK_URLS = os.environ.get(
    'LINK_CHECK_URLS',
    '/workspace/failure-catalog/link_check_2026-12-30/urls.csv',
)

sys.path.insert(0, HERE)
from catalog_reader_lib import REPO_URL_RE

NARRATIVE_FIELDS = [
    'description', 'example', 'provenance_notes', 'epistemic', 'acceptance_test',
    'probe', 'result', 'target', 'structural_cause', 'correction_mechanism',
    'structure_basis', 'source',
]

EPISTEMIC_CLASSES = [
    'real-world', 'paper-reported', 'benchmark-measured', 'company-disclosed',
    'observed-in-record', 'derived-from-design', 'research-evidence',
    'local-probe', 'hypothesis', 'analogy', 'unknown',
]
CLASS_PATTERNS = [
    ('real-world', re.compile(r'real-world', re.I)),
    ('paper-reported', re.compile(r'paper-reported', re.I)),
    ('benchmark-measured', re.compile(r'benchmark-measured', re.I)),
    ('company-disclosed', re.compile(r'company-disclosed', re.I)),
    ('observed-in-record', re.compile(r'observed-in-record', re.I)),
    ('derived-from-design', re.compile(r'derived-from-design', re.I)),
    ('research-evidence', re.compile(r'research evidence', re.I)),
    ('local-probe', re.compile(r'local probe|measured-in-own-test|own experiment', re.I)),
]
STATUS_RANK = {'judged': 3, 'range-judged': 2, 'proposed': 1, 'unreviewed': 0, 'not-applicable': 0}
ISO_DATE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
CTRL = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]')
WS = re.compile(r'\s+')

FAILURE_FIELDS = [
    'id', 'title', 'section', 'domain_numeral', 'domain_name', 'kind', 'status', 'is_ai',
    'tags', 'locus', 'generator', 'testable', 'epistemic_class', 'weak_flag',
    'n_external_urls', 'n_internal_urls', 'source_status', 'source_checked',
    'evidence_level', 'local_trials', 'local_failures', 'local_evidence_ref',
    'date', 'date_raw', 'cluster_ids', 'is_cluster_representative', 'exact_duplicate_of',
    'in_core_catalog', 'correction_types', 'structural_cause_layers', 'summary',
]


def read_csv(path):
    with open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def compact(s):
    if s is None:
        return ''
    s = CTRL.sub('', s)
    return WS.sub(' ', s).strip()


def extract_urls(s):
    """Same extractor as the 2026-12-30 link check, so URLs join to urls.csv."""
    result = []
    for m in re.finditer(r'https?://[^\s<>"\x27;|\]]+', s or '', re.I):
        u = m.group(0)
        while u:
            last = u[-1]
            if last in '.,!?:}':
                if u == 'https://en.wikipedia.org/wiki/Mata_v._Avianca,_Inc.':
                    break
                u = u[:-1]
            elif last == ')' and u.count(')') > u.count('('):
                u = u[:-1]
            else:
                break
        if u and u not in result:
            result.append(u)
    return result


def epistemic_class(row):
    text = row['epistemic']
    best = None
    for name, pat in CLASS_PATTERNS:
        m = pat.search(text)
        if m and (best is None or m.start() < best[0]):
            best = (m.start(), name)
    if best:
        return best[1]
    if row['status'] == 'unreviewed':
        return 'hypothesis'
    if row['is_ai'] == 'no-analogy':
        return 'analogy'
    return 'unknown'


def summary_of(description):
    text = compact(description)
    if not text:
        return ''
    parts = re.split(r'(?<=[.!?])\s+', text)
    chosen = ''
    for part in parts:
        candidate = part if not chosen else chosen + ' ' + part
        if len(candidate) <= 300:
            chosen = candidate
        else:
            break
    if chosen:
        return chosen
    cut = text[:299]
    if ' ' in cut:
        cut = cut.rsplit(' ', 1)[0]
    return cut.rstrip(' .,;:') + '…'


def split_tags(tag):
    tag = compact(tag)
    if not tag:
        return []
    return [p.strip() for p in tag.split(';') if p.strip()]


def split_types(value):
    value = compact(value)
    if not value:
        return []
    return [p.strip() for p in value.split(';') if p.strip()]


def cause_layers(value):
    m = re.match(r'^\[([^\]]+)\]', value.strip())
    if not m:
        return []
    return [p.strip() for p in m.group(1).split('/') if p.strip()]


def csv_cell(value):
    if value is None:
        return ''
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, list):
        return '|'.join(value)
    return str(value)


def write_csv(path, fields, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator='\n', extrasaction='raise')
        w.writeheader()
        for row in rows:
            w.writerow({k: csv_cell(row.get(k)) for k in fields})


def write_jsonl(path, rows):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + '\n')


def json_ready(row, list_fields, bool_fields, int_fields):
    out = {}
    for k, v in row.items():
        if k in list_fields:
            out[k] = list(v)
        elif k in bool_fields:
            out[k] = None if v is None else bool(v)
        elif k in int_fields:
            out[k] = None if v is None or v == '' else int(v)
        elif v == '' or v is None:
            out[k] = None
        else:
            out[k] = v
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    catalog = read_csv(os.path.join(HERE, 'catalog.csv'))
    domains = {d['id']: d for d in read_csv(os.path.join(HERE, 'domain_index.csv'))}
    clusters = read_csv(os.path.join(HERE, 'duplicate_clusters.csv'))
    core_ids = {r['id'] for r in read_csv(os.path.join(HERE, 'views', 'core_catalog.csv'))}
    link = {}
    if os.path.exists(LINK_URLS):
        link = {u['url']: u for u in read_csv(LINK_URLS)}
    by_id = {r['id']: r for r in catalog}
    ids = [r['id'] for r in catalog]

    # Cluster membership and connected components. Near-duplicates stay distinct.
    member_clusters = C.defaultdict(list)
    canonical = {}
    cluster_members = {}
    for c in clusters:
        cid = c['cluster_id'].strip()
        members = [m.strip() for m in c['member_ids'].split(';') if m.strip()]
        canonical[cid] = c['canonical_id'].strip()
        cluster_members[cid] = members
        for m in members:
            if cid not in member_clusters[m]:
                member_clusters[m].append(cid)

    parent = {}
    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra
    for members in cluster_members.values():
        for m in members[1:]:
            union(members[0], m)
    components = C.defaultdict(list)
    for m in list(parent):
        components[find(m)].append(m)

    component_rep = {}
    for members in components.values():
        canonicals = []
        for m in members:
            if any(canonical[cid] == m for cid in member_clusters[m]):
                canonicals.append(m)
        pool = canonicals or members
        pool = sorted(pool, key=lambda i: (-STATUS_RANK.get(by_id[i]['status'], 0), i))
        rep = pool[0]
        for m in members:
            component_rep[m] = rep

    # Byte-identical content copies, excluding id. None expected.
    content_groups = C.defaultdict(list)
    content_fields = [k for k in catalog[0] if k != 'id']
    for r in catalog:
        content_groups[tuple(r[k] for k in content_fields)].append(r['id'])
    exact_of = {}
    exact_groups = 0
    for group in content_groups.values():
        if len(group) > 1:
            exact_groups += 1
            keep = sorted(group)[0]
            for other in sorted(group)[1:]:
                exact_of[other] = keep

    failures = []
    for r in catalog:
        urls = extract_urls(r['source'])
        external = [u for u in urls if not REPO_URL_RE.search(u)]
        internal = [u for u in urls if REPO_URL_RE.search(u)]
        date_raw = r['date']
        date_iso = date_raw if ISO_DATE.fullmatch(date_raw or '') else ''
        clustered = r['id'] in component_rep
        failures.append({
            'id': r['id'],
            'title': compact(r['title']),
            'section': compact(r['section']),
            'domain_numeral': domains[r['id']]['domain_numeral'],
            'domain_name': compact(domains[r['id']]['domain_name']),
            'kind': r['kind'],
            'status': r['status'],
            'is_ai': r['is_ai'],
            'tags': split_tags(r['tag']),
            'locus': compact(r['locus']),
            'generator': compact(r['generator']),
            'testable': True if r['testable'].strip().lower() == 'yes' else None,
            'epistemic_class': epistemic_class(r),
            'weak_flag': bool(re.search(r'\bWEAK\b', r['epistemic'])),
            'n_external_urls': len(external),
            'n_internal_urls': len(internal),
            'source_status': r['source_status'],
            'source_checked': r['source_checked'] if ISO_DATE.fullmatch(r['source_checked'] or '') else '',
            'evidence_level': r.get('evidence_level', ''),
            'local_trials': int(r['local_trials']) if (r.get('local_trials') or '').strip() else None,
            'local_failures': int(r['local_failures']) if (r.get('local_failures') or '').strip() else None,
            'local_evidence_ref': r.get('local_evidence_ref', ''),
            'date': date_iso,
            'date_raw': compact(date_raw) if date_raw and not date_iso else '',
            'cluster_ids': list(member_clusters.get(r['id'], [])),
            'is_cluster_representative': (not clustered) or component_rep[r['id']] == r['id'],
            'exact_duplicate_of': exact_of.get(r['id'], ''),
            'in_core_catalog': r['id'] in core_ids,
            'correction_types': split_types(r['correction_type']),
            'structural_cause_layers': cause_layers(r['structural_cause']),
            'summary': summary_of(r['description']),
        })

    list_fields = {'tags', 'cluster_ids', 'correction_types', 'structural_cause_layers'}
    bool_fields = {'testable', 'weak_flag', 'is_cluster_representative', 'in_core_catalog'}
    int_fields = {'n_external_urls', 'n_internal_urls', 'local_trials', 'local_failures'}

    write_csv(os.path.join(OUT, 'failures.csv'), FAILURE_FIELDS, failures)
    write_jsonl(os.path.join(OUT, 'failures.jsonl'), [
        json_ready(row, list_fields, bool_fields, int_fields) for row in failures
    ])

    parquet_written = False
    parquet_note = 'pyarrow is not installed; failures.parquet was not written.'
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
    except ImportError:
        try:
            sys.path.insert(0, '/tmp/pyarrow_pkg')
            import pyarrow as pa
            import pyarrow.parquet as pq
        except ImportError:
            pa = pq = None
    if pa is not None:
        table_rows = [json_ready(row, list_fields, bool_fields, int_fields) for row in failures]
        arrays = {}
        for k in FAILURE_FIELDS:
            vals = [row[k] for row in table_rows]
            if k in list_fields:
                arrays[k] = pa.array(vals, type=pa.list_(pa.string()))
            elif k in bool_fields:
                arrays[k] = pa.array(vals, type=pa.bool_())
            elif k in int_fields:
                arrays[k] = pa.array(vals, type=pa.int32())
            else:
                arrays[k] = pa.array(vals, type=pa.string())
        pq.write_table(pa.table(arrays), os.path.join(OUT, 'failures.parquet'))
        parquet_written = True
        parquet_note = f'failures.parquet written with pyarrow {pa.__version__}.'

    # Narratives: verbatim cells.
    narratives = []
    for r in catalog:
        for field in NARRATIVE_FIELDS:
            if r[field] != '':
                narratives.append({'id': r['id'], 'field': field, 'text': r[field]})
        if r['date'] and not ISO_DATE.fullmatch(r['date']):
            narratives.append({'id': r['id'], 'field': 'date', 'text': r['date']})
    narrative_fields = ['id', 'field', 'text']
    write_csv(os.path.join(OUT, 'narratives.csv'), narrative_fields, narratives)
    write_jsonl(os.path.join(OUT, 'narratives.jsonl'), narratives)

    # Sources.
    sources = []
    for r in catalog:
        urls = extract_urls(r['source'])
        for pos, u in enumerate(urls, 1):
            info = link.get(u, {})
            internal = bool(REPO_URL_RE.search(u))
            sources.append({
                'id': r['id'],
                'record_type': 'url',
                'position': pos,
                'url': u,
                'source_text': '',
                'is_internal': internal,
                'counts_as_external_evidence': (not internal),
                'http_status': info.get('http_status', ''),
                'classification': info.get('classification', ''),
                'final_url': info.get('final_url', ''),
                'checked_at': info.get('checked_at', ''),
            })
        residual = r['source']
        for u in sorted(urls, key=len, reverse=True):
            residual = residual.replace(u, '')
        if any(ch.isalnum() for ch in residual):
            sources.append({
                'id': r['id'],
                'record_type': 'source_text',
                'position': '',
                'url': '',
                'source_text': r['source'],
                'is_internal': '',
                'counts_as_external_evidence': False,
                'http_status': '',
                'classification': '',
                'final_url': '',
                'checked_at': '',
            })
    source_fields = [
        'id', 'record_type', 'position', 'url', 'source_text', 'is_internal',
        'counts_as_external_evidence', 'http_status', 'classification', 'final_url', 'checked_at',
    ]
    write_csv(os.path.join(OUT, 'sources.csv'), source_fields, sources)
    src_json = []
    for s in sources:
        item = dict(s)
        item['position'] = int(s['position']) if s['position'] != '' else None
        for k in ('url', 'source_text', 'http_status', 'classification', 'final_url', 'checked_at'):
            if item[k] == '':
                item[k] = None
        if item['is_internal'] == '':
            item['is_internal'] = None
        src_json.append(item)
    write_jsonl(os.path.join(OUT, 'sources.jsonl'), src_json)

    # Relations.
    relations = []
    dangling = 0
    for r in catalog:
        for rel in [p for p in r['related'].split(';') if p]:
            bad = rel not in by_id
            dangling += int(bad)
            relations.append({
                'edge_type': 'related',
                'id': r['id'],
                'related_id': rel,
                'cluster_id': '',
                'role': '',
                'dangling': bad,
            })
    for c in clusters:
        cid = c['cluster_id'].strip()
        for m in cluster_members[cid]:
            bad = m not in by_id
            dangling += int(bad)
            relations.append({
                'edge_type': 'cluster_member',
                'id': m,
                'related_id': '',
                'cluster_id': cid,
                'role': 'canonical' if canonical[cid] == m else 'member',
                'dangling': bad,
            })
    relation_fields = ['edge_type', 'id', 'related_id', 'cluster_id', 'role', 'dangling']
    write_csv(os.path.join(OUT, 'relations.csv'), relation_fields, relations)
    rel_json = []
    for e in relations:
        item = dict(e)
        for k in ('related_id', 'cluster_id', 'role'):
            if item[k] == '':
                item[k] = None
        rel_json.append(item)
    write_jsonl(os.path.join(OUT, 'relations.jsonl'), rel_json)

    ingest = [
        row for row in failures
        if row['is_ai'] == 'yes' and row['kind'] == 'failure' and row['is_cluster_representative']
    ]
    write_csv(os.path.join(OUT, 'ingest_default.csv'), FAILURE_FIELDS, ingest)
    write_jsonl(os.path.join(OUT, 'ingest_default.jsonl'), [
        json_ready(row, list_fields, bool_fields, int_fields) for row in ingest
    ])

    stats = {
        'rows': len(catalog),
        'failures': len(failures),
        'narratives': len(narratives),
        'sources': len(sources),
        'source_urls': sum(s['record_type'] == 'url' for s in sources),
        'source_text': sum(s['record_type'] == 'source_text' for s in sources),
        'relations': len(relations),
        'related_edges': sum(e['edge_type'] == 'related' for e in relations),
        'cluster_edges': sum(e['edge_type'] == 'cluster_member' for e in relations),
        'dangling': dangling,
        'ingest_default': len(ingest),
        'exact_duplicate_rows': len(exact_of),
        'exact_duplicate_groups': exact_groups,
        'epistemic_class': dict(C.Counter(r['epistemic_class'] for r in failures)),
        'parquet_written': parquet_written,
        'parquet_note': parquet_note,
        'components': len(components),
        'clustered_rows': len(component_rep),
        'ingest_status': dict(C.Counter(r['status'] for r in ingest)),
    }
    with open(os.path.join(OUT, '_build_stats.json'), 'w', encoding='utf-8') as f:
        json.dump(stats, f, indent=2)
        f.write('\n')
    print(json.dumps(stats, indent=2))


if __name__ == '__main__':
    main()
