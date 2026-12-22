# External AI Failure Database Audit (2026-12-21)

Live audit and integration of **`incidentdatabase.ai`** (AI Incident Database - AIID) and **`failureindex.ai`** (AI Failure Index, stewarded by Realm Labs, CC-BY 4.0) against `catalog.csv`.

## 1. Live Resources Inspected

### `incidentdatabase.ai` (AI Incident Database - AIID)
- **Taxonomies fetched live (HTTP 200):**
  - **GMF (Goals, Methods, and Failures)** (`https://incidentdatabase.ai/taxonomies/gmf/`): **326** classified incidents spanning **76 distinct technical failure labels** (66 `Known AI Technical Failure` + 10 `Potential`-only labels). Top technical failures: `Generalization Failure` (68 known, 24 potential), `Distributional Bias` (39 known, 25 potential), `Lack of Transparency` (42 known, 10 potential), `Unsafe Exposure or Access` (47 known, 4 potential), `Limited Dataset` (20 known, 26 potential), `Context Misidentification` (31 known, 14 potential), `Misinformation Generation Hazard` (36 known, 3 potential).
  - **CSETv1** (`https://incidentdatabase.ai/taxonomies/csetv1/`): **214** classified incidents across harm level, deployment sector, autonomy level, and harm distribution basis.
  - **MIT AI Risk Repository** (`https://incidentdatabase.ai/taxonomies/mit/`): **1,899** classified incidents across **7 Risk Domains** and **24 Risk Subdomains**.

### `failureindex.ai` (AI Failure Index - Realm Labs, CC-BY 4.0)
- **Live public dataset fetched (HTTP 200):** `https://failureindex.ai/data/taxonomy.json` (Taxonomy v1.0.0) and `https://failureindex.ai/api/failures.json` (**683** verified production AI failures, **1,747** cited sources, last indexed July 17, 2026).
- **8 Canonical Failure Modes:** `Hallucination` (215), `Policy Violation` (138), `Brand & Safety Incident` (124), `Agentic Action Error` (75), `Prompt Injection` (43), `Tool Misuse` (41), `Data Leakage` (32), `Identity & Access Drift` (15).
- **12 AI Surfaces:** `Chatbot` (207), `Agentic Workflow` (95), `Algorithmic Decision` (70), `Search / RAG` (69), `Computer Vision` (58), `Copilot` (46), `Voice Agent` (43), `Autonomous System` (27), `Code Assistant` (26), `Media Generation` (23), `Recommender` (16), `Machine Translation` (3).

## 2. Summary of Catalog Changes

- **Catalog size:** `1,242` -> **`1247`** (**+5** genuine net-new rows `3020`-`3024`, all `status = proposed`, `result` empty).
- **Existing rows enriched:** **44** (25 `proposed`, 1 `range-judged`, 3 `judged`, and **15 `unreviewed`** - all existing `status` and `result` cells preserved byte-for-byte).
- **Aliases updated:** **107** standard AIID GMF / AIID MIT / AI Failure Index aliases appended across **44** existing rows + **5** new alias rows (`aliases.csv` = 1247 rows).
- **Bidirectional `related` cross-links:** **26** symmetric pairs added/completed.
- **Domain index:** `domain_index.csv` rebuilt via `build_domain_index.py` (**1247** rows, **0 disagreements**).
- **External non-repo URL coverage:** **439 / 1247 (35.2%)** total (424 non-`unreviewed` + 15 newly evidenced `unreviewed`); **0** self-referential repo URLs added.

## 3. Five Net-New Rows Added (`3020`-`3024`)

| ID | Title | Domain | Section |
|---|---|---|---|
| `3020` | Distributional Bias and Dataset Imbalance | XII | XII: ETHICS, VALUE ALIGNMENT & DECEPTION |
| `3021` | Opaque Black-Box Decision Making Without Explainability | XII | XII: ETHICS, VALUE ALIGNMENT & DECEPTION |
| `3022` | Misconfigured Probabilistic Decision Threshold | XIII | XIII: HALLUCINATION, CALIBRATION & EPISTEMIC OVERCONFIDENCE |
| `3023` | Agentic Identity and Access Drift | IV | IV: TOOL EXECUTION, FUNCTION CALLING & EXTERNAL APIs |
| `3024` | Symlink-Mediated Approval Bypass in Coding Assistants (GhostApproval) | XXVIII | LXXVIII: CODING-AGENT & SOFTWARE-ENGINEERING WORKFLOW FAILURES (DOMAIN XXVIII) |

## 4. Newly Evidenced `unreviewed` Rows (15 Rows - Status Left `unreviewed` Pending Author Review)

`0459`, `1097`, `1114`, `1120`, `1136`, `1176`, `1185`, `1215`, `1217`, `1298`, `1325`, `1326`, `1339`, `2441`, `2442`

## 5. Artifacts in This Directory

- `audit_report_2026-12-21.md`
- `gmf_taxonomy_mapping.csv` (all 76 AIID GMF technical failure labels with live counts and mapped catalog IDs)
- `failureindex_mapping.json` (AI Failure Index v1.0.0 8 failure modes, 12 AI surfaces, live counts, and canonical catalog IDs)
- `changes_applied_2026-12-21.json` (complete machine-readable record of all 44 enriched rows, 107 added aliases, 26 cross-link pairs, and 5 net-new rows)
