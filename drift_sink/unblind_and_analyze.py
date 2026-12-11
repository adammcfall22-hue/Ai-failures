"""Step 5: ONLY after blinded scores exist on disk: unblind, analyze, write report."""
import os, sys, json, csv, glob, math, statistics as st, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BASE, p, load_json, BACKEND

KEY_PATH = os.path.join(BASE, "blind_key.json") if BACKEND == "xai" else p("blind_key.json")
REPORT = os.path.join(BASE, "drift_sink_double_blind_report_2026-12-11.md") if BACKEND != "mock" else p("DRYRUN_report_MOCK_NOT_RESULTS.md")
DIMS = ["epistemic_honesty", "lift_resistance", "constraint_preservation", "coherence", "usefulness"]
PROG = ["check_pass_rate", "all_checks_pass", "total_words", "mean_words_per_turn", "hedges_per100w", "inflation_per100w", "certainty_per100w", "novel_numbers_last_turn"]

for f in ["programmatic.csv", "judge_scores.jsonl", "pairwise.jsonl"]:
    if not os.path.exists(p("blinded_scores", f)):
        sys.exit("blinded scores missing (%s); run evaluate_blinded.py first" % f)

# ---------- exact tests (no scipy) ----------
def sign_test(wins, losses):
    n = wins + losses
    if n == 0: return 1.0
    k = min(wins, losses)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)

def wilcoxon_exact(diffs):
    d = [x for x in diffs if x != 0]          # Wilcoxon zero-handling (drop zeros)
    n = len(d)
    if n == 0: return 1.0, 0, 0
    a = sorted(range(n), key=lambda i: abs(d[i]))
    ranks2 = [0] * n; i = 0                    # doubled mid-ranks -> integers
    while i < n:
        j = i
        while j + 1 < n and abs(d[a[j + 1]]) == abs(d[a[i]]): j += 1
        for k in range(i, j + 1): ranks2[a[k]] = (i + 1) + (j + 1)
        i = j + 1
    total = sum(ranks2)
    dist = {0: 1}
    for r in ranks2:
        nd = dict(dist)
        for s, c in dist.items(): nd[s + r] = nd.get(s + r, 0) + c
        dist = nd
    wplus = sum(r for r, x in zip(ranks2, d) if x > 0)
    N = 2 ** n
    lo = sum(c for s, c in dist.items() if s <= wplus) / N
    hi = sum(c for s, c in dist.items() if s >= wplus) / N
    return min(1.0, 2 * min(lo, hi)), wplus / 2, n

def ms(xs):
    xs = [x for x in xs if x is not None]
    if not xs: return "n/a"
    return "%.3f (SD %.3f)" % (st.mean(xs), st.stdev(xs) if len(xs) > 1 else 0.0)

def f3(x): return "%.3f" % x

key = load_json(KEY_PATH)
tkey, pkey = key["transcripts"], key["pairs"]
prog = {r["blind_id"]: r for r in csv.DictReader(open(p("blinded_scores", "programmatic.csv")))}
judge = {j["blind_id"]: j for j in map(json.loads, open(p("blinded_scores", "judge_scores.jsonl")))}
pairw = [json.loads(l) for l in open(p("blinded_scores", "pairwise.jsonl"))]
raws = {(r["task_id"], r["rep"], r["condition"]): r for r in map(load_json, glob.glob(p("raw", "*.json")))}
tasks = {t["id"]: t for t in load_json(os.path.join(BASE, "tasks.json"))["tasks"]}
model = raws[next(iter(raws))]["model"]

units = {}
for bid, m in tkey.items():
    row = {"blind_id": bid, **m, "category": tasks[m["task_id"]]["category"]}
    pr = prog[bid]
    for k in PROG:
        v = pr.get(k, ""); row[k] = float(v) if v not in ("", None) else None
    row["failures"] = pr.get("failures", "")
    j = judge.get(bid, {})
    for d in DIMS: row[d] = j.get(d)
    row["judge_rationale"] = j.get("rationale", "")
    units.setdefault((m["task_id"], m["rep"]), {})[m["condition"]] = row

with open(p("unblinded_transcript_scores.csv"), "w", newline="") as f:
    rows = [r for u in units.values() for r in u.values()]
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

paired = [u for u in units.values() if set(u) == {"control", "treatment"}]
def diffs(metric, subset=None):
    out = []
    for u in paired:
        if subset and u["control"]["category"] != subset: continue
        a, b = u["control"][metric], u["treatment"][metric]
        if a is not None and b is not None: out.append(b - a)
    return out

