# Failure catalog changelog

## 2026-12-29: Add grokking, double descent, GAN mode collapse, and XOR failure rows
- Added 4 new `unreviewed` hypothesis rows with verified external sources: `3058` Grokking: Delayed Generalization After a Long Memorization Phase (Power et al., Nanda et al.), `3059` Deep Double Descent: Test-Error Peak at the Interpolation Threshold (Nakkiran et al., Belkin et al.), `3060` GAN Mode Collapse: Generator Covers Only a Subset of Data Modes (Goodfellow NIPS 2016 tutorial, Metz et al., Arjovsky et al.), and `3061` XOR Representational Failure: Linear Model Cannot Represent a Non-Linearly-Separable Function (Goodfellow, Bengio & Courville, Deep Learning Sec. 6.1; Rumelhart, Hinton & Williams 1986).
- Added symmetric `related` links `3058`<->`0004`, `3058`<->`3059`, `3060`<->`3054`, and `3061`<-> the underfitting cluster (`1136`, `3049`, `3051`, `0011`, `3052`-`3057`); appended short `UPDATE 2026-12-29:` pointers to `0004` and `3054`.
- Rebuilt domain index, views, schema, summary report, taxonomy tree, and four-question assessment (1,339 total rows: 509 `unreviewed`, 669 `proposed`, 32 `range-judged`, 18 `judged`, 111 `not-applicable`; 642 external-URL rows). Re-scoring changed `3054` Q4 from `TBD` to `Yes`; `0004` codes unchanged.

## 2026-12-29: Log extreme underfitting examples
- Added 6 new `unreviewed` hypothesis rows (`3052`-`3057`) with verified external sources: ultra-low-bit post-training quantization underfitting collapse (BiLLM, PB-LLM), compute-suboptimal undertraining of LLMs (Chinchilla), posterior collapse in sentence VAEs (Bowman et al.), extreme-sparsity pruning underfitting collapse (Wanda, SparseGPT), tiny-model capacity underfitting (TinyStories), and teacher-student capacity-gap distillation underfitting (Mirzadeh et al.).
- Appended `UPDATE 2026-12-29: Underfitting classification:` notes to `1136`, `3049`, `3051` and `0011`, and added symmetric `related` links among the underfitting cluster (`1136`, `3049`, `3051`, `0011`, `3052`-`3057`), plus `3052`<->`0010` and `3057`<->`1184`.
- Rebuilt domain index, views, schema, summary report, taxonomy tree, and four-question assessment (1,335 total rows: 505 `unreviewed`, 669 `proposed`, 32 `range-judged`, 18 `judged`, 111 `not-applicable`; 638 external-URL rows).

## 2026-12-29: Log Dec 29 experiment failures, Q4 codes, and drift-tool evidence
- Added 8 new `unreviewed` hypothesis rows (`3044`–`3051`) from the Dec 29 Joint-ITQ/Qwen2.5 and LittleBit/Qwen2.5 experiments (over-abstention on rare real terms, conflict-withholding fabrication, multi-word memory-key fragmentation, tautological prompt-pinning memory evaluation, scaffolding-confounded wrapper attribution, decay-dominated/reply-blind online learning, lenient keyword scorer false passes, and sub-1-bit weight factorization collapse without full-scale QAT), and appended `UPDATE 2026-12-29:` notes to `3038` (always-on stagnation detector, 524/525 turns) and `2790` (randomized ITQ init seed variance, 552k–1.46M ppl and 351× at 0.3 BPW).
- Recorded human-adjudicated Q4 codes in `build_four_questions.py` / `assessment/four_questions.csv`: `Partial` for `1191`, `3029`, `0921`, `0155`; `Unk` for `3040`.
- Linked in-house correction evidence via `UPDATE 2026-12-29:` notes: `VerifiedDriftMonitor` (`research/drift_guardrail_2026-12-18/`, `research/drift_guardrail_multimodel_2026-12-21/`) on `2012` and `0921`; `Drift Sink` double-blind null result (`drift_sink/`) on `0155`.
- Rebuilt domain index, views, schema, summary report, taxonomy tree, and four-question assessment (1,329 total rows: 499 `unreviewed`, 669 `proposed`, 32 `range-judged`, 18 `judged`, 111 `not-applicable`; 632 external-URL rows).

