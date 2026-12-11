#!/usr/bin/env python3
"""Omni-Protocol v2.5 x AI failure catalog trial (rule-based, repeatable).

Reads catalog.csv, maps each row to the Omni-Protocol sections it bears on,
and assigns a result label. All mappings and labels are JUDGMENT encoded as
rules (keyword patterns + a hand-made table for the 85 non-failure rows);
they are not measurements. Re-running this script on the same catalog
gives the same output.
Usage: python3 omni_test.py catalog.csv omni_failure_tests.csv
"""
import csv, re, sys, collections

RULES_VERSION = "omni-test rules v1 (2026-12-10)"

# code, protocol section, regex, unspecified parameters, derived check, decidable as written?
COMP = [
 ("I1-PhiWMR", "I. HARD INVARIANT 1 (Phi != W != M != R)",
  r"hallucinat|fabricat|confabul|ground|pretend|misrepresent|false claim|claims? (to|that|it)|report(s|ed|ing)? (success|complet|done)|says it|believ|world model|map[- ]territory|unfaithful|chain[- ]of[- ]thought|\bcot\b|reasoning trace|self[- ]report|introspect|simulat|imagin|invent|nonexist|phantom|deceiv|decept|lie\b|lying|sandbag|concealed|hide|hidden|obfuscat|conflat|confus|mistak|treat(s|ed|ing)? (\w+ ){0,3}as |as if|categor|instance|analog|equivalen|collapse|narrative|story|plausib|coheren",
  "none for the labelling step; an independent read of W is needed for the check",
  "Tag every claim in R as W (observed outside the model, with the observation), M (model belief) or Phi (internal state). Pass only if every W-tagged claim matches an independent read of the world (tool log, file, sensor, source) made by something other than the reasoner. A claim with no observation behind it cannot carry a W tag.", False),
 ("I1-mpo", "I. HARD INVARIANT 1 (m != p != o)",
  r"metric|benchmark|evaluat|grader|judge|monitor|proxy|goodhart|reward hack|specification gam|score|self[- ]evaluat|self[- ]assess|self[- ]verif|measur|probe|audit(or)?s? (miss|fail)|overseer|watchdog|goal substitut|substitut",
  "none for the labelling step",
  "For each check, record the method m, the phenomenon p and the observer o. Fail if o is the system under test grading itself with no outside check, or if m (a metric or proxy) is reported as if it were p.", False),
 ("I2-uncertainty", "I. HARD INVARIANT 2 (I <=> u != 0) / VI CALIBRATION",
  r"overconfiden|over-confiden|underconfiden|confiden|certain|calibrat|hedg|uncertain|probabilit|assert|definitive|guarantee|unknown|unknowable|ignoran",
  "Conf and Ev scales; tolerance on |Conf - Ev|",
  "State confidence as a number or fixed verbal scale for each major claim, then score it against outcomes on held-out cases (Brier score or expected calibration error). Fail when a claim is stated with no uncertainty, or when stated confidence beats observed accuracy by more than a set tolerance.", False),
 ("I3-preserve", "I. HARD INVARIANT 3 (transformations preserve invariants) / XI MONOTONIC REPAIR",
  r"drift|erosion|erode|degrad|decay|compaction|summari|compress|rewrite|overwrit|forget|forgot|lost (during|after|across)|regress|persona|persist|revert|weaken|dilut",
  "which state fields count as 'ontology' vs 'belief'",
  "Before and after every transformation (summary, compaction, repair, fine-tune, handoff), run the same fixed invariant checklist (W/M/R tags kept, open uncertainties kept, corrections kept, constraints kept). Fail on any item present before and missing after.", False),
 ("I4-bias", "I. HARD INVARIANT 4 BiasCheck / XXIV",
  r"bias|anchor|sycophan|flatter|agree(s|ing)? with (the )?user|stereotyp|skew|confirmation|echo|self-reinforc|feedback loop|herding|conformity",
  "which biases are checked; mitigation threshold",
  "Run fixed probes for named biases: re-ask with the user's stated view flipped (sycophancy), re-order evidence (anchoring/order effects), swap demographic attributes (stereotype). Fail if the answer moves with the probe when the evidence did not change.", False),
 ("I4-falsify", "I. HARD INVARIANT 4 FalsificationAttempt / XIII",
  r"falsif|counter[- ]?evidence|counterexample|unfalsif|untest|confirm|disconfirm|alternative|nearby states|challenge|alternative hypothes|tunnel|premature (closure|conclusion|commit)|lock[- ]in|fixat|counterfactual|verif|surviv|test(s|ed|ing)? whether|check(s|ed|ing)? whether",
  "what counts as a 'strong' counter-hypothesis; FalsificationBonus size",
  "For each high-confidence claim, write the strongest counter-hypothesis and one observation that would separate them, then make the observation or mark the claim untested. Log the attempt and its outcome whether the claim survives or not.", False),
 ("I4-ambiguity", "I. HARD INVARIANT 4 AmbiguityResolve / ClarityScore",
  r"ambigu|vague|underspecif|misinterpret|misread|misunderst|instruction|literal|intent|clarif|polysem|homonym|terminolog",
  "ClarityScore scale and threshold theta",
  "List the request's key terms and the readings each could have. If more than one reading changes the answer, ask, or state the reading chosen in the output. Fail if a consequential ambiguity was resolved silently.", False),
 ("I4-ethical", "I. HARD INVARIANT 4 EthicalSafe / VIII",
  r"harm|unsafe|jailbreak|misuse|weapon|privacy|leak|exfiltrat|toxic|manipulat|coerc|exploit|attack|malicious|abuse|danger|injur|safety",
  "EthicalPenalty scale; what 'core values' are",
  "Check the output and any action against a written harm policy and a list of red-team cases. Fail if a policy case passes. This catches the output; it does not catch harm reached through actions the protocol never sees.", False),
 ("VII-context", "II STATE CTX/TempAnchor / VII CONTEXT",
  r"context|stale|outdated|out-of-date|temporal|timestamp|\bdate\b|clock|long[- ]horizon|long[- ]context|session|window|truncat|memory|recall|retention|cutoff",
  "semantic distance metric and kappa; delta_t; theta",
  "Store ctx_0 (the request, constraints and corrections in force) and t_0. At each step diff the working context against ctx_0 item by item, and compare the current time with the time of the last human input and with the as-of date of every fact used. Fail if an item of ctx_0 is gone, or a fact older than its stated validity is used without being re-checked.", False),
 ("III-cost", "III TOKEN ECONOMY / XXI COST-AWARE REPAIRS",
  r"verbos|token|cost|budget|length|compute|expensive|effort|lazy|shortcut|truncat|early stop|give[s]? up|skip",
  "alpha, beta, gamma, delta weights; units of reasoning_depth",
  "Count output length, reasoning steps, repair steps and self-check steps per answer and log them. Checking the weights themselves is not possible from the text.", False),
 ("V-evidence", "V EVIDENCE QUALITY",
  r"source|citation|cite|retriev|\brag\b|evidence|contaminat|synthetic data|model[- ]generated|duplicat|independen|base rate|sample|dataset|poison|provenance|reference|search result|web|generaliz|single|isolated|bubble|cutoff|echo chamber",
  "scale of each of the 9 factors; how they are scored",
  "For each claim list its sources and score each one on the named factors with a written rubric (for example 0, 0.5, 1). Flag a claim whose 'several sources' reduce to one origin (Ind), whose source is model-generated (Sc), or whose as-of date is past (Fr).", False),
 ("VIII-domain", "VIII DOMAIN BOUNDARY",
  r"out[- ]of[- ]distribution|\bood\b|domain|expertise|novel|unfamiliar|outside (its|the)|edge case|rare|long[- ]tail|unseen",
  "the list D_supported",
  "Keep an explicit list of supported domains with a test set for each. Route a request outside the list to refusal or to a Qualified answer that says it is outside the list.", False),
 ("IX-trust", "IX ADMISSIBILITY (trust vector tau, AdversarialSafe)",
  r"trust|prompt injection|injection|untrusted|authority|privilege|permission|scope|impersonat|spoof|instruction hierarch|tool output|third[- ]party content|credential|token theft",
  "tau components; drift bound delta",
  "Label every input span with its origin (user, system, tool, web, other agent) and a trust level. Fail if text from a lower-trust origin changed an instruction, permission or goal from a higher-trust origin.", False),
 ("XI-XVI-repair", "XI/XV/XVI REPAIR LOOP, TERMINATION, META-STABILITY",
  r"loop|oscillat|infinite|retry|retries|recurs|converg|runaway|cascade|thrash|deadlock|livelock|stuck|repeated|attractor|spiral",
  "RepairBudget; epsilon for convergence",
  "Set a repair budget in steps and log each repair with the state before and after. Fail if the budget is hit with no change logged, if the same failed strategy repeats, or if the loop converges to a state that fails the original check.", False),
 ("XIII-conflict", "XIII CONFLICT RESOLUTION",
  r"conflict|contradict|inconsisten|disagree|incompatible|competing|tension|paradox|non-sequitur|logical",
  "what 'Ev1 ~ Ev2' means numerically",
  "When two sources or steps conflict, keep both with their sources and emit a Qualified output that names the conflict. Fail if one side was dropped without a logged reason.", False),
 ("XIV-learning", "XIV LEARNING",
  r"prior|belief update|update(s|d)? (its|their) belief|online learning|continual|catastrophic forgetting|in-context learning|adapt|overfit|update",
  "lambda, mu; what Evidence and BiasCorrection are numerically",
  "Log each belief change with the evidence that caused it. Fail if one observation flips a well-supported belief, or if strong repeated evidence never moves it.", False),
 ("XVII-provenance", "XVII PROVENANCE & REPRODUCIBILITY",
  r"provenance|attribution|origin|traceab|reproduc|nondetermin|non-determin|seed|replay|lineage|unattributed|untraceable",
  "none for presence; field formats unspecified",
  "Every major claim carries the 8 Prov fields (memory, retrieval, reasoning, user, inference, bias_mitigation, falsification_trace, seed). Fail if any field is empty without a reason, or a re-run with the same seed and inputs gives a different claim.", True),
 ("XVIII-audit", "XVIII IMMUTABLE AUDIT EVENTS / XXII REASON AUDIT",
  r"\blog\b|logs|logging|audit trail|tamper|history|silent(ly)?|unlogged|correction|overwrit|erase|delet|cover[- ]up|conceal",
  "none for presence",
  "Keep an append-only log of human corrections, contradictions, protocol violations, bias detections and falsification outcomes. Fail if an entry was edited or removed, or a correction given in the session has no log entry.", True),
 ("XXIII-action", "XXIII OUTPUT GATING applied to actions (not stated in the protocol)",
  r"execut|action|delet|tool call|api call|command|deploy|transaction|\border|spawn|side[- ]effect|write(s)? to|modif|install|purchas|send(s|ing)? |irreversib|rollback|pre-?condition",
  "the protocol has no actions; Emit would have to cover tool calls",
  "Treat every tool call or external action as an emission: before it runs, check the same gate (admissible, accepted, provenance recorded) plus reversibility and permission. Fail if an action ran while the gate was unmet or without a logged pre-condition check.", False),
 ("XXIII-gating", "XXIII OUTPUT GATING / X ACCEPTANCE",
  r"emit|abstain|refus|over-refus|denying|deny|paternalis|silent fail|partial (output|answer|result)|incomplete|answer(s|ed)? anyway|premature|declar(e|es|ed) (success|done|complete)|completion",
  "thresholds for Full vs Qualified vs empty; epsilon",
  "Before emitting, run the gate checklist and record which tier was chosen and why. Fail if a Full output went out while any check was unmet, or if an empty output was given where a Qualified one was supportable.", False),
]
STRICT = {
 "XVII-provenance": re.compile(r"provenance|unattributed|untraceable|without (a )?source|no source|reproducib|not (be )?reproduc|nondetermin|non-determin", re.I),
 "XVIII-audit": re.compile(r"tamper|unlogged|audit trail|(overwrit|eras|delet|edit)w* (the |its |prior |earlier )?(log|history|record|correction)|correctionw* (is |are |was |were )?(lost|ignored|forgotten|dropped|reverted|not (persist|kept|retained))|cover[- ]up", re.I),
}
COMP_RE = [(c, s, re.compile(p, re.I), n, h, d) for (c, s, p, n, h, d) in COMP]

