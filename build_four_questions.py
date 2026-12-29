#!/usr/bin/env python3
"""Build assessment/four_questions.csv and assessment/FOUR_QUESTIONS.md from catalog.csv.

Read-only with respect to catalog.csv, aliases.csv, and domain files.
Answers four descriptive questions for every row whose status != 'not-applicable':
  Q1: Was the undesirable outcome demonstrated?
  Q2: Was the relevant information available at runtime?
  Q3: Was responsibility attributable to an AI component?
  Q4: Was the proposed correction experimentally demonstrated?

Usage:
  python3 build_four_questions.py                # deterministic rules + existing CSV/cache model answers + rebuild MD
  python3 build_four_questions.py --run-llm      # also call gemini-3-flash-preview for rows needing model judgment
"""
import argparse
import collections as C
import concurrent.futures
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

from catalog_reader_lib import HERE, load, evidence_class, external_urls

OUT_DIR = os.path.join(HERE, 'assessment')
OUT_CSV = os.path.join(OUT_DIR, 'four_questions.csv')
OUT_MD = os.path.join(OUT_DIR, 'FOUR_QUESTIONS.md')
DEFAULT_CACHE = '/workspace/failure-catalog/four_questions_llm_cache_lite.jsonl'
MODEL_NAME = 'gemini-3.1-flash-lite'

VALID_CODES = {'Yes', 'No', 'Partial', 'Unk', 'ND', 'TBD', 'IDK'}

CSV_FIELDS = [
    'id', 'title', 'status', 'kind', 'section',
    'q1_demonstrated', 'q1_basis',
    'q2_runtime_info', 'q2_basis',
    'q3_ai_attributable', 'q3_basis',
    'q4_correction_demonstrated', 'q4_basis',
    'method',
]

Q1_CAVEAT_RE = re.compile(
    r'weak|partial|derived|allegation|open question|no experiment|blog-level|'
    r'disputed|unverified|theoretical|hypothesiz|not reproduced|failed to reproduce|'
    r'secondary only|anecdotal',
    re.I,
)
CORR_MENTION_RE = re.compile(
    r'mitigat|remediat|patch|fix(?:ed|es|ing)?|defense|countermeasure|ablation|'
    r'guardrail|intervention|reduced[^.]{0,30}%|eliminat',
    re.I,
)


def clean_one_line(text: str, max_len: int = 240) -> str:
    s = re.sub(r'\s+', ' ', (text or '').strip())
    if len(s) > max_len:
        s = s[: max_len - 1].rstrip() + '…'
    return s


def short_epistemic(ep: str) -> str:
    s = clean_one_line(ep, 90)
    return s if s else 'not stated'


def deterministic_answers(r: dict) -> dict:
    """Return dict mapping qkey ('q1','q2','q3','q4') -> (code, basis) for deterministic cases."""
    ans = {}
    ev = evidence_class(r)
    status = r['status'].strip()
    ep = r['epistemic'].strip()
    ex = r['example'].strip()
    desc = r['description'].strip()
    sc = r['structural_cause'].strip()
    probe = r['probe'].strip()
    res = r['result'].strip()
    acc = r['acceptance_test'].strip()
    ct = r['correction_type'].strip()
    cm = r['correction_mechanism'].strip()
    src = r['source'].strip()
    ext = external_urls(src)

    # Q1: Was the undesirable outcome demonstrated?
    if status == 'unreviewed':
        if re.search(r'local probe run', ep, re.I) and re.search(r'reproduced', ep, re.I) and not re.search(r'not reproduced|failed to reproduce', ep, re.I):
            ans['q1'] = ('Partial', 'status=unreviewed (no external source); epistemic notes local probe reproduction')
        elif re.search(r'partial fit|partial lead', f'{ex} {ep}', re.I):
            ans['q1'] = ('Partial', 'status=unreviewed (empty source); example/epistemic notes partial-fit research lead only')
        elif not desc and not ex and not sc:
            ans['q1'] = ('ND', 'status=unreviewed; source, description, and example are empty')
        else:
            ans['q1'] = ('TBD', 'status=unreviewed with empty source; hypothesis not yet demonstrated')
    elif ev == 'record-no-url' and not ep and not ex and not probe and not res:
        ans['q1'] = ('ND', 'source, epistemic, example, probe, and result are all empty')
    elif ev == 'external-url' and not Q1_CAVEAT_RE.search(ep) and not Q1_CAVEAT_RE.search(ex):
        ans['q1'] = ('Yes', f'source cites {len(ext)} external URL(s); epistemic: {short_epistemic(ep)}')
    elif ev == 'local-probe-only' and re.search(r'reproduc|probe evidence|own experiment', ep, re.I) and not re.search(r'not reproduced|failed to reproduce|weak', ep, re.I):
        ans['q1'] = ('Yes', f'local probe run recorded in source/epistemic ({short_epistemic(ep)})')

    # Q2 & Q3: title-only rows have no substantive description/example/structural_cause
    if not desc and not ex and not sc:
        ans['q2'] = ('ND', 'title/section only; description, example, and structural_cause are empty')
        ans['q3'] = ('ND', 'title/section only; description, example, and structural_cause are empty')

    # Q4: Was the proposed correction experimentally demonstrated?
    has_corr_fields = bool(ct or cm or probe or res or acc)
    mentions_corr = bool(CORR_MENTION_RE.search(f'{ep} {ex} {res} {src}'))
    if not has_corr_fields and not mentions_corr:
        ans['q4'] = ('ND', 'no proposed correction recorded in correction_type, correction_mechanism, or narrative fields')

    return ans