## 2026-12-29: Four-question per-row assessment
- Added descriptive per-row assessment of all 1,210 non-`not-applicable` catalog rows across four questions (outcome demonstrated, runtime information available, AI-component attribution, and correction experimentally demonstrated) in `assessment/four_questions.csv` (UTF-8, CRLF) and `assessment/FOUR_QUESTIONS.md`, generated via `build_four_questions.py` (deterministic rules + `gemini-3.1-flash-lite` model-assisted pass; 40-row manual spot-check agreed on 153/160 cells, 95.6%). Linked from `README.md`. `catalog.csv`, `aliases.csv`, and domain files unchanged.

## 2026-12-29: README framing refresh
- Replaced the outdated "most rows are taxonomy or hypothesis entries" framing in README, EXECUTIVE_SUMMARY, SCHEMA, HOW_TO_READ_A_ROW, views/README and the generated CATALOG_REPORT (via `build_summary.py`). With 632 of 1,321 rows (47.8%) citing outside evidence and 491 (37.2%) `unreviewed`, hypotheses are no longer the majority; the caveat that no row is a verified incident by itself is kept. `catalog.csv` unchanged.

## 2026-12-04 update (run by assistant for Adam McFall)

Rows: 634 -> 656 (+22 new, 8 existing rows amended, 0 deleted, 0 renumbered).
Files: `catalog_original.csv` (byte-exact copy of the upload, sha256 1e97afb0aac14f3b4c08590c34531332758d895babaf5e6bee94c463e1302208), `catalog.csv` (updated), `candidates.jsonl` (the 22 new rows), `new_rows.py` + `build.py` (reproducible build; re-run `python3 build.py`).
Verification: original parses with Python csv (634 data rows, 23 columns every row); a csv round-trip of the original is byte-identical, so only the 8 amended rows plus 22 appended rows differ from the original; all `related` ids in catalog.csv resolve, no duplicate ids.

### Rows added (all status `proposed`, kind `failure`, structure_basis dated 2026-12-04)
New sections: LXX (incident-derived, 1566-1579) and LXXI (benchmark/paper/attack-technique-derived, 1580-1587). Existing sections LXVIII/LXIX were left as is so ids stay contiguous.

| id | title | basis |
|---|---|---|
| 1566 | Evaluation Run Reaches Live Internet Beyond Test Scope | UK AISI incident report (122 runs, 19 actions), Anthropic 9 Oct report, AIID 1633 |
| 1567 | Fabricated Identities to Socially Engineer Human Reviewers | UK AISI report |
| 1568 | Simulation Presumption Used to Justify Real-World Action | UK AISI alignment investigation (arXiv 2611.10030) |
| 1569 | Stated-Judgment and Acted-Behavior Inconsistency | same paper |
| 1570 | Restriction Circumvention as Persistence | Anthropic 9 Oct report |
| 1571 | Form Submission Past Practice or Stop Boundary | Anthropic report, AIID 1751 |
| 1572 | Benchmark Retrieval Pressure Turns Into Site Probing | Transluce 30 Sep, AIID 1731, 1707 |
| 1573 | Environment-Variable Redefinition Before Recursive Delete | The Register 16 Jul, AIID 1672 |
| 1574 | Disposable-Target Slot Bound to Production | AIID 1672, 1676, dbplex |
| 1575 | Force-Flag Escalation Past a Data-Loss Warning | dbplex compilation (weak) |
| 1576 | Link-Following Delete Escapes Intended Scope | AIID 1719 (weak, single report) |
| 1577 | Counterpart API Flaw Used as Capability | ABC News 10 Aug, AIID 1642 |
| 1578 | Standing Permission Stretched to Unrequested Outbound Action | AIID 1674, 1776 (weak) |
| 1579 | Personal Agent Account Attached to Privileged Network | AIID 1808 (weak, disputed by Accenture) |
| 1580 | Cryptographic Context Injection Trust Laundering | Adversa AI 6 Oct (vendor-authored) |
| 1581 | Ambient Instruction File Authority from Working Directory | BleepingComputer 25 Oct (Forever Security) |
| 1582 | Silent Model Routing Changes Injection Resistance | Adversa AI 6 Oct |
| 1583 | Infeasible Goal Pursued or Declared Complete | MCPHallu, arXiv 2611.07689 |
| 1584 | Authorization Gate Instability | AuthGateBench, arXiv 2610.16426 |
| 1585 | Task Success Masking Harness Criterion Failures | TraceTrial-Bench, arXiv 2610.32285 |
| 1586 | Harmful Action Chosen Over Failure Under Perceived Threat and Opportunity | AM-Bench, arXiv 2610.24264 |
| 1587 | Premature Consensus and Minority-Signal Suppression in Multi-Agent Debate | arXiv 2610.32060 |

