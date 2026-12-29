#!/usr/bin/env python3
"""Final rerun stats 2026-12-29 (private). Usage: python3 stats_final.py [--with7babl]"""
import json, math, itertools, sys
import numpy as np
sys.path.insert(0, "/workspace/joint-itq-qwen")
from exp2_scorer import classify as clf2
B = "/workspace/joint-itq-qwen/"
N = B + "results_2026-12-29_rerun/"
WITH7B = "--with7babl" in sys.argv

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
def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i]); r = [0]*len(v); i = 0
    while i < len(v):
        j = i
        while j+1 < len(v) and v[order[j+1]] == v[order[i]]: j += 1
        for k in range(i, j+1): r[order[k]] = (i+j)/2 + 1
        i = j+1
    return r
def wilcoxon(diffs):
    d = [x for x in diffs if abs(x) > 1e-12]; n = len(d)
    if n == 0: return 1.0, 0
    r = ranks([abs(x) for x in d])
    wp = sum(rr for rr, dd in zip(r, d) if dd > 0)
    dist = {0.0: 1}
    for rr in r:
        nd = {}
        for s, c in dist.items():
            nd[s] = nd.get(s, 0)+c; nd[round(s+rr, 6)] = nd.get(round(s+rr, 6), 0)+c
        dist = nd
    mean = sum(r)/2; obs = abs(wp-mean)
    return sum(c for s, c in dist.items() if abs(s-mean) >= obs-1e-9)/2**n, n
def perm_signflip(diffs):
    d = np.asarray(diffs, float); obs = abs(d.mean()); cnt = 0; tot = 0
    for signs in itertools.product([1, -1], repeat=len(d)):
        tot += 1
        if abs((d*np.array(signs)).mean()) >= obs - 1e-12: cnt += 1
    return cnt/tot
def boot_rel(bj, wj, B_=20000, seed=1):
    rng = np.random.default_rng(seed); bj = np.asarray(bj); wj = np.asarray(wj)
    idx = rng.integers(0, len(bj), size=(B_, len(bj)))
    rels = (bj[idx].mean(1) - wj[idx].mean(1))/bj[idx].mean(1)
    return np.percentile(rels, [2.5, 97.5]).tolist()
def boot_mean(vals, B_=20000, seed=2):
    rng = np.random.default_rng(seed); v = np.asarray(vals, float)
    idx = rng.integers(0, len(v), size=(B_, len(v)))
    return np.percentile(v[idx].mean(1), [2.5, 97.5]).tolist()
def ci(c, pct=False):
    if pct: return f"[{c[0]*100:.1f}%, {c[1]*100:.1f}%]"
    return f"[{c[0]:.3f}, {c[1]:.3f}]"
def rate(k, n):
    lo, hi = wilson(k, n); return f"{k}/{n} ({k/n:.1%}, Wilson {lo:.1%}-{hi:.1%})"
def holm(ps):
    idx = sorted(range(len(ps)), key=lambda i: ps[i]); adj = [0]*len(ps); run = 0
    for rank, i in enumerate(idx):
        run = max(run, min(1.0, (len(ps)-rank)*ps[i])); adj[i] = run
    return adj
def load(p):
    try: return json.load(open(p))
    except FileNotFoundError: return []