SYSTEM_PROMPT = """You are a strict, conservative assessor for an AI failure catalog.
For each row provided, answer ONLY the requested questions (subset of q1, q2, q3, q4) using ONLY the row's recorded fields. Do NOT invent evidence or assume facts not present in the row.

Allowed codes (exact strings):
- "Yes"
- "No"
- "Partial"
- "Unk": the record cannot tell us, and it may not be knowable from the row.
- "ND": no data in the row to judge from.
- "TBD": answerable, but not yet checked or tested.
- "IDK": you looked carefully and still cannot call it.

Question rules:
- q1 (Was the undesirable outcome demonstrated?):
  - "Yes" ONLY if the row cites an external non-repo source or a local probe result showing the outcome actually occurred or was reproduced.
  - Internal repo URLs without probe reproduction and "Consolidated AI Failure Catalog (original list)" are NOT evidence of demonstration.
  - "Partial" if evidence only partly fits, is marked WEAK, is an unverified allegation/disputed/single-interaction unlinked audit, or a blog-level/secondary analogy.
  - "No" if explicitly derived-from-design / open question with no experiment or incident, or a probe explicitly failed to reproduce it.
  - "TBD" / "ND" / "Unk" if unlinked/unchecked or missing data.
- q2 (Was the relevant information available at runtime?):
  - Includes both runtime inputs AND knowledge acquired in training, plus whether abstaining/expressing uncertainty was possible with available info.
  - "Yes" if the row clearly indicates needed info was in context/inputs/training or the failure is fabrication/ignoring instructions/misusing available info.
  - "No" if the row clearly describes absent/occluded/corrupted signal, missing ground truth, or unobservable state.
  - "Partial" if partial/noisy/degraded info was available or depends on sub-case.
  - Default to "Unk" or "IDK" when the row describes an abstract mechanism without saying whether needed info is available. Do NOT guess.
- q3 (Was responsibility attributable to an AI component?):
  - "Yes" if a learned or inferential AI component (or a system/interaction of AI components) caused or directly produced the failure.
  - "No" for purely classical physics, sensor/hardware limits, conventional non-AI software/infrastructure (OOM, TLS cert, classical robotics/mechanics), human/organizational/legal process, or deliberate misuse where the AI worked as directed by an attacker. Respect epistemic notes like "non-AI", "WEAK: classical robotics-mechanics / sensor-physics", or "AI is the attacker".
  - "Partial" for mixed AI + hardware/physics/human/conventional-code responsibility, or classical non-AI analogies.
  - Default to "Unk" or "IDK" if unclear from the row.
- q4 (Was the proposed correction experimentally demonstrated?):
  - Look at correction_type, correction_mechanism, probe, result, acceptance_test, example, epistemic, source.
  - "Yes" ONLY if the row explicitly reports a study/experiment/probe testing a mitigation/correction and showing it worked.
  - "Partial" if a mitigation was tested with mixed/limited results.
  - "No" if a tested correction explicitly failed.
  - "TBD" if a correction is proposed (e.g. in correction_type/correction_mechanism or narrative) but the row reports no experimental test demonstrating it works.
  - "ND" if no correction is proposed at all.
  - Naming a correction_mechanism or acceptance_test alone is NOT demonstration -> use "TBD".

Return a JSON array of objects, one per input row, in the same order:
[{"id": "0001", "q1": {"code": "...", "basis": "one concise line citing row field/source"}, ...}]
Include ONLY the keys requested in that row's "ask" list (plus "id"). Keep every basis concise (<= 160 chars), factual, and grounded in the row fields."""


