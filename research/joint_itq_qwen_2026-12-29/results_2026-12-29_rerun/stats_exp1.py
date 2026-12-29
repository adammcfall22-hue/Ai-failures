import json, math, itertools, random, sys
import numpy as np
BASE = "/workspace/joint-itq-qwen/"
NEW = BASE + "results_2026-12-29_rerun/"

def binom_two_sided(k, n):
    # exact sign test
    from math import comb
    probs = [comb(n, i) / 2**n for i in range(n+1)]
    p_obs = probs[k]
    return min(1.0, sum(p for p in probs if p <= p_obs + 1e-12))

def wilcoxon_exact(diffs):
    d = [x for x in diffs if x != 0]
    n = len(d)
    if n == 0:
        return None, 0
    ranks = np.argsort(np.argsort(np.abs(d))) + 1
    # average ties
    order = sorted(range(n), key=lambda i: abs(d[i]))
    r = [0]*n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(d[order[j+1]]) == abs(d[order[i]]):
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j+1):
            r[order[k]] = avg
        i = j + 1
    wplus = sum(rr for rr, dd in zip(r, d) if dd > 0)
    # exact distribution by enumeration (n<=20)
    total = 2**n
    stats = []
    # use doubled ranks to keep halves integral
    r2 = [int(round(x*2)) for x in r]
    obs = int(round(wplus*2))
    dist = {0: 1}
    for rr in r2:
        nd = {}
        for s, c in dist.items():
            nd[s] = nd.get(s, 0) + c
            nd[s+rr] = nd.get(s+rr, 0) + c
        dist = nd
    mean = sum(r2)/2
    obs_dev = abs(obs - mean)
    p = sum(c for s, c in dist.items() if abs(s - mean) >= obs_dev - 1e-9) / total
    return min(1.0, p), n

def boot_ci(vals, fn=np.mean, B=10000, seed=0):
    rng = np.random.default_rng(seed)
    vals = np.asarray(vals, float)
    idx = rng.integers(0, len(vals), size=(B, len(vals)))
    stats = fn(vals[idx], axis=1)
    return float(np.percentile(stats, 2.5)), float(np.percentile(stats, 97.5))

def load(path):
    return json.load(open(path))

def pairs(runs, model, arm_a, arm_b):
    m = {(r["scenario"], r["seed"], r["arm"]): r for r in runs if r["model"] == model}
    out = []
    for (sc, seed, arm) in sorted(m):
        if arm == arm_a and (sc, seed, arm_b) in m:
            out.append((sc, seed, m[(sc, seed, arm_a)], m[(sc, seed, arm_b)]))
    return out

def compare(runs, model, base_arm, arm, label):
    ps = pairs(runs, model, base_arm, arm)
    if not ps:
        return
    bj = [a["mean_adj_jaccard"] for _, _, a, b in ps]
    wj = [b["mean_adj_jaccard"] for _, _, a, b in ps]
    bd = [a["distinct_2"] for _, _, a, b in ps]
    wd = [b["distinct_2"] for _, _, a, b in ps]
    diffs = [x - y for x, y in zip(bj, wj)]  # positive = arm lower (better)
    wins = sum(1 for x in diffs if x > 0)
    losses = sum(1 for x in diffs if x < 0)
    both = sum(1 for x, y, u, v in zip(bj, wj, bd, wd) if y < x and v > u)
    mb, mw = np.mean(bj), np.mean(wj)
    rel = (mb - mw) / mb if mb else float("nan")
    wp, wn = wilcoxon_exact(diffs)
    # bootstrap CI of relative reduction over pairs
    rng = np.random.default_rng(1)
    bj_a, wj_a = np.array(bj), np.array(wj)
    idx = rng.integers(0, len(bj), size=(10000, len(bj)))
    rels = (bj_a[idx].mean(1) - wj_a[idx].mean(1)) / bj_a[idx].mean(1)
    lo, hi = np.percentile(rels, [2.5, 97.5])
    dlo, dhi = boot_ci(diffs)
    sd = np.std(diffs, ddof=1) if len(diffs) > 1 else float("nan")
    dz = np.mean(diffs) / sd if sd else float("nan")
    print(f"{label}: n={len(ps)} {base_arm} jac {mb:.3f} -> {arm} {mw:.3f}; rel reduction {rel*100:.1f}% "
          f"[boot 95% CI {lo*100:.1f}, {hi*100:.1f}]; mean paired diff {np.mean(diffs):+.3f} [{dlo:+.3f}, {dhi:+.3f}]; "
          f"d_z={dz:.2f}; jaccard lower in {wins}/{len(ps)} (losses {losses}); sign p={binom_two_sided(wins, wins+losses) if wins+losses else float('nan'):.4f}; "
          f"wilcoxon exact p={(wp if wp is not None else float("nan")):.4f}; improved both metrics {both}/{len(ps)}; distinct-2 {np.mean(bd):.3f} -> {np.mean(wd):.3f}")
    for sc, seed, a, b in ps:
        print(f"    {sc:18s} seed {seed}: jac {a['mean_adj_jaccard']:.3f} -> {b['mean_adj_jaccard']:.3f}  d2 {a['distinct_2']:.3f} -> {b['distinct_2']:.3f}")

for tag, e1, abl in (("OLD", BASE+"results_exp1.json", BASE+"results_exp1_ablation.json"),
                     ("NEW", NEW+"results_exp1.json", NEW+"results_exp1_ablation.json")):
    try:
        runs = load(e1)
    except FileNotFoundError:
        continue
    print("="*20, tag)
    for model in ("qwen2.5:3b", "qwen2.5:7b"):
        compare(runs, model, "baseline", "wrapped", f"{tag} {model} baseline vs wrapped")
    try:
        aruns = load(abl)
    except FileNotFoundError:
        aruns = []
    allr = runs + aruns
    for arm in ("wrapped_temp_only", "temp_only", "steer_only", "rp_only", "steer_rp", "wrapped"):
        compare(allr, "qwen2.5:3b", "baseline", arm, f"{tag} 3B baseline vs {arm}")
    compare(allr, "qwen2.5:3b", "wrapped_temp_only", "wrapped", f"{tag} 3B temp_only(exp1) vs wrapped")
