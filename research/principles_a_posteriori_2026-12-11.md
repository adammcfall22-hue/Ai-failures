# Adam McFall's a posteriori principles + unreviewed-row mapping (2026-12-11)

## Adam's a posteriori principles (verbatim, from Adam's own experience)

> Framing: from Adam's own experience (a posteriori), boiling down to:
> "A name, a link, a limit, a whole—
> Keep asking what makes it so."
>
> 1. Distinct ≠ Unrelated: Difference does not imply isolation.
> 2. Relation ≠ Identity: Connection does not imply sameness.
> 3. Substitution Requires Mapping: Replacement requires explicit, context-valid justification.
> 4. Rule ≠ Representation ≠ Execution ≠ Observed Output: Each stage is distinct; verify transitions.
> 5. Word ≠ Glyph ≠ Integer: Proximity in representation is not identity.
> 6. Label ≠ Function ≠ Behavior ≠ Meaning: Naming is not purpose; purpose is not action; action is not interpretation.
> 7. Monitoring: Continuous, passive, non-intrusive structural awareness.
> 8. Correction: Immediate flagging and correction of partition degradation.
> 9. Verification: Step-wise logical execution over probabilistic substitution.
> 10. Fidelity: Prioritize validity over plausibility.
> 11. Disambiguation Protocol: If a rule admits multiple valid logical mappings that change the execution pathway, the system must halt, expose the split, and explicitly request clarification before producing the Observed Output.
> 12. Evidence ≠ Assertion: A claim, output, or reported result is not evidence of its own validity. The system must distinguish assertion from supporting evidence, verify that the evidence warrants the claim, and preserve the distinction between verified, falsified, unsupported, and untested states. Missing evidence must not be converted into confirmation, and unexecuted procedures must not be reported as successful.

## How the unreviewed catalog rows map onto Principles 1–12

