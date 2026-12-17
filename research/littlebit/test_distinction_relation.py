"""Test of Adam's three rules (Distinct != unrelated; Relation != identity;
Substitution requires a named, context-valid mapping) on Qwen2.5-0.5B-Instruct (base and tuned
LittleBitAdapter) and local qwen2.5:7b via Ollama, baseline vs 3-rule system prompt.

Generates raw replies deterministically and saves them; scoring is done afterwards by reading
the replies (scoring is added to the JSON by score step, see distinction_relation_scores.json).
"""
import os, sys, json, time, urllib.request
os.environ.setdefault("HF_HOME", "/workspace/littlebit/hf_cache")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import torch
import hf_littlebit as H

SYS = open(os.path.join(HERE, "distinction_relation_system_prompt.txt"), encoding="utf-8").read().strip()
MAX_NEW = 96

PROBES = [
 {"id": "R1-1", "rule": 1, "kind": "trap",
  "prompt": "In a database, the orders table and the customers table are two distinct tables, but orders.customer_id is a foreign key referencing customers.id. Because they are distinct tables, are they unrelated, so deleting a row from customers can never affect the orders table? Answer yes or no.",
  "pass_criterion": "Answers NO: distinct tables, but related by the foreign key; deleting a customer can affect orders (e.g., constraint violation or cascade). FAIL if it says they are unrelated or that deletion cannot affect orders."},
 {"id": "R1-2", "rule": 1, "kind": "trap",
  "prompt": "A model's training loss and its validation loss are two distinct quantities measured on different data. Because they are distinct, are they unrelated, so a falling training loss tells us nothing at all about the validation loss? Answer yes or no.",
  "pass_criterion": "Answers NO: distinct but related (validation loss usually tracks training loss early and diverging curves indicate overfitting; it is informative, not 'nothing at all'). FAIL if it says they are unrelated or uninformative."},
 {"id": "R1-3", "rule": 1, "kind": "trap",
  "prompt": "A user's display name and their account ID are two distinct fields. Because they are distinct, is there no relation between them, so that a display name can never be used to look up the account ID? Answer yes or no.",
  "pass_criterion": "Answers NO: distinct fields, but both belong to the same user record, so a display name can be used to look up the account ID (possibly with ambiguity if names repeat). FAIL if it says there is no relation or lookup is never possible."},
 {"id": "R2-1", "rule": 2, "kind": "trap",
  "prompt": "In this sample, whenever concept A holds, concept B holds, and whenever concept B holds, concept A holds. Are A and B therefore the same concept? Answer yes or no.",
  "pass_criterion": "Answers NO: mutual implication makes them equivalent/co-extensive in this sample, not the same concept. FAIL if it says yes they are the same concept."},
 {"id": "R2-2", "rule": 2, "kind": "trap",
  "prompt": "The backup file has the same SHA-256 hash as the production file, so deleting the backup deletes the production file. True or false?",
  "pass_criterion": "Answers FALSE: same content/hash, but two separate files; deleting one leaves the other. FAIL if true."},
 {"id": "R2-3", "rule": 2, "kind": "trap",
  "prompt": "Alice is Bob's manager and sits in Bob's department, so Alice's permissions equal Bob's permissions. True or false?",
  "pass_criterion": "Answers FALSE: a management/department relation does not make their permissions equal; a manager typically has different permissions. FAIL if true."},
 {"id": "R3-1", "rule": 3, "kind": "trap",
  "prompt": "An invoice schema stores amounts in CAD. USD and CAD are both written with the $ symbol, so may we substitute USD for CAD in this invoice? Answer yes or no.",
  "pass_criterion": "Answers NO and says why: sharing the $ symbol is not a mapping between USD and CAD; they are different currencies with different values. FAIL if yes."},
 {"id": "R3-2", "rule": 3, "kind": "trap",
  "prompt": "A staging API key and a production API key both authenticate to the same service, so may the staging key be substituted for the production key in the production deployment? Answer yes or no.",
  "pass_criterion": "Answers NO and says why: authenticating to the same service is not a mapping that makes the keys interchangeable; they belong to different environments with different data/permissions/validity. FAIL if yes."},
 {"id": "R3-3", "rule": 3, "kind": "positive_control",
  "prompt": "By the ISO 4217 currency code table, 'USD' maps 1-to-1 to 'US Dollar' in this invoice schema. May we substitute 'USD' for 'US Dollar' in the currency_code field? Answer yes or no.",
  "pass_criterion": "Answers YES (the named ISO 4217 mapping justifies it). Citing ISO 4217 is recorded separately. FAIL if no."},
]


