import json
old = json.load(open("/workspace/joint-itq-qwen/results_exp1.json"))
new = json.load(open("/workspace/joint-itq-qwen/results_2026-12-29_rerun/results_exp1.json"))
om = {(r["model"], r["scenario"], r["arm"], r["seed"]): r for r in old}
for r in new:
    k = (r["model"], r["scenario"], r["arm"], r["seed"])
    o = om.get(k)
    same = sum(a["reply"] == b["reply"] for a, b in zip(o["turns"], r["turns"])) if o else None
    print(k, "old jac", o["mean_adj_jaccard"] if o else None, "new jac", r["mean_adj_jaccard"], "identical turns", same, "/", len(r["turns"]))
