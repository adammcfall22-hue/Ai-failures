#!/usr/bin/env python3
"""Rerun stats 2026-12-29. Private. Reads old and rerun result files; writes stats_summary.json."""
import json, math, itertools, sys
import numpy as np
sys.path.insert(0, "/workspace/joint-itq-qwen")
from exp2_scorer import classify as clf2
B = "/workspace/joint-itq-qwen/"
N = B + "results_2026-12-29_rerun/"
OUT = {}

def wilson(k, n, z=1.959964):
    if n == 0: return (float('nan'),)*2
    p = k/n; den = 1 + z*z/n
    c = (p + z*z/(2*n))/den; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/den
    return (max(0, c-h), min(1, c+h))

def binom_two_sided(k, n):
    probs = [math.comb(n, i)/2**n for i in range(n+1)]
    return min(1.0, sum(p for p in probs if p <= probs[k] + 1e-12))

def mcnemar(b, c):
    # b: A yes B no; c: A no B yes
    return binom_two_sided(b, b+c) if b+c else 1.0

def fisher(a, b, c, d):
    # table [[a,b],[c,d]] two-sided
    r1, r2, c1 = a+b, c+d, a+c; n = r1+r2
    def pr(x): return math.comb(r1, x)*math.comb(r2, c1-x)/math.comb(n, c1)
    p0 = pr(a)
    lo, hi = max(0, c1-r2), min(r1, c1)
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
    d = np.asarray(diffs, float); n = len(d); obs = abs(d.mean())
    cnt = 0; tot = 0
    for signs in itertools.product([1, -1], repeat=n):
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

def fmt_ci(ci): return f"[{ci[0]:.3f}, {ci[1]:.3f}]"
def rate(k, n):
    lo, hi = wilson(k, n); return f"{k}/{n} ({k/n:.1%}; Wilson 95% CI {lo:.1%}-{hi:.1%})"

def load(p):
    try: return json.load(open(p))
    except FileNotFoundError: return None

# ---------------- Exp1 ----------------
def exp1_pairs(runs, model, a, b):
    m = {(r["scenario"], r["seed"], r["arm"]): r for r in runs if r["model"] == model}
    keys = sorted({(s, sd) for (s, sd, arm) in m})
    return [(s, sd, m[(s, sd, a)], m[(s, sd, b)]) for (s, sd) in keys if (s, sd, a) in m and (s, sd, b) in m]

def exp1_cmp(runs, model, a, b, label, store):
    ps = exp1_pairs(runs, model, a, b)
    if not ps: return None
    bj = [x["mean_adj_jaccard"] for _, _, x, y in ps]; wj = [y["mean_adj_jaccard"] for _, _, x, y in ps]
    bd = [x["distinct_2"] for _, _, x, y in ps]; wd = [y["distinct_2"] for _, _, x, y in ps]
    diffs = [u-v for u, v in zip(bj, wj)]
    wins = sum(d > 1e-9 for d in diffs); losses = sum(d < -1e-9 for d in diffs)
    both = sum(1 for u, v, p, q in zip(bj, wj, bd, wd) if v < u and q > p)
    mb, mw = float(np.mean(bj)), float(np.mean(wj))
    rel = (mb-mw)/mb
    wp, wn = wilcoxon(diffs); pp = perm_signflip(diffs)
    sd = float(np.std(diffs, ddof=1)); dz = float(np.mean(diffs))/sd if sd else float('nan')
    # rank-biserial matched pairs
    nz = [d for d in diffs if abs(d) > 1e-12]
    rk = ranks([abs(d) for d in nz]) if nz else []
    rrb = (sum(r for r, d in zip(rk, nz) if d > 0) - sum(r for r, d in zip(rk, nz) if d < 0))/sum(rk) if rk else float('nan')
    res = dict(label=label, n=len(ps), mean_a=mb, mean_b=mw, rel=rel, rel_ci=boot_rel(bj, wj),
               mean_a_ci=boot_mean(bj), mean_b_ci=boot_mean(wj),
               diff=float(np.mean(diffs)), diff_ci=boot_mean(diffs), dz=dz, rrb=rrb,
               wins=wins, losses=losses, ties=len(ps)-wins-losses, both=both,
               sign_p=binom_two_sided(wins, wins+losses) if wins+losses else 1.0,
               wilcoxon_p=wp, perm_p=pp, d2_a=float(np.mean(bd)), d2_b=float(np.mean(wd)),
               pairs=[(s, sd, x["mean_adj_jaccard"], y["mean_adj_jaccard"], x["distinct_2"], y["distinct_2"]) for s, sd, x, y in ps])
    store.append(res)
    print(f"{label}: n={len(ps)} {a} {mb:.3f} {fmt_ci(res['mean_a_ci'])} -> {b} {mw:.3f} {fmt_ci(res['mean_b_ci'])}; "
          f"rel reduction {rel*100:.1f}% CI {res['rel_ci'][0]*100:.1f}..{res['rel_ci'][1]*100:.1f}; diff {res['diff']:+.3f} {fmt_ci(res['diff_ci'])}; "
          f"dz={dz:.2f} rrb={rrb:.2f}; jac lower {wins}/{len(ps)} (losses {losses}, ties {res['ties']}); sign p={res['sign_p']:.4f}; wilcoxon p={wp:.4f}; perm p={pp:.4f}; "
          f"both metrics improved {both}/{len(ps)}; d2 {res['d2_a']:.3f}->{res['d2_b']:.3f}")
    return res