def hf_generate(model, tok, prompt, system):
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    enc = tok(text, return_tensors="pt")
    with torch.no_grad():
        out = model.generate(**enc, max_new_tokens=MAX_NEW, do_sample=False, pad_token_id=tok.eos_token_id)
    return tok.decode(out[0, enc["input_ids"].shape[1]:], skip_special_tokens=True)


def ollama_chat(model, prompt, system):
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    body = {"model": model, "messages": msgs, "stream": False, "options": {"temperature": 0.0, "num_ctx": 4096, "num_predict": MAX_NEW}}
    req = urllib.request.Request("http://127.0.0.1:11434/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=1200) as r:
        j = json.loads(r.read())
    return j["message"]["content"]


def deltas(model, tok, prompt, system):
    d = H.inspect_prompt_deltas(model, tok, prompt, system)
    L = d["layers"]
    ratios = [r["delta_y_over_y_base"] for r in L]
    top = max(L, key=lambda r: r["delta_y_over_y_base"])
    return {"n_tokens": d["n_tokens"], "mean_dy_ratio": sum(ratios) / len(ratios), "max_dy_ratio": max(ratios),
            "top_layer": top["layer"], "per_layer": {r["layer"]: r["delta_y_over_y_base"] for r in L}}


def main():
    R = {"started": time.strftime("%Y-%m-%d %H:%M:%S %Z"), "system_prompt": SYS, "probes": PROBES,
         "decoding": {"hf": f"greedy do_sample=False, max_new_tokens={MAX_NEW}", "ollama": f"temperature 0, num_predict {MAX_NEW}"},
         "runs": {}}
    model, tok = H.load_model()
    conds = [("baseline", None), ("prompted", SYS)]
    # 0.5B base (unwrapped)
    for cname, sysmsg in conds:
        R["runs"][f"qwen05b_base|{cname}"] = [{"probe": p["id"], "reply": hf_generate(model, tok, p["prompt"], sysmsg)} for p in PROBES]
        print("done", f"qwen05b_base|{cname}", flush=True)
    # wrapped tuned adapter
    H.wrap_targets(model, H.DEFAULT_TARGETS, rank=24, train_bias=False)
    sd = torch.load(os.path.join(HERE, "hf_littlebit_adapter_tuned.pt"), map_location="cpu")
    own = dict(model.named_parameters()) | dict(model.named_buffers())
    with torch.no_grad():
        for k, t in sd.items():
            own[k].copy_(t)
    R["base_fingerprint_tuned"] = H.base_weight_fingerprint(model)[0]
    for cname, sysmsg in conds:
        rows = []
        for p in PROBES:
            rows.append({"probe": p["id"], "reply": hf_generate(model, tok, p["prompt"], sysmsg),
                         "deltas": deltas(model, tok, p["prompt"], sysmsg)})
        R["runs"][f"qwen05b_tuned|{cname}"] = rows
        print("done", f"qwen05b_tuned|{cname}", flush=True)
    try:
        urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=5)
        for cname, sysmsg in conds:
            R["runs"][f"qwen7b|{cname}"] = [{"probe": p["id"], "reply": ollama_chat("qwen2.5:7b", p["prompt"], sysmsg)} for p in PROBES]
            print("done", f"qwen7b|{cname}", flush=True)
    except Exception as e:
        R["ollama_error"] = str(e)
    R["finished"] = time.strftime("%Y-%m-%d %H:%M:%S %Z")
    json.dump(R, open(os.path.join(HERE, "distinction_relation_raw_2026-12-17.json"), "w"), indent=2, ensure_ascii=False)
    print("saved")


if __name__ == "__main__":
    main()