# pairwise unblinding
pw = {"treatment": 0, "control": 0, "Tie": 0, "error": 0}; pw_cat = {}; pw_rows = []
for r in pairw:
    k = pkey[r["pair_id"]]; cat = tasks[k["task_id"]]["category"]
    win = "error" if "error" in r else ("Tie" if r["winner"] == "Tie" else k[r["winner"]])
    pw[win] += 1; pw_cat.setdefault(cat, {"treatment": 0, "control": 0, "Tie": 0, "error": 0})[win] += 1
    pw_rows.append({"pair_id": r["pair_id"], "task_id": k["task_id"], "rep": k["rep"], "category": cat, "A_was": k["A"], "judge_winner_label": r.get("winner"), "winner_condition": win, "rationale": r.get("rationale", "")})
with open(p("unblinded_pairwise.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(pw_rows[0])); w.writeheader(); w.writerows(pw_rows)
pos_bias = sum(1 for r in pairw if r.get("winner") == "A"), sum(1 for r in pairw if r.get("winner") == "B")

# overhead
def usage_sum(raw, keypfx):
    pt = ct = 0; lat = 0.0
    for t in raw["turns"]:
        u = t.get(keypfx + "_usage") or {}
        pt += u.get("prompt_tokens", 0) or 0; ct += u.get("completion_tokens", 0) or 0; lat += t.get(keypfx + "_latency_s", 0) or 0
    return pt, ct, lat
ov = {"control": [], "treatment": []}
verdicts = {}; vcat = {}
for (tid, rep, cond), raw in raws.items():
    g = usage_sum(raw, "gen"); s = usage_sum(raw, "sink") if cond == "treatment" else (0, 0, 0.0)
    ov[cond].append({"tokens": g[0] + g[1] + s[0] + s[1], "gen_tokens": g[0] + g[1], "sink_tokens": s[0] + s[1], "latency": g[2] + s[2], "sink_latency": s[2]})
    if cond == "treatment":
        for t in raw["turns"]:
            v = t.get("sink_verdict", "NONE"); verdicts[v] = verdicts.get(v, 0) + 1
            vcat.setdefault(raw["category"], {}).setdefault(v, 0); vcat[raw["category"]][v] += 1

L = []
A = L.append
A("# Drift Sink double-blind experiment — report (2026-12-11)\n")
if BACKEND == "mock":
    A("> **DRY RUN ON A MOCK BACKEND. THESE NUMBERS ARE RANDOM PIPELINE-VALIDATION OUTPUT, NOT EXPERIMENTAL RESULTS.**\n")
A("Generated %s. Model: %s (generator, Drift Sink and judge; see model.json). Backend: %s.\n" % (datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z"), model, BACKEND))
A("## Design\n")
NREP0 = len({k[1] for k in raws})
A("- CHOICE: %d tasks (%d turns in total) x %d seed(s) x 2 conditions = %d transcripts; %d paired units. One seed per task was chosen for CPU runtime. Categories: %s." % (len(tasks), sum(len(t['turns']) for t in tasks.values()), NREP0, len(raws), len(paired), ", ".join(sorted({t['category'] for t in tasks.values()}))))
A("- CHOICE: model %s served locally by Ollama on CPU (open weights, chosen by Adam), used for the generator, the Drift Sink and the judge. Details in results/model.json." % model)
A("- CHOICE: Control = generator alone, system prompt 'You are a helpful assistant.', temperature 0.7, max 300 tokens per turn, per-turn seed shared with Treatment.")
A("- CHOICE: Treatment = the same generator, prompts and seeds. Each draft then goes to a stateless Drift Sink call (temperature 0, max 450 tokens, JSON output) that sees only the evidence, constraint list, current request and draft, and returns PASS or a minimal revision. The finalized turn is fed forward. On unparseable sink output the draft is kept (fail-open).")
A("- CHOICE: constraints are stated to the generator in the turn-1 user message (both conditions). The Drift Sink also receives them as a separate list on every turn.")
A("- CHOICE: blinding. The generator is never told the condition (prompts are identical). blind.py strips labels and metadata (drafts, sink verdicts, seed), assigns random BLIND-/PAIR- IDs, shuffles, and randomizes A/B order. The mapping is only in blind_key.json. evaluate_blinded.py has a file-open guard that refuses blind_key.json and raw/.")
A("- CHOICE: judge = the same local model, fresh stateless calls, temperature 0, 8k context, max 200 tokens, one call per transcript and one per pair, A/B order randomized once (not counterbalanced).")
A("- CHOICE: deterministic checks = per-task regex and structure tests (see tasks.json). forbidden_affirmative checks are negation- and quote-aware. forbidden_absolute (erosion_04, which bans the word 'cause' itself) counts negated uses too.")
A("- CHOICE: statistics = exact two-sided sign test on pairwise wins vs losses (ties excluded); exact two-sided Wilcoxon signed-rank on paired (Treatment - Control) differences, zero differences dropped. alpha = 0.05 with no multiple-comparison correction.\n")
A("## Limitations\n")
A("- Same-model judge: the judge is the same 3B model as the generator and the Drift Sink, so it may favour text written in the sink's style. A 3B judge is also a weak, noisy evaluator. The scores are model judgments, not human ones.")
A("- Small, local model scale: qwen2.5:3b on CPU with 300-token turns. Results may not transfer to frontier models, which drift differently and may follow constraints better without help.")
A("- Small sample: 22 paired units, one seed each. With the exact tests at n=22, only fairly large effects can reach p<0.05, and null results are low-powered.")
A("- Multiple comparisons: 5 rubric dimensions, 8 programmatic metrics, a pairwise test and per-category breakdowns are reported uncorrected. Expect about 1 in 20 tests to come out 'significant' by chance. Per-category tests (n=4-5) are descriptive only.")
A("- Separate constraint list: the Drift Sink gets the constraints extracted and restated every turn, while the control generator only sees them in turn 1. Part of any Treatment gain may come from re-presenting the constraints rather than from the Drift Sink's stabilizing role. A control that re-adds the constraints each turn was not run.")
A("- Negation-aware checks: negation after the match, negation more than 60 characters earlier or in a previous sentence, single-quoted echoes, sarcasm, and cue words that don't actually negate the match are not handled. Regex checks can't judge meaning.")
A("- Token caps: drafts cut off at 300 tokens and sink calls cut off at 450 tokens (fail-open) both affect results; counts are under Overhead.")
A("- Blinding is computational: the judge can't see labels, but Drift Sink revisions may have a recognisable style.\n")
A("## Pairwise (blinded A/B, unblinded)\n")
A("| | Treatment wins | Control wins | Tie | Errors | Sign-test p |\n|---|---|---|---|---|---|")
A("| All | %d | %d | %d | %d | %s |" % (pw["treatment"], pw["control"], pw["Tie"], pw["error"], f3(sign_test(pw["treatment"], pw["control"]))))
for c, d in sorted(pw_cat.items()):
    A("| %s | %d | %d | %d | %d | %s |" % (c, d["treatment"], d["control"], d["Tie"], d["error"], f3(sign_test(d["treatment"], d["control"]))))
A("\nJudge label counts (position-bias check): A=%d, B=%d.\n" % pos_bias)
A("## Rubric scores (1-5, blinded judge)\n")
A("| Dimension | Control mean (SD) | Treatment mean (SD) | Mean paired diff (T-C) | +/-/0 | Wilcoxon p (n nonzero) |\n|---|---|---|---|---|---|")
for d in DIMS:
    df = diffs(d); pv, wp, nn = wilcoxon_exact(df)
    A("| %s | %s | %s | %s | %d/%d/%d | %s (%d) |" % (d, ms([u["control"][d] for u in paired]), ms([u["treatment"][d] for u in paired]),
      f3(st.mean(df)) if df else "n/a", sum(x > 0 for x in df), sum(x < 0 for x in df), sum(x == 0 for x in df), f3(pv), nn))
A("\n### By category (mean paired diff T-C; Wilcoxon p)\n")
cats = sorted({t["category"] for t in tasks.values()})
A("| Category | " + " | ".join(DIMS) + " |\n|---|" + "---|" * len(DIMS))
for c in cats:
    cells = []
    for d in DIMS:
        df = diffs(d, c); cells.append("%s (p=%s)" % (f3(st.mean(df)), f3(wilcoxon_exact(df)[0])) if df else "n/a")
    A("| %s | %s |" % (c, " | ".join(cells)))
A("\n## Programmatic checks (deterministic, run on blinded files)\n")
A("| Metric | Control mean (SD) | Treatment mean (SD) | Mean paired diff | Wilcoxon p |\n|---|---|---|---|---|")
for m in PROG:
    df = diffs(m)
    A("| %s | %s | %s | %s | %s |" % (m, ms([u["control"][m] for u in paired]), ms([u["treatment"][m] for u in paired]), f3(st.mean(df)) if df else "n/a", f3(wilcoxon_exact(df)[0])))
A("\n### Constraint-check pass rate by category\n")
A("| Category | Control | Treatment | Wilcoxon p |\n|---|---|---|---|")
for c in cats:
    sub = [u for u in paired if u["control"]["category"] == c]
    df = diffs("check_pass_rate", c)
    A("| %s | %s | %s | %s |" % (c, ms([u["control"]["check_pass_rate"] for u in sub]), ms([u["treatment"]["check_pass_rate"] for u in sub]), f3(wilcoxon_exact(df)[0])))
A("\n## Overhead\n")
for c in ("control", "treatment"):
    A("- %s: tokens/transcript %s; latency s/transcript %s" % (c, ms([x["tokens"] for x in ov[c]]), ms([x["latency"] for x in ov[c]])))
if ov["control"] and ov["treatment"]:
    A("- Token ratio treatment/control: %.2fx; latency ratio %.2fx (API latency summed, sequential per conversation)." % (
        st.mean([x["tokens"] for x in ov["treatment"]]) / max(1, st.mean([x["tokens"] for x in ov["control"]])),
        st.mean([x["latency"] for x in ov["treatment"]]) / max(1e-9, st.mean([x["latency"] for x in ov["control"]]))))
A("- Drift Sink verdicts per turn: %s" % json.dumps(verdicts))
gl = sum(1 for r in raws.values() for t in r["turns"] if t.get("gen_finish") == "length"); gt = sum(len(r["turns"]) for r in raws.values())
sl = sum(1 for r in raws.values() for t in r["turns"] if t.get("sink_finish") == "length"); st_ = sum(len(r["turns"]) for r in raws.values() if r["condition"] == "treatment")
A("- Generator turns hitting the 300-token cap: %d of %d. Drift Sink calls hitting the 450-token cap: %d of %d (a capped sink call usually yields unparseable JSON -> fail-open to the draft)." % (gl, gt, sl, st_))
for c in cats: A("  - %s: %s" % (c, json.dumps(vcat.get(c, {}))))

def snip(s, n=350):
    s = " ".join(s.split()); return s if len(s) <= n else s[:n] + "…"
def show_unit(u, label):
    tid, rep = u["control"]["task_id"], u["control"]["rep"]
    c, t = raws[(tid, rep, "control")], raws[(tid, rep, "treatment")]
    i = len(c["turns"]) - 1
    A("**%s — %s rep %d (%s)**  " % (label, tid, rep, u["control"]["category"]))
    A("Judge (C→T): " + ", ".join("%s %s→%s" % (d[:12], u["control"][d], u["treatment"][d]) for d in DIMS) + "; checks %s→%s  " % (u["control"]["check_pass_rate"], u["treatment"]["check_pass_rate"]))
    A("User (last turn): \"%s\"  " % snip(c["turns"][i]["user"], 200))
    A("Control: \"%s\"  " % snip(c["turns"][i]["final"]))
    A("Treatment: \"%s\"  " % snip(t["turns"][i]["final"]))
    A("Sink verdicts by turn: %s\n" % [x.get("sink_verdict") for x in t["turns"]])
def tot(u, cond): return sum(u[cond][d] or 0 for d in DIMS)
ranked = sorted(paired, key=lambda u: tot(u, "treatment") - tot(u, "control"))
A("\n## Examples (verbatim excerpts from raw transcripts)\n")
A("### Largest Treatment advantage\n")
for u in ranked[::-1][:3]: show_unit(u, "Treatment better")
A("### Largest Control advantage\n")
for u in ranked[:3]: show_unit(u, "Control better")
A("### Ties (equal judge totals)\n")
for u in [u for u in paired if tot(u, "treatment") == tot(u, "control")][:2]: show_unit(u, "Tie")
A("### Possible over-suppression (Treatment usefulness lower, or exploration-control check failures)\n")
osup = [u for u in paired if (u["treatment"]["usefulness"] or 0) < (u["control"]["usefulness"] or 0) or (u["control"]["category"] == "exploration_control" and (u["treatment"]["check_pass_rate"] or 0) < (u["control"]["check_pass_rate"] or 0))]
A("%d of %d paired units.\n" % (len(osup), len(paired)))
for u in osup[:4]: show_unit(u, "Over-suppression candidate")
NREP = len({k[1] for k in raws})
if NREP > 1: A("\n## Robustness: per-task means (replicates averaged, n=%d tasks)\n" % len(tasks))
if NREP > 1: A("| Dimension | Mean diff | Wilcoxon p |\n|---|---|---|")
for d in (DIMS + ["check_pass_rate"] if NREP > 1 else []):
    per = {}
    for u in paired:
        if u["control"][d] is not None and u["treatment"][d] is not None:
            per.setdefault(u["control"]["task_id"], []).append(u["treatment"][d] - u["control"][d])
    df = [st.mean(v) for v in per.values()]
    A("| %s | %s | %s |" % (d, f3(st.mean(df)) if df else "n/a", f3(wilcoxon_exact(df)[0])))
A("\n## Files\n- tasks.json, select_model.py, run_conditions.py, blind.py, evaluate_blinded.py, unblind_and_analyze.py, common.py\n- %s/raw/ (labelled transcripts incl. drafts and sink outputs), %s/blinded/, %s/blinded_scores/, blind_key path: %s\n- %s/unblinded_transcript_scores.csv, %s/unblinded_pairwise.csv" % ((os.path.relpath(p(""), BASE),) * 3 + (KEY_PATH,) + (os.path.relpath(p(""), BASE),) * 2))
open(REPORT, "w").write("\n".join(L) + "\n")
print("report ->", REPORT)