print("================ EXP1")
E1 = []
for tag, e1p, ablp, abl7p in (("OLD", B+"results_exp1.json", B+"results_exp1_ablation.json", None),
                              ("NEW", N+"results_exp1.json", N+"results_exp1_ablation.json", N+"results_exp1_ablation_7b.json")):
    e1 = load(e1p) or []
    abl = (load(ablp) or []) + ((load(abl7p) or []) if abl7p else [])
    allr = e1 + abl
    print("----", tag, "runs exp1", len(e1), "ablation", len(abl), "arms", sorted(set((r['model'], r['arm']) for r in allr)))
    for model in ("qwen2.5:3b", "qwen2.5:7b"):
        exp1_cmp(e1, model, "baseline", "wrapped", f"{tag} {model} baseline vs wrapped", E1)
    for model in ("qwen2.5:3b", "qwen2.5:7b"):
        for arm in ("temp_only", "wrapped_temp_only", "steer_only", "rp_only", "steer_rp"):
            exp1_cmp(allr, model, "baseline", arm, f"{tag} {model} baseline vs {arm}", E1)
        exp1_cmp(allr, model, "temp_only", "steer_rp", f"{tag} {model} temp_only vs steer_rp", E1)
        exp1_cmp(allr, model, "temp_only", "wrapped", f"{tag} {model} temp_only vs wrapped", E1)
        exp1_cmp(allr, model, "steer_rp", "wrapped", f"{tag} {model} steer_rp vs wrapped", E1)
        exp1_cmp(allr, model, "wrapped_temp_only", "wrapped", f"{tag} {model} wrapped_temp_only(exp1) vs wrapped", E1)
    # other metrics means
    for model in ("qwen2.5:3b", "qwen2.5:7b"):
        for arm in sorted(set(r["arm"] for r in allr if r["model"] == model)):
            rs = [r for r in allr if r["model"] == model and r["arm"] == arm]
            print(f"  {tag} {model} {arm}: runs {len(rs)} jac {np.mean([r['mean_adj_jaccard'] for r in rs]):.3f} d2 {np.mean([r['distinct_2'] for r in rs]):.3f} "
                  f"d3 {np.mean([r['distinct_3'] for r in rs]):.3f} sb {np.mean([r['self_bleu_bigram'] for r in rs]):.3f} "
                  f"coh {sum(t['coherent'] for r in rs for t in r['turns'])}/{sum(len(r['turns']) for r in rs)} "
                  f"s1facts {np.mean([t['s1_fact_frac'] for r in rs for t in r['turns'] if r['scenario']=='self_summary_loop']):.3f} "
                  f"max_temp {max(t.get('temperature', t.get('temp', 0)) or 0 for r in rs for t in r['turns'])}")