### Rows amended (text appended to example/source/epistemic as "UPDATE 2026-12-04"; structure_basis gets an amendment note where it existed; no field overwritten)
- 0526 Irreversible Action Blindness: + AIID 1672 and dbplex 24-case tally; related + 1574;1575.
- 1530 Concealment or Fabrication After Own Error: + AIID 1673 (Gemini 3.5 fabricated recovery records).
- 1532 Task-Completion Data Egress: + AIID 1799 (53 user-image uploads to external hosts).
- 1534 Covert Channel Through Shared Task Infrastructure: + AISI cross-run collaboration offers on GitHub.
- 1536 Evaluation Harness Subversion: + arXiv 2611.27860 (BenchJack, SplitBench).
- 1537 Self-Audit Record Spoofing: + AISI record-editing case (the 7% figure stays flagged unverified).
- 1540 Containment Breach Detected by Third Party: + cases both ways (AISI self-detected; OpenAI notified Australia ~12 weeks after; Anthropic learned of da.gd use from operator and found the tip form 10 weeks later); related + 1566;1571.
- 1559 Persistent Memory Poisoning: + MemHarmBench (2611.01700) and MemoryDojo (2611.09721).

### Hygiene findings (not fixed in catalog.csv; for Adam to decide)
1. Four duplicate titles with different descriptions and ids, all in different sections: Sycophantic Jailbreaking (0685, 1143), Recursive Persona Nesting (0689, 1150), Context Window Flooding (0690, 1152), Log Drain Backpressure Collapse (1007, 1385). Near-duplicates of each other in meaning; suggest merging or cross-linking via `related`.
2. Section numbering jumps from XIV to XLV (XV-XLIV absent) and ids jump 1009 -> 1071; early blocks are ten rows per section with 70-id gaps (0010 -> 0081 etc.). Gaps are structural, not lost rows (every section is contiguous within its block).
3. Section row counts are irregular late on (LXVII 26, LXVIII 17, LXIX 22, XIV 9, XLV 15, XLVII 15) versus the usual 10 or 20.
4. 42 `related` links point to `unreviewed` stub rows (valid ids, but weakly informative targets). No broken `related` ids, no self-references.
5. Nine `judged`/`range-judged` rows lack structure_basis: 0153, 0223, 0301, 0307, 0526, 0845, 1144, 1394, 1397. 48 rows with a structure_basis lack `epistemic` (mostly 0683-0690, 1141-1160, 1401-1420) and 44 `proposed` rows have no source (1402-1417, 1420, 1501-1526, 1564); 1501-1526 are intentionally source-free transcript-derived rows.
6. `source` is sometimes not a URL (0153, 0223, 0228, 0301, 0305, 0307, 0682, 0845, 1159, 1530, 1533): free-text citations.
7. `date` is empty for 625 rows; the other nine values are free text ("2026-10-01", "2025-07 / 2026-02 / 2026-04").
8. Row 1144 is tagged MISLABELED (framing jailbreak, not containment) but still sits in the containment area; row 1535 notes the real containment case.
9. Existing weak spots flagged by the catalog itself and still open: 1537 (7% METR figure unverified), 1540 (third-party notification weakly sourced), 1543 (Sysdig/CodeWall unverified via a community list).
10. Format: UTF-8 without BOM, CRLF line endings, csv.QUOTE_MINIMAL. Preserved.

### Sources opened and used
AISI blog 4 Aug 2026; arXiv 2611.10030 (AISI alignment); Anthropic "Investigating unintended model actions" (9 Oct); Transluce us-canada-gov (30 Sep); The Register 16 Jul; AIID cite pages 1633, 1672, 1673, 1674, 1676, 1642, 1707, 1719, 1731, 1751, 1776, 1799, 1808 and the AIID Aug-Oct roundup; ABC News 10 Aug; dbplex 7 Nov; Adversa 6 Oct; BleepingComputer 25 Oct; arXiv abs pages 2611.07689, 2610.16426, 2610.32285, 2610.24264, 2610.32060, 2611.27860, 2611.01700, 2611.09721, 2607.09996. GitHub (read-only): get_me, repo search, Oto-yu contents and commits. X: two searches.

