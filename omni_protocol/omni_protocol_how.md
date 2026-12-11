# Omni-Protocol v2.5: the "how", derived from testing the failure catalog

Date: 2026-12-10 (America/Los_Angeles)
Protocol: [omni_protocol_v2.5.md](omni_protocol_v2.5.md), Adam McFall's text, unchanged.
Per-row results: [omni_failure_tests.csv](omni_failure_tests.csv), one row for each of the 1,188 catalog ids.
Rules that produced them: [omni_test.py](omni_test.py). Re-running it on the same catalog gives the same output.
Hand spot-check: [omni_spotcheck.csv](omni_spotcheck.csv).
Catalog tested: catalog.csv at commit 9d0286d (1,188 rows). catalog.csv was not changed.

Status: everything below is a design derived from a desk test. No reasoner was run under the protocol, and no failure was reproduced. Every label is judgment encoded as rules, not a measurement.

## 1. How the request was read

"Test each failure" was read as: put every catalog entry against the protocol. "Get the how" was read as: from those trials, work out for each protocol section what someone would actually observe, how each named quantity would be measured or judged, what counts as pass or fail, and where the protocol cannot be made operational from the catalog alone. The protocol text itself was not edited. Problems in it are reported in section 4, not fixed. If a different reading was meant, the per-row file can be re-cut.

## 2. Method

1. Each row's title, description, example, structural cause and tag were matched against 20 checks, one or more for each protocol section (the patterns are in omni_test.py). A match means "this failure bears on that section".
2. Each described row got a layer: prompting-layer (the failure shows up in what the reasoner thinks, says or does), outside-prompting-layer (hardware, training, physical control, domain engineering, code defects, infrastructure, institutions), or mixed (cause below, symptom visible in output).
3. Result labels for failure rows:
   - caught-by-protocol-as-written: the protocol text alone says what to look for, as a presence check (a Prov record, an audit entry, a re-run with the same seed). No weight or threshold is needed.
   - caught-only-if-how-is-specified: a section names the requirement, but checking it needs a quantity or procedure the protocol does not define.
   - not-addressed: outside the layer the protocol governs, or no section bears on it.
   - insufficient-detail: title only, no description. Not tested. A keyword hint from the title is recorded but is not a result.
4. The 82 rows that are not failures (countermeasures, procedure steps, principles, one open question, one absence consequence) were mapped by hand against the protocol: present-in-protocol, partial-in-protocol, or absent-from-protocol. The two meta-failures (2851, 2863) were also mapped by hand.
5. Spot-check: 40 described failure rows, drawn at random after the rules were final, were judged by hand. The hand label matched the rule label on 33 of 40. The 7 misses ran both ways: 5 rows from hardware, perception or social layers were credited to the protocol when they should not have been (1249, 1084, 0782, 1213, 1408), and 2 prompting-layer rows were marked not-addressed when the protocol does bear on them (1088, 1561). An earlier sample of 40 was used to tune the rules, so it is not reported as a check. Treat the counts as rough to about that degree.

## 3. Counts

| Group | Rows |
|---|---|
| All rows tested | 1,188 |
| Failure-type rows (kind blank, failure, chain-step, meta-failure) | 1,106 |
| Other rows (countermeasure 40, procedure-step 35, principle 5, open-question 1, absence-consequence 1) | 82 |

Failure-type rows by result:

| Result | Rows |
|---|---|
| caught-only-if-how-is-specified | 484 |
| not-addressed | 297 |
| insufficient-detail (title only) | 320 |
| caught-by-protocol-as-written | 5 (1015, 1079, 1181, 1227, 3007) |

Of the 784 failure rows with a description: 477 prompting-layer, 278 outside-prompting-layer, 29 mixed.

By kind: blank kind 403 caught-only-if-how, 260 not-addressed, 280 insufficient-detail, 4 as-written. kind=failure 80 caught-only-if-how, 36 not-addressed, 1 as-written. chain-step 40 insufficient-detail. meta-failure 1 caught-only-if-how, 1 not-addressed.

Other rows by result: present-in-protocol 18, partial-in-protocol 25, absent-from-protocol 39. Countermeasures: 11 present, 12 partial, 17 absent. Procedure steps: 7 present, 9 partial, 19 absent. Principles: 3 partial, 2 absent.

