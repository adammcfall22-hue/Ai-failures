"""Regenerate the saved views in views/ from catalog.csv and its sidecars.

Read-only with respect to catalog.csv, domain_index.csv and aliases.csv: this script
only writes files under views/. Run from the repository root:  python3 build_views.py
Definitions are documented in views/README.md.
"""
import os, json, collections as C
from catalog_reader_lib import (HERE, load, write_csv, evidence_class, external_urls,
                                repo_urls, KIND_CATEGORY, EVIDENCE_ORDER)

OUT = os.path.join(HERE, 'views')

FIELDS = ['id', 'domain_numeral', 'domain_name', 'title', 'status', 'kind', 'kind_category',
          'is_ai', 'evidence_class', 'external_url_count', 'source_checked', 'source_status', 'evidence_level', 'local_trials', 'local_failures', 'local_evidence_ref', 'epistemic', 'source']

REQ = {'countermeasure', 'procedure-step', 'principle'}
DEFN = {'chain-step', 'open-question', 'absence-consequence'}
HYP = {'hypothesis', 'meta-failure'}

VIEWS = [
    # (file stem, short label, predicate on (row, evidence_class))
    ('evidence_backed', 'Evidence-backed: source cites at least one external (non-repo) URL',
     lambda r, e: e == 'external-url'),
    ('evidence_backed_failures', 'Evidence-backed failure modes: evidence-backed AND kind = failure',
     lambda r, e: e == 'external-url' and r['kind'] == 'failure'),
    ('evidence_backed_other_kinds', 'Evidence-backed rows whose kind is not failure (requirements, chain steps, etc.)',
     lambda r, e: e == 'external-url' and r['kind'] != 'failure'),
    ('local_probe_backed', 'Local-probe-backed only: source points only to test runs in this repo; NOT external evidence',
     lambda r, e: e == 'local-probe-only'),
    ('no_external_url_other', 'Neither unreviewed nor not-applicable, but no external URL and no repo probe: named sources without a link, or records without a link',
     lambda r, e: e in ('named-source-no-url', 'record-no-url')),
    ('hypotheses', 'Hypotheses: kind = hypothesis or meta-failure',
     lambda r, e: r['kind'] in HYP),
    ('requirements_and_definitions', 'Requirements and definitions: kind = countermeasure, procedure-step, principle, chain-step, open-question or absence-consequence',
     lambda r, e: r['kind'] in REQ | DEFN),
    ('unreviewed', 'Unreviewed failure hypotheses: status = unreviewed',
     lambda r, e: r['status'] == 'unreviewed'),
    ('not_applicable', 'Not applicable: status = not-applicable; requirements and structural entries for which outside failure evidence does not apply',
     lambda r, e: r['status'] == 'not-applicable'),
    ('author_reviewed', 'Reviewed by the author: status = range-judged or judged',
     lambda r, e: r['status'] in ('range-judged', 'judged')),
    ('ai_only', 'AI/ML entries only: is_ai = yes (excludes non-AI structural analogies and mixed rows)',
     lambda r, e: r['is_ai'] == 'yes'),
]


def view_row(r, dom):
    d = dom[r['id']]
    return {
        'id': r['id'],
        'domain_numeral': d['domain_numeral'],
        'domain_name': d['domain_name'],
        'title': r['title'],
        'status': r['status'],
        'kind': r['kind'],
        'kind_category': KIND_CATEGORY[r['kind']],
        'is_ai': r.get('is_ai', 'yes'),
        'evidence_class': evidence_class(r),
        'external_url_count': len(external_urls(r['source'])),
        'source_checked': r.get('source_checked', ''),
        'source_status': r.get('source_status', ''),
        'evidence_level': r.get('evidence_level', ''),
        'local_trials': r.get('local_trials', ''),
        'local_failures': r.get('local_failures', ''),
        'local_evidence_ref': r.get('local_evidence_ref', ''),
        'epistemic': r['epistemic'],
        'source': r['source'],
    }



import csv as _csv, re as _re