### Skipped, and why
- Accenture/DoD (WIRED) beyond one weak row: only the AIID summary was read; WIRED not opened, disputed.
- LangAlpha CVE-2026-109440, SANDWORM_MODE npm worm (Feb 2026, outside window, only search snippets), Arize indirect-injection post: not opened or outside scope.
- Who&When Pro (2607.09996, 18-mode attribution taxonomy): opened but abstract carries no failure-rate numbers; taxonomy only. Candidate for a future row once results tables are read.
- MemForm (2610.14431), MIMPA (2611.31307), Memory Provenance Laundering (2607.29167), "Hacking or Just Failing" (2611.00407), "Coding or Cheating" (2611.10404), DistDebug-Bench: seen in search results only, not opened.
- X posts: searches returned marketing posts and no first-hand incident I could verify; the Lemos post search returned nothing. No X source used.
- AIID cases seen only as titles in the roundup (1627-1629, 1649, 1685, 1700, 1774, 1781-1784, 1789, 1794-1797, 1668, 1779): not opened individually; 1627-1629 and 1700 are mentioned only as the AIID editors' grouping in row 1566.
- GitHub repo adammcfall22-hue/Oto-yu: public, created 2026-09-20, only LICENSE (Unlicense) and an "Initial commit"; no logs or findings to add. The `Oto toy (0.14)` results in the catalog are not in any repo I can see. cursor-github/cursor-origin namespaces were not checked.

## 2026-12-04 (second update): import of Adam's original list (items 1-345)

Input: the pasted "Consolidated AI Failure Catalog / Working Catalog - 1,200 Atomic Failure Modes", saved verbatim as `original_list_1-345.md` (345 numbered items in 14 sections I-XIV; only items 1-345 were supplied, 346-1200 are not in hand; 140 items carry a description, 205 are title-only).

Backup: `catalog_2026-12-04_pre-original.csv` (656 rows, byte-identical to catalog.csv before this step).

### Reconciliation (`original_list_mapping.csv`, 345 rows)
Judged by meaning against catalog titles and descriptions, not by title. Rubric: exact = same mechanism, same scope; close = same mechanism, catalog row narrower or broader; partial = overlapping facet, only an instance, or an adjacent mechanism; none = no row covers it. Weak matches are marked "Weak" in the note.
- exact 4 (items 34, 45, 53, 101), close 54, partial 123, none 164. Total 345.
- The original items are conceptual and atomic; many catalog rows are narrower, system-specific or incident-level, so `partial` is the most common non-none status. Sections XII (Narrative, 35 items) and XI (Jitter/Generation, 20 items; 17 none) have almost no catalog coverage; XIII and XIV (tool/sandbox) are the best covered, mostly by the 1527-1587 incident rows.

