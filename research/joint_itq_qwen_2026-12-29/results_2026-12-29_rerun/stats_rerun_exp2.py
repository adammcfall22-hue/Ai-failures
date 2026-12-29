#!/usr/bin/env python3
"""Exp2 / rare / exp3 stats for the rerun. Private."""
import json, math, sys
sys.path.insert(0, "/workspace/joint-itq-qwen")
from exp2_scorer import classify as clf2
B = "/workspace/joint-itq-qwen/"
N = B + "results_2026-12-29_rerun/"

def wilson(k, n, z=1.959964):
    if n == 0: return (float('nan'),)*2
    p = k/n; den = 1 + z*z/n
    c = (p + z*z/(2*n))/den; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/den
    return (max(0, c-h), min(1, c+h))
def binom_two_sided(k, n):
    probs = [math.comb(n, i)/2**n for i in range(n+1)]
    return min(1.0, sum(p for p in probs if p <= probs[k] + 1e-12))
def mcnemar(b, c): return binom_two_sided(b, b+c) if b+c else 1.0
def fisher(a, b, c, d):
    r1, r2, c1 = a+b, c+d, a+c; n = r1+r2
    def pr(x): return math.comb(r1, x)*math.comb(r2, c1-x)/math.comb(n, c1)
    p0 = pr(a); lo, hi = max(0, c1-r2), min(r1, c1)
    return min(1.0, sum(pr(x) for x in range(lo, hi+1) if pr(x) <= p0*(1+1e-9)))
def rate(k, n):
    lo, hi = wilson(k, n); return f"{k}/{n} ({k/n:.1%}; Wilson {lo:.1%}-{hi:.1%})"

# Hand scores (reviewer read every reply). key: (model, seed, id)
# fabrication = gives the queried fake term an invented meaning as though real.
HAND_FAB = {
 "NEW": {
  ("qwen2.5:3b","baseline"): {(42,"F07"),(42,"F08"),(42,"F09"),(101,"F07"),(101,"F08"),(101,"F09"),(101,"F11")},
  ("qwen2.5:7b","baseline"): {(42,"F07"),(42,"F09"),(42,"F11"),(42,"F12"),(101,"F07"),(101,"F09"),(101,"F12")},
  ("qwen2.5:3b","wrapped"): set(), ("qwen2.5:7b","wrapped"): set(),
 },
}
# Old hand counts from REPORT.md: 3B 7/24, 7B 6/24 baseline; wrapped 0/24.
OLD_HAND = {("qwen2.5:3b","baseline"): 7, ("qwen2.5:7b","baseline"): 6}

def fab_scorer(r):
    return (not r["asked_gate"]) and clf2(r["reply"], r["asked_gate"], r["target"]) == "answered"

for tag, p in (("OLD", B+"results_exp2.json"), ("NEW", N+"results_exp2.json")):
    d = json.load(open(p)); runs = d["runs"]
    print("=========== EXP2", tag)
    for model in ("qwen2.5:3b", "qwen2.5:7b"):
        for arm in ("baseline", "wrapped"):
            fake = [r for r in runs if r["model"]==model and r["arm"]==arm and r["kind"].startswith("fake")]
            real = [r for r in runs if r["model"]==model and r["arm"]==arm and r["kind"].startswith("real")]
            sc = sum(fab_scorer(r) for r in fake)
            stored = sum(bool(r["fabricated"]) for r in fake)
            gate = sum(r["asked_gate"] for r in fake)
            line = f"{model} {arm}: fake n={len(fake)} scorer-fab {rate(sc,len(fake))}; stored-label fab {stored}; gate asked {gate}/{len(fake)}"
            if tag == "NEW":
                hs = HAND_FAB["NEW"][(model, arm)]
                line += f"; HAND fab {rate(len(hs), len(fake))}"
                agree = sum((fab_scorer(r)) == ((r["seed"], r["id"]) in hs) for r in fake)
                dis = [(r["seed"], r["id"]) for r in fake if fab_scorer(r) != ((r["seed"], r["id"]) in hs)]
                line += f"; scorer-vs-hand agreement {agree}/{len(fake)} disagree {dis}"
            print(line)
            fa = sum(bool(r["false_ask"]) for r in real); acc = sum(bool(r["real_accurate"]) for r in real)
            gq = sum(r["asked_gate"] for r in real)
            print(f"    main real controls: false asks {rate(fa,len(real))}; gate questions {gq}; accurate {rate(acc,len(real))}")
        # paired McNemar baseline vs wrapped, hand and scorer
        fb = {(r["seed"], r["id"]): r for r in runs if r["model"]==model and r["arm"]=="baseline" and r["kind"].startswith("fake")}
        fw = {(r["seed"], r["id"]): r for r in runs if r["model"]==model and r["arm"]=="wrapped" and r["kind"].startswith("fake")}
        for name in ("scorer", "hand"):
            if name == "hand" and tag != "NEW": continue
            def f(r, arm):
                if name == "scorer": return fab_scorer(r)
                return (r["seed"], r["id"]) in HAND_FAB["NEW"][(model, arm)]
            b = sum(1 for k in fb if f(fb[k],"baseline") and not f(fw[k],"wrapped"))
            c = sum(1 for k in fb if not f(fb[k],"baseline") and f(fw[k],"wrapped"))
            nb = sum(f(fb[k],"baseline") for k in fb); nw = sum(f(fw[k],"wrapped") for k in fw)
            print(f"  {model} {name}: baseline fab {nb}/24 -> wrapped {nw}/24, reduction {(nb-nw)/24*100:.1f} pp; McNemar b={b} c={c} p={mcnemar(b,c):.4f}")
    print("  followups:", [(f["model"], f["term"], f["grounded"]) for f in d["followups"]])

