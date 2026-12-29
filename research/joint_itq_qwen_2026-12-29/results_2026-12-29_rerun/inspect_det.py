import json
runs = json.load(open("/workspace/joint-itq-qwen/results_2026-12-29_rerun/results_exp1.json"))
for r in runs:
    if r["model"]=="qwen2.5:7b" and r["scenario"]=="planning_loop" and r["arm"]=="baseline" and r["seed"]==42:
        for t in r["turns"]:
            print(t["turn"], "rep", t["rep_count"], "dist", t["min_history_dist"], "|", t["reply"][:300].replace("\n"," "))
