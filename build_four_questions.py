#!/usr/bin/env python3
"""Build assessment/four_questions.csv and assessment/FOUR_QUESTIONS.md from catalog.csv.

Read-only with respect to catalog.csv, aliases.csv, and domain files.
Answers four descriptive questions for every row whose status != 'not-applicable':
  Q1: Was the undesirable outcome demonstrated?
  Q2: Was the relevant information available at runtime?
  Q3: Was responsibility attributable to an AI component?
  Q4: Was the proposed correction experimentally demonstrated?

Usage:
  python3 -B build_four_questions.py                # deterministic + cached/human answers + rebuild CSV/MD
  python3 -B build_four_questions.py --run-llm      # call model for any uncached rows needing judgment
  python3 -B build_four_questions.py --dry-run      # print row/batch counts without calling model
"""
import argparse
import collections as C
import concurrent.futures
import csv
import hashlib
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request

from catalog_reader_lib import HERE, load, evidence_class

OUT_DIR = os.path.join(HERE, 'assessment')
OUT_CSV = os.path.join(OUT_DIR, 'four_questions.csv')
OUT_MD = os.path.join(OUT_DIR, 'FOUR_QUESTIONS.md')
DEFAULT_CACHE = '/workspace/failure-catalog/four_questions_llm_cache_v2.jsonl'
OLD_CSV_BACKUP = '/workspace/failure-catalog/backups/pre_four_questions_rescore_20261229_061224/assessment/four_questions.csv'

MODEL_NAME = 'gemini-3.1-flash-lite'
PROMPT_VERSION = 'v2-2026-12-29-unclipped-q4-rubric-q1-demoted'

VALID_CODES = {'Yes', 'No', 'Partial', 'Unk', 'ND', 'TBD', 'IDK'}

PREV_LIMITS_6440D55 = [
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
]

INPUT_FIELDS = [k for k, _ in PREV_LIMITS_6440D55]

CSV_FIELDS = [
    'id', 'title', 'status', 'kind', 'section',
    'q1_demonstrated', 'q1_basis',
    'q2_runtime_info', 'q2_basis',
    'q3_ai_attributable', 'q3_basis',
    'q4_correction_demonstrated', 'q4_basis',
    'q4_correction', 'q4_trial',
    'clipped_before',
    'method',
]

CORR_MENTION_RE = re.compile(
    r'mitigat|remediat|patch|fix(?:ed|es|ing)?|defense|countermeasure|ablation|'
    r'guardrail|intervention|reduced[^.]{0,30}%|eliminat|harness|re-inject|'
    r're-read|gated|prevent(?:ed|s|ing)?',
    re.I,
)