STRONG_EP_RE = _re.compile(r'\b(real-world|paper-reported|benchmark-measured|company-disclosed)\b', _re.I)
RW_OR_CD_RE = _re.compile(r'\b(real-world|company-disclosed)\b', _re.I)
WEAK_EP_RE = _re.compile(r'\bWEAK\b|section-level evidence|ANALOGOUS-ONLY|anecdotal or single-report', _re.I)
STATUS_RANK = {'judged': 3, 'range-judged': 2, 'proposed': 1, 'unreviewed': 0, 'not-applicable': 0}

CORE_FIELDS = FIELDS + ['cluster_id', 'cluster_members', 'domain', 'domains', 'cluster_domain_differences']


def domain_label(d):
    if not d or not d.get('domain_numeral') or not d.get('domain_name'):
        return 'unassigned'
    return f"{d['domain_numeral']}: {d['domain_name']}"


def load_cross_domains(dom):
    """Read the Domain XXVIII cross-listing without changing it or domain_index.csv."""
    cross_path = os.path.join(HERE, 'coding_agent_cross_index.csv')
    if not os.path.exists(cross_path):
        return {}
    names = {d['domain_numeral']: d['domain_name'] for d in dom.values() if d.get('domain_numeral')}
    added_path = os.path.join(HERE, 'added_domains.json')
    if os.path.exists(added_path):
        with open(added_path, 'r', encoding='utf-8') as f:
            for k, v in json.load(f).items():
                if not k.startswith('_'):
                    names.setdefault(k, v['name'])
    cross = C.defaultdict(list)
    with open(cross_path, 'r', encoding='utf-8', newline='') as f:
        for c in _csv.DictReader(f):
            num = c['cross_domain'].strip()
            if num:
                label = domain_label({'domain_numeral': num, 'domain_name': names.get(num, '')})
                if label not in cross[c['id']]:
                    cross[c['id']].append(label)
    return cross


def build_core_catalog(rows, dom):
    """Build views/core_catalog.csv: highest-confidence, distinct AI failure modes."""
    dup_path = os.path.join(HERE, 'duplicate_clusters.csv')
    cluster_by_id = {}
    canonical_by_cid = {}
    with open(dup_path, 'r', encoding='utf-8', newline='') as f:
        for c in _csv.DictReader(f):
            cid = c['cluster_id'].strip()
            members = [m.strip() for m in c['member_ids'].split(';') if m.strip()]
            canonical_by_cid[cid] = c['canonical_id'].strip()
            for m in members:
                cluster_by_id[m] = (cid, members)

    candidates = []
    for r in rows:
        if r['kind'] != 'failure' or r.get('is_ai', 'yes') != 'yes':
            continue
        st = r['status']
        ext_n = len(external_urls(r['source']))
        ep = r['epistemic']
        if st in ('judged', 'range-judged'):
            candidates.append(r)
        elif st == 'proposed' and ext_n >= 1 and not WEAK_EP_RE.search(ep):
            if RW_OR_CD_RE.search(ep) or (ext_n >= 2 and STRONG_EP_RE.search(ep)):
                candidates.append(r)

    # Group candidates by cluster_id (or singleton)
    grouped = {}
    for r in candidates:
        info = cluster_by_id.get(r['id'])
        key = info[0] if info else f'SINGLE_{r["id"]}'
        grouped.setdefault(key, []).append(r)

    # domain_index.csv (generated by build_domain_index.py) is read-only via load().
    cross_domains = load_cross_domains(dom)
    selected = []
    collapsed_clusters = 0
    collapsed_rows = 0
    for key, group in grouped.items():
        if len(group) > 1:
            collapsed_clusters += 1
            collapsed_rows += len(group) - 1
        cid = '' if key.startswith('SINGLE_') else key
        canon = canonical_by_cid.get(cid, '')
        # Rank representative: strongest status, most external URLs, canonical_id tie-break, lowest id
        group.sort(key=lambda r: (
            -STATUS_RANK.get(r['status'], 0),
            -len(external_urls(r['source'])),
            0 if r['id'] == canon else 1,
            int(r['id']),
        ))
        rep = group[0]
        others = [r['id'] for r in group[1:]]
        vr = view_row(rep, dom)
        vr['cluster_id'] = cid
        vr['cluster_members'] = ';'.join(others)
        primary = domain_label(dom.get(rep['id']))
        all_domains = ([] if primary == 'unassigned' else [primary])
        for label in cross_domains.get(rep['id'], []):
            if label not in all_domains:
                all_domains.append(label)
        vr['domain'] = primary
        vr['domains'] = ' | '.join(all_domains) if all_domains else 'unassigned'
        differences = []
        for m in others:
            member_domain = domain_label(dom.get(m))
            if member_domain != primary:
                differences.append(f'{m}={member_domain}')
        vr['cluster_domain_differences'] = ' | '.join(differences)
        selected.append(vr)

    selected.sort(key=lambda x: int(x['id']))
    write_csv(os.path.join(OUT, 'core_catalog.csv'), CORE_FIELDS, selected)
    print(f'core_catalog.csv: {len(selected)} rows (from {len(candidates)} candidates; {collapsed_clusters} duplicate clusters collapsed, {collapsed_rows} rows merged)')
    return len(selected)


