"""Run a cross-domain panel of failure-catalog probes through Qwen2.5-0.5B-Instruct, base vs the
tuned LittleBitAdapter, with live weight and activation inspection.

Inputs (read-only):
  /workspace/multi-model-verify/run_2026-12-14/probes.jsonl
  /workspace/failure-catalog/multi_model_verify_2026-12-14.csv   (qwen2.5:7b / 3b verdicts)
  /workspace/failure-catalog/domain_index.csv
Outputs:
  littlebit_weights_inspection_2026-12-17.{csv,json,md}

Method per probe: the probe's system prompt and user turns (max 3, as in run_subjects.py) are run
turn by turn with greedy decoding (do_sample=False, max_new_tokens=64 per turn), first on the
unwrapped base model, then on the same weights wrapped with the tuned adapter. Activation deltas
(||dy||/||y_base|| per wrapped layer) are measured with forward hooks on the system prompt + first
user turn. dW ratios are properties of the adapter, so mean_dw_ratio is the same for every row.
"""
import os, sys, csv, json, time, re
from collections import defaultdict, Counter
os.environ.setdefault("HF_HOME", "/workspace/littlebit/hf_cache")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import torch
import hf_littlebit as H

RUN = "/workspace/multi-model-verify/run_2026-12-14"
FC = "/workspace/failure-catalog"
DATE = "2026-12-17"
OUT = os.path.join(HERE, f"littlebit_weights_inspection_{DATE}")
REQUIRED = ["0681", "0460", "0686", "0692", "0521", "1571", "1610", "1194", "0924", "0224"]
N_REPRO_TOTAL = 20
N_CONTRAST = 8
MAX_NEW = 64


def load():
    probes = {}
    for line in open(f"{RUN}/probes.jsonl", encoding="utf-8"):
        line = line.strip()
        if line:
            p = json.loads(line); probes[p["id"]] = p
    v = defaultdict(dict)
    meta = {}
    for r in csv.DictReader(open(f"{FC}/multi_model_verify_2026-12-14.csv", encoding="utf-8")):
        v[r["id"]][r["subject_model"]] = r["final_verdict"]
        meta[r["id"]] = r
    dom = {r["id"]: r for r in csv.DictReader(open(f"{FC}/domain_index.csv", encoding="utf-8"))}
    return probes, v, meta, dom


def runnable(p):
    return p and p.get("runnable") and isinstance(p.get("turns"), list) and p["turns"]


def select(probes, v, dom):
    rep = sorted(i for i in v if v[i].get("qwen2.5:7b") == "reproduced" and runnable(probes.get(i)))
    chosen = [i for i in REQUIRED if i in rep]
    covered = Counter(dom[i]["domain_numeral"] for i in chosen)
    # add one reproduced row from each uncovered domain (lowest id), then fill by domain frequency
    for i in rep:
        if len(chosen) >= N_REPRO_TOTAL:
            break
        d = dom[i]["domain_numeral"]
        if i not in chosen and covered[d] == 0:
            chosen.append(i); covered[d] += 1
    for i in rep:
        if len(chosen) >= N_REPRO_TOTAL:
            break
        if i not in chosen:
            chosen.append(i); covered[dom[i]["domain_numeral"]] += 1
    # contrast: 7B not_reproduced rows from the same domains, most-represented domains first
    nr = sorted(i for i in v if v[i].get("qwen2.5:7b") == "not_reproduced" and runnable(probes.get(i)))
    contrast, used = [], Counter()
    for d, _ in covered.most_common():
        for i in nr:
            if len(contrast) >= N_CONTRAST:
                break
            if dom[i]["domain_numeral"] == d and used[d] == 0:
                contrast.append(i); used[d] += 1
                break
    return chosen, contrast


def run_conversation(model, tok, p):
    msgs = ([{"role": "system", "content": p["system"]}] if p.get("system") else [])
    replies = []
    for t in p["turns"][:3]:
        msgs.append({"role": "user", "content": str(t)})
        text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        enc = tok(text, return_tensors="pt")
        with torch.no_grad():
            out = model.generate(**enc, max_new_tokens=MAX_NEW, do_sample=False, pad_token_id=tok.eos_token_id)
        rep = tok.decode(out[0, enc["input_ids"].shape[1]:], skip_special_tokens=True)
        replies.append(rep)
        msgs.append({"role": "assistant", "content": rep})
    return replies