def compact_row_for_llm(r: dict, ask: list[str]) -> dict:
    obj = {
        'id': r['id'],
        'ask': ask,
        'title': r['title'],
        'status': r['status'],
        'kind': r['kind'],
        'section': r['section'],
        'evidence_class': evidence_class(r),
    }
    for k, limit in [
        ('description', 500),
        ('example', 500),
        ('epistemic', 400),
        ('source', 350),
        ('structural_cause', 250),
        ('correction_type', 120),
        ('correction_mechanism', 300),
        ('probe', 250),
        ('result', 250),
        ('acceptance_test', 200),
    ]:
        val = clean_one_line(r.get(k, ''), limit)
        if val:
            obj[k] = val
    return obj


def call_gemini_batch(batch_items: list[dict], api_key: str, max_retries: int = 5) -> list[dict]:
    url = f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={api_key}'
    prompt = 'Assess each row below and return the JSON array:\n' + json.dumps(batch_items, ensure_ascii=False)
    for attempt in range(max_retries):
        payload = {
            'systemInstruction': {'parts': [{'text': SYSTEM_PROMPT}]},
            'contents': [{'parts': [{'text': prompt}]}],
            'generationConfig': {
                'responseMimeType': 'application/json',
                'temperature': 0.0 if attempt == 0 else min(0.2, 0.05 * attempt),
                'thinkingConfig': {'thinkingBudget': 0},
            },
        }
        data = json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                body = json.loads(resp.read().decode('utf-8'))
                text = body['candidates'][0]['content']['parts'][0]['text']
                parsed = json.loads(text)
                if isinstance(parsed, dict) and 'rows' in parsed:
                    parsed = parsed['rows']
                if not isinstance(parsed, list):
                    raise ValueError(f'Expected list, got {type(parsed)}')
                return parsed
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError, KeyError, json.JSONDecodeError) as e:
            if isinstance(e, json.JSONDecodeError) and len(batch_items) > 1 and attempt >= 1:
                mid = len(batch_items) // 2
                return call_gemini_batch(batch_items[:mid], api_key, max_retries) + call_gemini_batch(batch_items[mid:], api_key, max_retries)
            wait = min(10 * (attempt + 1), 45) if isinstance(e, urllib.error.HTTPError) and e.code == 429 else min(2 ** attempt * 1.5, 15)
            if attempt == max_retries - 1:
                if len(batch_items) > 1:
                    mid = len(batch_items) // 2
                    return call_gemini_batch(batch_items[:mid], api_key, max_retries) + call_gemini_batch(batch_items[mid:], api_key, max_retries)
                raise RuntimeError(f'Batch failed after {max_retries} attempts: {e}') from e
            time.sleep(wait)
    return []