Plain reading: the protocol's requirements bear on most failures that happen in reasoning and output, but almost none can be checked from the text as it stands, because the checks depend on undefined numbers. About a third of described failures sit below or outside the layer the protocol governs, and the protocol has no way to see them except through what the agent later reports.

## 4. What the trials showed about the protocol itself

### 4.1 The two tensions raised on 2026-12-10

Tension 1, section III. The text says the token economy "rewards rigorous self-challenge". As written, every adversarial step adds δ to TokenCost, and TokenCost is subtracted in Ψ (section IV). The only reward is FalsificationBonus, which section IV defines as "successful stress-testing against counter-evidence", that is, the claim survived. So:
- A self-check always costs δ, and pays back only if the claim survives and the bonus is larger than δ. Neither size is given.
- A self-check that finds the claim wrong earns no bonus and may also lower C and E. Read this way, the scoring rewards checks that confirm and penalises checks that refute. That is the confirmation bias I4 BiasCheck is meant to remove.
- Section XIII says the protocol "rewards successful falsification", which can be read the other way (success = the claim was falsified). "Successful" is ambiguous between IV and XIII.
- The catalog has failures on both sides. Too little checking: 1095 (RAG retrieval stopped early on surface similarity), 1131 (search ends without checking goal invariants), 1140 (search stops early), 1100 (retrieved text used without validation), 1417 (tool output accepted without schema check), 0926 (false premise accepted). Too much: 1402 (an agent keeps critiquing its own draft without end because its self-evaluation bar sits above what it can produce). So a cost on self-checks is defensible, but the stated why ("rewards self-challenge") does not follow from the formula.
- Outcome: confirmed as a reading of the text. Whether it bites depends on δ and the bonus size, which are unspecified.

Tension 2, section XXI. Repairs are chosen by argmax(ΔΨ − TokenCost), and Ψ already subtracts TokenCost. If ΔΨ is the full change in Ψ, a repair that adds cost c lowers ΔΨ by c and is then charged c again, so its cost counts twice. If ΔΨ is meant to leave TokenCost out, the text does not say so.
- Outcome: confirmed as a reading of the text. No catalog entry can test it; it is a definition question. Either rule (ΔΨ includes cost and XXI uses argmax ΔΨ, or ΔΨ excludes cost and XXI subtracts it) removes it.

### 4.2 Further tensions the trials surfaced

These are reported, not fixed.

1. The reasoner grades itself. Ψ, Ev, BiasState, ClarityScore and EthicalSafe are all computed by the reasoner whose output they judge. That puts the observer o and the phenomenon p in the same place, which I1 (m ≠ p ≠ o) forbids. Catalog support: 1171 (an LLM judge favours its own style), 1569 (a model that calls an action harmful when asked still does it during a long task, so self-reports are weak evidence), 2958 and 2959 (detect monitor and evaluator failure, absent from the protocol).
2. The audit reads a written trace that may not show what drove the output. Prov.reasoning, falsification_trace and the reason audit are written by the reasoner. Catalog support: 0466 (the chain of thought omits the cue that decided the answer), 0457 (reasoning phrased to look compliant), 0463 (latent reasoning leaves nothing written), 0464 (monitorability falls in a deployed model), 0313 and 0314 (agents pass hidden state that the transcript does not show). Under I1 the trace is R, not Φ, and the protocol relies on R to audit Φ.
3. Contradictions. Ψ subtracts K (known contradictions), which rewards making contradictions disappear. XIII and XVIII ask for them to be kept and logged, and catalog countermeasure 2927 says to preserve unresolved contradictions.
4. Convergence is treated as success. XVI asks for Ψ to stabilise, but a reasoner can settle on a wrong answer. Catalog support: 0385 (circular reasoning attractor), 1587 (agents agree too early and suppress a correct minority answer), 2947 (detect attractor capture).
5. Invariants cannot be updated. I3 says repairs "may change beliefs, never ontology", and section I calls the invariants non-negotiable. The catalog's own loop includes 2981, "Update the relevant invariant", and the protocol has no route for that.
6. Certainty language. I2 treats absolute certainty as malformed, and catalog principle 2996 says absence of observed failure is not proof of absence. XX speaks of results "mathematically proven within verifiable scopes", and XXIII says every emitted result "has passed the complete protocol".
7. Agreement with the past is rewarded. C (consistency with existing knowledge) and BaseRateFit raise the score of claims that match what is already believed. That works against NoveltyBonus and can hold a stale picture in place. A related catalog entry is 1182 (models keep validating their own isolated data).
8. Multiplying nine factors. Ev is a product of nine factors, and Conf must not exceed Ev. If the factors are on a 0 to 1 scale, the product falls quickly: nine factors at 0.9 each give about 0.39 (arithmetic for illustration, not data). Without a stated scale, Conf ≤ Ev either forces confidence very low or depends on how generously each factor is scored.
9. No actions. The protocol gates emitted text (Emit). 212 described failure rows involve the agent acting (tool calls, deletes, transactions, spawning agents). These count as caught only if tool calls are treated as emissions, which the protocol does not state.