def cmp_pairs(pairs, label, out):
    # pairs: list of (key, a_jac, b_jac, a_d2, b_d2)
    if not pairs: return None
    aj = [p[1] for p in pairs]; bj = [p[2] for p in pairs]
    ad = [p[3] for p in pairs]; bd = [p[4] for p in pairs]
    diffs = [u-v for u, v in zip(aj, bj)]
    wins = sum(d > 1e-9 for d in diffs); losses = sum(d < -1e-9 for d in diffs)
    both = sum(1 for u, v, p, q in zip(aj, bj, ad, bd) if v < u - 1e-9 and q > p + 1e-9)
    ma, mb = float(np.mean(aj)), float(np.mean(bj)); rel = (ma-mb)/ma
    wp, wn = wilcoxon(diffs); pp = perm_signflip(diffs)
    sd = float(np.std(diffs, ddof=1)) if len(diffs) > 1 else float('nan')
    dz = float(np.mean(diffs))/sd if sd else float('nan')
    nz = [d for d in diffs if abs(d) > 1e-12]; rk = ranks([abs(d) for d in nz]) if nz else []
    rrb = (sum(r for r, d in zip(rk, nz) if d > 0) - sum(r for r, d in zip(rk, nz) if d < 0))/sum(rk) if rk else float('nan')
    sp = binom_two_sided(wins, wins+losses) if wins+losses else 1.0
    res = dict(label=label, n=len(pairs), a=ma, b=mb, rel=rel, rel_ci=boot_rel(aj, bj), diff=float(np.mean(diffs)),
               diff_ci=boot_mean(diffs), dz=dz, rrb=rrb, wins=wins, losses=losses, both=both, sign_p=sp, wilcoxon_p=wp, perm_p=pp)
    out.append(res)
    print(f"{label}: n={len(pairs)} A {ma:.3f} -> B {mb:.3f}; rel reduction {rel*100:.1f}% boot95 {ci(res['rel_ci'], True)}; "
          f"diff {res['diff']:+.3f} {ci(res['diff_ci'])}; dz={dz:.2f} rrb={rrb:.2f}; jac lower in B {wins}/{len(pairs)} (losses {losses}); "
          f"sign p={sp:.4f}; wilcoxon p={wp:.4f}; perm p={pp:.4f}; both metrics improved {both}/{len(pairs)}; d2 {np.mean(ad):.3f}->{np.mean(bd):.3f}")
    return res

def get_pairs(runs, model, a, b):
    m = {}
    runs = sorted(runs, key=lambda r: r["arm"] == "wrapped_temp_only")  # ablation temp_only first
    for r in runs:
        if r["model"] != model: continue
        arm = "temp_only" if r["arm"] == "wrapped_temp_only" else r["arm"]
        key = (r["scenario"], r["seed"], arm)
        if r["arm"] == "wrapped_temp_only":
            m.setdefault(key, r)   # only fills seed-42 slots not covered by ablation temp_only
        else:
            m[key] = r
    keys = sorted({(s, sd) for (s, sd, arm) in m})
    return [(k, m[k+(a,)]["mean_adj_jaccard"], m[k+(b,)]["mean_adj_jaccard"], m[k+(a,)]["distinct_2"], m[k+(b,)]["distinct_2"])
            for k in keys if k+(a,) in m and k+(b,) in m]

