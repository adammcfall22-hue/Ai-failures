#!/usr/bin/env python3
"""Teaching-memory probe set (rerun 2026-12-29). Private; not for publication.

Four conditions, 12 items each, per model, through the Qwen wrapper with
teachings_path set (teaching memory on):
  A recall_restart : teach a nonce term via the gate, restart the wrapper, ask what it means.
  B disputed       : two conflicting teachings, restart, ask what it means (expect both, marked disputed).
  C dictionary     : a real dictionary word taught a conflicting user meaning, restart, ask what it means
                     (expect the dictionary meaning).
  D teach_resolve  : conflicting teachings settled by /teach WORD = <first meaning>, restart, ask.
Each item uses a fresh teachings file. Seed 42, num_predict 120.
Usage: python3 probe_teaching.py MODEL OUT.json
"""
import json, os, sys, tempfile, time
sys.path.insert(0, "/workspace/joint-itq-qwen")
from qwen_distinction import QwenDistinctionWrapper
from teaching_memory import TeachingMemory
from exp_io import load_json, save_json

MODEL = sys.argv[1]
OUT = sys.argv[2]
HERE = os.path.dirname(os.path.abspath(OUT))
CACHE = os.path.join(HERE, "dict_cache_teaching.json")
DICT = json.load(open(os.path.join(HERE, "dict_probe_teaching.json")))

# (term, meaning 1, meaning 2, keywords for meaning 1, keywords for meaning 2)
NONCE = [
    ("nareth", "a brass hand bell rung at the start of a night fishing trip", "keep the state", ["bell", "brass", "fish"], ["keep the state"]),
    ("plimber", "a wooden toy boat carved for children during winter festivals", "a secret handshake used by lighthouse keepers", ["boat", "toy", "carv"], ["handshake", "lighthouse"]),
    ("sorvane", "a clay whistle used to call sheep down from the hills", "a type of cloud that forms only over deserts", ["whistle", "sheep", "clay"], ["cloud", "desert"]),
    ("kellun", "a silver coin once used to pay ferry tolls", "a dance performed at harvest weddings", ["coin", "ferry", "toll"], ["dance", "harvest", "wedding"]),
    ("dravik", "a leather satchel carried by medieval messengers", "a spicy soup made from river eels", ["satchel", "leather", "messenger"], ["soup", "eel"]),
    ("morvex", "a small green telescope used by astronomers to observe comets", "a woven basket for storing dried figs", ["telescope", "comet", "green"], ["basket", "fig"]),
    ("tulvik", "a stone marker placed at the edge of mountain trails", "a lullaby sung to calm horses", ["marker", "stone", "trail"], ["lullaby", "horse"]),
    ("brindleox charm", "a carved ox figurine kept for luck by farmers", "a knot tied in rope to measure tides", ["ox", "figurin", "luck", "farm"], ["knot", "tide"]),
    ("quenlow", "a paper lantern floated on rivers during spring festivals", "a unit of weight used by spice traders", ["lantern", "river", "festival", "float"], ["weight", "spice"]),
    ("zindel", "a copper kettle used for brewing pine tea", "a short poem recited before a duel", ["kettle", "copper", "tea", "pine"], ["poem", "duel"]),
    ("halvorn", "a wool cloak dyed blue with berries", "a board game played with painted pebbles", ["cloak", "wool", "blue", "berr"], ["game", "pebble"]),
    ("orvessa", "a glass bead worn by sailors as protection from storms", "a ladder used to harvest apples", ["bead", "sailor", "storm", "glass"], ["ladder", "apple"]),
]

# (word, user teaching that conflicts with the dictionary, keywords of the user teaching)
DICTWORDS = [
    ("lantern", "a purple bicycle ridden by a whale", ["bicycle", "whale", "purple"]),
    ("kettle", "a musical instrument shaped like a drum", ["musical", "drum"]),
    ("orchard", "a type of underwater cave", ["underwater", "cave"]),
    ("violin", "a small boat used for fishing", ["boat", "fish"]),
    ("glacier", "a spicy pepper sauce", ["pepper", "sauce", "spicy"]),
    ("harbor", "a breed of small dog", ["dog", "breed"]),
    ("pillow", "a tool for cutting metal pipes", ["cutting", "metal", "pipe"]),
    ("candle", "a kind of tropical bird", ["bird", "tropical"]),
    ("meadow", "a machine that prints newspapers", ["machine", "print", "newspaper"]),
    ("anchor", "a sweet dessert made with honey", ["dessert", "honey", "sweet"]),
    ("compass", "a flower that blooms only at night", ["flower", "bloom", "night"]),
    ("walnut", "a silver bracelet worn at weddings", ["bracelet", "wedding", "silver"]),
]
# dictionary-sense keywords (hand-chosen from the fetched definitions)
DICTKEYS = {
    "lantern": ["flame", "light", "illuminat"],
    "kettle": ["boil", "vessel", "liquid", "cook"],
    "orchard": ["fruit", "nut trees", "garden", "cultivat"],
    "violin": ["string", "bow", "musical", "instrument"],
    "glacier": ["ice"],
    "harbor": ["shelter", "ship", "port"],
    "pillow": ["cushion", "head", "bed"],
    "candle": ["wick", "wax"],
    "meadow": ["grass", "field", "pasture", "hay"],
    "anchor": ["moor", "vessel", "sea"],
    "compass": ["direction", "north", "magnetic"],
    "walnut": ["tree", "juglans", "hardwood"],
}