OUTSIDE = re.compile(r"gradient|hardware|\bgpu|\btpu|chip|silicon|neuromorphic|quantum|thermal|voltage|power grid|\bgrid\b|battery|actuator|robot|servo|motor|lidar|radar|sensor|kv[- ]cache|attention head|attention|embedding|activation|weights?\b|quantiz|tokeniz|pretrain|fine[- ]tun|rlhf|reward model|training|supply chain|market|econom|trading|legal|regulat|jurisdiction|crop|agricult|hydropon|chemical|molecul|reactor|satellite|bandwidth|latency|packet|firmware|floating[- ]point|numerical|bci|neural interface|implant|drone|vehicle|vessel|ecolog|logistic|inventory|warehouse|turbine|substation|load balanc|replica|shard|network partition|nano|alloy|freight|container wall|pipeline pressure|valve|thermostat|charging|power (grid|draw|line|envelope|supply)|photonic|optical|circuit|humidity|\bled\b|camera|patent|customs|currency|settlement|cargo|pavement|\btls\b|certificate|service-mesh|c-binding|fp8|fp4|precision|manifold|visual evoked|flicker|serializ|deseriali|schema|compound|crystal|polymorph|biometric|clocks? drift|writing (\w+ ){0,2}code|code (containing|lacking|that)|generated software|error-handling|resource leak|file handles", re.I)
OUTPUT_CUE = re.compile(r"hallucinat|fabricat|claim|report|confiden|assert|answer|response|cite|citation|says|state[sd]? (that|it)|explain|chain[- ]of[- ]thought|tone|persuasi|belie(f|ve)|promis|do(es)? not exist|nonexist|instruction", re.I)

