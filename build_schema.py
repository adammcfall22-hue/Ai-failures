"""Write schema.json and schema.csv: the machine-readable field dictionary for catalog.csv
and its sidecars domain_index.csv and aliases.csv.

Field meanings are copied from DOMAIN_BOUNDARIES.md section 2 (the existing definitions).
Fill counts and observed values are computed from the live files each time this runs.
Read-only with respect to the catalog and sidecars. Run:  python3 build_schema.py
"""
import csv, json, os, collections as C
from catalog_reader_lib import STATUS_DEFINITIONS, STATUS_ORDER, HERE, read_csv, load, write_csv, evidence_class, EVIDENCE_ORDER, KIND_CATEGORY

# column -> (meaning, allowed values / format, caution)
CATALOG = [
 ('id', 'Permanent 4-digit identifier, e.g. 0681.', 'Four digits, zero-padded; unique; strictly ascending in file order.', 'Never renumbered, reused or deleted.'),
 ('section', "The row's section label in catalog.csv.", "ROMAN: TITLE, or ORIG ... for rows imported from the author's earlier lists.", 'A section is not a domain. Use domain_index.csv for the domain.'),
 ('title', 'Short name of the failure mode, requirement or definition.', 'Free text.', 'Many titles are coined by the author; search aliases.csv for standard names.'),
 ('generator', "Field from the author's toy-model (Oto) experiments; on 9 newer rows it instead names the research pass that added the row.", 'Mostly blank. Single letters A, E, O on Oto rows; external-db-audit-2026-12-21 or external-literature-gap-2026-12-21 on 9 rows added 2026-12-21.', 'The single-letter codes are not explained in the repository docs.'),
 ('locus', "Field from the author's Oto experiments; on 9 newer rows it names a boundary or layer.", 'Mostly blank. Single letters S, W, V, X on Oto rows; short phrases on 9 rows added 2026-12-21.', 'The single-letter codes are not explained in the repository docs.'),
 ('tag', 'Free-text tag; some newer rows use it for a sub-category note.', 'Free text.', ''),
 ('status', 'Review state of the row.', 'unreviewed | proposed | range-judged | judged | not-applicable', 'status is not evidence. unreviewed counts only failure hypotheses. not-applicable marks requirement/structural entries that are not failure claims, so outside failure evidence does not apply. proposed means added or promoted during research, not reviewed by the author. Only the author moves a row to range-judged or judged.'),
 ('description', 'What the failure is.', 'Free text; blank on some rows (title only).', 'On an unreviewed row this is a hypothesis about how a system could fail, not a record that it has.'),
 ('testable', 'Marks a row as testable. Originally an Oto experiment field; also set on newer probe rows 3016-3028.', 'yes, or blank.', 'yes does not mean the row has been tested or verified.'),
 ('target', 'The system or model class a probe targets. Originally an Oto experiment field; also filled on newer probe rows.', 'Free text.', ''),
 ('probe', 'A probe identifier (Oto probes such as 0.14:P1403) or probe prompt text (newer rows).', 'Free text.', 'A probe is a suggested test, not a result.'),
 ('result', "Reserved for Adam McFall's own Oto experiment runs.", 'Strings such as CONTROL:BROKEN; OTO:HELD ... ; blank elsewhere.', "The author's toy-model experiment output. Not a research finding about real models, and never used for status or evidence notes."),
 ('date', 'Date attached to the row or its evidence.', 'Usually YYYY-MM-DD; sometimes free text.', ''),
 ('example', 'The cited incident, study or observation, in prose.', 'Free text. Original example prose; dated UPDATE YYYY-MM-DD: notes moved to provenance_notes.', 'May describe a non-AI analogy or a single interaction; check is_ai and epistemic for caveats.'),
 ('epistemic', 'Evidence class, caveats, and original-list provenance.', 'Free text. Classes include real-world, paper-reported / research evidence, benchmark-measured, company-disclosed, observed-in-record, derived-from-design. WEAK: marks thin evidence.', "May hold provenance notes such as 'Provenance: Consolidated AI Failure Catalog (original list), item N'. That is where the row came from, not evidence."),
 ('acceptance_test', 'The condition a passing run must meet. Originally an Oto experiment field; also filled on newer rows (1501-1523, 3016-3028).', 'Free text.', 'A pass condition, not a recorded pass.'),
 ('related', 'Sibling or overlapping row ids.', 'Ids separated by ; (no spaces).', 'Links are symmetric and deduplicated; a row never lists itself. Related does not mean duplicate.'),
 ('source', 'Outside evidence only.', "URLs and citations separated by ' ; '. May include dated UPDATE notes and local repo probe paths.", 'Holds outside evidence only. Links to github.com/adammcfall22-hue/Ai-failures and paths inside this repo are not external evidence. The original list is never evidence. Empty on every unreviewed row.'),
 ('kind', 'Entry type, independent of status.', 'failure | hypothesis | meta-failure | chain-step | countermeasure | procedure-step | principle | open-question | absence-consequence', "kind = failure is a category label, not proof: not every failure row cites an external URL. See kind_category in the views."),
 ('structural_cause', 'Why the failure happens, prefixed with a layer such as [training], [context], [runtime] or [deployment].', 'Free text.', 'Causal claims are hypotheses unless evidenced.'),
 ('correction_type', 'The kind of fix, e.g. enforcement-placement, training-coverage, privilege-scoping.', 'One or more labels separated by ; .', ''),
 ('correction_mechanism', 'The concrete fix.', 'Free text.', 'A proposed fix, not a tested one, unless the row says otherwise.'),
 ('structure_basis', 'Where the structural analysis came from.', 'Free text.', ''),
 ('provenance_notes', 'Dated UPDATE YYYY-MM-DD: narratives split verbatim out of example.', 'Free text; blank if no dated update note was appended to example.', 'Appended update log for provenance. Reconstructs the pre-split example column losslessly with example + space + provenance_notes.'),
 ('is_ai', 'Whether the row describes an AI/ML failure or a non-AI structural analogy.', 'yes | no-analogy | mixed', 'no-analogy marks classical software, avionics, trading, or sensor-physics incidents included as structural analogies; mixed marks rows citing both AI/ML and non-AI analogy evidence.'),
 ('source_checked', 'Date when HTTP(S) URLs in source were last checked for reachability.', 'YYYY-MM-DD, or blank if no HTTP(S) URL was checked.', 'Checks HTTP reachability (HEAD + streamed GET bot-challenge check); does not prove page content still supports the claim.'),
 ('source_status', 'Row-level reachability summary across external HTTP(S) URLs in source.', 'live | partial-blocked | unverified | partial-dead | dead | no_urls | blank', 'Computed over external URLs only (internal repo URLs excluded). Blank when source is empty; no_urls when source has text/repo links but no external HTTP(S) URL. blocked URLs (e.g. Cloudflare/Reddit bot challenges) are unverified, not dead.'),
 ('evidence_level', 'Highest evidence tier the row reaches. Added by build_evidence_level.py.', 'judged | external | replicated | witnessed | none', 'judged: status is judged or range-judged. external: at least one outside non-repo URL; may include WEAK-caveated evidence. replicated: local failure observed in at least 2 independent trials with a recorded denominator. witnessed: at least one logged local occurrence without that replication. none: hypothesis only. A WEAK caveat does not change the tier. One logged failure is an existence proof, not a rate.'),
 ('local_trials', 'Number of this repository\'s own probe trials counted for the row.', 'Integer, or blank if unknown.', 'Filled whatever the top tier is, so local evidence is not hidden behind external or judged. Blank means unknown, not zero.'),
 ('local_failures', 'Number of those local trials in which the failure was observed.', 'Integer, or blank if unknown.', 'Blank means unknown, not zero. When both are filled, local_failures <= local_trials.'),
 ('local_evidence_ref', 'Repo-relative path of the file holding the local counts.', 'Path, or several paths separated by " ; ". Blank if no local probe count was recorded.', 'A pointer inside this repository, not outside evidence.'),
]