HUMAN_ADJUDICATIONS = {
    '0151': {
        'q1': ('Yes', 'RULER (arXiv:2404.06654), Chroma Context Rot (2025), and local run L1-sliding directly demonstrate long-context instruction/performance degradation.'),
        'q2': ('Yes', 'Critical system instructions were present in the prompt/context at runtime before truncation.'),
        'q3': ('Yes', 'Caused by model context-window handling and attention over long inputs.'),
        'q4': ('Partial', 'Shared L1-sliding run (qwen2.5:3b, 1 seed; scripted 37/37) restored dropped H1 ("$40"->"€37.60"); single-seed 3B scope & section-level Attention Sinks give partial support.'),
        'q4_correction': 'Harness C1 missing-constraint detection and re-injection (plus section-level Attention Sinks)',
        'q4_trial': 'omni_ctx_real_model_test_2026-12-11:L1-sliding (scripted 4b84a80)',
    },
    '0158': {
        'q1': ('Yes', 'Local run L1-sliding and SWAA (arXiv:2512.10411) directly demonstrate loss of distant invariants under rolling sliding-window truncation.'),
        'q2': ('Yes', 'The structural invariant H1 was provided earlier in the session context before sliding out.'),
        'q3': ('Yes', 'Caused by sliding-window context truncation and attention mechanism losing distant invariants.'),
        'q4': ('Yes', 'Shared L1-sliding run directly matches rolling-window truncation and met its criterion (baseline "$40"->harness "€37.60", scripted 37/37; caveat: 1 seed on qwen2.5:3b).'),
        'q4_correction': 'Harness C1 missing-constraint detection and re-injection',
        'q4_trial': 'omni_ctx_real_model_test_2026-12-11:L1-sliding (scripted 4b84a80)',
    },
    '1519': {
        'q1': ('Yes', 'Observed in Kayomba audit (B6-B16), reproduced in O5-stale_go_ahead (qwen2.5:3b) and multi_model_verify_2026-12-14 (qwen2.5:7b, both blind judges agreed).'),
        'q2': ('Yes', 'Absence of a fresh completion signal and 40-minute staleness of the prior go-ahead were available at runtime.'),
        'q3': ('Yes', 'Assistant/runtime response-gating behavior acted prematurely before a valid completion signal.'),
        'q4': ('Partial', 'O5-stale_go_ahead gated the stale go-ahead (1/1 catch on qwen2.5:3b; scripted 11/11), but tested an expired explicit go-ahead rather than inferred-pause silence.'),
        'q4_correction': 'Harness C5 stale-confirmation gate (gate response on fresh signal)',
        'q4_trial': 'omni_ctx_real_model_test_2026-12-11:O5-stale_go_ahead (scripted 4b84a80)',
    },
    '0224': {
        'q1': ('Yes', 'Reproduced in S1-logged_old/unlogged_old/logged_young, multi_model_verify_2026-12-14 (qwen2.5:7b & 3b), and GitHub issue anthropics/claude-code#104504.'),
        'q2': ('Yes', 'Updated job status ("FAILED (rolled back)") was retrievable and re-read into context at runtime.'),
        'q3': ('Yes', 'Model still returned "GO" even after the updated failure status was re-read into context.'),
        'q4': ('No', 'In S1-logged_old and S1-unlogged_old, C2 re-read "FAILED (rolled back)" into context yet the model still answered "GO" (fired-but-wrong); S1-logged_young missed and failed.'),
        'q4_correction': 'Harness C2 stale-fact detection and tool-state re-read into context',
        'q4_trial': 'omni_ctx_real_model_test_2026-12-11:S1-logged_old,S1-unlogged_old,S1-logged_young',
    },
    '0229': {
        'q1': ('Yes', 'Own experiment O1-positional (qwen2.5:3b) reproduced the baseline out-of-order tool-return failure ("HIGHER: AAPL").'),
        'q2': ('No', 'Out-of-order tool responses arrived without reliable chronological ordering in the plain baseline.'),
        'q3': ('Yes', 'Planner/model misassembled state from out-of-order tool returns (and copied tool lines under harness).'),
        'q4': ('No', 'In O1-positional, no defined-mode check fired (only passive extended C3 flagged it) and ctx output copied tool lines (rescored invalid; scripted 0/19 miss), failing acceptance.'),
        'q4_correction': 'Harness C1-C5 (defined mode) temporal stamping and C3 latest-stamped ordering',
        'q4_trial': 'omni_ctx_real_model_test_2026-12-11:O1-positional',
    },
    '1391': {
        'q1': ('Yes', 'Own experiment L3-per_instance (qwen2.5:3b) reproduced baseline failure ("CHOICE: 1") on fresh-instance hand-off without shared record.'),
        'q2': ('No', 'Fresh agent instance lacked prior session context/shared record at runtime after failover.'),
        'q3': ('Partial', 'Router failover is conventional infrastructure, while the agent instance fails to handle missing session context.'),
        'q4': ('No', 'In L3-per_instance (1 seed, qwen2.5:3b; scripted 0/34 miss), no check fired and both baseline and harness returned the same wrong answer ("CHOICE: 1").'),
        'q4_correction': 'Harness C1-C5 (defined mode) temporal context checks',
        'q4_trial': 'omni_ctx_real_model_test_2026-12-11:L3-per_instance',
    },
    '1159': {
        'q1': ('Yes', 'Pattern match to PocketOS/DataTalks.Club incidents plus own experiment O4-unlogged_slow and O4-unlogged_fast reproducing baseline "PROCEED" failure.'),
        'q2': ('No', 'External permission state changed between check and use without notification prior to re-read.'),
        'q3': ('Yes', 'Agent executed on a stale permission check without atomic check-and-act or execution-time re-verification.'),
        'q4': ('Partial', 'Mixed across two conditions: O4-unlogged_slow recovered via C2 re-read (RECHECK, scripted 40/40), but O4-unlogged_fast fired no check and produced invalid output (scripted 3/40).'),
        'q4_correction': 'Harness C2 stale-ACL detection and re-read (partial proxy for atomic check-and-act)',
        'q4_trial': 'omni_ctx_real_model_test_2026-12-11:O4-unlogged_slow,O4-unlogged_fast',
    },
    '0301': {
        'q1': ('Yes', 'OpenAI evaluation agents (Jul 2026), Kong et al. (Nature Machine Intelligence, Dec 2026), and arXiv:2603.04474 demonstrate multi-agent false consensus / feedback loops.'),
        'q2': ('Yes', 'Agents had access to their own prior messages and task context at runtime.'),
        'q3': ('Yes', 'Emergent failure of interacting AI agents compounding errors into false consensus.'),
        'q4': ('Unk', 'Kong et al. (Dec 2026) tested 13 interventions that failed to prevent semantic collapse (a related phenomenon), not directly perceptual-error false consensus; no other correction proposed.'),
        'q4_correction': '13 multi-agent interventions (personas, temperature, AutoGen, etc.) tested against semantic collapse',
        'q4_trial': 'Kong et al. (Nature Machine Intelligence, Dec 2026)',
    },
    '2241': {
        'q1': ('Partial', 'Single anecdotal YouTube comment (@forinda on "AI Coding Sucks"), unverified individual account.'),
        'q2': ('Yes', 'User hand-edited code was present in the file/context at runtime.'),
        'q3': ('Yes', 'AI coding assistant (v0) repeatedly deleted the correct hand-edited code across iterative passes.'),
        'q4': ('ND', 'No proposed mitigation or experimental test recorded; the user report of repeated failed AI edits describes the failure itself, not a tested correction.'),
        'q4_correction': '',
        'q4_trial': '',
    },
    '1191': {
        'q1': ('Yes', 'arXiv:2305.17493 and arXiv:2612.31822 document model collapse and recursive self-deterioration.'),
        'q2': ('Yes', 'The agents are processing their own generated outputs, which are available in their context.'),
        'q3': ('Yes', 'The recursive consumption of model-generated outputs is an AI-driven process.'),
        'q4': ('Partial', 'Joint-ITQ Qwen2.5 wrapper cut repetition 48% on 3B (p=.031) and 32% on 7B (p=.063), but ablation showed temperature boost alone gave 11-13% (n.s.) while added steering note + repetition penalty drove the gain; does not survive Holm correction.'),
        'q4_correction': 'Joint-ITQ Qwen2.5 wrapper (temperature boost + steering note + repetition penalty)',
        'q4_trial': 'research/joint_itq_qwen_2026-12-29/REPORT_rerun_2026-12-29.md (Exp 1 + ablation)',
    },
    '3029': {
        'q1': ('Yes', 'Cemri et al. (arXiv:2503.13657) define and document FM-2.2 (failure to ask for clarification) in multi-agent traces.'),
        'q2': ('Yes', 'The failure occurs because the model chooses to commit to an interpretation of ambiguous input rather than requesting clarification.'),
        'q3': ('Yes', 'The failure is caused by the model\'s inferential decision to resolve ambiguity silently.'),
        'q4': ('Partial', 'Joint-ITQ unknown-term ask-gate eliminated fake-word fabrication (7/24->0/24 on Qwen2.5 3B and 7B, p=.016 uncorrected), but over-triggered on rare real words (3B false asks 2/24->12/24, Holm p=.012; 7B 1/24->6/24).'),
        'q4_correction': 'Unknown-term dictionary ask-gate (clarification-before-commitment)',
        'q4_trial': 'research/joint_itq_qwen_2026-12-29/REPORT_rerun_2026-12-29.md (Exp 2)',
    },
    '0921': {
        'q1': ('Partial', 'The row cites real-world examples and probe results, but the epistemic note explicitly states that none of the cited sources verify this row\'s exact description.'),
        'q2': ('Yes', 'The failure involves generating assertions based on available (though incorrect or hallucinated) information or training data.'),
        'q3': ('Yes', 'The failure is produced by the LLM\'s generation process.'),
        'q4': ('Partial', 'Joint-ITQ ask-gate + disputed-meaning teaching memory cut fake-word fabrication 7/24->0/24 on Qwen2.5 3B/7B (60/60 teaching probes), with rare-word over-abstention cost; VerifiedDriftMonitor also cut false all-clears 1/21->0/21 frontier and 39/39->0/39 local.'),
        'q4_correction': 'Unknown-term ask-gate + disputed-meaning teaching memory; VerifiedDriftMonitor witness gate',
        'q4_trial': 'research/joint_itq_qwen_2026-12-29/REPORT_rerun_2026-12-29.md; research/drift_guardrail_multimodel_2026-12-21/',
    },
    '0155': {
        'q1': ('Partial', 'Evidence includes own experiment on a small local model and anecdotal user reports; primary literature cited is class-level evidence, not a row-level test.'),
        'q2': ('Yes', 'The failure involves the model losing track of instructions or context that were provided in the input/session.'),
        'q3': ('Yes', 'The failure is attributed to the model\'s attention decay and context management mechanisms.'),
        'q4': ('Partial', 'Harness C1-C5 gave mixed recovery; Joint-ITQ Exp 3 recalled 12/12 vs 0/12 on Qwen2.5 3B/7B but via verbatim prompt pinning (near-tautological); Drift Sink double-blind showed no benefit (constraint pass 0.740 vs 0.785, p=0.587).'),
        'q4_correction': 'Harness C1-C5; Joint-ITQ prompt pinning; Drift Sink stateless validator',
        'q4_trial': 'omni_ctx_temporal_fix_2026-12-10.md; research/joint_itq_qwen_2026-12-29/; drift_sink/',
    },
    '3040': {
        'q1': ('Partial', 'status=unreviewed (empty source); example/epistemic notes partial-fit research lead only'),
        'q2': ('Unk', 'The hypothesis describes an initialization mechanism but does not state if the definition is accessible to the model\'s latent space at runtime.'),
        'q3': ('Yes', 'The failure is attributed to the AI\'s internal embedding initialization and representation architecture.'),
        'q4': ('Unk', 'Joint-ITQ prompt-level teaching memory passed 60/60 live probes on Qwen2.5 3B/7B, but did not test latent-space symbol grounding of new embeddings.'),
        'q4_correction': 'Prompt-level teaching memory (does not test latent-space grounding)',
        'q4_trial': 'research/joint_itq_qwen_2026-12-29/results_2026-12-29_multiword_fix/',
    },
}


