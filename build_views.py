"""Regenerate the saved views in views/ from catalog.csv and its sidecars.

Read-only with respect to catalog.csv, domain_index.csv and aliases.csv: this script
only writes files under views/. Run from the repository root:  python3 build_views.py
Definitions are documented in views/README.md.
"""
import os, collections as C
from catalog_reader_lib import (HERE, load, write_csv, evidence_class, external_urls,
                                repo_urls, KIND_CATEGORY, EVIDENCE_ORDER)

OUT = os.path.join(HERE, 'views')

FIELDS = ['id', 'domain_numeral', 'domain_name', 'title', 'status', 'kind', 'kind_category',
          'is_ai', 'evidence_class', 'external_url_count', 'epistemic', 'source']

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
        'epistemic': r['epistemic'],
        'source': r['source'],
    }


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