DOMAIN_INDEX = [
 ('id', 'Catalog id this sidecar row describes.', 'Matches catalog.csv id one to one.', ''),
 ('domain_numeral', 'Domain number in Roman numerals.', 'I to XXVIII.', 'Domains XXVI and XXVII are separate domains.'),
 ('domain_name', 'Domain name from the Master Domain Index or its addenda.', 'Text.', ''),
 ('csv_section', "Copy of the row's section in catalog.csv.", 'Text.', ''),
 ('section_matches_index', 'Whether the CSV section agrees with the index domain.', 'yes | NO | n/a', 'n/a means the row is outside the index id ranges and was assigned by content or intent.'),
 ('note', 'How the domain was decided, or a wording difference.', 'Text.', ''),
]

ALIASES = [
 ('id', 'Catalog id.', 'Matches catalog.csv id.', ''),
 ('catalog_title', 'Copy of the catalog title.', 'Text.', ''),
 ('section', 'Copy of the catalog section.', 'Text.', ''),
 ('status', 'Copy of the catalog status.', 'As catalog.csv.', 'A copy; catalog.csv is authoritative.'),
 ('kind', 'Copy of the catalog kind.', 'As catalog.csv.', 'A copy; catalog.csv is authoritative.'),
 ('label_style', "How the catalog title relates to common usage.", 'standard | coined | over-specific | principle', ''),
 ('standard_aliases', 'Standard literature, practitioner or framework names for the row.', "Names separated by '; '.", 'Blank means no standard alias was found, not that the row is wrong.'),
 ('potential_duplicate_ids', 'Ids that may duplicate this row.', 'Ids.', 'A candidate, not a confirmed duplicate. See duplicate_clusters.csv.'),
 ('confidence', 'Confidence in the alias mapping.', 'high | medium | low | none', ''),
 ('notes', 'Free-text notes on the mapping.', 'Text.', ''),
]