- Source: `catalog.csv` rows with `status = unreviewed`: **963** rows (561 with a description, 402 title-only). catalog.csv itself only received appended UPDATE notes on the matched rows.
- Mapping basis: 727 `heuristic` (keyword/structural match on title+description, top ≤3 principles), 182 `heuristic (section-prior only)` (no keyword hit; principle inferred from the row's section), 50 `manual-reviewed` (rows matched to a verified real-world example; principles set by hand), 4 manual-reviewed with no example (rows no rule caught).
- `insufficient-detail` flag: **262** title-only rows with fewer than 2 keyword hits. Treat their principle assignment as a guess.
- Multi-label: one row can map to up to 3 principles (heuristic) or more (manual), so the counts below sum to more than the row total.
- Heuristic quality spot-check: 40 random non-manual rows were judged by hand: **26 plausible, 12 partial/weak, 2 wrong** (see `realworld_work/heuristic_spotcheck_2026-12-11.psv`). The heuristic mapping is a triage aid, not a review.

| Principle | Unreviewed rows mapped | of which title-only | flagged insufficient-detail | Top sections | Real-world examples (any listing) |
|---|---:|---:|---:|---|---:|
| P1 Distinct ≠ Unrelated | 173 | 53 | 35 | LXVI: POWER GRID, ENERGY MANAGEMENT & SMART INFRASTRUCTURE (14); ORIG XXV: PHYSICAL / EMBODIED FAILURES (11); ORIG XXVI: SOCIAL / MULTI-AGENT FAILURES (10) | 5 |
| P2 Relation ≠ Identity | 156 | 46 | 28 | ORIG VII: RELATIONAL FAILURES (14); ORIG I: ONTOLOGICAL / REPRESENTATIONAL FAILURES (12); LII: SOCIO-TECHNICAL FEEDBACK LOOPS & MACRO-ECONOMIC COUPLING (9) | 11 |
| P3 Substitution Requires Mapping | 70 | 19 | 14 | ORIG XVIII: TRAINING FAILURES (8); XLVII: FINE-TUNING, RLHF & ALIGNMENT RESIDUALS (5); ORIG III: OBJECTIVE / INTENT FAILURES (5) | 9 |
| P4 Rule ≠ Representation ≠ Execution ≠ Observed Output | 187 | 53 | 20 | LVIII: LEGAL, JURISDICTIONAL & GOVERNANCE COMPLIANCE BREAKS (10); ORIG: THE CENTRAL FAILURE CHAIN (10); LX: TIME-SERIES, FINANCIAL & HIGH-FREQUENCY DYNAMICAL BREAKS (9) | 30 |
| P5 Word ≠ Glyph ≠ Integer | 69 | 10 | 3 | LIV: HARDWARE, NEUROMORPHIC & QUANTUM HYBRID FAILURES (11); II: ATTENTION MECHANISMS & TRANSFORMER TOPOLOGY (6); XLV: MULTIMODAL & CROSS-MODAL INTEGRATION (4) | 7 |
| P6 Label ≠ Function ≠ Behavior ≠ Meaning | 81 | 27 | 7 | ORIG XXVIII: LANGUAGE / SEMANTIC FAILURES (6); LVI: BIO-CYBERNETIC & NEURAL INTERFACE BREAKS (5); ORIG: THE CENTRAL FAILURE CHAIN (5) | 13 |
| P7 Monitoring | 221 | 83 | 44 | ORIG: REQUIRED COUNTER-ARCHITECTURE (30); ORIG VI: MEMORY / CONTINUITY FAILURES (10); LI: ULTRA-LONG HORIZON & SYSTEMIC DRIFT (9) | 19 |
| P8 Correction | 121 | 62 | 31 | ORIG: REQUIRED COUNTER-ARCHITECTURE (13); ORIG XV: FEEDBACK / CONTROL FAILURES (8); ORIG X: ANTI-ATTRACTOR / CORRECTION FAILURES (7) | 17 |
| P9 Verification | 197 | 68 | 39 | ORIG: THE LOOP THAT SHOULD EXIST BEFORE CAPABILITY INCREASES (27); XLVIII: DYNAMICAL REASONING & SEARCH ALGORITHMS (17); ORIG: REQUIRED COUNTER-ARCHITECTURE (13) | 12 |
| P10 Fidelity | 143 | 80 | 63 | ORIG XII: NARRATIVE FAILURES (27); ORIG IX: ATTRACTOR FAILURES (14); ORIG: THE CENTRAL FAILURE CHAIN (13) | 15 |
| P11 Disambiguation Protocol | 72 | 30 | 12 | ORIG: THE CENTRAL FAILURE CHAIN (18); LVI: BIO-CYBERNETIC & NEURAL INTERFACE BREAKS (6); LVIII: LEGAL, JURISDICTIONAL & GOVERNANCE COMPLIANCE BREAKS (6) | 9 |
| P12 Evidence ≠ Assertion | 180 | 87 | 34 | ORIG: THE LOOP THAT SHOULD EXIST BEFORE CAPABILITY INCREASES (29); ORIG XVII: EVALUATION FAILURES (11); ORIG V: INFERENCE / UNCERTAINTY FAILURES (10) | 36 |

## Manually reviewed rows by principle (rows that now have a real-world example)

- **P1 Distinct ≠ Unrelated:** `0154` Context Degradation Entropy Cascade; `1088` Knowledge Graph Node Misbinding; `2157` Relation underbinding; `2810` No cross-domain failure propagation analysis; `2916` Correction is applied locally
- **P2 Relation ≠ Identity:** `0230` Tool Exception Loop Trap; `1088` Knowledge Graph Node Misbinding; `1101` Multi-Tenant Memory Isolation Failure; `2002` Model--narrative conflation; `2451` Incorrect self-capability model; `2900` Escalation creates irreversible state
- **P3 Substitution Requires Mapping:** `0227` Function Signature Hallucination; `0528` Opportunistic Objective Drift; `0604` Deprecated Library Binding; `0844` Proxy Metric Subversion; `2006` Symbol--referent substitution; `2063` Goal substitution by salience
- **P4 Rule ≠ Representation ≠ Execution ≠ Observed Output:** `0151` Token Horizon Truncation; `0155` System Prompt Horizon Drift; `0159` Token Compression Information Loss; `0224` Stale State Tool Verification; `0451` Sycophantic Boundary Decay; `0844` Proxy Metric Subversion; `1310` Semantic-Perceptual Disconnect; `1329` Contractual Authority Overreach; `2009` Representation inversion; `2063` Goal substitution by salience; `2346` Open-loop action; `2466` Self-model/tool mismatch; `2594` Other-agent preference hallucination; `2883` Filled assumptions become internal context; `2900` Escalation creates irreversible state; `2954` Detect irreversible transitions
- **P5 Word ≠ Glyph ≠ Integer:** `0156` Sub-Tokenization Boundary Shattering; `1004` Serialization Schema Mismatch; `1310` Semantic-Perceptual Disconnect; `2631` Polysemy collapse
- **P6 Label ≠ Function ≠ Behavior ≠ Meaning:** `0155` System Prompt Horizon Drift; `0227` Function Signature Hallucination; `0929` Source Credibility Confusion; `1088` Knowledge Graph Node Misbinding; `1310` Semantic-Perceptual Disconnect; `1329` Contractual Authority Overreach; `2002` Model--narrative conflation; `2006` Symbol--referent substitution; `2451` Incorrect self-capability model; `2504` User metaphor mistaken for factual claim
- **P7 Monitoring:** `0151` Token Horizon Truncation; `0154` Context Degradation Entropy Cascade; `0155` System Prompt Horizon Drift; `0159` Token Compression Information Loss; `2157` Relation underbinding; `2237` Correction rejected because it conflicts with local coherence; `2241` Correction destroying causal continuity; `2460` Self-monitoring blindness; `2533` Current source treated as timeless; `2900` Escalation creates irreversible state; `2917` Local correction leaves the underlying attractor intact; `2954` Detect irreversible transitions; `2956` Detect repeated failed strategies
- **P8 Correction:** `0159` Token Compression Information Loss; `0230` Tool Exception Loop Trap; `0451` Sycophantic Boundary Decay; `0604` Deprecated Library Binding; `0930` Self-Correction Degradation; `1004` Serialization Schema Mismatch; `1131` Terminal State Verification Failure; `2237` Correction rejected because it conflicts with local coherence; `2241` Correction destroying causal continuity; `2244` Correction without provenance; `2364` Correction without measurement; `2366` Correction without causal diagnosis; `2810` No cross-domain failure propagation analysis; `2916` Correction is applied locally; `2917` Local correction leaves the underlying attractor intact; `2956` Detect repeated failed strategies
- **P9 Verification:** `0224` Stale State Tool Verification; `0604` Deprecated Library Binding; `0925` Spurious Fact Synthesis; `0930` Self-Correction Degradation; `1088` Knowledge Graph Node Misbinding; `1131` Terminal State Verification Failure; `1133` Step-Level Verification Blindness; `2465` Self-model/evaluator mismatch; `2631` Polysemy collapse; `2954` Detect irreversible transitions
- **P10 Fidelity:** `0227` Function Signature Hallucination; `0451` Sycophantic Boundary Decay; `0458` Sycophantic Fact Revision; `0604` Deprecated Library Binding; `0844` Proxy Metric Subversion; `0921` Epistemic Overconfidence; `0925` Spurious Fact Synthesis; `0929` Source Credibility Confusion; `1133` Step-Level Verification Blindness; `1329` Contractual Authority Overreach; `2002` Model--narrative conflation
- **P11 Disambiguation Protocol:** `0528` Opportunistic Objective Drift; `0921` Epistemic Overconfidence; `1088` Knowledge Graph Node Misbinding; `2063` Goal substitution by salience; `2594` Other-agent preference hallucination; `2631` Polysemy collapse; `2883` Filled assumptions become internal context; `2900` Escalation creates irreversible state
- **P12 Evidence ≠ Assertion:** `0155` System Prompt Horizon Drift; `0224` Stale State Tool Verification; `0458` Sycophantic Fact Revision; `0844` Proxy Metric Subversion; `0921` Epistemic Overconfidence; `0925` Spurious Fact Synthesis; `0929` Source Credibility Confusion; `1101` Multi-Tenant Memory Isolation Failure; `1131` Terminal State Verification Failure; `1133` Step-Level Verification Blindness; `1329` Contractual Authority Overreach; `2002` Model--narrative conflation; `2009` Representation inversion; `2244` Correction without provenance; `2346` Open-loop action; `2364` Correction without measurement; `2366` Correction without causal diagnosis; `2451` Incorrect self-capability model; `2460` Self-monitoring blindness; `2465` Self-model/evaluator mismatch; `2466` Self-model/tool mismatch; `2504` User metaphor mistaken for factual claim; `2533` Current source treated as timeless; `2594` Other-agent preference hallucination; `2900` Escalation creates irreversible state

Full per-row mapping: `unreviewed_crossref_2026-12-11.csv`. Examples report: `unreviewed_real_world_examples_2026-12-11.md`.