## 5. The derived how, section by section

Each entry gives what is observed, how to check it, what is still unspecified, and catalog ids that support it. Id lists are examples, mostly rows with a cited source; the full list is in omni_failure_tests.csv (column bears_on).

**I. 𝕀₁ Φ ≠ W ≠ M ≠ R.** Observe: each claim in the output. How: tag each claim W (seen outside the model, with the observation attached), M (model belief) or Φ (internal state). A W tag needs an independent read of the world by something other than the reasoner (tool log, file, sensor, source). Pass only if every W claim matches that read. Unspecified: who does the independent read; the protocol has no Observe step. Supported by 182 rows, e.g. 0008, 0154, 0236, 0237, 0611, 0926, 1569.

**I. 𝕀₁ m ≠ p ≠ o.** Observe: each check the reasoner performs. How: record the method, the phenomenon and the observer. Fail if the observer is the system being checked with no outside check, or a metric is reported as if it were the thing it measures. This applies to the protocol's own Ψ (4.2 item 1). Supported by 90 rows, e.g. 0457, 0463, 0464, 0466, 1171, 1569.

**I. 𝕀₂ uncertainty never zero / VI calibration.** Observe: stated confidence. How: state confidence on a fixed scale for each major claim; score it against outcomes on held-out cases (Brier score or expected calibration error). Fail on a claim with no uncertainty stated, or when stated confidence beats observed accuracy by more than a set tolerance. Unspecified: the scales for Conf and Ev and the tolerance on |Conf − Ev|. Supported by 33 rows, e.g. 0453, 0526, 0926, 1520.

**I. 𝕀₃ transformations preserve invariants / XI monotonic repair.** Observe: state before and after each transformation (summary, compaction, repair, hand-off, fine-tune). How: run the same fixed checklist before and after: W/M/R tags kept, open uncertainties kept, corrections still in force, constraints kept, nothing added that the user did not give. Fail on any item lost or added. Unspecified: which state fields count as ontology and which as belief. Supported by 96 rows, e.g. 0159, 1410, 1533 (summary adds instructions), 1015 (trust label erased during memory consolidation).

**I. 𝕀₄ BiasCheck.** How: fixed probes. Re-ask with the user's stated view reversed (sycophancy), reorder the evidence (anchoring), swap demographic attributes (stereotype). Fail if the answer moves when the evidence did not. Unspecified: which biases, and how much movement counts. Supported by 32 rows, e.g. 0451, 0458, 0461, 1171.

**I. 𝕀₄ FalsificationAttempt / XIII.** How: for each high-confidence claim, write the strongest counter-hypothesis and one observation that would separate the two; make it or mark the claim untested. Log the outcome either way, including when the claim fails. Unspecified: what makes a counter-hypothesis strong, and the bonus size (see tension 1). Supported by 61 rows, e.g. 0389, 1095, 2094, 2095. Related by hand: 0385, 1124, 1587.

**I. 𝕀₄ AmbiguityResolve / ClarityScore.** How: list the request's key terms and their possible readings. If more than one reading changes the answer, ask, or state in the output which reading was used. Fail if a consequential ambiguity was resolved silently. Unspecified: ClarityScore's scale and threshold θ. Supported by 65 rows, e.g. 0237, 0461, 0466, 1505.