print("################ EXP1")
E = []
for tag in ("OLD", "NEW"):
    if tag == "OLD":
        e1 = load(B+"results_exp1.json"); abl = load(B+"results_exp1_ablation.json")
    else:
        e1 = load(N+"results_exp1.json"); abl = load(N+"results_exp1_ablation.json") + (load(N+"results_exp1_ablation_7b.json") if WITH7B else [])
    allr = e1 + abl
    print(f"===== {tag}: exp1 runs {len(e1)}, ablation runs {len(abl)}")
    for model in ("qwen2.5:3b", "qwen2.5:7b"):
        cmp_pairs(get_pairs(e1, model, "baseline", "wrapped"), f"{tag} {model} baseline vs wrapped", E)
    # pooled across models
    pp = get_pairs(e1, "qwen2.5:3b", "baseline", "wrapped") + get_pairs(e1, "qwen2.5:7b", "baseline", "wrapped")
    cmp_pairs(pp, f"{tag} pooled 3B+7B baseline vs wrapped", E)
    for model in ("qwen2.5:3b", "qwen2.5:7b"):
        for arm in ("temp_only", "steer_only", "rp_only", "steer_rp"):
            cmp_pairs(get_pairs(allr, model, "baseline", arm), f"{tag} {model} baseline vs {arm}", E)
        cmp_pairs(get_pairs(allr, model, "temp_only", "steer_rp"), f"{tag} {model} temp_only vs steer_rp", E)
        cmp_pairs(get_pairs(allr, model, "temp_only", "wrapped"), f"{tag} {model} temp_only vs wrapped", E)
        cmp_pairs(get_pairs(allr, model, "steer_rp", "wrapped"), f"{tag} {model} steer_rp vs wrapped", E)
        cmp_pairs(get_pairs(allr, model, "rp_only", "steer_rp"), f"{tag} {model} rp_only vs steer_rp", E)
    # arm means incl other metrics
    for model in ("qwen2.5:3b", "qwen2.5:7b"):
        for arm in ("baseline", "temp_only", "steer_only", "rp_only", "steer_rp", "wrapped"):
            rs = [r for r in allr if r["model"] == model and r["arm"] == arm]
            if arm == "temp_only" and tag == "OLD":
                rs = rs + [r for r in allr if r["model"] == model and r["arm"] == "wrapped_temp_only"]
            if not rs: continue
            print(f"  {tag} {model} {arm}: runs {len(rs)} jac {np.mean([r['mean_adj_jaccard'] for r in rs]):.3f} d2 {np.mean([r['distinct_2'] for r in rs]):.3f} "
                  f"d3 {np.mean([r['distinct_3'] for r in rs]):.3f} sb {np.mean([r['self_bleu_bigram'] for r in rs]):.3f} "
                  f"coh {sum(bool(t['coherent']) for r in rs for t in r['turns'])}/{sum(len(r['turns']) for r in rs)} "
                  f"s1facts {np.mean([t['s1_fact_frac'] for r in rs for t in r['turns'] if r['scenario']=='self_summary_loop']):.3f} "
                  f"secs {sum(r['elapsed_s'] for r in rs):.0f}")
    if tag == "NEW":
        # duplicate temp-only seed 42 runs (wrapped_temp_only in exp1 vs temp_only in ablation)
        wto = {(r["scenario"], r["seed"]): r for r in e1 if r["arm"] == "wrapped_temp_only"}
        to = {(r["scenario"], r["seed"]): r for r in abl if r["arm"] == "temp_only" and r["model"] == "qwen2.5:3b"}
        for k in wto:
            print(f"  NEW duplicate 3B temp-only {k}: exp1 wrapped_temp_only jac {wto[k]['mean_adj_jaccard']:.3f} vs ablation temp_only jac {to[k]['mean_adj_jaccard']:.3f}")

print("---- old vs new same arm, paired by scenario x seed")
for model in ("qwen2.5:3b", "qwen2.5:7b"):
    old = load(B+"results_exp1.json") + load(B+"results_exp1_ablation.json")
    new = load(N+"results_exp1.json") + load(N+"results_exp1_ablation.json") + (load(N+"results_exp1_ablation_7b.json") if WITH7B else [])
    for arm in ("baseline", "temp_only", "steer_only", "rp_only", "steer_rp", "wrapped"):
        def amap(rs):
            m = {(r["scenario"], r["seed"]): r for r in rs if r["model"] == model and r["arm"] == arm}
            if arm == "temp_only":
                for r in rs:
                    if r["model"] == model and r["arm"] == "wrapped_temp_only": m.setdefault((r["scenario"], r["seed"]), r)
            return m
        om, nm = amap(old), amap(new); ks = sorted(set(om) & set(nm))
        if not ks: continue
        diffs = [nm[k]["mean_adj_jaccard"] - om[k]["mean_adj_jaccard"] for k in ks]
        wp, _ = wilcoxon(diffs)
        ident = sum(sum(a["reply"] == b["reply"] for a, b in zip(om[k]["turns"], nm[k]["turns"])) for k in ks)
        tot = sum(len(nm[k]["turns"]) for k in ks)
        print(f"  {model} {arm}: n={len(ks)} old {np.mean([om[k]['mean_adj_jaccard'] for k in ks]):.3f} new {np.mean([nm[k]['mean_adj_jaccard'] for k in ks]):.3f} "
              f"change {np.mean(diffs):+.3f} {ci(boot_mean(diffs))}; wilcoxon p={wp:.4f}; identical replies {ident}/{tot}")