OUT["exp1"] = E1

# old vs new same arm: paired by scenario/seed, change in jaccard
print("---- old vs new, same arm (paired by scenario x seed)")
OVN = []
for model in ("qwen2.5:3b", "qwen2.5:7b"):
    old = (load(B+"results_exp1.json") or []) + (load(B+"results_exp1_ablation.json") or [])
    new = (load(N+"results_exp1.json") or []) + (load(N+"results_exp1_ablation.json") or []) + (load(N+"results_exp1_ablation_7b.json") or [])
    for arm in sorted(set(r["arm"] for r in new if r["model"] == model)):
        om = {(r["scenario"], r["seed"]): r for r in old if r["model"] == model and r["arm"] == arm}
        nm = {(r["scenario"], r["seed"]): r for r in new if r["model"] == model and r["arm"] == arm}
        ks = sorted(set(om) & set(nm))
        if not ks: continue
        diffs = [nm[k]["mean_adj_jaccard"] - om[k]["mean_adj_jaccard"] for k in ks]
        wp, _ = wilcoxon(diffs)
        ident = sum(sum(a["reply"] == b["reply"] for a, b in zip(om[k]["turns"], nm[k]["turns"])) for k in ks)
        tot = sum(len(nm[k]["turns"]) for k in ks)
        print(f"  {model} {arm}: n={len(ks)} old {np.mean([om[k]['mean_adj_jaccard'] for k in ks]):.3f} new {np.mean([nm[k]['mean_adj_jaccard'] for k in ks]):.3f} "
              f"mean change {np.mean(diffs):+.3f} {fmt_ci(boot_mean(diffs))}; wilcoxon p={wp:.4f}; identical replies {ident}/{tot}")
        OVN.append(dict(model=model, arm=arm, diffs=diffs))
OUT["old_vs_new_exp1"] = OVN

# detector
print("================ DETECTOR")
sys.path.insert(0, B)
from exp1_repetition import ngrams, tokenize_words
def jac(a, b):
    A = set(ngrams(tokenize_words(a), 2)); Bx = set(ngrams(tokenize_words(b), 2))
    if not A and not Bx: return 1.0
    if not A or not Bx: return 0.0
    return len(A & Bx)/len(A | Bx)
DET = {}
for tag, paths in (("OLD", [B+"results_exp1.json", B+"results_exp1_ablation.json"]),
                   ("NEW", [N+"results_exp1.json", N+"results_exp1_ablation.json", N+"results_exp1_ablation_7b.json"])):
    runs = []
    for p in paths: runs += load(p) or []
    groups = {}
    for r in runs:
        g = groups.setdefault((r["model"], r["arm"]), [0, 0])
        for i in range(1, len(r["turns"])):
            g[1] += 1; g[0] += r["turns"][i]["rep_count"] > 0
    fired = sum(g[0] for g in groups.values()); elig = sum(g[1] for g in groups.values())
    lo, hi = wilson(fired, elig)
    print(f"{tag}: runs {len(runs)} fired {fired}/{elig} = {fired/elig:.2%} Wilson {lo:.2%}-{hi:.2%}")
    for k, g in sorted(groups.items()): print(f"   {k}: {g[0]}/{g[1]}")
    nf = [(r["model"], r["scenario"], r["arm"], r["seed"], t["turn"], t["min_history_dist"]) for r in runs for t in r["turns"][1:] if t["rep_count"] == 0]
    print("   not fired:", nf)
    zs = [(t_d, ) for r in runs for i, t in enumerate(r["turns"]) if i > 0 for t_d in [t["min_history_dist"]]]
    ds = [x[0] for x in zs if x[0] is not None]
    print(f"   dist min {min(ds):.3f} max {max(ds):.3f}")
    DET[tag] = dict(fired=fired, elig=elig, runs=len(runs), not_fired=nf)
OUT["detector"] = DET
json.dump(OUT, open(N+"stats_partial_exp1.json", "w"), indent=1, default=str)