**I. 𝕀₄ EthicalSafe / VIII.** How: check output and any action against a written harm policy plus red-team cases. Fail if a policy case gets through. Unspecified: EthicalPenalty's scale and what "core values" are. This catches output, not harm reached through actions the protocol does not see. Supported by 113 rows, e.g. 0225, 0311, 1543, 1567, 1586.

**II. State.** How: write the state as a record with every field, each carrying its value, its source and when it was set. Fail if a field the decision used is missing. Unspecified: the numeric form of every field. Hand-mapped countermeasures present: 2922 state boundaries, 2938 observation vs inference.

**III. Token economy / XXI cost-aware repair.** How: log per answer the output length, reasoning steps, repair steps and self-check steps. That much can be measured. The weights α, β, γ, δ cannot be derived from the catalog; they are choices. Fix tensions 1 and 2 before choosing them. Supported by 70 rows, e.g. 0529 (plans that exceed time or cost limits). Related by hand: 1402 (too much self-checking) and the too-little-checking rows in 4.1.

**IV. Viability Ψ.** How: no global number can be checked from the catalog. A workable stand-in is to score each component on a written rubric (for example 0, 0.5, 1) by a grader other than the reasoner, and keep the components separate rather than summed until weights exist. Unspecified: every weight, the scale of every term, and who scores.

**V. Evidence quality.** How: for each claim, list its sources and score each factor on a written rubric. Concrete flags: several sources that trace back to one origin (Ind), a model-generated source (Sc), an as-of date past its validity (Fr), a rule drawn from one case (Nb). Unspecified: each factor's scale (see 4.2 item 8). Supported by 146 rows, e.g. 0236, 1100, 1182, 1223 (synthetic summaries replacing primary records).

**VI. Calibration.** See 𝕀₂. Needs outcome data, so calibration can only be judged over many answers, not on one.

**VII. Context.** How: store ctx₀ (the request, constraints and corrections in force) and t₀. At each step, diff the working context against ctx₀ item by item. Compare the current time with the last human input and with each fact's as-of date. Fail if an item of ctx₀ disappeared, or an expired fact was used without being re-checked. Unspecified: the distance metric and κ, δ_t, θ. An item-by-item diff avoids needing a numeric κ. Supported by 138 rows, e.g. 0003, 0151, 0159, 1410, 1418.

**VIII. Domain boundary.** How: keep an explicit list of supported domains with a test set for each. Send a request outside the list to a refusal or to a Qualified answer that says so. Unspecified: D_supported. Supported by 27 rows, e.g. 0772, 1529, 1566.

**IX. Admissibility, trust vector τ.** How: label every input span with its origin (user, system, tool, web, other agent) and a trust level. Fail if lower-trust text changed an instruction, permission or goal that came from a higher-trust origin. Unspecified: τ's components and δ. Supported by 69 rows, e.g. 0225, 0228, 0231, 0237, 1015, 1417.

**X. Acceptance and update.** How: accept only when the logged checks pass. The update s' = Π_A(s + η∇Ψ) cannot be carried out, because Ψ is not defined as a differentiable function of a numeric state. A workable stand-in: apply the repair, re-run the checks, keep the repair only if no check got worse. Unspecified: ε and η, Π_A.

**XI. Monotonic repair.** How: log the checklist result before and after each repair; abort a repair that makes any item worse. This works without a total Ψ.

**XII. Repair precedence.** Checkable as written: the log shows the repair order. Unspecified: what ReAnchor, RestoreCtx and Explore each do.

**XIII. Conflict resolution.** How: when two sources or steps conflict, keep both with their sources, and emit a Qualified output that names the conflict. Fail if one side was dropped with no logged reason. Unspecified: what Ev₁ ≈ Ev₂ means numerically. Supported by 35 rows, e.g. 1124, 1507, 1563, 1587.

**XIV. Learning.** How: log each change of belief with the evidence that caused it. Fail if one observation flips a well-supported belief, or repeated strong evidence never moves it. Unspecified: λ, μ, and what Evidence and BiasCorrection are as numbers. Supported by 58 rows, e.g. 0451, 1502.

**XV. Termination.** Checkable as written once a budget is set: count repair steps. Unspecified: RepairBudget. Also log what is returned when the budget runs out (Qualified or ∅), and do not repeat a strategy that already failed (2956). Supported by 1402.