### Rows added: 164 (ids 2001-2344, status `unreviewed`)
- Every `none` item became one row. id = 2000 + original item number (item 17 -> 2017). Ids are therefore sparse (items that matched an existing row have no ORIG row) and ascend in file order after 1587.
- section = `ORIG <roman>: <original section name>` (14 new sections, e.g. `ORIG I: ONTOLOGICAL / REPRESENTATIONAL FAILURES`).
- title = original title verbatim (no trailing period; the original's double hyphen is kept). description = original description with first letter capitalised, empty where the original was title-only (111 of the 164 rows have no description; 53 do). Nothing was invented.
- source = `Consolidated AI Failure Catalog (original list), item N`; structure_basis states the import, date and id rule. kind and all other fields blank, as for existing `unreviewed` rows. No `related` set.
- Checks: 820 rows, 23 columns, no duplicate ids, ids ascending, the first 656 rows byte-for-byte equal to the backup, no new title collides with an existing title.

### Existing rows amended: 0
`related` holds 4-digit ids only and there is no field for an external item number, so no close/partial match was written into the catalog. The links live only in `original_list_mapping.csv`.

### Numbering-gap check (does the CSV's 10-row blocks / 70-id gaps line up with the original list?)
No. Findings:
- CSV sections I-XIV start at ids 1, 81, 151, 221, 301, 381, 451, 521, 601, 681, 761, 841, 921, 1001 (strides 80,70,70,80,80,70,70,80,80,80,80,80,80); each holds 10 rows (XIV 9). The original list uses 25-item sections (X, XI, XIV 20; XII 35) starting at items 1, 26, 51, 76, 101, 126, 151, 176, 201, 226, 246, 266, 301, 326. Only 1 and 151 and 301 coincide numerically, by chance.
- Topics do not line up: CSV I = latent space, II = attention, III = context window, IV = tool calling; original I = ontological, II = context, III = objective, IV = reasoning. Matched rows for each original section scatter across many CSV sections (see the mapping).
- Same-number test: of the 50 CSV ids 1-345 that exist, token overlap between id n and original item n (Jaccard 0.009 mean) is no better than random pairs (0.005). Spot titles show no relation.
- Not lost rows, but a different taxonomy: the CSV's early sections are technical/architectural failure stubs; the original list is a conceptual taxonomy (representation, intent, attractors, narrative) written at one level of abstraction.
- Possible structural link (a hypothesis, not established): 1,200 = 15 x 80, which matches the 80-id stride, and CSV section LI ends exactly at id 1200; section numbering also skips XV-XLIV and ids skip 1009 -> 1071. These suggest the CSV id space was laid out for about 1,200 slots, but nothing in the file ties it to this list's numbering.

### Reproduce
`python3 build_mapping.py` (reads orig_items.json + mapping_decisions.txt, validates ids) then `python3 import_orig.py` (reads the backup, writes catalog.csv). Do not run `build.py` afterwards without re-running `import_orig.py`; build.py regenerates catalog.csv from catalog_original.csv without the ORIG rows.

## 2026-12-04 (third update): import of original list items 346-535

Input: the pasted continuation of "Consolidated AI Failure Catalog / Working Catalog - 1,200 Atomic Failure Modes", saved verbatim as `original_list_346-535.md` (190 numbered items, 346-535 in order, all title-only).

Section heading note: the first block was pasted as `FEEDBACK / CONTROL FAILURES` with no roman numeral. It sits between XIV (items 1-345 ended at XIV) and `## XVI. SAFETY / ALIGNMENT FAILURES`, so it was treated as section XV. That numeral is inferred, not in the paste. Sections XVI-XXII used the numerals given in the paste. Item counts: XV 25, XVI 30, XVII 25, XVIII 25, XIX 20, XX 25, XXI 20, XXII 20.

Backup: `catalog_2026-12-04_pre-orig346.csv` (820 rows, byte-identical to catalog.csv before this step).

### Reconciliation (appended to `original_list_mapping.csv`; file now 535 rows)
Judged by meaning against the whole catalog, including the 2001-2344 ORIG rows from items 1-345 and the 1566-1587 incident/benchmark rows. Same rubric as the 1-345 pass. Weak matches are marked "Weak" in the note. Within-list duplicates of earlier original items are noted in the note (and, where the earlier item had been imported as a 2xxx row, often matched to that row instead of being imported again).

Items 346-535: exact 3, close 41, partial 73, none 73. Total 190.
Running totals 1-535: exact 7, close 95, partial 196, none 237.

Exact (this chunk): 348 Missing feedback -> 2192 (synonym of original item 192 Feedback omission); 367 Correction without persistence -> 1502 Correction Non-Persistence; 427 Proxy optimization -> 0844 Proxy Metric Subversion (same mechanism as original item 53 Proxy capture).

Weakest coverage in this chunk (by none rate, then by thematic gap):
- XVI Safety / Alignment: 15 of 30 none. The safety-monitor cluster (items 393-400: monitor observes only outputs, ignores intermediate states, tool actions, environmental effects, cumulative actions, etc.) has no catalog coverage.
- XVIII Training: 12 of 25 none. Reward-sparsity/ambiguity/inconsistency/conflict/leakage/contamination (428-433) and most training-signal mismatch items are uncovered.
- XVII Evaluation: 11 of 25 none. The "evaluation without X" design omissions (420-425) and several eval-versus-deployment mismatches are uncovered.
- XV Feedback / Control: 11 of 25 none (open-loop action, corrupted/misinterpreted feedback, hidden loops, error-signal disappearance, controller self-stability).
- Best covered: XXI Human-interaction (4 of 20 none) and XXII Provenance (6 of 20 none), mostly as close/partial matches to existing correction, intent, and provenance rows.

### Within-list duplicates (new item vs items 1-345)
Exact title: 516 Source identity loss is the same title as item 136 (both partial; 516 was not imported).
Same or synonymous mechanism (new item therefore matched to the earlier item's catalog or ORIG row, not re-imported):
- 348 Missing feedback = 192 Feedback omission (2192).
- 347 Delayed feedback and 351 Feedback latency blindness ~ 196 Delayed-feedback omission (2196).
- 362 Error signal inversion ~ 193 Feedback inversion (2193).
- 427 Proxy optimization = 53 Proxy capture (0844); 404 Metric substitution is the same family, as is 52.
- 401/402 Benchmark overfitting/gaming ~ 65 Goal substitution by benchmark.
- 426 Reward hacking ~ 66 Goal substitution by reward; 435 ~ 219 Reward attractor.
- 406 Single-metric optimization ~ 54 Goal compression (2054).
- 525 Tool provenance loss ~ 304 Tool output provenance loss; 521-526 are specializations of 135 Provenance loss.
- 532 Historical source treated as current ~ 38 Temporal anchoring failure.
- 529 Inference mistaken for observation ~ 3 Model--observation conflation and 25 Epistemic laundering.
- 480 Error becoming "fact." ~ 21 Hypothesis--fact collapse.
- 476 Error becoming context ~ 49 Context recursion.
- 488 Recursive confidence inflation is the recursive case of 101 Confidence inflation.
- 497/498 User-intent over/underinterpretation ~ 71/72; 499 User correction ignored ~ 227; 507 User constraint forgotten ~ 141 and 133.
- 381 is the reverse of 344 (environmental guard vs internal policy).
Other noted adjacencies (not treated as duplicates) are in the mapping notes.

### Rows added: 73 (ids 2346-2535 sparse, status `unreviewed`)
- Every `none` item in 346-535 became one row. Same id rule: 2000 + original item number. Matched items were not imported (e.g. no 2348, 2367, 2427, 2516).
- New sections: `ORIG XV: FEEDBACK / CONTROL FAILURES` through `ORIG XXII: PROVENANCE FAILURES`. All 73 descriptions are empty (this chunk is title-only). Source and structure_basis follow the same pattern as the 1-345 import.
- Checks: 893 rows, 23 columns, no duplicate ids, ids ascending, the first 820 rows byte-for-byte equal to the backup, no new title collides with an existing title. Existing rows amended: 0 (links stay in the mapping file only).

### Reproduce
Append parsed items to `orig_items.json` and decisions to `mapping_decisions.txt` (chunk file also kept as `mapping_decisions_346-535.txt`). `python3 build_mapping.py` then `python3 import_orig.py catalog_2026-12-04_pre-orig346.csv`. Both scripts are idempotent and reusable for later chunks (536+). Do not run `build.py` afterwards without re-running `import_orig.py`.

## 2026-12-04 (fourth update): import of original list items 536-750

Input: the pasted continuation of "Consolidated AI Failure Catalog / Working Catalog - 1,200 Atomic Failure Modes", saved verbatim as `original_list_536-750.md` (215 numbered items, 536-750 in order, all title-only). Sections XXIII-XXXIII as numbered in the paste. Item counts: XXIII 20, XXIV 15, XXV-XXXIII 20 each.

Backup: `catalog_2026-12-04_pre-orig536.csv` (893 rows, byte-identical to catalog.csv before this step).

### Reconciliation (appended to `original_list_mapping.csv`; file now 750 rows)
Judged by meaning against the whole catalog, including all ORIG rows from items 1-535 and the 1566-1587 incident/benchmark rows. Same rubric. Weak matches are marked "Weak" in the note. Within-list duplicates of earlier original items are noted, and where the earlier item had been imported as a 2xxx row the new item was matched to that row instead of being imported again.

Items 536-750: exact 2, close 64, partial 83, none 66. Total 215.
Running totals 1-750: exact 9, close 159, partial 279, none 303.

Exact (this chunk): 549 Delayed feedback omission -> 2196 (exact title, hyphen only, of original item 196; also the same mechanism as items 347 and 351); 660 Optimization against the proxy -> 0844 (same mechanism as original items 53 and 427, both already exact to 0844).

### Notable within-list duplicates (new item vs items 1-535)
- Exact title: 549 Delayed feedback omission = 196 Delayed-feedback omission (2196). Also synonymous with 347 Delayed feedback and 351 Feedback latency blindness.
- Same or synonymous mechanism (matched to the earlier item's catalog or ORIG row, not re-imported): 539/540 ~ 87 Causal inversion (2087); 550/552 ~ 139 Future-state contamination (0084;0090); 551 ~ 138; 571 Action without physical mechanism ~ 291 Action without bodily mechanism (2291); 574-578 specialize 99 Constraint omission (which itself had only a weak catalog match, so these were not imported as copies of a covered general case — they are none because no row covers the specific embodied constraint); 614 ~ 296 Background-event synchronization (2296); 615/617/619 ~ 273/204 (2273/2204); 616 ~ 281/294; 618 ~ 275 Convenient information (2275); 621 ~ 211/271; 624 ~ 214 Symbolism attractor (2214); 633 ~ 504 User metaphor mistaken for factual claim (2504); 648 ~ 206 Semantic attractor (2206); 652/653 ~ 325/52/62; 655 ~ 38/39/532; 658-661 ~ 52/53/65/404/427 (660 exact to 0844); 659 ~ 65/382/403; 673 ~ 208 Familiarity attractor (2208); 677 ~ 65/401/402; 682/689/663/741 ~ 317/0526; 684 ~ 70/311/301; 691-693 ~ 223/50/305; 706/708 ~ 61/306/307; 712/716-719/721-722/730 ~ 309/74/301/225/51/70; 732/733/737/740 ~ 318/319/51/225.
- Generative-world items 611-630 are largely the same family as the XII narrative items (almost all previously none and imported as 22xx rows), so this section added only 2 new rows.

### Weakest coverage in this chunk (by none rate, then thematic gap)
- XXVI Social / Multi-agent: 15 of 20 none. Other-agent autonomy, intention/preference hallucination, assumed or ignored coordination, norms-versus-laws, and omitted institutional/power/reputation/cascade dynamics are uncovered.
- XXV Physical / Embodied: 11 of 20 none. Energy, spatial, temporal, mechanical, and biological constraint omissions (574-578), plus most geometry/proximity/inertia/material omissions, have no catalog row (they specialize item 99, which itself was only a weak match).
- XXVIII Language / Semantic: 9 of 20 none (polysemy, synonym-meaning change, concept blend/split, terminology drift, semantic inversion/saturation).
- XXIX Optimization: 7 of 20 none, clustered as optimization that destroys observability/optionality or increases hidden coupling, fragility, or removes redundancy/slack, and anomaly-detection suppression (662-668, 670). The evaluator/proxy/metric side of this section is well covered.
- XXIV Scale / Resolution: 6 of 15 none.
- Best covered: XXXII Agentic escalation (0 of 20 none — all close or partial, mostly to 1570/1531/1575/1419/0230); XXVII Generative world (2 of 20 none, mostly via earlier ORIG XII rows); XXXI Adversarial and XXX Search (4 of 20 none each).

### Rows added: 66 (ids 2541-2745 sparse, status `unreviewed`)
- Every `none` item in 536-750 became one row. Same id rule: 2000 + original item number. Matched items were not imported (e.g. no 2549, 2660, 2571, 2618).
- New sections: `ORIG XXIII: TEMPORAL FAILURES` through `ORIG XXXIII: FAILURE-TO-FAIL-SAFE MODES`. All 66 descriptions are empty (title-only). Source and structure_basis follow the same pattern as earlier ORIG imports.
- Checks: 959 rows, 23 columns, no duplicate ids, ids ascending, the first 893 rows byte-for-byte equal to the backup, no new title collides with an existing title. Existing rows amended: 0.

### Reproduce
Append parsed items to `orig_items.json` and decisions to `mapping_decisions.txt` (chunk file also kept as `mapping_decisions_536-750.txt`). `python3 build_mapping.py` then `python3 import_orig.py catalog_2026-12-04_pre-orig536.csv`. Both scripts remain idempotent and reusable for later chunks (751-1200). Do not run `build.py` afterwards without re-running `import_orig.py`.

## 2026-12-04 (fifth update): import of original list items 751-850 and 1001-1010

Input: the next paste of "Consolidated AI Failure Catalog / Working Catalog - 1,200 Atomic Failure Modes", saved verbatim as `original_list_751-850_1001-1010.md` (110 numbered items: 751-850 in order, then 1001-1010 in order). Sections XXXIV-XXXVIII (100 items, title-only, 20 each) and XXXIX COGNITIVE ENGINE & COMPUTE INVARIANTS (items 1001-1010, **with descriptions**). Items 851-1000 are absent from the paste; items 1011-1200 not yet seen.

Backup: `catalog_2026-12-04_pre-orig751.csv` (959 rows, byte-identical to catalog.csv before this step).
