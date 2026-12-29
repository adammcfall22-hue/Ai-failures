"""Shared read-only helpers for the catalog reader layers (SCHEMA, views, report).

Never writes catalog.csv or any sidecar. Classifies each row's evidence from its
'source' cell (and 'status' when source is empty), following the anti-circularity rule in DOMAIN_BOUNDARIES.md 2.3:
links to github.com/adammcfall22-hue/Ai-failures and paths inside this repository
are not external evidence, and the author's original list is provenance, not evidence.
"""
import csv, os, re

HERE = os.path.dirname(os.path.abspath(__file__))

URL_RE = re.compile(r'https?://[^\s;,|]+')
REPO_URL_RE = re.compile(r'github\.com/adammcfall22-hue/Ai-failures', re.I)
REPO_PATH_RE = re.compile(r'(?<![\w/.-])(?:research|omni_protocol|drift_sink)/[\w./-]+')
ORIGINAL_LIST = 'Consolidated AI Failure Catalog'

# Evidence classes, in priority order. Each row gets exactly one.
EVIDENCE_CLASSES = {
    'external-url': 'source cites at least one external (non-repo) URL. This is the "evidence-backed" class.',
    'local-probe-only': 'source is not empty and has no external URL, but points to test or probe runs stored in this repository (repo paths or links to this repo). Not external evidence.',
    'named-source-no-url': 'source is not empty and has no URL and no repo path: it names sources in words only, so a reader cannot open them from the catalog.',
    'record-no-url': 'source is empty, but the row is neither unreviewed nor not-applicable. Some of these rows describe an observation in example/epistemic without a link (for example the single-interaction audit rows 1503-1526); others have no example or epistemic text either.',
    'none': 'source is empty and the row is unreviewed: a failure hypothesis with no evidence checked.',
    'not-applicable': 'source is empty and the row has status not-applicable: a requirement or structural entry, not a failure claim, so outside failure evidence does not apply. Not evidence-backed, and not a missing-evidence failure.',
}

STATUS_DEFINITIONS = {
    'unreviewed': 'Failure hypothesis (kind = hypothesis or meta-failure) with no evidence checked.',
    'proposed': 'Added or promoted during research. Not yet reviewed by the author.',
    'range-judged': 'Reviewed by the author as part of a range of related entries.',
    'judged': 'Individually reviewed by the author.',
    'not-applicable': 'A requirement or structural entry (countermeasure, procedure-step, chain-step or principle), not a failure claim. Outside failure evidence does not apply.',
}
STATUS_ORDER = list(STATUS_DEFINITIONS)
EVIDENCE_ORDER = ['external-url', 'local-probe-only', 'named-source-no-url', 'record-no-url', 'none', 'not-applicable']

KIND_CATEGORY = {
    'failure': 'evidenced failure mode / example',
    'hypothesis': 'hypothesis',
    'meta-failure': 'hypothesis',
    'countermeasure': 'requirement',
    'procedure-step': 'requirement',
    'principle': 'requirement',
    'chain-step': 'definition / structural',
    'open-question': 'definition / structural',
    'absence-consequence': 'definition / structural',
}

ROMAN = ['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX','XXI','XXII','XXIII','XXIV','XXV','XXVI','XXVII','XXVIII']


def read_csv(name):
    with open(os.path.join(HERE, name), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def write_csv(path, fieldnames, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\r\n')
        w.writeheader()
        w.writerows(rows)


def all_urls(s):
    return URL_RE.findall(s)


def external_urls(s):
    """URLs in s that do not point back into this repository."""
    return [u for u in URL_RE.findall(s) if not REPO_URL_RE.search(u)]


def repo_urls(s):
    return [u for u in URL_RE.findall(s) if REPO_URL_RE.search(u)]


def evidence_class(row):
    s = row['source']
    if external_urls(s):
        return 'external-url'
    if s.strip():
        if repo_urls(s) or REPO_PATH_RE.search(s):
            return 'local-probe-only'
        return 'named-source-no-url'
    if row['status'] == 'not-applicable':
        return 'not-applicable'
    if row['status'] != 'unreviewed':
        return 'record-no-url'
    return 'none'


def load():
    rows = read_csv('catalog.csv')
    dom = {d['id']: d for d in read_csv('domain_index.csv')}
    ali = {a['id']: a for a in read_csv('aliases.csv')}
    ids = [r['id'] for r in rows]
    assert ids == sorted(ids) and len(set(ids)) == len(ids), 'ids not unique ascending'
    assert set(dom) == set(ids), 'domain_index ids differ from catalog ids'
    invalid = [(r['id'], r['status']) for r in rows if r['status'] not in STATUS_DEFINITIONS]
    assert not invalid, f'invalid status values: {invalid}'
    return rows, dom, ali