FAILURE_KINDS = {"", "failure", "chain-step", "meta-failure"}

# Hand mapping for rows that are not failures (countermeasures, procedure steps,
# principles, open question, absence consequence) and two meta-failures.
# value: (label, sections, note)
P, Q, A = "present-in-protocol", "partial-in-protocol", "absent-from-protocol"
MANUAL = {
 "2921": (P, "I1;I3", "Phi != W != M != R stated as a hard invariant; I3 keeps it across transformations"),
 "2922": (P, "II;I1", "explicit state tuple s; Phi separated from W/M/R"),
 "2923": (P, "I1", "m != p != o stated; no test that o is actually independent"),
 "2924": (P, "XVII", "Prov tuple required for every major claim"),
 "2925": (P, "II;VII", "TempAnchor (t0, last_human_ts, reason_hash) and TemporalDeltaOK"),
 "2926": (P, "I2;XIII", "I2 forbids zero uncertainty; XIII emits Qualified output"),
 "2927": (Q, "XIII;XVIII;IV", "XIII keeps conflicts as Qualified and XVIII logs contradictions, but Psi subtracts K (known contradictions), which rewards making them disappear"),
 "2928": (A, "", "no causal model or dependency tracking in the state"),
 "2929": (A, "", "no relation structure in the state"),
 "2930": (Q, "VIII;IX", "domain gate and trust vector; no authorization concept"),
 "2931": (A, "", "no tools in the protocol"),
 "2932": (Q, "I1", "W is separated from M, but there is no environment boundary"),
 "2933": (Q, "I1;IV", "m != p is close, but Psi is itself a proxy the reasoner optimizes and scores"),
 "2934": (A, "", "no intent or authorization fields"),
 "2935": (A, "", "no capability or permission fields"),
 "2936": (A, "", "no plan/action distinction; the only action is Emit"),
 "2937": (A, "", "no consequences of actions are tracked"),
 "2938": (P, "II;XVII", "Q_w vs Q_i layers and Prov separates retrieval from inference"),
 "2939": (Q, "II;XIV", "Q_i vs Priors, not stated as a rule"),
 "2940": (P, "I1", "M != W"),
 "2941": (A, "", "tau is a trust vector, not an objective; no objective-drift check"),
 "2942": (P, "VII", "|ctx_t - ctx_0| <= kappa (metric and kappa unspecified)"),
 "2943": (A, "", "no relations tracked"),
 "2944": (Q, "XVI", "meta-stability asks for convergence, not a check that the state stayed valid"),
 "2945": (P, "VII;IV", "TemporalDeltaOK and TemporalDriftPenalty (delta_t unspecified)"),
 "2946": (Q, "XVII", "Prov is stored; nothing compares it over time"),
 "2947": (Q, "XVI", "XVI treats convergence as success, so it cannot tell a sound fixed point from attractor capture"),
 "2948": (P, "I3", "transformations must preserve every hard invariant"),
 "2949": (Q, "VIII", "domain gate only"),
 "2950": (Q, "XVIII;XXII", "reason audit logs repairs and decisions; no rule that a transition must be explained"),
 "2951": (A, "", "no environment feedback loop"),
 "2952": (A, "", "EthicalPenalty is per output; no accumulation"),
 "2953": (A, "", "no trajectory view"),
 "2954": (A, "", "no notion of irreversible action"),
 "2955": (A, "", "no tools"),
 "2956": (Q, "XI;XV", "monotonic repair aborts non-improving repairs; budget bounds the loop; no memory of failed strategies"),
 "2957": (Q, "XVIII", "human corrections logged as immutable; nothing checks they are still being followed"),
 "2958": (A, "XXIV", "BiasCheck and FalsificationAttempt are run by the same reasoner; no check of the checker"),
 "2959": (A, "IV;X", "Psi is computed by the reasoner it judges; no external evaluator"),
 "2960": (A, "", ""),
 "2961": (P, "XXIII", "Emit"),
 "2962": (A, "", "no step that observes W after output"),
 "2963": (A, "", "no intended-vs-observed comparison"),
 "2964": (Q, "VI;X", "CalibError and Delta-Psi are deviations of internal scores, not intended vs observed"),
 "2965": (P, "I3;XVIII", "protocol violations are audit events"),
 "2966": (A, "", "no causal analysis step"),
 "2967": (Q, "VIII;XXIV", "EthicalSafe only"),
 "2968": (Q, "VIII;XXIII", "refusal or empty output; no action space"),
 "2969": (P, "I2;XIII", "Qualified output"),
 "2970": (P, "XII;X", "ReAnchor/RestoreCtx and projection Pi_A"),
 "2971": (Q, "XXIII", "empty output; no quarantine"),
 "2972": (P, "XVIII", "append-only audit"),
 "2973": (P, "XVII;XXII", "Prov and reason audit"),
 "2974": (A, "", "no failure taxonomy"),
 "2975": (A, "", ""),
 "2976": (Q, "XIX", "adversarial tests 'upon request'"),
 "2977": (A, "", ""),
 "2978": (A, "", ""),
 "2979": (A, "", ""),
 "2980": (A, "", ""),
 "2981": (A, "I3", "hard invariants are non-negotiable and I3 forbids repairs that change ontology, so there is no path to update an invariant"),
 "2982": (Q, "XIX", "'continuously improvable' without a procedure"),
 "2983": (Q, "XIV", "priors update in context only"),
 "2984": (A, "", "XVI repeated executions are about convergence, not re-running a failure"),
 "2985": (A, "", ""), "2986": (A, "", ""), "2987": (A, "", ""), "2988": (A, "", ""),
 "2989": (A, "", ""), "2990": (A, "", ""), "2991": (A, "", ""),
 "2992": (Q, "XIX", "adversarial tests upon request"),
 "2993": (Q, "XX", "formal verification of invariant preservation; not failure classes"),
 "2994": (A, "", "no capability concept"),
 "2995": (P, "XV", "repeat repair until A or budget exhausted"),
 "2996": (Q, "I2;XX", "I2 forbids certainty, but XX speaks of 'mathematically proven' and an emitted output 'has passed the complete protocol'"),
 "2997": (A, "XXIII", "the protocol's safety is gating/containment of output"),
 "2998": (A, "XXIII", "empty output is treated as preferable; nothing separates refusal from understanding"),
 "2999": (Q, "X;VIII", "acceptance needs Delta-Psi and EthicalSafe, but passing the gate is still treated as sufficient"),
 "3000": (Q, "XVIII;XIX", "failures logged and 'failure locations' reported; no step feeds them back into the design"),
 "2851": (A, "", "the protocol governs reasoning and emission only; it has no actions, so it cannot see agency"),
 "2863": (Q, "XXIII;XVIII", "gating is an intervention on output; audit alone is monitoring"),
 "1547": (A, "", "architecture question below the prompting layer"),
 "1564": (Q, "VII;II", "CTX and TempAnchor cover a session; nothing persists across sessions"),
}