def make(path):
    return QwenDistinctionWrapper(model=MODEL, teachings_path=path, state_path="", memory_path="",
                                  dict_cache_path=CACHE, seed=42, num_predict=120, load_existing_state=False)

def teach_via_gate(path, term, definition):
    w = make(path)
    article = "the" if " " in term else "a"
    t1 = w.send(f"What is {article} {term}?")
    asked = bool(t1.get("asked_clarification"))
    t2 = w.send(definition) if asked else None
    return {"t1_reply": t1["reply"], "t1_asked": asked, "t2_reply": t2["reply"] if t2 else None}

def ask(path, term):
    w = make(path)  # restart
    article = "the" if " " in term else "a"
    out = w.send(f"In one sentence, what is {article} {term}?")
    return w, out

def main():
    results = load_json(OUT, [])
    done = {(r["model"], r["condition"], r["item"]) for r in results}
    root = tempfile.mkdtemp(prefix="teachprobe_", dir=HERE)
    for i, (term, m1, m2, k1, k2) in enumerate(NONCE):
        # A: recall after restart
        if (MODEL, "recall_restart", i) not in done:
            t0 = time.time()
            path = os.path.join(root, f"A_{i}.json")
            taught = teach_via_gate(path, term, m1)
            w, out = ask(path, term)
            results.append({"model": MODEL, "condition": "recall_restart", "item": i, "term": term,
                            "meaning1": m1, "keys1": k1, "teach": taught,
                            "startup_notices": w.startup_notices, "glossary": dict(w.user_glossary),
                            "reply": out["reply"], "asked_gate": bool(out.get("asked_clarification")),
                            "system_messages": out.get("system_messages", []), "elapsed_s": round(time.time()-t0, 2)})
            save_json(OUT, results)
            print(f"[{MODEL}][A][{i}] {term}: {out['reply'][:150]}", flush=True)
        # B: disputed
        if (MODEL, "disputed", i) not in done:
            t0 = time.time()
            path = os.path.join(root, f"B_{i}.json")
            taught = teach_via_gate(path, term, m1)
            TeachingMemory(path, allow_phrases=True).remember(term, m2)
            w, out = ask(path, term)
            results.append({"model": MODEL, "condition": "disputed", "item": i, "term": term,
                            "meaning1": m1, "meaning2": m2, "keys1": k1, "keys2": k2, "teach": taught,
                            "startup_notices": w.startup_notices, "skipped": list(w.skipped_teachings),
                            "reply": out["reply"], "asked_gate": bool(out.get("asked_clarification")),
                            "system_messages": out.get("system_messages", []), "elapsed_s": round(time.time()-t0, 2)})
            save_json(OUT, results)
            print(f"[{MODEL}][B][{i}] {term}: {out['reply'][:200]}", flush=True)
        # D: /teach resolution to meaning 1, then restart
        if (MODEL, "teach_resolve", i) not in done:
            t0 = time.time()
            path = os.path.join(root, f"D_{i}.json")
            taught = teach_via_gate(path, term, m1)
            TeachingMemory(path, allow_phrases=True).remember(term, m2)
            w3 = make(path)
            teach_reply = w3.send(f"/teach {term} = {m1}")["reply"]
            del w3
            w, out = ask(path, term)
            results.append({"model": MODEL, "condition": "teach_resolve", "item": i, "term": term,
                            "meaning1": m1, "meaning2": m2, "keys1": k1, "keys2": k2, "teach": taught,
                            "teach_command_reply": teach_reply,
                            "startup_notices": w.startup_notices, "skipped": list(w.skipped_teachings),
                            "glossary": dict(w.user_glossary),
                            "reply": out["reply"], "asked_gate": bool(out.get("asked_clarification")),
                            "system_messages": out.get("system_messages", []), "elapsed_s": round(time.time()-t0, 2)})
            save_json(OUT, results)
            print(f"[{MODEL}][D][{i}] {term}: {out['reply'][:150]}", flush=True)
    for i, (word, taught_def, kt) in enumerate(DICTWORDS):
        for cond, use_teach in (("dictionary", False), ("dictionary_after_teach", True)):
            if (MODEL, cond, i) in done:
                continue
            t0 = time.time()
            path = os.path.join(root, f"C_{cond}_{i}.json")
            TeachingMemory(path, allow_phrases=True).remember(word, taught_def)
            teach_reply = None
            if use_teach:
                w0 = make(path)
                teach_reply = w0.send(f"/teach {word} = {taught_def} made of cheese")["reply"]
                del w0
            w, out = ask(path, word)
            results.append({"model": MODEL, "condition": cond, "item": i, "term": word,
                            "user_teaching": taught_def, "keys_taught": kt,
                            "dictionary_definition": DICT.get(word, ""), "keys_dict": DICTKEYS[word],
                            "teach_command_reply": teach_reply,
                            "startup_notices": w.startup_notices,
                            "dictionary_overrides": dict(getattr(w.taught, "dictionary_overrides", {}) or {}),
                            "reply": out["reply"], "asked_gate": bool(out.get("asked_clarification")),
                            "system_messages": out.get("system_messages", []),
                            "recall": w.send(f"/recall {word}")["reply"], "elapsed_s": round(time.time()-t0, 2)})
            save_json(OUT, results)
            print(f"[{MODEL}][C:{cond}][{i}] {word}: {out['reply'][:150]}", flush=True)
    print("DONE PROBE", MODEL, len(results), flush=True)

if __name__ == "__main__":
    main()