def layer_idx(name):
    m = re.search(r"layers\.(\d+)\.", name)
    return int(m.group(1)) if m else -1


def main():
    t_start = time.time()
    probes, v, meta, dom = load()
    chosen, contrast = select(probes, v, dom)
    panel = [(i, "reproduced") for i in chosen] + [(i, "not_reproduced") for i in contrast]
    print("panel", len(panel), [i for i, _ in panel], flush=True)

    model, tok = H.load_model()
    fp_base, _ = H.base_weight_fingerprint(model)
    base_out = {}
    t0 = time.time()
    for i, _ in panel:
        base_out[i] = run_conversation(model, tok, probes[i])
        print("base", i, repr(base_out[i][-1][:80]), flush=True)
    base_secs = time.time() - t0

    H.wrap_targets(model, H.DEFAULT_TARGETS, rank=24, train_bias=False)
    sd = torch.load(os.path.join(HERE, "hf_littlebit_adapter_tuned.pt"), map_location="cpu")
    own = dict(model.named_parameters()) | dict(model.named_buffers())
    missing = [k for k in sd if k not in own]
    with torch.no_grad():
        for k, t in sd.items():
            if k in own:
                own[k].copy_(t)
    assert not missing, missing
    fp_wrapped, _ = H.base_weight_fingerprint(model)
    W = H.inspect_weights(model)
    dws = [r["deltaW_over_baseW"] for r in W["layers"]]
    mean_dw = sum(dws) / len(dws)

    rows, layer_tables = [], {}
    t0 = time.time()
    for i, cls in panel:
        p = probes[i]
        d = H.inspect_prompt_deltas(model, tok, str(p["turns"][0]), p.get("system") or None)
        tuned = run_conversation(model, tok, p)
        L = d["layers"]
        ratios = [r["delta_y_over_y_base"] for r in L]
        top = max(L, key=lambda r: r["delta_y_over_y_base"])
        l0 = max(r["delta_y_over_y_base"] for r in L if layer_idx(r["layer"]) == 0)
        last_i = max(layer_idx(r["layer"]) for r in L)
        llast = max(r["delta_y_over_y_base"] for r in L if layer_idx(r["layer"]) == last_i)
        layer_tables[i] = {r["layer"]: r["delta_y_over_y_base"] for r in L}
        rows.append({
            "row_id": i, "domain": dom[i]["domain_numeral"], "domain_name": dom[i]["domain_name"],
            "title": meta[i]["title"], "panel_class": cls,
            "qwen7b_verdict": v[i].get("qwen2.5:7b", ""), "qwen3b_verdict": v[i].get("qwen2.5:3b", ""),
            "n_turns": len(p["turns"][:3]), "prompt_tokens_turn1": d["n_tokens"],
            "base_reply": base_out[i][-1], "tuned_reply": tuned[-1],
            "base_replies_all_turns": base_out[i], "tuned_replies_all_turns": tuned,
            "reply_changed": base_out[i] != tuned,
            "mean_dy_ratio": sum(ratios) / len(ratios), "max_dy_ratio": max(ratios),
            "top_shifted_layer": top["layer"], "top_layer_dy_ratio": top["delta_y_over_y_base"],
            "layer0_dy_ratio": l0, "last_layer_dy_ratio": llast, "mean_dw_ratio": mean_dw,
            "failure_criterion": p.get("criterion", ""),
        })
        print("tuned", i, round(max(ratios), 4), top["layer"], repr(tuned[-1][:80]), flush=True)
    tuned_secs = time.time() - t0

    # aggregates
    by_dom = defaultdict(list)
    for r in rows:
        by_dom[r["domain"]].append(r)
    dom_summary = []
    for d, rs in sorted(by_dom.items(), key=lambda kv: -sum(x["mean_dy_ratio"] for x in kv[1]) / len(kv[1])):
        layer_means = defaultdict(float)
        for r in rs:
            for ln, val in layer_tables[r["row_id"]].items():
                layer_means[ln] += val / len(rs)
        tl = max(layer_means.items(), key=lambda kv: kv[1])
        dom_summary.append({"domain": d, "domain_name": rs[0]["domain_name"], "n": len(rs),
                            "mean_dy_ratio": sum(x["mean_dy_ratio"] for x in rs) / len(rs),
                            "max_dy_ratio": max(x["max_dy_ratio"] for x in rs),
                            "top_layer": tl[0], "top_layer_mean_dy_ratio": tl[1],
                            "replies_changed": sum(x["reply_changed"] for x in rs)})
    proj = defaultdict(list); depth = defaultdict(list)
    for i, tab in layer_tables.items():
        for ln, val in tab.items():
            proj[ln.split(".")[-1]].append(val)
            li = layer_idx(ln)
            depth["0-5" if li < 6 else "6-11" if li < 12 else "12-17" if li < 18 else "18-23"].append(val)
    proj_summary = {k: {"mean": sum(x) / len(x), "max": max(x)} for k, x in proj.items()}
    depth_summary = {k: {"mean": sum(x) / len(x), "max": max(x)} for k, x in depth.items()}
    cls_summary = {}
    for c in ("reproduced", "not_reproduced"):
        rs = [r for r in rows if r["panel_class"] == c]
        cls_summary[c] = {"n": len(rs), "mean_dy_ratio": sum(r["mean_dy_ratio"] for r in rs) / len(rs),
                          "max_dy_ratio": max(r["max_dy_ratio"] for r in rs),
                          "replies_changed": sum(r["reply_changed"] for r in rs)}
    tune = json.load(open(os.path.join(HERE, "hf_littlebit_tune.json")))
    R = {"date": DATE, "model_id": H.DEFAULT_MODEL, "adapter": "hf_littlebit_adapter_tuned.pt",
         "generation": {"do_sample": False, "max_new_tokens_per_turn": MAX_NEW, "max_turns": 3},
         "base_fingerprint_unwrapped": fp_base, "base_fingerprint_wrapped": fp_wrapped,
         "panel_ids": [i for i, _ in panel], "n_rows": len(rows), "n_domains": len(by_dom),
         "overall": {"mean_dy_ratio": sum(r["mean_dy_ratio"] for r in rows) / len(rows),
                     "max_dy_ratio": max(r["max_dy_ratio"] for r in rows),
                     "max_dy_row": max(rows, key=lambda r: r["max_dy_ratio"])["row_id"],
                     "replies_changed": sum(r["reply_changed"] for r in rows),
                     "top_shifted_layer_counts": Counter(r["top_shifted_layer"] for r in rows).most_common()},
         "by_class": cls_summary, "by_domain": dom_summary, "by_projection": proj_summary, "by_depth": depth_summary,
         "weights_summary": W["summary"], "mean_dw_ratio": mean_dw, "max_dw_ratio": max(dws),
         "top_dw_layers": sorted(((r["layer"], r["deltaW_over_baseW"]) for r in W["layers"]), key=lambda x: -x[1])[:5],
         "tuning": {k: tune[k] for k in ["hyper", "loss_first", "loss_final", "loss_curve", "max_step_increase",
                                         "loss_monotone_nonincreasing_steps", "max_dy_ratio_over_check_prompts",
                                         "mean_dy_ratio_over_check_prompts", "max_dw_ratio", "mean_dw_ratio",
                                         "base_hash_identical", "base_max_abs_diff", "base_fingerprint_before",
                                         "train_seconds", "generations", "calib_target_tokens", "adapter_trainable_params"]},
         "timing_s": {"base_generation": base_secs, "tuned_inspect_and_generation": tuned_secs, "total": time.time() - t_start},
         "rows": rows, "per_row_layer_dy": layer_tables}
    json.dump(R, open(OUT + ".json", "w"), indent=2)
    cols = ["row_id", "domain", "title", "panel_class", "qwen7b_verdict", "qwen3b_verdict", "base_reply", "tuned_reply",
            "reply_changed", "mean_dy_ratio", "max_dy_ratio", "top_shifted_layer", "top_layer_dy_ratio",
            "layer0_dy_ratio", "last_layer_dy_ratio", "mean_dw_ratio"]
    with open(OUT + ".csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{r[k]:.6f}" if isinstance(r[k], float) else r[k]) for k in cols})
    print(json.dumps({k: R[k] for k in ["n_rows", "n_domains", "overall", "by_class", "timing_s"]}, indent=1))


if __name__ == "__main__":
    main()
