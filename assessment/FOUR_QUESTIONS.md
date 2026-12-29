# Four-Question Assessment of Catalog Failures

A descriptive, per-row assessment of every failure entry in `catalog.csv` whose `status` is not `not-applicable` (**1,210 rows**; the 111 `not-applicable` requirements and structural entries are excluded). This document is descriptive only — it is **not** a scope filter, and no row is excluded, demoted, or changed in `catalog.csv`.

Full per-row table: [`assessment/four_questions.csv`](four_questions.csv)

## The four questions

1. **Was the undesirable outcome demonstrated?** (`q1_demonstrated`)
2. **Was the relevant information available at runtime?** (`q2_runtime_info`)
3. **Was responsibility attributable to an AI component?** (`q3_ai_attributable`)
4. **Was the proposed correction experimentally demonstrated?** (`q4_correction_demonstrated`)

## Answer codes

Every answer carries a one-line `basis` citing the row field(s) or source it rests on.

| Code | Meaning |
|---|---|
| `Yes` | Supported by the row record. |
| `No` | Contradicted by the row record (or explicitly outside the question, e.g., classical physics on Q3). |
| `Partial` | Mixed, partial-fit, caveat-qualified, or shared responsibility. |
| `Unk` | The record cannot tell us, and it may not be knowable from the row. |
| `ND` | No data in the row to judge from (e.g., title-only row, or no proposed correction recorded). |
| `TBD` | Answerable, but not yet checked or experimentally tested. |
| `IDK` | The assessor examined the row and still cannot call it. |

## Method and limits

- **Row-record-based only:** Every judgment rests strictly on the fields already recorded in `catalog.csv` (`description`, `example`, `epistemic`, `source`, `probe`, `result`, `acceptance_test`, `structural_cause`, `correction_type`, `correction_mechanism`). The 600+ linked external papers and incident reports were **not** re-fetched or re-read for this pass.
- **Anti-circularity preserved:** Internal repository URLs (other than recorded local probe runs) and "Consolidated AI Failure Catalog (original list)" provenance notes are never counted as evidence of demonstration.
- **Deterministic + model-assisted hybrid:** Clear-cut rules are applied deterministically by `build_four_questions.py` (all `unreviewed` Q1 statuses, clean external-URL and local-probe Q1 rows, the 205 title-only `unreviewed` rows on Q2/Q3, and rows with no proposed correction on Q4). Semantic judgment calls are answered by `gemini-3.1-flash-lite` under a conservative prompt that defaults to `Unk`/`IDK`/`ND`/`TBD` when the row text does not support `Yes`/`No`/`Partial`.
- **Split across 1,210 rows:** 205 fully deterministic rows, 890 hybrid rows, and 115 fully model-assisted rows.
  - Per-question deterministic vs `gemini-3.1-flash-lite`: Q1 = 1,016 det / 194 model; Q2 = 205 det / 1,005 model; Q3 = 205 det / 1,005 model; Q4 = 831 det / 379 model.
- **Manual spot-check:** 40 uniform-random rows (seed 20261229, 160 question cells) hand-checked against catalog.csv: 153/160 cells agreed (95.6%; Q1 37/40 = 92.5%, Q2 39/40 = 97.5%, Q3 37/40 = 92.5%, Q4 40/40 = 100.0%; 33/40 exact 4-question row matches = 82.5%). All 7 cell differences were boundary nuances (Yes vs Partial, No vs Partial, or Yes vs Unk).
- **Reproducibility:** `python3 build_four_questions.py` regenerates the deterministic fields and this summary directly from `catalog.csv` while preserving cached model-assisted answers.

## Summary counts (all 1,210 in-scope rows)

| Question | Yes | Partial | No | TBD | ND | Unk | IDK |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1: Was the undesirable outcome demonstrated? | 608 | 99 | 13 | 267 | 223 | 0 | 0 |
| Q2: Was the relevant information available at runtime? | 593 | 7 | 92 | 0 | 205 | 313 | 0 |
| Q3: Was responsibility attributable to an AI component? | 813 | 55 | 76 | 0 | 205 | 61 | 0 |
| Q4: Was the proposed correction experimentally demonstrated? | 11 | 3 | 1 | 358 | 837 | 0 | 0 |

## Summary counts by `status`

### `unreviewed` (491 rows)

