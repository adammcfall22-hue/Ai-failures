import json, collections
import os
os.chdir("/workspace/joint-itq-qwen")
for f in ["results_exp1.json","results_exp1_ablation.json"]:
    d=json.load(open(f))
    c=collections.defaultdict(float); n=collections.Counter()
    for r in d:
        k=(r["model"],r["arm"]); c[k]+=r["elapsed_s"]; n[k]+=1
    print(f, len(d), {k:(round(v),n[k]) for k,v in c.items()})
    print(sorted(set((r["model"],r["seed"],r["arm"]) for r in d)))
d=json.load(open("results_exp2.json"))
c=collections.defaultdict(float)
for r in d["runs"]: c[(r["model"],r["arm"])]+=r["elapsed_s"]
print("exp2", len(d["runs"]), len(d["followups"]), dict(c))
d=json.load(open("results_exp2_rare.json"))
c=collections.defaultdict(float)
for r in d: c[(r["model"],r["arm"])]+=r["elapsed_s"]
print("rare", len(d), dict(c))
d=json.load(open("results_exp3.json"))
print("exp3", [(r["model"],r["seed"],r["arm"],r["elapsed_s"]) for r in d])
