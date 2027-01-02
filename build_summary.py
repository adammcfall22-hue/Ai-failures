"""Generate CATALOG_REPORT.md and catalog_report.json: a summary layer over catalog.csv.

Read-only with respect to catalog.csv and the sidecars. Run from the repository root:
    python3 build_summary.py
Evidence classes are defined in catalog_reader_lib.py and views/README.md.
"""
import json, os, collections as C
from catalog_reader_lib import (HERE, load, read_csv, evidence_class, external_urls,
                                EVIDENCE_CLASSES, EVIDENCE_ORDER, KIND_CATEGORY, ROMAN)

KIND_ORDER = ['failure', 'hypothesis', 'meta-failure', 'chain-step', 'countermeasure',
              'procedure-step', 'principle', 'open-question', 'absence-consequence']
STATUS_ORDER = ['unreviewed', 'proposed', 'range-judged', 'judged', 'not-applicable']
CAT_ORDER = ['evidenced failure mode / example', 'hypothesis', 'requirement', 'definition / structural']


def pct(a, b):
    return f'{100 * a / b:.1f}%' if b else '-'


def table(head, rows):
    out = ['| ' + ' | '.join(head) + ' |', '|' + '|'.join(['---'] * len(head)) + '|']
    for r in rows:
        out.append('| ' + ' | '.join(str(x) for x in r) + ' |')
    return '\n'.join(out)