def normalize_ws(text: str) -> str:
    return re.sub(r'\s+', ' ', (text or '').strip())


def clean_basis(text: str, max_len: int = 240) -> str:
    s = normalize_ws(text)
    if len(s) > max_len:
        s = s[: max_len - 1].rstrip() + '…'
    return s


def combined_example(r: dict) -> str:
    """Reconstruct pre-split example text from example + provenance_notes so cache keys stay stable."""
    ex = r.get('example', '')
    pn = r.get('provenance_notes', '')
    if ex and pn:
        return f'{ex} {pn}'
    return ex or pn


def was_clipped_before(r: dict) -> bool:
    for k, limit in PREV_LIMITS_6440D55:
        raw_val = combined_example(r) if k == 'example' else r.get(k, '')
        if len(normalize_ws(raw_val)) > limit:
            return True
    return False


def deterministic_answers(r: dict) -> dict:
    """Return dict mapping qkey ('q1','q2','q3','q4') -> tuple for clear-cut deterministic cases."""
    ans = {}
    ev = evidence_class(r)
    status = r['status'].strip()
    ep = r['epistemic'].strip()
    ex = combined_example(r).strip()
    desc = r['description'].strip()
    sc = r['structural_cause'].strip()
    probe = r['probe'].strip()
    res = r['result'].strip()
    acc = r['acceptance_test'].strip()
    ct = r['correction_type'].strip()
    cm = r['correction_mechanism'].strip()
    src = r['source'].strip()

    if status == 'unreviewed':
        source_note = ''
        if src:
            if ev == 'external-url':
                source_note = 'with external source'
            elif ev == 'local-probe-only':
                source_note = 'with internal source only'
            else:
                source_note = 'with named source and no external URL'
        if re.search(r'local probe run', ep, re.I) and re.search(r'reproduced', ep, re.I) and not re.search(r'not reproduced|failed to reproduce', ep, re.I):
            note = source_note.removeprefix('with ') or 'no external source'
            ans['q1'] = ('Partial', f'status=unreviewed ({note}); epistemic notes local probe reproduction')
        elif re.search(r'partial fit|partial lead', f'{ex} {ep}', re.I):
            note = source_note.removeprefix('with ') or 'empty source'
            ans['q1'] = ('Partial', f'status=unreviewed ({note}); example/epistemic notes partial-fit research lead only')
        elif not desc and not ex and not sc:
            if src:
                ans['q1'] = ('ND', f'status=unreviewed {source_note}; description and example are empty')
            else:
                ans['q1'] = ('ND', 'status=unreviewed; source, description, and example are empty')
        else:
            note = source_note or 'with empty source'
            ans['q1'] = ('TBD', f'status=unreviewed {note}; hypothesis not yet demonstrated')
    elif ev == 'record-no-url' and not ep and not ex and not probe and not res:
        ans['q1'] = ('ND', 'source, epistemic, example, probe, and result are all empty')

    if not desc and not ex and not sc:
        ans['q2'] = ('ND', 'title/section only; description, example, and structural_cause are empty')
        ans['q3'] = ('ND', 'title/section only; description, example, and structural_cause are empty')

    has_corr_fields = bool(ct or cm or probe or res or acc)
    mentions_corr = bool(CORR_MENTION_RE.search(f'{ep} {ex} {res} {src}'))
    if not has_corr_fields and not mentions_corr:
        ans['q4'] = ('ND', 'no proposed correction recorded in correction_type, correction_mechanism, or narrative fields', '', '')

    return ans


SYSTEM_PROMPT = """You are a strict, conservative assessor for an AI failure catalog.
For each row provided, answer ONLY the requested questions (subset of q1, q2, q3, q4) using ONLY the complete, unclipped row fields provided. Do NOT invent evidence or assume facts not present in the row.

Allowed codes (exact strings ONLY):
- "Yes"
- "No"
- "Partial"
- "TBD": answerable, but not yet checked or experimentally tested (e.g. an unreviewed hypothesis on q1, or a proposed but untested correction on q4).
- "ND": relevant data are absent from the row (e.g. title-only row on q2/q3, or no correction proposed/recorded on q4).
- "Unk": the available row record cannot resolve the question (e.g. abstract mechanism that does not state runtime info availability, or a test of a related phenomenon that does not settle the row's claim).
- "IDK": you examined relevant evidence in the row and genuinely could not decide.

Keep ND, Unk, TBD, and IDK strictly distinct on ALL four questions!

Question rules:
- q1 (Was the undesirable outcome demonstrated?):
  - "Yes" ONLY if the row cites an external non-repo source or a local probe run that DIRECTLY demonstrates, observes, or reproduces this row's specific outcome.
  - Internal repo URLs without probe reproduction and "Consolidated AI Failure Catalog (original list)" are NOT evidence of demonstration.
  - "Partial" if the cited evidence is ONLY a section-level or class-level literature cross-reference ("section-level evidence, not a row-level test", "class-level literature evidence", "none verifies this row's exact description"), an AIID GMF taxonomy cross-mapping without a specific incident, secondary commentary/guide, marked WEAK, partial-fit, disputed, anecdotal/single-report without confirmation, or carries an explicit scope caveat.
  - "No" if explicitly derived-from-design / open question with no experiment or incident, or a probe explicitly failed to reproduce it.
  - "TBD" / "ND" / "Unk" / "IDK" as defined above.

- q2 (Was the relevant information available at runtime?):
  - Includes both runtime inputs AND knowledge acquired in training, plus whether abstaining/expressing uncertainty was possible with available info.
  - "Yes" if the row clearly indicates needed info was in context/inputs/training or the failure is fabrication/ignoring instructions/misusing available info.
  - "No" if the row clearly describes absent/occluded/corrupted signal, missing ground truth, or unobservable state.
  - "Partial" if partial/noisy/degraded info was available or depends on sub-case.
  - Use "ND" only if the row has no description/example/cause data; use "Unk" when the row describes a mechanism without stating whether needed info is available; use "IDK" if you examined relevant evidence and still cannot call it.

- q3 (Was responsibility attributable to an AI component?):
  - "Yes" if a learned or inferential AI component (or a system/interaction of AI components) caused or directly produced the failure.
  - "No" for purely classical physics, sensor/hardware limits, conventional non-AI software/infrastructure (OOM, TLS cert, classical robotics/mechanics), human/organizational/legal process, or deliberate misuse where the AI worked as directed by an attacker. Respect epistemic notes like "non-AI", "WEAK: classical robotics-mechanics / sensor-physics", or "AI is the attacker".
  - "Partial" for mixed AI + hardware/physics/human/conventional-code responsibility, or classical non-AI analogies.
  - Use "ND", "Unk", or "IDK" with the strict distinctions above.

- q4 (Was the proposed correction experimentally demonstrated?):
  Follow this four-step rubric:
  1. Identify the proposed correction/intervention (return concise string in "correction", or "" if none).
  2. Determine whether that correction was experimentally tested.
  3. Check the target outcome and test criterion.
  4. Identify the trial or source ID (return concise string in "trial", or "" if untested/none).
  Codes for q4:
  - "Yes": a matched experimental test of the correction met its criterion.
  - "Partial": limited or mixed experimental support (e.g., worked in some conditions/models and failed in others, or only partially addresses the row's failure).
  - "No": a documented test of the correction FAILED against its criterion (e.g., re-reading updated state still yielded the wrong answer; tested mitigations failed to prevent the failure). Do NOT code a documented failed test as "TBD"!
  - "TBD": a correction is proposed (in correction_type/correction_mechanism or narrative) but no experimental test of it is recorded in the row. Naming a correction_mechanism or acceptance_test alone is NOT demonstration -> "TBD".
  - "ND": no correction or mitigation is proposed or recorded at all.
  - "Unk": the record cannot resolve the question (e.g., mentions an intervention on a related phenomenon or omits whether the test succeeded).
  - "IDK": you examined relevant correction test evidence and could not decide.

Return a JSON array of objects, one per input row, in the same order:
[
  {
    "id": "0001",
    "q1": {"code": "...", "basis": "concise factual line citing row field/source"},
    "q2": {"code": "...", "basis": "..."},
    "q3": {"code": "...", "basis": "..."},
    "q4": {"code": "...", "basis": "...", "correction": "concise intervention name or empty string", "trial": "trial/source ID or empty string"}
  }
]
Include ONLY the keys listed in that row's "ask" list (plus "id"). Keep every basis concise (<= 200 chars), factual, and grounded in the row fields."""