def main():
    rows, dom, ali = load()
    os.makedirs(OUT, exist_ok=True)
    index = []
    for stem, label, pred in VIEWS:
        sel = [view_row(r, dom) for r in rows if pred(r, evidence_class(r))]
        write_csv(os.path.join(OUT, stem + '.csv'), FIELDS, sel)
        index.append({'view': stem + '.csv', 'rows': len(sel), 'definition': label})
        print(f'{stem}.csv: {len(sel)} rows')

    # Every row with its evidence class, so any other filter can be built in a spreadsheet.
    allev = [view_row(r, dom) for r in rows]
    write_csv(os.path.join(OUT, 'all_rows_evidence_class.csv'), FIELDS, allev)
    index.append({'view': 'all_rows_evidence_class.csv', 'rows': len(allev),
                  'definition': 'All rows, with evidence_class filled in; filter this file on evidence_class, kind or status'})
    print(f'all_rows_evidence_class.csv: {len(allev)} rows')
    core_n = build_core_catalog(rows, dom)
    index.append({'view': 'core_catalog.csv', 'rows': core_n,
                  'definition': 'Core catalog: highest-confidence distinct AI failures (kind=failure, is_ai=yes, judged/range-judged OR proposed with external URL + non-weak real-world/company-disclosed or >=2 external URLs + paper/benchmark; near-duplicates collapsed via duplicate_clusters.csv)'})
    witnessed = [view_row(r, dom) for r in rows if r['status'] == 'unreviewed' and r.get('evidence_level') in ('witnessed', 'replicated')]
    write_csv(os.path.join(OUT, 'witnessed_unreviewed.csv'), FIELDS, witnessed)
    index.append({'view': 'witnessed_unreviewed.csv', 'rows': len(witnessed),
                  'definition': 'Unreviewed rows whose evidence_level is witnessed or replicated: a local occurrence was logged, but the row is still unreviewed'})
    print(f'witnessed_unreviewed.csv: {len(witnessed)} rows')

    write_csv(os.path.join(OUT, 'views_index.csv'), ['view', 'rows', 'definition'], index)

    # Checks: the evidence classes partition the catalog, and no view treats a repo link as external.
    cls = C.Counter(evidence_class(r) for r in rows)
    assert sum(cls.values()) == len(rows)
    assert set(cls) <= set(EVIDENCE_ORDER)
    for r in rows:
        if evidence_class(r) == 'external-url':
            assert external_urls(r['source'])
        for u in repo_urls(r['source']):
            assert u not in external_urls(r['source'])
        assert 'Consolidated AI Failure Catalog' not in r['source']
    print('evidence classes:', dict(cls))


if __name__ == '__main__':
    main()