def main():
    rows, dom, ali = load()
    n = len(rows)
    ev = {r['id']: evidence_class(r) for r in rows}
    evc = C.Counter(ev.values())
    st = C.Counter(r['status'] for r in rows)
    kd = C.Counter(r['kind'] for r in rows)
    cat = C.Counter(KIND_CATEGORY[r['kind']] for r in rows)
    ext = evc['external-url']
    ext_fail = sum(1 for r in rows if ev[r['id']] == 'external-url' and r['kind'] == 'failure')
    reviewed = st['range-judged'] + st['judged']
    tax_rows = cat['hypothesis'] + cat['requirement'] + cat['definition / structural']

    dc = read_csv('duplicate_clusters.csv')
    dup_members = {x.strip() for d in dc for x in d['member_ids'].split(';') if x.strip()}

    per = {d: {'rows': 0, 'status': C.Counter(), 'kind_category': C.Counter(), 'evidence': C.Counter()} for d in ROMAN}
    for r in rows:
        p = per[dom[r['id']]['domain_numeral']]
        p['rows'] += 1
        p['status'][r['status']] += 1
        p['kind_category'][KIND_CATEGORY[r['kind']]] += 1
        p['evidence'][ev[r['id']]] += 1
    names = {dom[r['id']]['domain_numeral']: dom[r['id']]['domain_name'] for r in rows}

    cross_sk = C.Counter((r['status'], r['kind']) for r in rows)
    cross_ek = C.Counter((ev[r['id']], r['kind']) for r in rows)

    data = {
        'generated_by': 'build_summary.py',
        'total_rows': n,
        'headline': {
            'unreviewed': st['unreviewed'],
            'not_applicable': st['not-applicable'],
            'hypothesis_kind': kd['hypothesis'],
            'hypotheses_incl_meta_failure': cat['hypothesis'],
            'taxonomy_rows_not_failure_kind': tax_rows,
            'kind_failure': kd['failure'],
            'evidence_backed_external_url': ext,
            'evidence_backed_and_kind_failure': ext_fail,
            'local_probe_only': evc['local-probe-only'],
            'author_reviewed': reviewed,
        },
        'status': {s: st[s] for s in STATUS_ORDER},
        'kind': {k: kd[k] for k in KIND_ORDER},
        'kind_category': {c: cat[c] for c in CAT_ORDER},
        'evidence_class': {e: evc[e] for e in EVIDENCE_ORDER},
        'evidence_class_definitions': EVIDENCE_CLASSES,
        'external_urls_total_in_source': sum(len(external_urls(r['source'])) for r in rows),
        'rows_whose_source_also_links_this_repo': sum(1 for r in rows if 'adammcfall22-hue/Ai-failures' in r['source']),
        'status_by_kind': {f'{s} | {k}': c for (s, k), c in sorted(cross_sk.items())},
        'evidence_class_by_kind': {f'{e} | {k}': c for (e, k), c in sorted(cross_ek.items())},
        'duplicate_clusters': {'clusters': len(dc), 'distinct_rows': len(dup_members)},
        'domains': {d: {'name': names[d], 'rows': per[d]['rows'],
                        'status': {s: per[d]['status'][s] for s in STATUS_ORDER},
                        'kind_category': {c: per[d]['kind_category'][c] for c in CAT_ORDER},
                        'evidence_class': {e: per[d]['evidence'][e] for e in EVIDENCE_ORDER}} for d in ROMAN},
    }
    core = read_csv(os.path.join('views', 'core_catalog.csv'))
    ai_rows = read_csv(os.path.join('views', 'ai_only.csv'))
    core_domains = C.Counter(r['domain_numeral'] or 'unassigned' for r in core)
    data['catalog_columns'] = len(rows[0])
    data['provenance_notes'] = {
        'rows_with_notes': sum(1 for r in rows if r.get('provenance_notes')),
        'rows_with_notes_and_empty_example': sum(1 for r in rows if r.get('provenance_notes') and not r['example']),
    }
    data['is_ai'] = dict(C.Counter(r.get('is_ai', '') for r in rows))
    data['source_checked'] = dict(C.Counter(r.get('source_checked', '') for r in rows))
    data['source_status'] = dict(C.Counter(r.get('source_status', '') for r in rows))
    data['ai_only_rows'] = len(ai_rows)
    data['core_catalog'] = {
        'rows': len(core),
        'collapsed_clusters': sum(1 for r in core if r['cluster_members']),
        'cluster_domain_differences': sum(1 for r in core if r.get('cluster_domain_differences')),
        'by_domain': {d: core_domains.get(d, 0) for d in ROMAN},
        'unassigned': sum(c for d, c in core_domains.items() if d not in ROMAN),
    }
    with open(os.path.join(HERE, 'catalog_report.json'), 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')

    L = []
    A = L.append
    A('# Catalog report')
    A('')
    A('*Generated by `python3 build_summary.py` from `catalog.csv`, `domain_index.csv`, `aliases.csv` and `duplicate_clusters.csv`. Re-run it after any catalog change. Machine-readable copy: [`catalog_report.json`](catalog_report.json).*')
    A('')
    A('> **Read this first: no row is a verified incident by itself.** Unreviewed rows are hypotheses with no evidence checked, and most evidence-backed rows are `proposed`, not yet individually reviewed by the author.')
    A(f'> The catalog has **{n:,} rows**. **{st["unreviewed"]} ({pct(st["unreviewed"], n)})** are `unreviewed` failure hypotheses with no evidence checked. **{st["not-applicable"]} ({pct(st["not-applicable"], n)})** are `not-applicable`: requirements and structural entries, not failure claims.')
    A(f'> **{ext} rows ({pct(ext, n)})** are evidence-backed, meaning their `source` cites at least one outside (non-repo) URL, and **{ext_fail}** of those are failure modes (`kind = failure`).')
    A('> Even an evidence-backed row is a *failure mode* with sources attached, not proof of a verified incident. Check the links and the caveats in `epistemic` before relying on a row.')
    A('')
    A('New to the catalog? Start with [HOW_TO_READ_A_ROW.md](HOW_TO_READ_A_ROW.md), then [SCHEMA.md](SCHEMA.md) for the columns and [views/README.md](views/README.md) for ready-made filters.')
    A('')
    A('## 1. Headline counts')
    A('')
    A(table(['Measure', 'Rows', 'Share'], [
        ['All rows', n, '100%'],
        ['`unreviewed` (failure hypotheses, no evidence checked)', st['unreviewed'], pct(st['unreviewed'], n)],
        ['`not-applicable` (requirements and structural entries; outside failure evidence does not apply)', st['not-applicable'], pct(st['not-applicable'], n)],
        ['`kind = hypothesis`', kd['hypothesis'], pct(kd['hypothesis'], n)],
        ['Hypotheses including `meta-failure`', cat['hypothesis'], pct(cat['hypothesis'], n)],
        ['Requirements, definitions and hypotheses (every `kind` except `failure`)', tax_rows, pct(tax_rows, n)],
        ['`kind = failure` (category label, not proof of evidence)', kd['failure'], pct(kd['failure'], n)],
        ['**Evidence-backed** (external URL in `source`)', ext, pct(ext, n)],
        ['Evidence-backed and `kind = failure`', ext_fail, pct(ext_fail, n)],
        ['Backed only by local repo probe runs (not external evidence)', evc['local-probe-only'], pct(evc['local-probe-only'], n)],
        ['Reviewed by the author (`range-judged` + `judged`)', reviewed, pct(reviewed, n)],
    ]))
    A('')
    A('## 2. By `status` (review state)')
    A('')
    meaning = {
        'unreviewed': "Failure hypothesis (kind = hypothesis or meta-failure) imported from the author's working lists. No evidence checked.",
        'proposed': 'Added or promoted during research. Not yet reviewed by the author.',
        'range-judged': 'Reviewed by the author as part of a range of related entries.',
        'judged': 'Individually reviewed by the author.',
        'not-applicable': 'A requirement or structural entry (countermeasure, procedure-step, chain-step or principle), not a failure claim. Outside failure evidence does not apply.',
    }
    A(table(['`status`', 'Rows', 'Share', 'Meaning'], [[f'`{s}`', st[s], pct(st[s], n), meaning[s]] for s in STATUS_ORDER]))
    A('')
    A('## 3. By `kind` (entry type)')
    A('')
    A(table(['Category', '`kind`', 'Rows', 'Share'], [[KIND_CATEGORY[k], f'`{k}`', kd[k], pct(kd[k], n)] for k in KIND_ORDER]))
    A('')
    A('`kind` says what type of entry a row is. `status` says how far it has been reviewed. They are independent, so filter on both.')
    A('')
    A('## 4. By evidence class (computed from `source` and, when empty, `status`)')
    A('')
    A(table(['Evidence class', 'Rows', 'Share', 'Meaning'], [[f'`{e}`', evc[e], pct(evc[e], n), EVIDENCE_CLASSES[e]] for e in EVIDENCE_ORDER]))
    A('')
    A(f'The {n:,} rows split exactly across these {len(EVIDENCE_ORDER)} classes. Links to this repository (`github.com/adammcfall22-hue/Ai-failures`) and paths inside it are never counted as external URLs. {data["rows_whose_source_also_links_this_repo"]} rows link to this repo somewhere in `source`; where such a row also cites an outside URL it is still evidence-backed, and the repo link itself adds nothing to the count.')
    A('')
    A('### Evidence class by `kind`')
    A('')
    A(table(['Evidence class'] + [f'`{k}`' for k in KIND_ORDER] + ['Total'],
            [[f'`{e}`'] + [cross_ek[(e, k)] for k in KIND_ORDER] + [evc[e]] for e in EVIDENCE_ORDER]))
    A('')
    A('### `status` by `kind`')
    A('')
    A(table(['`status`'] + [f'`{k}`' for k in KIND_ORDER] + ['Total'],
            [[f'`{s}`'] + [cross_sk[(s, k)] for k in KIND_ORDER] + [st[s]] for s in STATUS_ORDER]))
    A('')
    A('## 5. By domain (`domain_index.csv`)')
    A('')
    A('Domains XXVI and XXVII are separate. "Evidence-backed" counts rows with an external URL in `source`.')
    A('')
    drows = []
    for d in ROMAN:
        p = per[d]
        drows.append([d, names[d], p['rows'], p['status']['unreviewed'], p['status']['not-applicable'], p['kind_category']['hypothesis'],
                      str(p['evidence']['external-url']) + f' ({pct(p["evidence"]["external-url"], p["rows"])})',
                      p['evidence']['local-probe-only']])
    drows.append(['**Total**', '', n, st['unreviewed'], st['not-applicable'], cat['hypothesis'], f'**{ext} ({pct(ext, n)})**', evc['local-probe-only']])
    A(table(['Domain', 'Name', 'Rows', '`unreviewed`', '`not-applicable`', 'Hypotheses', 'Evidence-backed', 'Local-probe only'], drows))
    A('')
    A('### Per-domain detail: `status` and entry category')
    A('')
    A(table(['Domain', 'Rows'] + [f'`{s}`' for s in STATUS_ORDER] + ['Failure kind', 'Hypothesis', 'Requirement', 'Definition'],
            [[d, per[d]['rows']] + [per[d]['status'][s] for s in STATUS_ORDER] + [per[d]['kind_category'][c] for c in CAT_ORDER] for d in ROMAN]))
    A('')
    A('## 6. Notes, AI classification, source link checks and curated views')
    A('')
    pn = data['provenance_notes']
    A(f"- `catalog.csv` has {data['catalog_columns']} columns. `provenance_notes` holds dated update notes on {pn['rows_with_notes']:,} rows; {pn['rows_with_notes_and_empty_example']:,} of those rows have an empty `example` because it contained only update notes.")
    A('')
    aic = data['is_ai']
    A(table(['`is_ai`', 'Rows', 'Meaning'], [
        ['`yes`', f"{aic.get('yes', 0):,}", 'AI or machine-learning entry'],
        ['`no-analogy`', f"{aic.get('no-analogy', 0):,}", 'Non-AI structural analogy'],
        ['`mixed`', f"{aic.get('mixed', 0):,}", 'Both AI and non-AI analogy evidence'],
    ]))
    A('')
    dates = ', '.join(f'{d} ({c:,} rows)' for d, c in sorted(data['source_checked'].items()) if d)
    A(f'Source link check dates in `source_checked`: {dates or "none"}. `source_status` covers external URLs only.')
    A('')
    order = ['live', 'partial', 'partial-blocked', 'unverified', 'partial-dead', 'dead', 'no_urls', '']
    A(table(['`source_status`', 'Rows'], [[f'`{k}`' if k else '(blank: empty `source`)', f'{c:,}'] for k, c in sorted(data['source_status'].items(), key=lambda x: (order.index(x[0]) if x[0] in order else len(order), x[0]))]))
    A('')
    A('The 2026-12-30 check covered 888 unique URLs: 793 live, 17 redirected, 75 blocked, and 3 dead. The 2027-01-01 check of 15 newly cited URLs found 14 live and 1 blocked. See [SCHEMA.md](SCHEMA.md#source-link-check-2026-12-30) for the dead links.')
    A('')
    A(f"- [views/ai_only.csv](views/ai_only.csv): {data['ai_only_rows']:,} rows with `is_ai = yes`.")
    cc = data['core_catalog']
    A(f"- [views/core_catalog.csv](views/core_catalog.csv): {cc['rows']:,} rows, with {cc['collapsed_clusters']} duplicate clusters collapsed; {cc['cluster_domain_differences']} of those clusters have a collapsed member in a different domain. Domain columns in this view are `domain`, `domains`, and `cluster_domain_differences`.")
    A('')
    core_table = [[d, names[d], cc['by_domain'][d]] for d in ROMAN]
    core_table.append(['unassigned', '', cc['unassigned']])
    core_table.append(['**Total**', '', cc['rows']])
    A(table(['Domain', 'Name', 'Core catalog rows (primary domain)'], core_table))
    A('')
    A('## 7. Other counts')
    A('')
    A(f'- External (non-repo) URLs listed in `source` across all rows: {data["external_urls_total_in_source"]}.')
    A(f'- `aliases.csv`: {sum(1 for a in ali.values() if a["standard_aliases"].strip())} of {n} rows have at least one standard alias.')
    A(f'- `duplicate_clusters.csv`: {len(dc)} clusters covering {len(dup_members)} distinct rows. Check it before counting rows, so near-duplicates are not counted twice.')
    labels = {}
    for c in dc:
        labels[c['relationship']] = labels.get(c['relationship'], 0) + 1
    levels = {}
    for r in rows:
        levels[r.get('evidence_level', '')] = levels.get(r.get('evidence_level', ''), 0) + 1
    A('- `evidence_level`: ' + ', '.join(f'`{k}` {levels.get(k, 0):,}' for k in ('judged', 'external', 'replicated', 'witnessed', 'none')) + '. A WEAK caveat does not change the tier, and `external` can include WEAK-caveated evidence.')
    known = sum(1 for r in rows if (r.get('local_trials') or '').strip())
    wit = sum(1 for r in rows if r['status'] == 'unreviewed' and r.get('evidence_level') in ('witnessed', 'replicated'))
    A(f'- Rows with local probe counts in `local_trials`: {known:,}. Unreviewed rows with `evidence_level` witnessed or replicated: {wit:,} ([views/witnessed_unreviewed.csv](views/witnessed_unreviewed.csv)).')
    A('- Cluster relationship labels: ' + ', '.join(f'`{k}` {labels[k]}' for k in sorted(labels)) + '.')
    A('- `unreviewed` rows supported only by local probes stay `unreviewed` (decision of 2027-01-01). See [research/review_passes_2026-12-31_2027-01-01.md](research/review_passes_2026-12-31_2027-01-01.md).')
    dataset_files = [name for name in ('failures', 'narratives', 'sources', 'relations', 'ingest_default') if os.path.exists(os.path.join(HERE, 'dataset', name + '.csv'))]
    if dataset_files:
        counts = ', '.join(f'[{name}](dataset/{name}.csv) {len(read_csv(os.path.join("dataset", name + ".csv"))):,}' for name in dataset_files)
        A(f'- Derived dataset ([dataset/DATACARD.md](dataset/DATACARD.md)), as present when this report was generated: {counts}.')
        failures = read_csv(os.path.join('dataset', 'failures.csv')) if 'failures' in dataset_files else []
        ep = {}
        for r in failures:
            ep[r['epistemic_class']] = ep.get(r['epistemic_class'], 0) + 1
        if ep:
            A('- Dataset `epistemic_class`: ' + ', '.join(f'`{k}` {v:,}' for k, v in sorted(ep.items(), key=lambda x: (-x[1], x[0]))) + '.')
    A('')
    A('## 8. How the terms are used here')
    A('')
    A('- **Evidence-backed**: `source` cites at least one URL that is not a link to this repository. See [views/README.md](views/README.md).')
    A('- **Local-probe-backed**: `source` points only to test runs stored in this repository. Kept separate and not counted as external evidence.')
    A('- **Taxonomy / hypothesis**: a named way a system could fail, without checked outside evidence. Most of the catalog.')
    A('- **Not applicable**: a requirement or structural entry, not a failure claim. Listed separately; not counted as `unreviewed`, as evidence-backed, or as reviewed by the author.')
    A('- Nothing in this report changes `catalog.csv`.')
    A('')
    with open(os.path.join(HERE, 'CATALOG_REPORT.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(L))
    print('report written:', n, 'rows;', ext, 'evidence-backed;', ext_fail, 'evidence-backed failures;', st['unreviewed'], 'unreviewed')


if __name__ == '__main__':
    main()