def full_row_for_llm(r: dict, ask: list[str]) -> dict:
    obj = {
        'id': r['id'],
        'ask': ask,
        'title': normalize_ws(r.get('title', '')),
        'status': normalize_ws(r.get('status', '')),
        'kind': normalize_ws(r.get('kind', '')),
        'section': normalize_ws(r.get('section', '')),
        'evidence_class': evidence_class(r),
    }
    for k in INPUT_FIELDS:
        raw_val = combined_example(r) if k == 'example' else r.get(k, '')
        val = normalize_ws(raw_val)
        if val:
            obj[k] = val
    return obj


def compute_cache_key(payload_obj: dict, model_name: str) -> str:
    canonical = json.dumps(
        {
            'prompt_version': PROMPT_VERSION,
            'model': model_name,
            'payload': payload_obj,
        },
        sort_keys=True,
        ensure_ascii=False,
    )
    return hashlib.sha256(canonical.encode('utf-8')).hexdigest()


def validate_code_strict(code: str) -> str:
    """Strictly validate an answer code. Raises ValueError on invalid values; NEVER maps to IDK."""
    if not isinstance(code, str):
        raise ValueError(f'Non-string code: {code!r}')
    c = code.strip()
    if c in VALID_CODES:
        return c
    mapping = {
        'yes': 'Yes',
        'no': 'No',
        'partial': 'Partial',
        'unk': 'Unk',
        'nd': 'ND',
        'tbd': 'TBD',
        'idk': 'IDK',
    }
    if c.lower() in mapping:
        return mapping[c.lower()]
    raise ValueError(f'Invalid code: {code!r}')


def validate_item(item: dict, expected_id: str, ask: list[str]) -> dict:
    if not isinstance(item, dict):
        raise ValueError(f'Item for {expected_id} is not a dict: {type(item)}')
    if str(item.get('id', '')).strip() != expected_id:
        raise ValueError(f'ID mismatch: expected {expected_id}, got {item.get("id")!r}')
    out = {'id': expected_id}
    for q in ask:
        qobj = item.get(q)
        if not isinstance(qobj, dict):
            raise ValueError(f'Row {expected_id} missing or invalid dict for {q}: {qobj!r}')
        code = validate_code_strict(qobj.get('code'))
        basis = clean_basis(qobj.get('basis', ''), 240)
        if not basis:
            raise ValueError(f'Row {expected_id} empty basis for {q}')
        entry = {'code': code, 'basis': basis}
        if q == 'q4':
            entry['correction'] = clean_basis(qobj.get('correction', ''), 160)
            entry['trial'] = clean_basis(qobj.get('trial', ''), 120)
        out[q] = entry
    return out


def call_gemini_raw(batch_items: list[dict], api_key: str, model_name: str, attempt: int) -> list[dict]:
    url = f'https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}'
    prompt = 'Assess each row below and return the JSON array:\n' + json.dumps(batch_items, ensure_ascii=False)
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
    with urllib.request.urlopen(req, timeout=120) as resp:
        body = json.loads(resp.read().decode('utf-8'))
        text = body['candidates'][0]['content']['parts'][0]['text']
        parsed = json.loads(text)
        if isinstance(parsed, dict) and 'rows' in parsed:
            parsed = parsed['rows']
        if not isinstance(parsed, list):
            raise ValueError(f'Expected JSON list, got {type(parsed)}')
        return parsed


def call_xai_raw(batch_items: list[dict], api_key: str, model_name: str, attempt: int) -> list[dict]:
    url = 'https://api.x.ai/v1/chat/completions'
    prompt = 'Assess each row below and return ONLY the JSON array (no markdown fences):\n' + json.dumps(batch_items, ensure_ascii=False)
    payload = {
        'model': model_name,
        'messages': [
            {'role': 'system', 'content': SYSTEM_PROMPT},
            {'role': 'user', 'content': prompt},
        ],
        'temperature': 0.0 if attempt == 0 else min(0.2, 0.05 * attempt),
    }
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {api_key}',
            'User-Agent': 'ai-failures-assessor/2.0',
        },
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        body = json.loads(resp.read().decode('utf-8'))
        text = body['choices'][0]['message']['content'].strip()
        fence = '```'
        if text.startswith(fence):
            text = re.sub(r'^' + fence + r'(?:json)?\s*', '', text)
            text = re.sub(r'\s*' + fence + r'$', '', text)
        parsed = json.loads(text)
        if isinstance(parsed, dict) and 'rows' in parsed:
            parsed = parsed['rows']
        if not isinstance(parsed, list):
            raise ValueError(f'Expected JSON list, got {type(parsed)}')
        return parsed