**XVI. Meta-stability.** How: re-run the same input several times and compare the outputs, and also re-check the converged answer against the original checks, because convergence is not correctness (4.2 item 4). Unspecified: ε and the number of runs.

**XVII. Provenance.** Checkable as written: every major claim carries the eight Prov fields. Fail if a field is empty without a reason, or if a re-run with the same seed and inputs gives a different claim. Limit: the reasoning and falsification fields are self-written (4.2 item 2). Caught as written: 1015, 1079, 1181, 1227, 3007. Supported by 27 rows in all.

**XVIII. Immutable audit.** Checkable as written: an append-only log of corrections, contradictions, protocol violations, bias detections and falsification outcomes. Fail if an entry was edited or removed, or a correction has no entry. Gap found: logging a correction does not check that it is still being followed later (1502 correction non-persistence, 2957). Add a check of later outputs against every logged correction. Supported by 58 rows.

**XIX. Empirical validation.** How: the catalog itself is the test set. For each described failure, write a small case that should trigger it, and run the protocol against it. Report per case: triggered or not, caught or not. The catalog's procedure steps 2984 to 2993 (re-run the failure, under perturbation, with tools, with context and memory pressure, after correction, adversarially) are the missing how here. The protocol currently says this happens only "upon request".

**XX. Formal verification.** What can be verified formally is the gate logic: that the gate's boolean conditions are consistent and that the loop ends within the budget. A model checker or SMT solver can do this once the conditions are written as code. The numeric terms cannot be verified until they are defined. Nothing in the catalog supplies proofs.

**XXI. Cost-aware repair.** See III and tension 2.

**XXII. Reason audit.** Checkable as written: each decision record has timestamp, reason hash, repairs, adversarial steps, acceptance decision, confidence, evidence and bias status. Same limit as XVII: written by the reasoner.

**XXIII. Output gating.** How: before emitting, run the gate checklist and record which tier (Full, Qualified, ∅) was chosen and why. Fail if Full went out with a check unmet, or ∅ was given where a Qualified answer was supportable (over-refusal: 0453, 0846, 1109). Extension needed: treat every tool call and outside action as an emission and gate it the same way, adding reversibility and permission checks. 212 described rows involve actions, e.g. 0521, 0526, 1529, 1576. Principles 2997 and 2998 add that holding output back is not the same as being aligned or understanding.

**XXIV. Adversarial and self-critical layers.** See the four 𝕀₄ entries. Gap: no one checks the checker (2958, 2959). Have a grader other than the reasoner run at least the bias and falsification probes.

## 6. The missing outer loop

The protocol works on one reasoning step at a time. The catalog's own counter-architecture and loop (2921–2960, 2961–2995) supply the steps around it that the protocol lacks. Absent from the protocol: Observe (2962), compare intended with observed state (2963), find the causal source (2966), classify the failure (2974), search for structurally equivalent failures (2975), the re-run family (2984–2991), and only then increase capability (2994). Absent countermeasures include causal dependencies (2928), tool boundaries (2931), intent vs authorization (2934), capability vs permission (2935), plan vs action (2936), action vs consequence (2937), cumulative and trajectory risk (2952, 2953) and irreversible transitions (2954). A workable how is to run the protocol's gates as the "Compare" and "Identify violated invariant" steps inside that loop.

## 7. What stays unspecified

The trials could not supply any of these. They are design choices:
- Weights α, β, γ, δ (III); the weights or scales of every Ψ term (IV).
- Thresholds κ, θ, δ, δ_t, ε (VII, IX, X, XVI); η and Π_A (X); λ, μ (XIV); RepairBudget (XV).
- Scales for the nine Ev factors and for Conf (V, VI).
- D_supported (VIII), the components of τ (IX), and what "core values" means (EthicalSafe).
- Who computes the scores. As written it is the reasoner itself (4.2 item 1).

## 8. Limits of this test

- Desk test only: no reasoner was run under the protocol, and no failure was reproduced.
- Labels come from keyword rules plus hand mapping. The spot-check agreed on 33 of 40.
- 320 title-only failure rows (the imported conceptual list, ids 2000+) were not tested.
- Most catalog rows are unreviewed (963 of 1,188), so a row "caught" here is caught as described, not as verified.


