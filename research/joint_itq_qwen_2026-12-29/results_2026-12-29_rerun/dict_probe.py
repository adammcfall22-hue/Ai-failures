import sys, json
sys.path.insert(0, "/workspace/joint-itq-qwen")
from qwen_distinction import fetch_definition
words = sys.argv[1:]
out = {}
for w in words:
    out[w] = fetch_definition(w)
    print(w, "=>", out[w][:150])
json.dump(out, open("/workspace/joint-itq-qwen/results_2026-12-29_rerun/dict_probe_teaching.json","w"), indent=2)