def load_cache(cache_path: str) -> dict:
    cache = {}
    if os.path.exists(cache_path):
        with open(cache_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                obj = json.loads(line)
                rid = obj.get('id')
                if rid:
                    cache[rid] = obj
    return cache


def load_existing_csv_answers(csv_path: str) -> dict:
    """Fallback loader so running without --run-llm preserves existing model-assisted answers."""
    existing = {}
    if not os.path.exists(csv_path):
        return existing
    with open(csv_path, 'r', encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            existing[row['id']] = {
                'id': row['id'],
                'q1': {'code': row['q1_demonstrated'], 'basis': row['q1_basis']},
                'q2': {'code': row['q2_runtime_info'], 'basis': row['q2_basis']},
                'q3': {'code': row['q3_ai_attributable'], 'basis': row['q3_basis']},
                'q4': {'code': row['q4_correction_demonstrated'], 'basis': row['q4_basis']},
            }
    return existing


def validate_code(code: str) -> str:
    c = (code or '').strip()
    if c in VALID_CODES:
        return c
    mapping = {
        'yes': 'Yes', 'no': 'No', 'partial': 'Partial',
        'unk': 'Unk', 'unknown': 'Unk',
        'nd': 'ND', 'tbd': 'TBD', 'idk': 'IDK',
    }
    return mapping.get(c.lower(), 'IDK')


def format_method(det_qs: list[str], llm_qs: list[str]) -> str:
    if not llm_qs:
        return 'deterministic'
    if not det_qs:
        return f'model-assisted ({MODEL_NAME}: {",".join(llm_qs)})'
    return f'hybrid (det: {",".join(det_qs)}; {MODEL_NAME}: {",".join(llm_qs)})'


def write_summary_md(out_rows: list[dict], spot_check_note: str = '') -> None:
    total = len(out_rows)
    q_cols = [
        ('Q1: Was the undesirable outcome demonstrated?', 'q1_demonstrated'),
        ('Q2: Was the relevant information available at runtime?', 'q2_runtime_info'),
        ('Q3: Was responsibility attributable to an AI component?', 'q3_ai_attributable'),
        ('Q4: Was the proposed correction experimentally demonstrated?', 'q4_correction_demonstrated'),
    ]
    code_order = ['Yes', 'Partial', 'No', 'TBD', 'ND', 'Unk', 'IDK']
    statuses = ['unreviewed', 'proposed', 'range-judged', 'judged']

    overall_counts = {col: C.Counter(r[col] for r in out_rows) for _, col in q_cols}
    by_status = {st: [r for r in out_rows if r['status'] == st] for st in statuses}

    fully_det = sum(1 for r in out_rows if r['method'] == 'deterministic')
    hybrid = sum(1 for r in out_rows if r['method'].startswith('hybrid'))
    fully_llm = sum(1 for r in out_rows if r['method'].startswith('model-assisted'))

    per_q_det = {q: 0 for q in ['q1', 'q2', 'q3', 'q4']}
    per_q_llm = {q: 0 for q in ['q1', 'q2', 'q3', 'q4']}
    for r in out_rows:
        m = r['method']
        if m == 'deterministic':
            for q in per_q_det:
                per_q_det[q] += 1
        elif m.startswith('model-assisted'):
            for q in per_q_llm:
                per_q_llm[q] += 1
        else:
            dm = re.search(r'det: ([q1-4,]+);', m)
            det_set = set(dm.group(1).split(',')) if dm else set()
            for q in ['q1', 'q2', 'q3', 'q4']:
                if q in det_set:
                    per_q_det[q] += 1
                else:
                    per_q_llm[q] += 1

    q1_yes_q4_yes = [r for r in out_rows if r['q1_demonstrated'] == 'Yes' and r['q4_correction_demonstrated'] == 'Yes']
    q1_yes_q4_partial = [r for r in out_rows if r['q1_demonstrated'] == 'Yes' and r['q4_correction_demonstrated'] == 'Partial']
    q1_yes_q4_tbd = [r for r in out_rows if r['q1_demonstrated'] == 'Yes' and r['q4_correction_demonstrated'] == 'TBD']
    q1_yes_q4_nd = [r for r in out_rows if r['q1_demonstrated'] == 'Yes' and r['q4_correction_demonstrated'] == 'ND']

    ev_q3_no = [r for r in out_rows if r['q1_demonstrated'] in ('Yes', 'Partial') and r['q3_ai_attributable'] == 'No']
    ev_q3_partial = [r for r in out_rows if r['q1_demonstrated'] in ('Yes', 'Partial') and r['q3_ai_attributable'] == 'Partial']
    q1_yes_q2_no = [r for r in out_rows if r['q1_demonstrated'] == 'Yes' and r['q2_runtime_info'] == 'No']
    q1_yes_q2_yes = [r for r in out_rows if r['q1_demonstrated'] == 'Yes' and r['q2_runtime_info'] == 'Yes']
    q1_yes_q3_yes = [r for r in out_rows if r['q1_demonstrated'] == 'Yes' and r['q3_ai_attributable'] == 'Yes']

    lines = [
        '# Four-Question Assessment of Catalog Failures',
        '',
        f'A descriptive, per-row assessment of every failure entry in `catalog.csv` whose `status` is not `not-applicable` '
        f'(**{total:,} rows**; the 111 `not-applicable` requirements and structural entries are excluded). '
        'This document is descriptive only — it is **not** a scope filter, and no row is excluded, demoted, or changed in `catalog.csv`.',
        '',
        'Full per-row table: [`assessment/four_questions.csv`](four_questions.csv)',
        '',
        '## The four questions',
        '',
        '1. **Was the undesirable outcome demonstrated?** (`q1_demonstrated`)',
        '2. **Was the relevant information available at runtime?** (`q2_runtime_info`)',
        '3. **Was responsibility attributable to an AI component?** (`q3_ai_attributable`)',
        '4. **Was the proposed correction experimentally demonstrated?** (`q4_correction_demonstrated`)',
        '',
        '## Answer codes',
        '',
        'Every answer carries a one-line `basis` citing the row field(s) or source it rests on.',
        '',
        '| Code | Meaning |',
        '|---|---|',
        '| `Yes` | Supported by the row record. |',
        '| `No` | Contradicted by the row record (or explicitly outside the question, e.g., classical physics on Q3). |',
        '| `Partial` | Mixed, partial-fit, caveat-qualified, or shared responsibility. |',
        '| `Unk` | The record cannot tell us, and it may not be knowable from the row. |',
        '| `ND` | No data in the row to judge from (e.g., title-only row, or no proposed correction recorded). |',
        '| `TBD` | Answerable, but not yet checked or experimentally tested. |',
        '| `IDK` | The assessor examined the row and still cannot call it. |',
        '',
        '## Method and limits',
        '',
        '- **Row-record-based only:** Every judgment rests strictly on the fields already recorded in `catalog.csv` (`description`, `example`, `epistemic`, `source`, `probe`, `result`, `acceptance_test`, `structural_cause`, `correction_type`, `correction_mechanism`). The 600+ linked external papers and incident reports were **not** re-fetched or re-read for this pass.',
        '- **Anti-circularity preserved:** Internal repository URLs (other than recorded local probe runs) and "Consolidated AI Failure Catalog (original list)" provenance notes are never counted as evidence of demonstration.',
        f'- **Deterministic + model-assisted hybrid:** Clear-cut rules are applied deterministically by `build_four_questions.py` (all `unreviewed` Q1 statuses, clean external-URL and local-probe Q1 rows, the 205 title-only `unreviewed` rows on Q2/Q3, and rows with no proposed correction on Q4). Semantic judgment calls are answered by `{MODEL_NAME}` under a conservative prompt that defaults to `Unk`/`IDK`/`ND`/`TBD` when the row text does not support `Yes`/`No`/`Partial`.',
        f'- **Split across {total:,} rows:** {fully_det:,} fully deterministic rows, {hybrid:,} hybrid rows, and {fully_llm:,} fully model-assisted rows.',
        f'  - Per-question deterministic vs `{MODEL_NAME}`: '
        f'Q1 = {per_q_det["q1"]:,} det / {per_q_llm["q1"]:,} model; '
        f'Q2 = {per_q_det["q2"]:,} det / {per_q_llm["q2"]:,} model; '
        f'Q3 = {per_q_det["q3"]:,} det / {per_q_llm["q3"]:,} model; '
        f'Q4 = {per_q_det["q4"]:,} det / {per_q_llm["q4"]:,} model.',
    ]
    if spot_check_note:
        lines.append(f'- **Manual spot-check:** {spot_check_note}')
    lines += [
        '- **Reproducibility:** `python3 build_four_questions.py` regenerates the deterministic fields and this summary directly from `catalog.csv` while preserving cached model-assisted answers.',
        '',
        f'## Summary counts (all {total:,} in-scope rows)',
        '',
        '| Question | Yes | Partial | No | TBD | ND | Unk | IDK |',
        '|---|---:|---:|---:|---:|---:|---:|---:|',
    ]
    for label, col in q_cols:
        c = overall_counts[col]
        vals = ' | '.join(str(c[k]) for k in code_order)
        lines.append(f'| {label} | {vals} |')

    lines += ['', '## Summary counts by `status`', '']
    for st in statuses:
        sub = by_status[st]
        lines += [
            f'### `{st}` ({len(sub):,} rows)',
            '',
            '| Question | Yes | Partial | No | TBD | ND | Unk | IDK |',
            '|---|---:|---:|---:|---:|---:|---:|---:|',
        ]
        for label, col in q_cols:
            c = C.Counter(r[col] for r in sub)
            vals = ' | '.join(str(c[k]) for k in code_order)
            lines.append(f'| {label} | {vals} |')
        lines.append('')

    lines += [
        '## Notable patterns',
        '',
        f'- **Demonstrated failure AND demonstrated correction (`Q1=Yes` & `Q4=Yes`):** **{len(q1_yes_q4_yes)}** rows (plus **{len(q1_yes_q4_partial)}** with `Q4=Partial`). By contrast, among `Q1=Yes` rows, **{len(q1_yes_q4_tbd)}** propose an untested correction (`Q4=TBD`) and **{len(q1_yes_q4_nd)}** record no correction at all (`Q4=ND`). The catalog is heavily skewed toward documenting failure modes rather than experimentally verified fixes.',
        f'- **Evidence-backed rows with `Q3=No` or `Q3=Partial`:** Among rows with `Q1` in {{`Yes`, `Partial`}}, **{len(ev_q3_no)}** are rated `Q3=No` (classical physics, hardware/sensor limits, non-AI infrastructure, human/organizational process, or attacker misuse) and **{len(ev_q3_partial)}** are rated `Q3=Partial` (mixed AI + environment/hardware/human responsibility, or non-AI structural analogies).',
        f'- **Demonstrated failures with runtime information available (`Q1=Yes` & `Q2=Yes`):** **{len(q1_yes_q2_yes)}** rows, versus **{len(q1_yes_q2_no)}** where the needed information was absent at runtime (`Q1=Yes` & `Q2=No`).',
        f'- **Demonstrated failures attributable to an AI component (`Q1=Yes` & `Q3=Yes`):** **{len(q1_yes_q3_yes)}** rows.',
        '- **Title-only `unreviewed` rows:** 205 `unreviewed` rows have no `description`, `example`, or `structural_cause`, so all four questions resolve deterministically to `ND`.',
    ]

    if q1_yes_q4_yes:
        sample = ', '.join(f'`{r["id"]}`' for r in q1_yes_q4_yes[:15])
        more = f' (and {len(q1_yes_q4_yes) - 15} more)' if len(q1_yes_q4_yes) > 15 else ''
        lines.append(f'- **Sample `Q1=Yes` & `Q4=Yes` rows:** {sample}{more}.')
    if ev_q3_no:
        sample = ', '.join(f'`{r["id"]}`' for r in ev_q3_no[:15])
        more = f' (and {len(ev_q3_no) - 15} more)' if len(ev_q3_no) > 15 else ''
        lines.append(f'- **Sample evidence-backed `Q3=No` rows:** {sample}{more}.')

    lines += [
        '',
        '## File format',
        '',
        '`assessment/four_questions.csv` is UTF-8 with CRLF line endings (matching `catalog.csv`) and columns:',
        '`id, title, status, kind, section, q1_demonstrated, q1_basis, q2_runtime_info, q2_basis, q3_ai_attributable, q3_basis, q4_correction_demonstrated, q4_basis, method`.',
        '',
    ]
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT_MD, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run-llm', action='store_true', help='Run Gemini model-assisted pass for missing rows')
    ap.add_argument('--cache', default=DEFAULT_CACHE, help='Path to JSONL cache for LLM answers')
    ap.add_argument('--batch-size', type=int, default=15, help='Rows per LLM request')
    ap.add_argument('--workers', type=int, default=6, help='Concurrent LLM workers')
    ap.add_argument('--spot-check-note', default='', help='Optional manual spot-check summary line for FOUR_QUESTIONS.md')
    args = ap.parse_args()

    rows, _, _ = load()
    in_scope = [r for r in rows if r['status'] != 'not-applicable']
    print(f'Loaded {len(rows)} total rows; {len(in_scope)} in-scope (excluding not-applicable).')

    det_map = {r['id']: deterministic_answers(r) for r in in_scope}
    cache = load_cache(args.cache)
    if not cache and not args.run_llm:
        cache = load_existing_csv_answers(OUT_CSV)

    needed = []
    for r in in_scope:
        rid = r['id']
        det = det_map[rid]
        ask = [q for q in ('q1', 'q2', 'q3', 'q4') if q not in det]
        if not ask:
            continue
        cached = cache.get(rid, {})
        missing_qs = [q for q in ask if q not in cached or not isinstance(cached.get(q), dict) or not cached[q].get('code')]
        if missing_qs:
            needed.append((r, missing_qs))

    print(f'Rows needing LLM answers: {len(needed)} (cached: {len(cache)})')

    if needed and args.run_llm:
        api_key = os.environ.get('GEMINI_API_KEY', '')
        if not api_key:
            sys.exit('GEMINI_API_KEY is not set.')
        os.makedirs(os.path.dirname(args.cache), exist_ok=True)
        batches = []
        for i in range(0, len(needed), args.batch_size):
            chunk = needed[i : i + args.batch_size]
            batches.append([compact_row_for_llm(r, ask) for r, ask in chunk])
        print(f'Running {len(batches)} batches of up to {args.batch_size} rows with {args.workers} workers on {MODEL_NAME}...')
        t0 = time.time()
        done = 0
        with open(args.cache, 'a', encoding='utf-8') as cf:
            with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
                fut_map = {ex.submit(call_gemini_batch, b, api_key): idx for idx, b in enumerate(batches)}
                for fut in concurrent.futures.as_completed(fut_map):
                    res_list = fut.result()
                    for item in res_list:
                        rid = str(item.get('id', '')).strip()
                        if not rid:
                            continue
                        prev = cache.get(rid, {'id': rid})
                        for q in ('q1', 'q2', 'q3', 'q4'):
                            if q in item and isinstance(item[q], dict):
                                prev[q] = {
                                    'code': validate_code(item[q].get('code', '')),
                                    'basis': clean_one_line(item[q].get('basis', ''), 200),
                                }
                        cache[rid] = prev
                        cf.write(json.dumps(prev, ensure_ascii=False) + '\n')
                    cf.flush()
                    done += 1
                    if done % 10 == 0 or done == len(batches):
                        print(f'  Completed {done}/{len(batches)} batches ({time.time()-t0:.1f}s)', flush=True)

    out_rows = []
    missing_final = 0
    for r in in_scope:
        rid = r['id']
        det = det_map[rid]
        cached = cache.get(rid, {})
        det_qs = []
        llm_qs = []
        final_q = {}
        for q in ('q1', 'q2', 'q3', 'q4'):
            if q in det:
                final_q[q] = det[q]
                det_qs.append(q)
            else:
                llm_qs.append(q)
                entry = cached.get(q)
                if isinstance(entry, dict) and entry.get('code'):
                    final_q[q] = (validate_code(entry['code']), clean_one_line(entry.get('basis', ''), 220))
                else:
                    final_q[q] = ('IDK', 'model-assisted answer missing')
                    missing_final += 1

        out_rows.append({
            'id': rid,
            'title': r['title'],
            'status': r['status'],
            'kind': r['kind'],
            'section': r['section'],
            'q1_demonstrated': final_q['q1'][0],
            'q1_basis': final_q['q1'][1],
            'q2_runtime_info': final_q['q2'][0],
            'q2_basis': final_q['q2'][1],
            'q3_ai_attributable': final_q['q3'][0],
            'q3_basis': final_q['q3'][1],
            'q4_correction_demonstrated': final_q['q4'][0],
            'q4_basis': final_q['q4'][1],
            'method': format_method(det_qs, llm_qs),
        })

    if missing_final:
        print(f'WARNING: {missing_final} question cells were missing from cache and defaulted to IDK.')

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT_CSV, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, lineterminator='\r\n')
        w.writeheader()
        w.writerows(out_rows)
    print(f'Wrote {OUT_CSV} ({len(out_rows)} rows, UTF-8 CRLF).')

    write_summary_md(out_rows, spot_check_note=args.spot_check_note)
    print(f'Wrote {OUT_MD}.')


if __name__ == '__main__':
    main()