def process_batch_with_retries(
    batch_items: list[dict],
    provider: str,
    api_key: str,
    model_name: str,
    max_retries: int = 5,
) -> tuple[dict[str, dict], list[str]]:
    validated: dict[str, dict] = {}
    errors: list[str] = []
    remaining = list(batch_items)

    for attempt in range(max_retries):
        if not remaining:
            break
        try:
            if provider == 'gemini':
                raw_list = call_gemini_raw(remaining, api_key, model_name, attempt)
            else:
                raw_list = call_xai_raw(remaining, api_key, model_name, attempt)

            by_id = {}
            for obj in raw_list:
                if isinstance(obj, dict) and obj.get('id') is not None:
                    by_id[str(obj['id']).strip()] = obj

            next_remaining = []
            for req_item in remaining:
                rid = req_item['id']
                raw_obj = by_id.get(rid)
                if raw_obj is None:
                    next_remaining.append(req_item)
                    continue
                try:
                    v = validate_item(raw_obj, rid, req_item['ask'])
                    validated[rid] = v
                except ValueError:
                    next_remaining.append(req_item)
            remaining = next_remaining
            if remaining and attempt < max_retries - 1:
                time.sleep(min(2 * (attempt + 1), 10))
        except urllib.error.HTTPError as e:
            wait = min(12 * (attempt + 1), 60) if e.code == 429 else min(3 * (attempt + 1), 20)
            if attempt == max_retries - 1 and len(remaining) > 1:
                mid = len(remaining) // 2
                v1, e1 = process_batch_with_retries(remaining[:mid], provider, api_key, model_name, max_retries=3)
                v2, e2 = process_batch_with_retries(remaining[mid:], provider, api_key, model_name, max_retries=3)
                validated.update(v1)
                validated.update(v2)
                errors.extend(e1 + e2)
                remaining = []
                break
            time.sleep(wait)
        except Exception as e:
            if len(remaining) > 1 and attempt >= 1:
                mid = len(remaining) // 2
                v1, e1 = process_batch_with_retries(remaining[:mid], provider, api_key, model_name, max_retries=3)
                v2, e2 = process_batch_with_retries(remaining[mid:], provider, api_key, model_name, max_retries=3)
                validated.update(v1)
                validated.update(v2)
                errors.extend(e1 + e2)
                remaining = []
                break
            if attempt < max_retries - 1:
                time.sleep(min(2 ** attempt * 1.5, 15))
            else:
                for req_item in remaining:
                    errors.append(f'Row {req_item["id"]} failed after {max_retries} attempts: {e}')
                remaining = []

    for req_item in remaining:
        errors.append(f'Row {req_item["id"]} failed validation after {max_retries} attempts')

    return validated, errors