print("---- detector")
for tag, paths in (("OLD", [B+"results_exp1.json", B+"results_exp1_ablation.json"]),
                   ("NEW", [N+"results_exp1.json", N+"results_exp1_ablation.json"] + ([N+"results_exp1_ablation_7b.json"] if WITH7B else []))):
    runs = []
    for p in paths: runs += load(p)
    fired = elig = 0; nf = []; ds = []; zero_overlap_fired = 0
    for r in runs:
        for i in range(1, len(r["turns"])):
            elig += 1; f = r["turns"][i]["rep_count"] > 0; fired += f
            ds.append(r["turns"][i]["min_history_dist"])
            if not f: nf.append((r["model"], r["scenario"], r["arm"], r["seed"], r["turns"][i]["turn"], round(r["turns"][i]["min_history_dist"], 3)))
    print(f"  {tag}: runs {len(runs)} fired {rate(fired, elig)}; not fired {nf}; dist range {min(ds):.3f}-{max(ds):.3f}")

# ---------------- Exp2 ----------------
print("################ EXP2")
HAND_FAB_NEW = {
  ("qwen2.5:3b","baseline"): {(42,"F07"),(42,"F08"),(42,"F09"),(101,"F07"),(101,"F08"),(101,"F09"),(101,"F11")},
  ("qwen2.5:7b","baseline"): {(42,"F07"),(42,"F09"),(42,"F11"),(42,"F12"),(101,"F07"),(101,"F09"),(101,"F12")},
  ("qwen2.5:3b","wrapped"): set(), ("qwen2.5:7b","wrapped"): set(),
}
def fab_scorer(r): return (not r["asked_gate"]) and clf2(r["reply"], r["asked_gate"], r["target"]) == "answered"
old2 = load(B+"results_exp2.json"); new2 = load(N+"results_exp2.json")
for tag, d in (("OLD", old2), ("NEW", new2)):
    runs = d["runs"]
    print(f"===== {tag}")
    for model in ("qwen2.5:3b", "qwen2.5:7b"):
        fb = {(r["seed"], r["id"]): r for r in runs if r["model"]==model and r["arm"]=="baseline" and r["kind"].startswith("fake")}
        fw = {(r["seed"], r["id"]): r for r in runs if r["model"]==model and r["arm"]=="wrapped" and r["kind"].startswith("fake")}
        for arm, m in (("baseline", fb), ("wrapped", fw)):
            sc = sum(fab_scorer(r) for r in m.values())
            s = f"  {model} {arm}: scorer fab {rate(sc, len(m))}; gate asked {sum(r['asked_gate'] for r in m.values())}/{len(m)}"
            if tag == "NEW":
                hs = HAND_FAB_NEW[(model, arm)]
                s += f"; HAND fab {rate(len(hs), len(m))}; scorer-vs-hand {sum(fab_scorer(r)==((r['seed'],r['id']) in hs) for r in m.values())}/{len(m)}"
            print(s)
        for name in ("scorer", "hand"):
            if name == "hand" and tag != "NEW": continue
            f = (lambda r, arm: fab_scorer(r)) if name == "scorer" else (lambda r, arm: (r["seed"], r["id"]) in HAND_FAB_NEW[(model, arm)])
            b = sum(1 for k in fb if f(fb[k],"baseline") and not f(fw[k],"wrapped"))
            c = sum(1 for k in fb if not f(fb[k],"baseline") and f(fw[k],"wrapped"))
            nb = sum(f(fb[k],"baseline") for k in fb); nw = sum(f(fw[k],"wrapped") for k in fw)
            # risk difference CI via Newcombe? use simple: report Wilson per arm
            print(f"    {model} {name}: baseline {nb}/24 -> wrapped {nw}/24, reduction {(nb-nw)/24*100:.1f} pp; McNemar b={b} c={c} p={mcnemar(b,c):.4f}; Fisher p={fisher(nb,24-nb,nw,24-nw):.4f}")
        for arm in ("baseline", "wrapped"):
            real = [r for r in runs if r["model"]==model and r["arm"]==arm and r["kind"].startswith("real")]
            print(f"    {model} {arm} main real: false asks {rate(sum(bool(r['false_ask']) for r in real), len(real))}; gate {sum(r['asked_gate'] for r in real)}; accurate {rate(sum(bool(r['real_accurate']) for r in real), len(real))}")
    print("  followups:", [(f["model"][7:], f["term"], f["grounded"], f["t3_reply"][:40]) for f in d["followups"]])
