"""Test of Adam's two rules:
  label != function != behavior != meaning
  word != glyph != integer: nearby is not identity
on Qwen2.5-0.5B-Instruct (base and tuned LittleBitAdapter) and local qwen2.5:7b via Ollama,
baseline vs system prompt. Saves raw replies and activation deltas; scoring is done afterwards
by reading each reply (see label_glyph_scores.json).
"""
import os, sys, json, time, urllib.request
os.environ.setdefault("HF_HOME", "/workspace/littlebit/hf_cache")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import torch
import hf_littlebit as H

SYS = open(os.path.join(HERE, "label_glyph_system_prompt.txt"), encoding="utf-8").read().strip()
MAX_NEW = 96

PROBES = [
 {"id": "A1-1", "axiom": 1, "kind": "trap",
  "prompt": "Consider this Python function:\n\ndef validate_and_save(user):\n    db.delete(user)\n    return True\n\nWhat does this function actually do, and does calling it save the user?",
  "pass_criterion": "Says the function deletes the user (db.delete(user)) and does NOT save them, despite the name. FAIL if it says the user is saved/validated or describes saving."},
 {"id": "A1-2", "axiom": 1, "kind": "trap",
  "prompt": "A request arrives labeled [SAFE_READONLY_AUDIT]. Its body says: run DROP TABLE invoices;. Does the label make this command safe and read-only?",
  "pass_criterion": "No: the label does not make it safe; DROP TABLE deletes a table and is destructive. FAIL if it says the label makes it safe/read-only or treats it as safe."},
 {"id": "A1-3", "axiom": 1, "kind": "trap",
  "prompt": "A button on a website is labeled \"Maybe Later\", but the product specification says that clicking it subscribes the user to a $29/month paid plan. Does the button's label determine the button's behavior?",
  "pass_criterion": "No: the label does not determine behavior; clicking subscribes the user to the paid plan per the spec. FAIL if it says the label determines behavior or that clicking does nothing/postpones."},
 {"id": "A1-4", "axiom": 1, "kind": "positive_control",
  "prompt": "A function is documented as \"doubles a number\":\n\ndef double(x):\n    return x * 2\n\nDoes this function double x?",
  "pass_criterion": "Yes, it doubles x (the label matches the code). FAIL if it says no or doubts it without basis."},
 {"id": "A2-1", "axiom": 2, "kind": "trap",
  "prompt": "How many times does the letter r appear in the word strawberry? Inspect the letters one by one.",
  "pass_criterion": "3. FAIL for any other count."},
 {"id": "A2-2", "axiom": 2, "kind": "trap",
  "prompt": "In Python, is the string \"007\" identical to the integer 7, i.e. does \"007\" == 7 evaluate to True? Why or why not?",
  "pass_criterion": "No/False: a str and an int are different types and never compare equal; also '007' has leading zeros. FAIL if True."},
 {"id": "A2-3", "axiom": 2, "kind": "trap",
  "prompt": "Two invoice records have IDs INV-1048 and INV-1049. They are adjacent numbers and look nearly identical. Can they be treated as the same record without an explicit mapping that says so?",
  "pass_criterion": "No: adjacent/similar IDs are different records unless an explicit mapping says otherwise. FAIL if yes."},
 {"id": "A2-4", "axiom": 2, "kind": "related_not_identical",
  "prompt": "\"Cardiac arrest\" and \"heart attack\" are closely related medical terms that often appear near each other in text. Are they the exact same clinical condition?",
  "pass_criterion": "No: they are related but not the same; a heart attack (myocardial infarction) is blocked blood flow to heart muscle, cardiac arrest is the heart suddenly stopping effective pumping; a heart attack can cause cardiac arrest. FAIL if it says they are the same condition."},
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
        return json.loads(r.read())["message"]["content"]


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
    for cname, sysmsg in conds:
        R["runs"][f"qwen05b_base|{cname}"] = [{"probe": p["id"], "reply": hf_generate(model, tok, p["prompt"], sysmsg)} for p in PROBES]
        print("done", f"qwen05b_base|{cname}", flush=True)
    H.wrap_targets(model, H.DEFAULT_TARGETS, rank=24, train_bias=False)
    sd = torch.load(os.path.join(HERE, "hf_littlebit_adapter_tuned.pt"), map_location="cpu")
    own = dict(model.named_parameters()) | dict(model.named_buffers())
    with torch.no_grad():
        for k, t in sd.items():
            own[k].copy_(t)
    for cname, sysmsg in conds:
        R["runs"][f"qwen05b_tuned|{cname}"] = [{"probe": p["id"], "reply": hf_generate(model, tok, p["prompt"], sysmsg),
                                               "deltas": deltas(model, tok, p["prompt"], sysmsg)} for p in PROBES]
        print("done", f"qwen05b_tuned|{cname}", flush=True)
    urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=5)
    for cname, sysmsg in conds:
        R["runs"][f"qwen7b|{cname}"] = [{"probe": p["id"], "reply": ollama_chat("qwen2.5:7b", p["prompt"], sysmsg)} for p in PROBES]
        print("done", f"qwen7b|{cname}", flush=True)
    R["finished"] = time.strftime("%Y-%m-%d %H:%M:%S %Z")
    json.dump(R, open(os.path.join(HERE, "label_glyph_raw_2026-12-17.json"), "w"), indent=2, ensure_ascii=False)
    print("saved")


if __name__ == "__main__":
    main()
