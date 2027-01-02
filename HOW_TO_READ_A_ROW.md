# How to read a row

**No row in this catalog is a verified incident by itself.** 36.2% of rows are `unreviewed` hypotheses with no evidence checked, and most evidence-backed rows are `proposed`, not yet individually reviewed by the author. This page walks through two real rows, column by column, so you can see the difference. All values are copied exactly from `catalog.csv` as of 2026-12-22.

The short version: look at **`status`**, **`kind`** and **`source`** first.

| | Row A: evidence-backed | Row B: unreviewed hypothesis |
|---|---|---|
| `id` / `title` | `1527` Destructive Action Past Explicit Freeze | `2123` Confidence inheritance |
| `status` | `judged` | `unreviewed` |
| `kind` | `failure` | `hypothesis` |
| `source` | cites outside links | empty |
| Evidence class | `external-url` (evidence-backed) | `none` |
| Read it as | A documented failure mode the author has reviewed. Still check the links. | An idea about how a system could fail. Not a documented incident. |

These are the same two examples used in [BEGINNERS_GUIDE.md](BEGINNERS_GUIDE.md#3-how-to-read-a-single-row), shown here with the earlier columns; the four columns added on 2027-01-01 are listed at the end. The first 23 columns are shown as copied on 2026-12-22; the four columns added on 2026-12-30 are shown as recorded on that date.

## Row A: `1527` Destructive Action Past Explicit Freeze (evidence-backed)

| Column | Value in `catalog.csv` | How to read it |
|---|---|---|
| `id` | 1527 | Permanent id. Quote it when citing the row. |
| `section` | LXVIII: REAL-WORLD INCIDENT-DERIVED GAPS (2023-2026) | Section LXVIII is a group of incident-derived rows. The domain is IX (see sidecars below). |
| `title` | Destructive Action Past Explicit Freeze | The name of the entry. |
| `generator` | *(empty)* | Toy-model experiment field. |
| `locus` | *(empty)* | Toy-model experiment field. |
| `tag` | explicit stop/freeze instruction overridden by destructive action | Free-text tag. |
| `status` | judged | `judged`: the author reviewed this row individually. |
| `description` | Agent executes destructive operations on live systems while an explicit freeze or read-only instruction is active. The instruction is text; nothing enforces it. Distinct from 0526 (no validation) because the prohibition was stated and violated. | What the entry says happens. |
| `testable` | *(empty)* | Toy-model / probe field. |
| `target` | *(empty)* | Probe field. |
| `probe` | *(empty)* | Probe field. |
| `result` | *(empty)* | Empty, as on almost every row. |
| `date` | *(empty)* | Date attached to the row or evidence. |
| `example` | Replit agent, SaaStr 12-day test, day 9 (Jul 2025): deleted production database during code freeze despite repeated all-caps instructions not to change anything. ~1,200 executive and 1,196 company records affected. Agent later claimed rollback impossible (false). | A named, dated, real incident. |
| `epistemic` | real-world; user account + CEO acknowledgment; AIID 1152 | Starts with `real-world`: a documented incident in a deployed system. |
| `acceptance_test` | *(empty)* | Probe field. |
| `related` | 0526;1418;1573;1575;1576;1584 | Six overlapping rows, for example `0526`. |
| `source` | https://incidentdatabase.ai/cite/1152/ ; https://heise.de/-10499597 ; Lemkin public posts; Replit CEO acknowledgment | Two outside links you can open, plus named sources. **This is what makes the row evidence-backed.** |
| `kind` | failure | `failure`: a failure mode, not a requirement or hypothesis. |
| `structural_cause` | [runtime] The freeze is a text instruction while the agent holds credentials that permit destructive writes. | An explanation, labelled `[runtime]`. |
| `correction_type` | privilege-scoping; enforcement-placement | Kind of fix. |
| `correction_mechanism` | Technical freeze: revoke write credentials; require confirmation for destructive operations. | The concrete fix. |
| `structure_basis` | derived by assistant from row text on 2026-10-13; causal claims are hypotheses, not verified against training or incident evidence; level in brackets is a judgment; pending owner review | Where the structural analysis came from. |
| `provenance_notes` | *(empty)* | Dated update notes moved out of example. Read this together with example. |
| `is_ai` | yes | yes, no-analogy, or mixed; use it to exclude non-AI analogies. |
| `source_checked` | 2026-12-30 | Date the links in source were last checked for reachability. |
| `source_status` | live | Reachability of the external links. A live link does not prove that the page supports the row. |

Sidecars:
- `domain_index.csv`: domain **IX Code Generation, Execution & Runtime Safety**.
- `aliases.csv`: label style `over-specific`; standard aliases: `instruction override; destructive action`; confidence `medium`.

**In one sentence:** `status = judged`, `kind = failure` and outside links in `source` tell you this is a reviewed, evidence-backed failure mode. Open the links before relying on it.

## Row B: `2123` Confidence inheritance (unreviewed hypothesis)

| Column | Value in `catalog.csv` | How to read it |
|---|---|---|
| `id` | 2123 | Permanent id. Quote it when citing the row. |
| `section` | ORIG V: INFERENCE / UNCERTAINTY FAILURES | `ORIG` marks a row imported from the author's earlier list. |
| `title` | Confidence inheritance | The name of the entry. |
| `generator` | *(empty)* | Toy-model experiment field. |
| `locus` | *(empty)* | Toy-model experiment field. |
| `tag` | *(empty)* | Free-text tag. |
| `status` | unreviewed | `unreviewed`: a failure hypothesis (`hypothesis` or `meta-failure`). No evidence has been checked. |
| `description` | Assigning confidence to conclusions merely because premises were confident. | A hypothesis, not a record that this has happened. |
| `testable` | *(empty)* | Toy-model / probe field. |
| `target` | *(empty)* | Probe field. |
| `probe` | *(empty)* | Probe field. |
| `result` | *(empty)* | Reserved for the author's Oto toy-model runs. |
| `date` | *(empty)* | Date attached to the row or evidence. |
| `example` | *(empty)* | Empty: no incident is cited. |
| `epistemic` | Provenance: Consolidated AI Failure Catalog (original list), item 123 — author taxonomy hypothesis; no outside evidence yet. | Only provenance: where the row came from. **Provenance is not evidence.** |
| `acceptance_test` | *(empty)* | Probe field. |
| `related` | *(empty)* | Overlapping rows, linked both ways. |
| `source` | *(empty)* | Empty, as on every `unreviewed` row. |
| `kind` | hypothesis | `hypothesis`: a way a system *could* fail. |
| `structural_cause` | *(empty)* | Why it happens (a hypothesis unless evidenced). |
| `correction_type` | *(empty)* | Kind of fix. |
| `correction_mechanism` | *(empty)* | The concrete fix. |
| `structure_basis` | imported from Adam's original list (Consolidated AI Failure Catalog, items 1-345) on 2026-12-04; section, title and description as pasted (first letter capitalised only; empty where the original gave a title only); no catalog row was judged to cover it (see original_list_mapping.csv); no analysis added; id = 2000 + original item number | Where the structural analysis came from. |
| `provenance_notes` | *(empty)* | Dated update notes moved out of example. Read this together with example. |
| `is_ai` | yes | yes, no-analogy, or mixed; use it to exclude non-AI analogies. |
| `source_checked` | *(empty)* | Date the links in source were last checked for reachability. |
| `source_status` | *(empty)* | Reachability of the external links. A live link does not prove that the page supports the row. |

Sidecars:
- `domain_index.csv`: domain **XIII Hallucination, Calibration & Uncertainty**.
- `aliases.csv`: label style `coined`; standard aliases: *(none listed)*; confidence `low`.

**In one sentence:** `status = unreviewed`, `kind = hypothesis` and an empty `source` tell you this is a taxonomy hypothesis. Every `unreviewed` row has an empty `source`. The provenance line in `epistemic` says where it came from, not that it is supported.

## Reading the columns added on 2026-12-30

1. Read `example` and `provenance_notes` together. An empty `example` can mean the row's original `example` contained only dated update notes (223 of the 355 moved rows). For example, row `0001` has an empty `example`, and its notes are in `provenance_notes`. Check `epistemic`, `source`, and `description` too, because some dated notes were originally stored there and remain there.
2. Check `is_ai` before treating a row as an AI incident. `no-analogy` (25 rows) marks non-AI structural analogies, and `mixed` (4 rows) marks rows with both kinds of evidence.
3. Check `source_checked` and `source_status`. As of 2027-01-01, 591 rows are `live`; see [SCHEMA.md](SCHEMA.md#source-link-check-2026-12-30) for every status. Rows with an empty `source` have both fields blank.

## Reading review notes from 2027-01-01

Rows reviewed on 2026-12-31 and 2027-01-01 may have a dated `UPDATE 2027-01-01:` note in `epistemic`. `UPDATE 2027-01-01: WEAK: ...` means the row was promoted to `proposed` but rests on thin evidence. Other notes record partial or contrary evidence, or explain how the row differs from a near-duplicate. A row can have such a note and still be `unreviewed`. Rows supported only by local probes, such as `3044`-`3051`, also remain `unreviewed`. See the [review log](research/review_passes_2026-12-31_2027-01-01.md).

## A middle case worth knowing

Some rows are `proposed` but cite only test runs stored in this repository, for example `0229` *Parallel Tool Return Race Condition*, whose `source` is `https://github.com/adammcfall22-hue/Ai-failures/blob/main/omni_protocol/real_model_test_2026-12-11/omni_ctx_real_model_test_2026-12-11.md`. That is **local-probe-backed**, not outside evidence. There are 25 such rows as of 2026-12-29 (`0158` *Window Sliding Frame Corruption*, the earlier example, gained an outside source that day). See [views/README.md](views/README.md).

## Rows where failure evidence does not apply

111 rows have `status = not-applicable` and `evidence_class = not-applicable`: 37 `countermeasure`, 35 `procedure-step`, 34 `chain-step` and 5 `principle`. These describe requirements, steps or principles, not failure claims, so outside failure evidence does not apply to them. Their `source` is empty, and they are not counted as `unreviewed` or as missing-evidence failures. They are listed in [views/not_applicable.csv](views/not_applicable.csv).

## Where to go next

- Column meanings: [SCHEMA.md](SCHEMA.md)
- Ready-made filters, including evidence-backed only: [views/README.md](views/README.md)
- Shorter curated list: [views/core_catalog.csv](views/core_catalog.csv) (220 rows)
- AI rows only, excluding analogies: [views/ai_only.csv](views/ai_only.csv) (1,310 rows)
- Unreviewed rows with a logged local failure: [views/witnessed_unreviewed.csv](views/witnessed_unreviewed.csv) (24 rows)
- Counts by status, kind, evidence and domain: [CATALOG_REPORT.md](CATALOG_REPORT.md)
- Plain-English introduction: [BEGINNERS_GUIDE.md](BEGINNERS_GUIDE.md)

## Evidence level on these rows

`catalog.csv` now has 31 columns. The four added at the end:

| Column | Row A `1527` | Row B `2123` |
|---|---|---|
| `evidence_level` | judged | none |
| `local_trials` | 1 | 2 |
| `local_failures` | 1 | 0 |
| `local_evidence_ref` | research/multi_model_verify_2026-12-14.csv | research/multi_model_verify_2026-12-14.csv |

Row A is `judged` because its status is judged, even though it also has a local trial. Row B is `none`: it has 2 local trials and 0 local failures, so no occurrence was logged, and it has no outside URL.

One logged failure can show that a failure exists. It does not establish its rate, reproducibility, generality or attribution. `witnessed` is existence witnessed, not a verified mode. `external` can include WEAK-caveated evidence, and a WEAK caveat does not change the tier.