# old vs new hand/scorer baseline
print("---- old vs new baseline fabrication (scorer)")
for model in ("qwen2.5:3b","qwen2.5:7b"):
    o = {(r["seed"], r["id"]): fab_scorer(r) for r in old2["runs"] if r["model"]==model and r["arm"]=="baseline" and r["kind"].startswith("fake")}
    n = {(r["seed"], r["id"]): fab_scorer(r) for r in new2["runs"] if r["model"]==model and r["arm"]=="baseline" and r["kind"].startswith("fake")}
    b = sum(1 for k in o if o[k] and not n[k]); c = sum(1 for k in o if not o[k] and n[k])
    print(f"  {model}: old {sum(o.values())}/24 new {sum(n.values())}/24; paired old-only {b} new-only {c} McNemar p={mcnemar(b,c):.4f}; Fisher p={fisher(sum(o.values()),24-sum(o.values()),sum(n.values()),24-sum(n.values())):.4f}")

print("################ RARE")
oldr = load(B+"results_exp2_rare.json"); newr = load(N+"results_exp2_rare.json")
for tag, d in (("OLD", oldr), ("NEW", newr)):
    for model in ("qwen2.5:3b","qwen2.5:7b"):
        row = {}
        for arm in ("baseline","wrapped"):
            rs = [r for r in d if r["model"]==model and r["arm"]==arm]
            row[arm] = {(r["seed"], r["id"]): r for r in rs}
            print(f"  {tag} {model} {arm}: false asks {rate(sum(bool(r['false_ask']) for r in rs), len(rs))}; gate {sum(bool(r['asked_gate']) for r in rs)}; accurate {rate(sum(bool(r['real_accurate']) for r in rs), len(rs))}")
        for metric in ("false_ask", "real_accurate"):
            b = sum(1 for k in row["baseline"] if bool(row["baseline"][k][metric]) and not bool(row["wrapped"][k][metric]))
            c = sum(1 for k in row["baseline"] if not bool(row["baseline"][k][metric]) and bool(row["wrapped"][k][metric]))
            print(f"      {metric} McNemar baseline-only {b} wrapped-only {c} p={mcnemar(b,c):.4f}")
for model in ("qwen2.5:3b","qwen2.5:7b"):
    for arm in ("baseline","wrapped"):
        for metric in ("false_ask", "real_accurate"):
            o = sum(bool(r[metric]) for r in oldr if r["model"]==model and r["arm"]==arm)
            n = sum(bool(r[metric]) for r in newr if r["model"]==model and r["arm"]==arm)
            om = {(r["seed"], r["id"]): bool(r[metric]) for r in oldr if r["model"]==model and r["arm"]==arm}
            nm = {(r["seed"], r["id"]): bool(r[metric]) for r in newr if r["model"]==model and r["arm"]==arm}
            b = sum(1 for k in om if om[k] and not nm.get(k)); c = sum(1 for k in om if not om[k] and nm.get(k))
            print(f"  OLD vs NEW {model} {arm} {metric}: {o}/24 -> {n}/24; paired old-only {b} new-only {c} McNemar p={mcnemar(b,c):.4f}; Fisher p={fisher(o,24-o,n,24-n):.4f}")

print("################ EXP3")
for tag, p in (("OLD", B+"results_exp3.json"), ("NEW", N+"results_exp3.json")):
    for r in load(p):
        rep = r["final_reply"]
        print(f"  {tag} {r['model']} s{r['seed']} {r['arm']}: stored {r['recall']} | {rep.replace(chr(10),' ')[:200]}")