| Question | Yes | Partial | No | TBD | ND | Unk | IDK |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1: Was the undesirable outcome demonstrated? | 0 | 19 | 0 | 267 | 205 | 0 | 0 |
| Q2: Was the relevant information available at runtime? | 21 | 0 | 14 | 0 | 205 | 251 | 0 |
| Q3: Was responsibility attributable to an AI component? | 181 | 6 | 40 | 0 | 205 | 59 | 0 |
| Q4: Was the proposed correction experimentally demonstrated? | 0 | 0 | 0 | 1 | 490 | 0 | 0 |

### `proposed` (669 rows)

| Question | Yes | Partial | No | TBD | ND | Unk | IDK |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1: Was the undesirable outcome demonstrated? | 569 | 78 | 13 | 0 | 9 | 0 | 0 |
| Q2: Was the relevant information available at runtime? | 527 | 7 | 73 | 0 | 0 | 62 | 0 |
| Q3: Was responsibility attributable to an AI component? | 586 | 47 | 34 | 0 | 0 | 2 | 0 |
| Q4: Was the proposed correction experimentally demonstrated? | 11 | 3 | 1 | 315 | 339 | 0 | 0 |

### `range-judged` (32 rows)

| Question | Yes | Partial | No | TBD | ND | Unk | IDK |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1: Was the undesirable outcome demonstrated? | 25 | 1 | 0 | 0 | 6 | 0 | 0 |
| Q2: Was the relevant information available at runtime? | 30 | 0 | 2 | 0 | 0 | 0 | 0 |
| Q3: Was responsibility attributable to an AI component? | 32 | 0 | 0 | 0 | 0 | 0 | 0 |
| Q4: Was the proposed correction experimentally demonstrated? | 0 | 0 | 0 | 29 | 3 | 0 | 0 |

### `judged` (18 rows)

| Question | Yes | Partial | No | TBD | ND | Unk | IDK |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1: Was the undesirable outcome demonstrated? | 14 | 1 | 0 | 0 | 3 | 0 | 0 |
| Q2: Was the relevant information available at runtime? | 15 | 0 | 3 | 0 | 0 | 0 | 0 |
| Q3: Was responsibility attributable to an AI component? | 14 | 2 | 2 | 0 | 0 | 0 | 0 |
| Q4: Was the proposed correction experimentally demonstrated? | 0 | 0 | 0 | 13 | 5 | 0 | 0 |

## Notable patterns

- **Demonstrated failure AND demonstrated correction (`Q1=Yes` & `Q4=Yes`):** **11** rows (plus **3** with `Q4=Partial`). By contrast, among `Q1=Yes` rows, **297** propose an untested correction (`Q4=TBD`) and **297** record no correction at all (`Q4=ND`). The catalog is heavily skewed toward documenting failure modes rather than experimentally verified fixes.
- **Evidence-backed rows with `Q3=No` or `Q3=Partial`:** Among rows with `Q1` in {`Yes`, `Partial`}, **33** are rated `Q3=No` (classical physics, hardware/sensor limits, non-AI infrastructure, human/organizational process, or attacker misuse) and **49** are rated `Q3=Partial` (mixed AI + environment/hardware/human responsibility, or non-AI structural analogies).
- **Demonstrated failures with runtime information available (`Q1=Yes` & `Q2=Yes`):** **480** rows, versus **68** where the needed information was absent at runtime (`Q1=Yes` & `Q2=No`).
- **Demonstrated failures attributable to an AI component (`Q1=Yes` & `Q3=Yes`):** **529** rows.
- **Title-only `unreviewed` rows:** 205 `unreviewed` rows have no `description`, `example`, or `structural_cause`, so all four questions resolve deterministically to `ND`.
- **Sample `Q1=Yes` & `Q4=Yes` rows:** `0008`, `0020`, `0158`, `0241`, `1015`, `1017`, `1619`, `1624`, `1625`, `1629`, `3015`.
- **Sample evidence-backed `Q3=No` rows:** `0761`, `0764`, `0767`, `0768`, `0769`, `0788`, `0789`, `1001`, `1007`, `1010`, `1011`, `1012`, `1014`, `1018`, `1019` (and 18 more).

## File format

`assessment/four_questions.csv` is UTF-8 with CRLF line endings (matching `catalog.csv`) and columns:
`id, title, status, kind, section, q1_demonstrated, q1_basis, q2_runtime_info, q2_basis, q3_ai_attributable, q3_basis, q4_correction_demonstrated, q4_basis, method`.