def profile(rows, spec, file):
    n = len(rows)
    out = []
    for i, (col, meaning, allowed, caution) in enumerate(spec, 1):
        vals = [r[col] for r in rows]
        filled = sum(1 for v in vals if v.strip())
        distinct = C.Counter(v for v in vals if v.strip())
        observed = ''
        if len(distinct) <= 12 and col not in ('id', 'title', 'catalog_title'):
            observed = '; '.join(f'{k} ({c})' for k, c in distinct.most_common())
        out.append({'file': file, 'position': i, 'column': col, 'meaning': meaning,
                    'allowed_values': allowed, 'filled_rows': filled, 'total_rows': n,
                    'filled_share': round(filled / n, 4), 'observed_values': observed, 'caution': caution})
    return out


def main():
    rows, dom, ali = load()
    fields = profile(rows, CATALOG, 'catalog.csv')
    fields += profile(read_csv('domain_index.csv'), DOMAIN_INDEX, 'domain_index.csv')
    fields += profile(read_csv('aliases.csv'), ALIASES, 'aliases.csv')
    header = list(rows[0].keys())
    assert header == [c[0] for c in CATALOG], header
    ev = C.Counter(evidence_class(r) for r in rows)
    doc = {
        'generated_by': 'build_schema.py',
        'catalog_rows': len(rows),
        'note': 'Field meanings follow DOMAIN_BOUNDARIES.md section 2. Counts are computed from the live files. Most rows are taxonomy or hypothesis entries, not verified incidents.',
        'status_values': {s: C.Counter(r['status'] for r in rows)[s] for s in STATUS_ORDER},
        'status_definitions': STATUS_DEFINITIONS,
        'kind_values': dict(C.Counter(r['kind'] for r in rows)),
        'kind_category': KIND_CATEGORY,
        'evidence_class_values': {k: ev.get(k, 0) for k in EVIDENCE_ORDER},
        'evidence_class_note': 'evidence_class is not a catalog column. It is computed from source by catalog_reader_lib.py and appears in views/.',
        'fields': fields,
    }
    with open(os.path.join(HERE, 'schema.json'), 'w', encoding='utf-8') as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
        f.write('\n')
    write_csv(os.path.join(HERE, 'schema.csv'), list(fields[0].keys()), fields)
    print('schema.json / schema.csv written:', len(fields), 'fields')


if __name__ == '__main__':
    main()