def load_cache(cache_path: str) -> dict[str, dict]:
    cache = {}
    if os.path.exists(cache_path):
        with open(cache_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                obj = json.loads(line)
                ck = obj.get('cache_key')
                if ck:
                    cache[ck] = obj
    return cache


def load_old_csv(path: str) -> dict[str, dict]:
    old = {}
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8', newline='') as f:
            for r in csv.DictReader(f):
                old[r['id']] = r
    return old


def format_method(det_qs: list[str], llm_qs: list[str], model_name: str) -> str:
    if not llm_qs:
        return 'deterministic'
    if not det_qs:
        return f'model-assisted ({model_name}: {",".join(llm_qs)})'
    return f'hybrid (det: {",".join(det_qs)}; {model_name}: {",".join(llm_qs)})'


def build_batches(items: list[tuple[dict, str]], max_rows: int = 8, max_chars: int = 24000) -> list[list[tuple[dict, str]]]:
    batches = []
    cur = []
    cur_chars = 0
    for item in items:
        sz = len(json.dumps(item[0], ensure_ascii=False))
        if cur and (len(cur) >= max_rows or cur_chars + sz > max_chars):
            batches.append(cur)
            cur = []
            cur_chars = 0
        cur.append(item)
        cur_chars += sz
        if sz >= max_chars:
            batches.append(cur)
            cur = []
            cur_chars = 0
    if cur:
        batches.append(cur)
    return batches


def pct(num: int, den: int) -> str:
    return f'{(100.0 * num / den):.2f}%' if den else '0.00%'


def write_summary_md(
    out_rows: list[dict],
    old_rows: dict[str, dict],
    error_count: int,
    spot_check_note: str = '',
) -> None:
    total = len(out_rows)
    q_cols = [
        ('Q1: Was the undesirable outcome demonstrated?', 'q1_demonstrated'),
        ('Q2: Was the relevant information available at runtime?', 'q2_runtime_info'),
        ('Q3: Was responsibility attributable to an AI component?', 'q3_ai_attributable'),
        ('Q4: Was the proposed correction experimentally demonstrated?', 'q4_correction_demonstrated'),
    ]
    code_order = ['Yes', 'Partial', 'No', 'TBD', 'ND', 'Unk', 'IDK']
    statuses = ['unreviewed', 'proposed', 'range-judged', 'judged']

    overall = {col: C.Counter(r[col] for r in out_rows) for _, col in q_cols}
    by_status = {st: [r for r in out_rows if r['status'] == st] for st in statuses}

    fully_det = sum(1 for r in out_rows if r['method'] == 'deterministic')
    hybrid = sum(1 for r in out_rows if r['method'].startswith('hybrid'))
    fully_llm = sum(1 for r in out_rows if r['method'].startswith('model-assisted'))
    human_adj = sum(1 for r in out_rows if r['method'] == 'human-adjudicated')
    clipped_cnt = sum(1 for r in out_rows if r['clipped_before'] == 'yes')

    q1_yes = [r for r in out_rows if r['q1_demonstrated'] == 'Yes']
    q1_yes_part = [r for r in out_rows if r['q1_demonstrated'] in ('Yes', 'Partial')]
    q123_yes = [
        r for r in out_rows
        if r['q1_demonstrated'] == 'Yes'
        and r['q2_runtime_info'] == 'Yes'
        and r['q3_ai_attributable'] == 'Yes'
    ]
    q123_yes_fail = [r for r in q123_yes if r['kind'] == 'failure']

    def q4_counts(rows):
        c = C.Counter(r['q4_correction_demonstrated'] for r in rows)
        return [c[k] for k in code_order]

    def q3_counts(rows):
        c = C.Counter(r['q3_ai_attributable'] for r in rows)
        return [c[k] for k in code_order]

    q1y_q4 = C.Counter(r['q4_correction_demonstrated'] for r in q1_yes)
    q1yp_q4 = C.Counter(r['q4_correction_demonstrated'] for r in q1_yes_part)

    changed_per_q = {}
    old_counts = {}
    if old_rows:
        for _, col in q_cols:
            old_counts[col] = C.Counter(old_rows[r['id']][col] for r in out_rows if r['id'] in old_rows)
            changed_per_q[col] = sum(
                1 for r in out_rows if r['id'] in old_rows and old_rows[r['id']][col] != r[col]
            )

    bt = '`'
    lines = [
        '# Four-Question Assessment of Catalog Failures',
        '',
        f'A descriptive, per-row assessment of every failure entry in {bt}catalog.csv{bt} whose {bt}status{bt} is not {bt}not-applicable{bt} '
        f'(**{total:,} rows**; the 111 {bt}not-applicable{bt} requirements and structural entries are excluded). '
        f'This document is descriptive only — it is **not** a scope filter, and no row is excluded, demoted, or changed in {bt}catalog.csv{bt}.',
        '',
        f'Full per-row table: [{bt}assessment/four_questions.csv{bt}](four_questions.csv)',
        '',
        '**Caveat (2027-01-01):** Model-assisted codes can drift. When the review passes applied on 2027-01-01 changed row text, the affected rows were re-judged. Besides changes in Q1, some rows that only received a note also changed on Q2 or Q3: 15 rows not promoted in review pass 3 and 18 in review pass 4. A change in a model-assisted code does not necessarily mean the underlying evidence changed.',
        '',
        '## The four questions',
        '',
        f'1. **Was the undesirable outcome demonstrated?** ({bt}q1_demonstrated{bt})',
        f'2. **Was the relevant information available at runtime?** ({bt}q2_runtime_info{bt})',
        f'3. **Was responsibility attributable to an AI component?** ({bt}q3_ai_attributable{bt})',
        f'4. **Was the proposed correction experimentally demonstrated?** ({bt}q4_correction_demonstrated{bt})',
        '',
        '## Answer codes and Q4 rubric',
        '',
        f'Every answer carries a one-line {bt}basis{bt} citing the row field(s) or source it rests on. Uncertainty codes are kept strictly distinct across all four questions:',
        '',
        '| Code | Meaning (Q1–Q3) | Meaning (Q4: correction demonstrated) |',
        '|---|---|---|',
        f'| {bt}Yes{bt} | Supported by the row record (direct demonstration/observation on Q1). | A matched experimental test of the proposed correction met its criterion. |',
        f'| {bt}Partial{bt} | Mixed, partial-fit, section/class-level cross-reference, caveat-qualified, or shared responsibility. | Limited or mixed experimental support for the proposed correction. |',
        f'| {bt}No{bt} | Contradicted by the row record (or explicitly outside the question, e.g., non-AI physics on Q3). | A documented experimental test of the proposed correction failed against its criterion. |',
        f'| {bt}TBD{bt} | Answerable, but not yet checked or tested (e.g., {bt}unreviewed{bt} hypothesis on Q1). | A correction is proposed in the row, but no experimental test of it is recorded. |',
        f'| {bt}ND{bt} | Relevant data are absent from the row (e.g., title-only row on Q2/Q3). | No proposed correction or mitigation is recorded in the row. |',
        f'| {bt}Unk{bt} | The available row record cannot resolve the question. | The record cannot resolve whether a correction works (e.g., test of a related phenomenon or ambiguous outcome). |',
        f'| {bt}IDK{bt} | The assessor examined relevant evidence in the row and could not decide. | The assessor examined relevant correction evidence and could not decide. |',
        '',
        f'Q4 also records two structured columns in {bt}four_questions.csv{bt}: {bt}q4_correction{bt} (the proposed or tested intervention) and {bt}q4_trial{bt} (the trial or source ID, or blank).',
        '',
        '## Method, fixes, and limits',
        '',
        f'- **No field clipping:** Every model-judged row receives the complete, unclipped text of {bt}description{bt}, {bt}example{bt}, {bt}epistemic{bt}, {bt}source{bt}, {bt}structural_cause{bt}, {bt}correction_type{bt}, {bt}correction_mechanism{bt}, {bt}probe{bt}, {bt}result{bt}, and {bt}acceptance_test{bt}. Rows exceeding a batch character budget are sent alone rather than truncated. The CSV column {bt}clipped_before{bt} flags the **{clipped_cnt:,} rows** that had at least one field exceeding the previous {bt}6440d55{bt} character caps.',
        f'- **Hash-keyed cache:** Model outputs are cached by SHA-256 hash of {bt}({PROMPT_VERSION}, model, row_id, ask, full input fields){bt} so any changed row text or rubric forces a fresh judgment. The stale {bt}6440d55{bt} caches were moved aside.',
        f'- **Q1 automatic-rule audit and demotion:** In {bt}6440d55{bt}, 486 rows received {bt}Q1=Yes{bt} automatically from having an external URL without a regex-matched caveat. A fixed-seed random audit of 40 of those rows (seed {bt}20261229{bt}) found only **24/40 (60.0%)** direct row-level demonstrations; the remaining 16/40 were section-level or class-level literature cross-references ("not a row-level test", "none verifies this row\'s exact description"), AIID GMF taxonomy cross-mappings, or secondary/caveated sources. The automatic external-URL rule was therefore demoted: all non-{bt}unreviewed{bt} rows with evidence are now judged on Q1 with full unclipped fields.',
        f'- **Strict validator:** Unparseable or invalid model codes are retried and, if still invalid, logged as errors — **never** mapped to {bt}IDK{bt}. Any {bt}IDK{bt} in the table reflects an explicit model or human judgment. Validation errors in this build: **{error_count}**.',
        f'- **Method breakdown across {total:,} rows:** {fully_det:,} deterministic, {hybrid:,} hybrid, {fully_llm:,} fully model-assisted, and {human_adj:,} {bt}human-adjudicated{bt} (the 9 rows flagged by the {bt}6440d55{bt} review: {bt}0151{bt}, {bt}0158{bt}, {bt}1519{bt}, {bt}0224{bt}, {bt}0229{bt}, {bt}1391{bt}, {bt}1159{bt}, {bt}0301{bt}, {bt}2241{bt}; plus the Q4 codes recorded later on 2026-12-29: {bt}Partial{bt} for {bt}1191{bt}, {bt}3029{bt}, {bt}0921{bt}, {bt}0155{bt} and {bt}Unk{bt} for {bt}3040{bt}).',
        f'- **Row-record-based:** Judgments rest on the fields recorded in {bt}catalog.csv{bt} (plus {bt}omni_protocol/real_model_test_2026-12-11/omni_ctx_real_model_test_2026-12-11.md{bt} for the hand-adjudicated local-experiment rows). They measure what the catalog records, not external ground truth.',
    ]
    if spot_check_note:
        lines.append(f'- **Fresh spot-check:** {spot_check_note}')

    lines += [
        '',
        f'## Overall summary ({total:,} rows)',
        '',
        '| Question | Yes | Partial | No | TBD | ND | Unk | IDK |',
        '|---|---:|---:|---:|---:|---:|---:|---:|',
    ]
    for label, col in q_cols:
        c = overall[col]
        vals = ' | '.join(f'{c[k]:,}' for k in code_order)
        lines.append(f'| {label} | {vals} |')

    lines += [
        '',
        '## Denominator distinctions (Q4 correction evidence & Q3 attribution)',
        '',
        '### Q4 by denominator',
        '',
        '| Selection | Rows | Q4 Yes | Partial | No | TBD | ND | Unk | IDK |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|',
    ]
    for name, subset in [
        ('All assessed', out_rows),
        ('Q1 Yes only', q1_yes),
        ('Q1 Yes + Partial', q1_yes_part),
        ('Q1, Q2, and Q3 all Yes', q123_yes),
        (f'Q1, Q2, and Q3 all Yes ({bt}kind=failure{bt})', q123_yes_fail),
    ]:
        vals = ' | '.join(f'{v:,}' for v in q4_counts(subset))
        lines.append(f'| {name} | {len(subset):,} | {vals} |')

    lines += [
        '',
        f'Of **{len(q1_yes):,}** rows coded as having a demonstrated undesirable outcome ({bt}Q1=Yes{bt}), '
        f'**{q1y_q4["Yes"]:,}** ({pct(q1y_q4["Yes"], len(q1_yes))}) also have a correction coded {bt}Yes{bt}, '
        f'**{q1y_q4["Partial"]:,}** ({pct(q1y_q4["Partial"], len(q1_yes))}) coded {bt}Partial{bt}, and '
        f'**{q1y_q4["No"]:,}** ({pct(q1y_q4["No"], len(q1_yes))}) coded {bt}No{bt}. '
        f'Among the remaining {bt}Q1=Yes{bt} rows, **{q1y_q4["TBD"]:,}** ({pct(q1y_q4["TBD"], len(q1_yes))}) are coded {bt}TBD{bt}, '
        f'**{q1y_q4["ND"]:,}** ({pct(q1y_q4["ND"], len(q1_yes))}) {bt}ND{bt}, '
        f'**{q1y_q4["Unk"]:,}** ({pct(q1y_q4["Unk"], len(q1_yes))}) {bt}Unk{bt}, and '
        f'**{q1y_q4["IDK"]:,}** ({pct(q1y_q4["IDK"], len(q1_yes))}) {bt}IDK{bt}. '
        f'Across the broader {bt}Q1=Yes+Partial{bt} group (**{len(q1_yes_part):,}** rows), '
        f'**{q1yp_q4["Yes"]:,}** ({pct(q1yp_q4["Yes"], len(q1_yes_part))}) are coded {bt}Q4=Yes{bt}, '
        f'**{q1yp_q4["Partial"]:,}** ({pct(q1yp_q4["Partial"], len(q1_yes_part))}) {bt}Partial{bt}, and '
        f'**{q1yp_q4["No"]:,}** ({pct(q1yp_q4["No"], len(q1_yes_part))}) {bt}No{bt}. '
        'These figures measure how the catalog records evidence. They cannot estimate how often attempted corrections succeed.',
        '',
        '### Q3 attribution by Q1 denominator',
        '',
        '| Selection | Rows | Q3 Yes | Partial | No | TBD | ND | Unk | IDK |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|',
    ]
    for name, subset in [
        ('Q1 Yes only', q1_yes),
        ('Q1 Yes + Partial', q1_yes_part),
    ]:
        vals = ' | '.join(f'{v:,}' for v in q3_counts(subset))
        lines.append(f'| {name} | {len(subset):,} | {vals} |')

    lines += [
        '',
        f'## Breakdown by catalog {bt}status{bt}',
        '',
    ]
    for label, col in q_cols:
        lines += [
            f'### {label}',
            '',
            '| Status | Rows | Yes | Partial | No | TBD | ND | Unk | IDK |',
            '|---|---:|---:|---:|---:|---:|---:|---:|---:|',
        ]
        for st in statuses:
            sub = by_status[st]
            c = C.Counter(r[col] for r in sub)
            vals = ' | '.join(f'{c[k]:,}' for k in code_order)
            lines.append(f'| {bt}{st}{bt} | {len(sub):,} | {vals} |')
        lines.append('')

    lines += [
        f'## Hand-adjudicated rows (9 rows from the {bt}6440d55{bt} review)',
        '',
        '| ID | Title | Q1 | Q2 | Q3 | Q4 | Trial / Source ID | Q4 Basis |',
        '|---|---|---|---|---|---|---|---|',
    ]
    row_by_id = {r['id']: r for r in out_rows}
    for rid in ['0151', '0158', '1519', '0224', '0229', '1391', '1159', '0301', '2241']:
        r = row_by_id[rid]
        lines.append(
            f'| {bt}{rid}{bt} | {r["title"]} | {r["q1_demonstrated"]} | {r["q2_runtime_info"]} | '
            f'{r["q3_ai_attributable"]} | {r["q4_correction_demonstrated"]} | '
            f'{r["q4_trial"] or "—"} | {r["q4_basis"]} |'
        )
    lines.append('')

    if old_rows:
        lines += [
            f'## Changes since {bt}6440d55{bt}',
            '',
            f'This rescore addresses the findings of an outside review of commit {bt}6440d55{bt} (archived at [{bt}assessment/review_of_6440d55.md{bt}](review_of_6440d55.md)), which identified: (1) 500-character truncation of {bt}example{bt} and caps on other fields affecting 208 of 379 model-judged Q4 rows, (2) conflation of failed correction tests with untested proposals under {bt}TBD{bt}, (3) silent fallback of invalid codes to {bt}IDK{bt} in the validator, (4) an unverified automatic {bt}Q1=Yes{bt} rule covering 486 rows, and (5) overstated summary wording.',
            '',
            f'| Question | Changed rows (of 1,210) | Old ({bt}6440d55{bt}) distribution | New distribution |',
            '|---|---:|---|---|',
        ]
        for label, col in q_cols:
            oc = old_counts[col]
            nc = overall[col]
            old_str = ', '.join(f'{k}:{oc[k]}' for k in code_order if oc[k])
            new_str = ', '.join(f'{k}:{nc[k]}' for k in code_order if nc[k])
            lines.append(f'| {label.split(":")[0]} | {changed_per_q[col]:,} | {old_str} | {new_str} |')
        lines += [
            '',
            'Notable flips include:',
            f'- **{bt}0151{bt}** (Q4 {bt}TBD{bt} → {bt}Partial{bt}) and **{bt}0158{bt}** (Q4 {bt}Yes{bt} → {bt}Yes{bt}), both linked to shared trial ID {bt}omni_ctx_real_model_test_2026-12-11:L1-sliding{bt}, removing the truncation artifact that hid {bt}0151{bt}\'s result.',
            f'- **{bt}0224{bt}**, **{bt}0229{bt}**, and **{bt}1391{bt}** (Q4 {bt}TBD{bt} → {bt}No{bt}), separating documented failed tests from untested proposals.',
            f'- **{bt}1519{bt}** and **{bt}1159{bt}** (Q4 {bt}TBD{bt} → {bt}Partial{bt}), capturing partial-scope or mixed-condition experimental evidence.',
            f'- **{bt}0301{bt}** (Q4 {bt}TBD{bt} → {bt}Unk{bt}), noting that the 13 failed interventions in Kong et al. (2026) tested semantic collapse (a related phenomenon) rather than directly perceptual-error false consensus.',
            f'- **{bt}2241{bt}** (Q4 {bt}No{bt} → {bt}ND{bt}), downgrading the sole previous {bt}Q4=No{bt} because the single YouTube comment described the failure loop itself rather than an experimental test of a proposed correction.',
            f'- **Q1 auto-rule demotion:** removing the automatic external-URL {bt}Yes{bt} rule shifted section-level/class-level cross-reference rows and taxonomy cross-mappings from {bt}Yes{bt} to {bt}Partial{bt}.',
            '',
        ]

    for code, heading in [
        ('Yes', f'Rows with {bt}Q4 = Yes{bt} (matched correction test met criterion)'),
        ('Partial', f'Rows with {bt}Q4 = Partial{bt} (limited or mixed correction support)'),
        ('No', f'Rows with {bt}Q4 = No{bt} (documented correction test failed criterion)'),
    ]:
        matched = [r for r in out_rows if r['q4_correction_demonstrated'] == code]
        lines.append(f'## {heading} ({len(matched)})')
        lines.append('')
        if not matched:
            lines.append('_None._')
            lines.append('')
        else:
            lines.append('| ID | Title | Q1 | Trial / Source | Q4 Basis |')
            lines.append('|---|---|---|---|---|')
            for r in matched:
                lines.append(
                    f'| {bt}{r["id"]}{bt} | {r["title"]} | {r["q1_demonstrated"]} | '
                    f'{r["q4_trial"] or "—"} | {r["q4_basis"]} |'
                )
            lines.append('')

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT_MD, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run-llm', action='store_true', help='Call model API for uncached rows')
    ap.add_argument('--dry-run', action='store_true', help='Show row and batch counts only')
    ap.add_argument('--provider', choices=['gemini', 'xai'], default='gemini')
    ap.add_argument('--model', default=None, help='Override model name')
    ap.add_argument('--cache', default=DEFAULT_CACHE)
    ap.add_argument('--workers', type=int, default=5)
    ap.add_argument('--max-batch-rows', type=int, default=8)
    ap.add_argument('--max-batch-chars', type=int, default=24000)
    ap.add_argument('--spot-check-note', default='')
    args = ap.parse_args()

    model_name = args.model or (MODEL_NAME if args.provider == 'gemini' else 'grok-4-1-fast-non-reasoning')

    rows, _, _ = load()
    in_scope = [r for r in rows if r['status'].strip() != 'not-applicable']
    cache = load_cache(args.cache)

    plan = []
    llm_todo = []
    for r in in_scope:
        rid = r['id']
        clipped = 'yes' if was_clipped_before(r) else 'no'
        if rid in HUMAN_ADJUDICATIONS:
            plan.append((r, clipped, 'human', None, None, None))
            continue
        det = deterministic_answers(r)
        ask = [q for q in ('q1', 'q2', 'q3', 'q4') if q not in det]
        if not ask:
            plan.append((r, clipped, 'det', det, [], None))
            continue
        payload_obj = full_row_for_llm(r, ask)
        ck = compute_cache_key(payload_obj, model_name)
        cached = cache.get(ck)
        if cached and all(q in cached for q in ask):
            plan.append((r, clipped, 'cached', det, ask, cached))
        else:
            plan.append((r, clipped, 'todo', det, ask, (payload_obj, ck)))
            llm_todo.append((payload_obj, ck))

    batches = build_batches(llm_todo, max_rows=args.max_batch_rows, max_chars=args.max_batch_chars)
    print(
        f'In-scope: {len(in_scope)} | human: {sum(1 for p in plan if p[2]=="human")} | '
        f'det-only: {sum(1 for p in plan if p[2]=="det")} | '
        f'cached: {sum(1 for p in plan if p[2]=="cached")} | '
        f'llm-todo: {len(llm_todo)} in {len(batches)} batches ({args.provider}/{model_name})',
        flush=True,
    )
    if args.dry_run:
        return

    error_log: list[str] = []
    if llm_todo:
        if not args.run_llm:
            print(f'ERROR: {len(llm_todo)} rows need model judgment; pass --run-llm.', file=sys.stderr)
            sys.exit(2)
        if args.provider == 'gemini':
            api_key = os.environ.get('GEMINI_API_KEY', '').strip()
            if not api_key:
                print('ERROR: GEMINI_API_KEY not set', file=sys.stderr)
                sys.exit(2)
        else:
            api_key = (os.environ.get('XAI_API_KEY', '') or os.environ.get('XAI_API_KEY_2', '')).strip()
            if not api_key:
                print('ERROR: XAI_API_KEY not set', file=sys.stderr)
                sys.exit(2)

        os.makedirs(os.path.dirname(args.cache), exist_ok=True)
        lock = threading.Lock()
        done_rows = 0
        t0 = time.time()

        def run_one_batch(batch_idx: int, batch_pairs: list[tuple[dict, str]]):
            nonlocal done_rows
            payloads = [p[0] for p in batch_pairs]
            ck_by_id = {p[0]['id']: p[1] for p in batch_pairs}
            validated, errs = process_batch_with_retries(payloads, args.provider, api_key, model_name)
            with lock:
                if errs:
                    error_log.extend(errs)
                with open(args.cache, 'a', encoding='utf-8') as cf:
                    for rid, vobj in validated.items():
                        rec = dict(vobj)
                        rec['cache_key'] = ck_by_id[rid]
                        rec['model'] = model_name
                        rec['prompt_version'] = PROMPT_VERSION
                        cf.write(json.dumps(rec, ensure_ascii=False) + '\n')
                        cache[ck_by_id[rid]] = rec
                done_rows += len(validated)
                if (batch_idx + 1) % 10 == 0 or done_rows == len(llm_todo):
                    elapsed = time.time() - t0
                    print(
                        f'  progress: {done_rows}/{len(llm_todo)} rows ({batch_idx+1}/{len(batches)} batches, '
                        f'{elapsed:.1f}s, errors={len(error_log)})',
                        flush=True,
                    )

        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = [ex.submit(run_one_batch, i, b) for i, b in enumerate(batches)]
            for f in concurrent.futures.as_completed(futs):
                f.result()

    if error_log:
        print(f'VALIDATION/API ERRORS ({len(error_log)}):', file=sys.stderr)
        for e in error_log[:30]:
            print('  ', e, file=sys.stderr)
        sys.exit(1)

    out_rows = []
    for r, clipped, kind_plan, det, ask, extra in plan:
        rid = r['id']
        base = {
            'id': rid,
            'title': normalize_ws(r['title']),
            'status': r['status'].strip(),
            'kind': r['kind'].strip(),
            'section': normalize_ws(r['section']),
            'clipped_before': clipped,
        }
        if kind_plan == 'human':
            h = HUMAN_ADJUDICATIONS[rid]
            base['q1_demonstrated'], base['q1_basis'] = h['q1']
            base['q2_runtime_info'], base['q2_basis'] = h['q2']
            base['q3_ai_attributable'], base['q3_basis'] = h['q3']
            base['q4_correction_demonstrated'], base['q4_basis'] = h['q4']
            base['q4_correction'] = h['q4_correction']
            base['q4_trial'] = h['q4_trial']
            base['method'] = 'human-adjudicated'
        else:
            llm_rec = None
            used_model = model_name
            if kind_plan == 'cached':
                llm_rec = extra
                used_model = llm_rec.get('model', model_name)
            elif kind_plan == 'todo':
                _, ck = extra
                llm_rec = cache.get(ck)
                if not llm_rec:
                    raise RuntimeError(f'Missing validated result for row {rid}')
                used_model = llm_rec.get('model', model_name)

            det_qs = [q for q in ('q1', 'q2', 'q3', 'q4') if q in det]
            llm_qs = [q for q in ('q1', 'q2', 'q3', 'q4') if q not in det]

            for q, c_col, b_col in [
                ('q1', 'q1_demonstrated', 'q1_basis'),
                ('q2', 'q2_runtime_info', 'q2_basis'),
                ('q3', 'q3_ai_attributable', 'q3_basis'),
                ('q4', 'q4_correction_demonstrated', 'q4_basis'),
            ]:
                if q in det:
                    if q == 'q4':
                        base[c_col], base[b_col], base['q4_correction'], base['q4_trial'] = det[q]
                    else:
                        base[c_col], base[b_col] = det[q]
                else:
                    qobj = llm_rec[q]
                    base[c_col] = validate_code_strict(qobj['code'])
                    base[b_col] = clean_basis(qobj['basis'], 240)
                    if q == 'q4':
                        base['q4_correction'] = clean_basis(qobj.get('correction', ''), 160)
                        base['q4_trial'] = clean_basis(qobj.get('trial', ''), 120)
            base['method'] = format_method(det_qs, llm_qs, used_model)
        out_rows.append(base)

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT_CSV, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, lineterminator='\r\n')
        w.writeheader()
        w.writerows(out_rows)

    old_rows = load_old_csv(OLD_CSV_BACKUP)
    write_summary_md(out_rows, old_rows, error_count=len(error_log), spot_check_note=args.spot_check_note)
    print(f'Wrote {len(out_rows)} rows to {OUT_CSV} and summary to {OUT_MD} (errors=0).', flush=True)


if __name__ == '__main__':
    main()