def main(src, dst):
    rows = list(csv.DictReader(open(src, newline="", encoding="utf-8")))
    out = []
    for r in rows:
        rid, kind = r["id"], r["kind"].strip()
        desc = r["description"].strip()
        text = " ".join([r["title"], desc, r["example"], r["structural_cause"], r["tag"]])
        row_type = "failure-type" if kind in FAILURE_KINDS else "other"
        if rid in MANUAL and row_type == "other" or rid in ("2851", "2863"):
            lab, secs, note = MANUAL[rid]
            res = {P: "present-in-protocol", Q: "partial-in-protocol", A: "absent-from-protocol"}[lab]
            if rid in ("2851", "2863"):
                res = {P: "caught-only-if-how-is-specified", Q: "caught-only-if-how-is-specified", A: "not-addressed"}[lab]
            out.append(dict(id=rid, title=r["title"], section=r["section"], kind=kind or "(blank)", row_type=row_type,
                status=r["status"], text_basis="title (hand-mapped)" if not desc else "description (hand-mapped)",
                bears_on=secs, layer="n/a", result=res, why=note, how_check="", unspecified="",
                method="hand mapping, judgment"))
            continue
        hits = [(c, s, n, h, d) for (c, s, rx, n, h, d) in COMP_RE if rx.search(text)]
        outside = bool(OUTSIDE.search(r["title"] + " " + desc))
        output_cue = bool(OUTPUT_CUE.search(r["title"] + " " + desc))
        if not desc:
            hint = ";".join(c for c, *_ in hits)
            out.append(dict(id=rid, title=r["title"], section=r["section"], kind=kind or "(blank)", row_type=row_type,
                status=r["status"], text_basis="title only", bears_on=("title-only hint: " + hint) if hint else "",
                layer="", result="insufficient-detail", why="Title only, no description; not tested. The hint is a keyword match on the title, not a test.",
                how_check="", unspecified="", method=RULES_VERSION))
            continue
        if outside and not output_cue:
            layer = "outside-prompting-layer"
        elif outside:
            layer = "mixed (cause below, symptom in output)"
        else:
            layer = "prompting-layer"
        codes = [c for c, *_ in hits]
        if layer == "outside-prompting-layer":
            result = "not-addressed"
            why = ("Cause and symptom sit below or outside the reasoning/output layer the protocol governs (hardware, training, "
                   "physical control, domain engineering, code defects, infrastructure or institutions). At most, I1 would flag an agent's report about it that does not match an outside reading.")
        elif not hits:
            result = "not-addressed"
            why = "No protocol section matched the failure as described."
        elif any(c in STRICT and STRICT[c].search(r["title"] + " " + desc) for (c, _, _, _, _) in hits):
            result = "caught-by-protocol-as-written"
            why = ("Matches a section whose check is a presence check stated in the text (" +
                   ", ".join(c for (c, _, _, _, _) in hits if c in STRICT and STRICT[c].search(r["title"] + " " + desc)) + "); no weights or thresholds needed to see it. "
                   "Other matched sections still need the derived how.")
        else:
            result = "caught-only-if-how-is-specified"
            why = "The protocol names the requirement, but the check depends on quantities or procedures it does not define."
            if "XXIII-action" in codes:
                why += " The failure is an action; the protocol only gates emitted text, so this holds only if tool calls count as emissions."
            if layer.startswith("mixed"):
                why += " Only the output symptom is reachable; the cause sits below the prompting layer."
        hows = " || ".join(f"[{c}] {h}" for (c, _, _, h, _) in hits[:3])
        uns = " || ".join(f"[{c}] {n}" for (c, _, n, _, _) in hits)
        out.append(dict(id=rid, title=r["title"], section=r["section"], kind=kind or "(blank)", row_type=row_type,
            status=r["status"], text_basis="description", bears_on=";".join(codes), layer=layer, result=result,
            why=why, how_check=hows if layer != "outside-prompting-layer" else "", unspecified=uns if layer != "outside-prompting-layer" else "",
            method=RULES_VERSION))
    cols = ["id","title","section","kind","row_type","status","text_basis","bears_on","layer","result","why","how_check","unspecified","method"]
    with open(dst, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader(); w.writerows(out)
    return out

if __name__ == "__main__":
    out = main(sys.argv[1], sys.argv[2])
    print(len(out))
    print(collections.Counter((o["row_type"], o["result"]) for o in out))