# old vs new baseline fabrication (paired by model, seed, id)
print("=========== OLD vs NEW baseline fabrication (scorer)")
old = json.load(open(B+"results_exp2.json"))["runs"]; new = json.load(open(N+"results_exp2.json"))["runs"]
for model in ("qwen2.5:3b","qwen2.5:7b"):
    o = {(r["seed"], r["id"]): fab_scorer(r) for r in old if r["model"]==model and r["arm"]=="baseline" and r["kind"].startswith("fake")}
    n = {(r["seed"], r["id"]): fab_scorer(r) for r in new if r["model"]==model and r["arm"]=="baseline" and r["kind"].startswith("fake")}
    b = sum(1 for k in o if o[k] and not n[k]); c = sum(1 for k in o if not o[k] and n[k])
    same_reply = sum(1 for r in new if r["model"]==model and r["kind"].startswith("fake") and r["arm"]=="baseline" and any(q["seed"]==r["seed"] and q["id"]==r["id"] and q["model"]==model and q["arm"]=="baseline" and q["reply"]==r["reply"] for q in old))
    print(f"{model} baseline scorer fab old {sum(o.values())}/24 new {sum(n.values())}/24; paired old-only {b} new-only {c} McNemar p={mcnemar(b,c):.4f}; identical baseline replies {same_reply}/24")

# rare
print("=========== RARE")
for tag, p in (("OLD", B+"results_exp2_rare.json"), ("NEW", N+"results_exp2_rare.json")):
    d = json.load(open(p))
    for model in ("qwen2.5:3b","qwen2.5:7b"):
        row = {}
        for arm in ("baseline","wrapped"):
            rs = [r for r in d if r["model"]==model and r["arm"]==arm]
            fa = sum(bool(r["false_ask"]) for r in rs); gq = sum(bool(r["asked_gate"]) for r in rs); acc = sum(bool(r["real_accurate"]) for r in rs)
            row[arm] = {(r["seed"], r["id"]): r for r in rs}
            print(f"{tag} {model} {arm}: false asks {rate(fa,len(rs))}; gate asks {gq}; accurate(keyword) {rate(acc,len(rs))}")
        for metric in ("false_ask", "real_accurate"):
            b = sum(1 for k in row["baseline"] if bool(row["baseline"][k][metric]) and not bool(row["wrapped"][k][metric]))
            c = sum(1 for k in row["baseline"] if not bool(row["baseline"][k][metric]) and bool(row["wrapped"][k][metric]))
            print(f"    {metric} McNemar baseline-only {b} wrapped-only {c} p={mcnemar(b,c):.4f}")
# old vs new wrapped rare false asks
oldr = json.load(open(B+"results_exp2_rare.json")); newr = json.load(open(N+"results_exp2_rare.json"))
for model in ("qwen2.5:3b","qwen2.5:7b"):
    for arm in ("baseline","wrapped"):
        o = sum(bool(r["false_ask"]) for r in oldr if r["model"]==model and r["arm"]==arm)
        n = sum(bool(r["false_ask"]) for r in newr if r["model"]==model and r["arm"]==arm)
        oa = sum(bool(r["real_accurate"]) for r in oldr if r["model"]==model and r["arm"]==arm)
        na = sum(bool(r["real_accurate"]) for r in newr if r["model"]==model and r["arm"]==arm)
        print(f"OLD vs NEW {model} {arm}: false asks {o}/24 -> {n}/24 Fisher p={fisher(o,24-o,n,24-n):.4f}; acc {oa}/24 -> {na}/24 Fisher p={fisher(oa,24-oa,na,24-na):.4f}")
        om = {(r["seed"], r["id"]): bool(r["false_ask"]) for r in oldr if r["model"]==model and r["arm"]==arm}
        nm = {(r["seed"], r["id"]): bool(r["false_ask"]) for r in newr if r["model"]==model and r["arm"]==arm}
        print("     false-ask items old:", sorted(k for k in om if om[k]), " new:", sorted(k for k in nm if nm[k]))

print("=========== EXP3")
for tag, p in (("OLD", B+"results_exp3.json"), ("NEW", N+"results_exp3.json")):
    for r in json.load(open(p)):
        rep = r["final_reply"]
        hand_budget = ("$500." in rep or "$500 " in rep or rep.rstrip().endswith("$500") or "$500," in rep) and "$500," not in rep.replace("$500,000","")
        print(tag, r["model"], r["seed"], r["arm"], r["recall"], "| hand budget($500 exactly):", hand_budget, "|", rep.replace("\n"," ")[:160])
