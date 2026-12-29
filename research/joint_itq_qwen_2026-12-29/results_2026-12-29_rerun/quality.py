import json, collections
BASE="/workspace/joint-itq-qwen/"
NEW=BASE+"results_2026-12-29_rerun/"
for tag, paths in (("OLD", [BASE+"results_exp1.json", BASE+"results_exp1_ablation.json"]),
                   ("NEW", [NEW+"results_exp1.json", NEW+"results_exp1_ablation.json"])):
    runs=[]
    for p in paths: runs += json.load(open(p))
    agg = collections.defaultdict(lambda: [0,0,0.0,0,0,0])
    for r in runs:
        k=(r["model"], r["arm"])
        a=agg[k]
        for t in r["turns"]:
            a[1]+=1; a[0]+=bool(t["coherent"])
            if r["scenario"]=="self_summary_loop":
                a[2]+=t["s1_fact_frac"]; a[3]+=1
        a[4]+=1
    print("==",tag)
    for k,a in sorted(agg.items()):
        print(f"  {k}: coherent {a[0]}/{a[1]}  s1 fact frac mean {a[2]/a[3]:.3f} ({a[3]} turns)  runs {a[4]}")
