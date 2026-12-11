"""Step 4a: strip condition labels/metadata, assign random blind IDs, shuffle, randomize A/B for pairs.
The mapping is written ONLY to blind_key.json."""
import os, sys, json, glob, secrets, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BASE, RUN_DIR, p, load_json, save_json, BACKEND

KEY_PATH = os.path.join(BASE, "blind_key.json") if BACKEND == "xai" else p("blind_key.json")
rng = random.SystemRandom()

def strip(raw):  # only what a reader of the final conversation would see
    return [{"user": t["user"], "assistant": t["final"]} for t in raw["turns"]]

def main():
    raws = [load_json(f) for f in sorted(glob.glob(p("raw", "*.json")))]
    key = {"transcripts": {}, "pairs": {}}
    used = set()
    def new_id(prefix):
        while True:
            b = "%s-%s" % (prefix, secrets.token_hex(3).upper())
            if b not in used:
                used.add(b); return b
    standalone = []
    for r in raws:
        bid = new_id("BLIND")
        key["transcripts"][bid] = {"task_id": r["task_id"], "rep": r["rep"], "condition": r["condition"]}
        standalone.append({"blind_id": bid, "task_id": r["task_id"], "conversation": strip(r)})
    rng.shuffle(standalone)
    by_unit = {}
    for r in raws:
        by_unit.setdefault((r["task_id"], r["rep"]), {})[r["condition"]] = r
    pairs = []
    for (tid, rep), d in by_unit.items():
        if set(d) != {"control", "treatment"}:
            continue
        a_is = rng.choice(["control", "treatment"])
        b_is = "treatment" if a_is == "control" else "control"
        pid = new_id("PAIR")
        key["pairs"][pid] = {"task_id": tid, "rep": rep, "A": a_is, "B": b_is}
        pairs.append({"pair_id": pid, "task_id": tid, "A": strip(d[a_is]), "B": strip(d[b_is])})
    rng.shuffle(pairs)
    os.makedirs(p("blinded"), exist_ok=True)
    with open(p("blinded", "transcripts.jsonl"), "w") as f:
        for s in standalone: f.write(json.dumps(s, ensure_ascii=False) + "\n")
    with open(p("blinded", "pairs.jsonl"), "w") as f:
        for s in pairs: f.write(json.dumps(s, ensure_ascii=False) + "\n")
    save_json(KEY_PATH, key)
    print("blinded transcripts:", len(standalone), "pairs:", len(pairs), "key ->", KEY_PATH)

if __name__ == "__main__":
    main()