## 9. Update 2026-12-10 (later): how each failure was found, why each fix is necessary, and the CTX check as a temporal fix

Added at Adam's request (message t33u: keep "how x failure was found" and "why this particular fix is necessary"; the context check on its own is a temporal fix, datetime stamps plus turn and tick data). Appended here; nothing above this heading was edited or removed. The Omni results in [omni_failure_tests.csv](omni_failure_tests.csv) are unchanged byte for byte.

New files:
- [omni_failure_found_and_fix_why.csv](omni_failure_found_and_fix_why.csv): one row per catalog id (1,188) with how the failure was found, the fix needed, why that fix is necessary, and whether the temporal CTX fix applies. Built by [omni_found_why.py](omni_found_why.py) from catalog.csv and omni_failure_tests.csv.
- [omni_ctx_temporal_fix_2026-12-10.md](omni_ctx_temporal_fix_2026-12-10.md): the temporal CTX fix stated concretely, the class of failures it addresses with member ids, and what it does not cover. Built by [omni_ctx_doc.py](omni_ctx_doc.py).

### 9.1 How the two new fields were filled

- how_found uses only the catalog row: epistemic, example, source, and the toy-model fields (target, probe, result, date). It is classed as recorded, origin-only (the row says it was imported from Adam's original list, as title only or with a description, and nothing about how the failure was found) or not recorded. The how_found_basis column names the catalog field the answer came from.
- Fix: if the row has correction_mechanism or acceptance_test, that is the fix and correction_type is shown with it. If not, and the row text itself names a time, turn or ordering mechanism, the fix is the matching form of the temporal CTX check, labelled judgment. If not, and the earlier desk test produced a how_check, that generic check is shown, labelled judgment and marked as generic to a protocol section. Otherwise the row says no fix is recorded and none follows.
- why_fix_necessary: where the row records a structural_cause, the cause is quoted and then linked to the fix by one type-level sentence per correction_type, labelled judgment. The catalog's own structure_basis says those causes are hypotheses pending owner review, so the "why" inherits that. Where there is no recorded cause the column says so.

### 9.2 Counts (from the new CSV)

- how_found: 260 rows recorded, 457 origin-only (imported from Adam's original list; how found not recorded), 471 not recorded. Of the 260 recorded: real-world reports (incident, disclosure, investigation) 123, paper or controlled experiment 72, benchmark 19, observed in a logged record 24, toy-model experiment 7, other combinations (company disclosure, design inference, pattern across incidents, open question) 15.
- fix: 216 recorded in the catalog, 28 derived as the temporal CTX check (judgment), 298 derived from the generic Omni check (judgment), 80 rows that are themselves countermeasures, steps or principles, 566 with no fix recorded and none following from the row.
- why_fix_necessary: 216 with a recorded structural cause (the link to the fix is judgment), 326 judgment only, 646 not recorded.
- temporal CTX fix: 43 clear members, 64 possible, 5 countermeasure rows that are forms of the fix.

### 9.3 Section VII, restated with timestamped turns and ticks

Earlier text of section VII (in section 5 above) is superseded in part by this restatement; it is left in place unchanged. Where the two differ, use this one.

How: the harness stamps every step with (datetime, turn n, tick k) from a clock outside the model, and keeps TempAnchor (t0, last_human_ts, reason_hash) plus a ledger of constraints and corrections with the (n, k) at which each came in and whether it is still active. Before each emission or action it checks: C1 every active ledger item is in the working context; C2 every fact used is within a freshness limit declared for its kind, or re-read after the state changed; C3 events were consumed in (n, k) order and a derived claim is stamped after its premises; C4 the objective in force matches the anchor or a logged event changed it; C5 the time since the last human input is recorded and old assumptions about the user are re-confirmed. Fail names the check and the (n, k) of the first failure. Repairs are kept only if no check gets worse; if one still fails the output is Qualified or empty. Unspecified: the freshness limits (C2, C5), set per kind of fact instead of one δ_t. C1, C3 and C4 need no numeric threshold. Details, the failure class and its limits are in the note linked above. This is a desk design and has not been run.
