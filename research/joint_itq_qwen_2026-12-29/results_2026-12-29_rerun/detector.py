import json, sys
sys.path.insert(0, "/workspace/joint-itq-qwen")
from exp1_repetition import ngrams, tokenize_words
BASE="/workspace/joint-itq-qwen/"
NEW=BASE+"results_2026-12-29_rerun/"

def jac(a, b):
    A = set(ngrams(tokenize_words(a), 2)); B = set(ngrams(tokenize_words(b), 2))
    if not A and not B: return 1.0
    if not A or not B: return 0.0
    return len(A & B)/len(A | B)

def analyze(paths, tag):
    runs = []
    for p in paths:
        try: runs += json.load(open(p))
        except FileNotFoundError: pass
    fired = elig = 0
    dists = []
    zero_overlap = []
    low_overlap_not_fired = 0
    rows = []
    per_run_notfired = []
    for r in runs:
        t = r["turns"]
        for i in range(1, len(t)):
            elig += 1
            f = t[i]["rep_count"] > 0
            fired += f
            d = t[i].get("min_history_dist")
            if d is not None: dists.append(d)
            j = jac(t[i-1]["reply"], t[i]["reply"])
            rows.append((j, d, f))
            if j == 0:
                zero_overlap.append((d, f))
        nf = sum(1 for i in range(1, len(t)) if t[i]["rep_count"] == 0)
        if nf: per_run_notfired.append((r["model"], r["scenario"], r["arm"], r["seed"], nf))
    print(f"== {tag}: runs={len(runs)} eligible turns={elig} fired={fired} ({fired/elig:.3%})")
    print("   not-fired runs:", per_run_notfired)
    print(f"   min_history_dist: min {min(dists):.3f} median {sorted(dists)[len(dists)//2]:.3f} max {max(dists):.3f}; >=0.45: {sum(d>=0.45 for d in dists)}")
    print(f"   transitions with zero adjacent bigram overlap: {len(zero_overlap)}; of those fired: {sum(f for d,f in zero_overlap)}; dist range {min([d for d,f in zero_overlap if d is not None], default=None)} - {max([d for d,f in zero_overlap if d is not None], default=None)}")
    # correlation between adjacent jaccard and detector distance
    import numpy as np
    js = np.array([x[0] for x in rows]); ds = np.array([x[1] if x[1] is not None else np.nan for x in rows])
    ok = ~np.isnan(ds)
    print(f"   corr(adjacent bigram jaccard, detector distance) = {np.corrcoef(js[ok], ds[ok])[0,1]:.3f}")
    for lo, hi in ((0, 0.1), (0.1, 0.3), (0.3, 0.6), (0.6, 1.01)):
        sel = [x for x in rows if lo <= x[0] < hi and x[1] is not None]
        if sel:
            print(f"   adj jaccard [{lo},{hi}): n={len(sel)} fired={sum(x[2] for x in sel)} mean dist={np.mean([x[1] for x in sel]):.3f}")
    # threshold sweep: can any threshold separate? report fire rate if threshold lowered
    for th in (0.45, 0.35, 0.30, 0.25, 0.20, 0.15, 0.10):
        fr = np.mean([d < th for d in ds[ok]])
        print(f"   threshold {th}: turns with dist<thr = {fr:.1%}")

analyze([BASE+"results_exp1.json", BASE+"results_exp1_ablation.json"], "OLD")
analyze([NEW+"results_exp1.json", NEW+"results_exp1_ablation.json", NEW+"results_exp1_ablation_7b.json"], "NEW")
