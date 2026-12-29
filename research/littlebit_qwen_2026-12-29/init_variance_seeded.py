#!/usr/bin/env python3
"""Seeded check of the initial-perplexity discrepancy, Qwen2.5-0.5B ITQ 1.0 BPW."""
import sys, json, time, math, gc, hashlib
sys.dont_write_bytecode = True
from pathlib import Path
from types import SimpleNamespace
import torch
import torch.nn as nn
from transformers import AutoModelForCausalLM, AutoTokenizer

D = Path("/workspace/littlebit/samsung_littlebit_2026-12-29")
sys.path[:0] = [str(D), "/workspace/littlebit/LittleBit", "/workspace/littlebit"]
from quantization.hub import LittleBitConfig, LittleBitModel
from quantization.modules.littlebit import LittleBitLinear
from quantization.utils.quant_util import apply_littlebit_patch
from run_benchmark import get_wikitext2_chunks

torch.set_num_threads(8)
OUT = D / "init_variance_seeded.json"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 16
mid = "Qwen/Qwen2.5-0.5B-Instruct"
tok = AutoTokenizer.from_pretrained(mid, local_files_only=True)
ch = get_wikitext2_chunks(tok, 512, 64)
res = {"dataset":"wikitext-2-raw-v1/test", "num_seqs":N, "seq_len":512, "rows":[]}
T0 = time.time()

def log(*a):
    print(f"[{time.time()-T0:.1f}s]", *a, flush=True)
def save():
    OUT.write_text(json.dumps(res, indent=2))

@torch.no_grad()
def ppl(model, n=N):
    model.eval()
    losses = []
    for i in range(0, n, 4):
        b = ch[i:min(i+4,n)]
        lg = model(input_ids=b, use_cache=False).logits[:, :-1].contiguous().float()
        lab = b[:, 1:].contiguous()
        ls = nn.functional.cross_entropy(lg.transpose(1,2), lab, reduction="none").mean(1)
        losses.extend(ls.tolist())
    return math.exp(sum(losses)/len(losses)), losses

def fingerprint(model):
    h = hashlib.sha256()
    with LittleBitLinear.unpacked_state_dict():
        for k, v in model.state_dict().items():
            if k.startswith("model.layers.0.q_proj.") or k.startswith("model.layers.23.down_proj."):
                h.update(k.encode())
                h.update(v.detach().contiguous().numpy().tobytes())
    return h.hexdigest()[:16]

def build(seed, replay_qat=False):
    t = time.time()
    if replay_qat:
        torch.manual_seed(42)
        torch.randperm(4918)
    m = AutoModelForCausalLM.from_pretrained(mid, torch_dtype=torch.float32, local_files_only=True)
    if not replay_qat:
        torch.manual_seed(seed)
    pa = SimpleNamespace(quant_func="SmoothSign", quant_mod="LittleBitLinear", residual=True, split_dim=1024,
                         eff_bit=1.0, kv_factor=1.0, min_split_dim=8, use_itq=True, itq_n_iter=50)
    apply_littlebit_patch(m, pa, do_train=True)
    return m, time.time()-t

def fold(m):
    for mm in m.modules():
        if isinstance(mm, LittleBitLinear):
            mm.fold_for_inference()

trials = [("qat_replay",42,True), ("seed_0",0,False), ("seed_1",1,False), ("qat_replay_repeat",42,True)]
for label, seed, replay in trials:
    if label == "qat_replay_repeat" and time.time()-T0 > 300:
        log("skip repeat: time budget")
        break
    m, ti = build(seed, replay)
    n = 64 if label == "qat_replay" else N
    t = time.time()
    p, losses = ppl(m, n)
    sub = losses[:N]
    row = {"trial":label, "seed":seed, "init_s":round(ti,1), "eval_s":round(time.time()-t,1),
           "fingerprint":fingerprint(m), "num_seqs":n, "ppl":round(p,2),
           "ppl_subset":round(math.exp(sum(sub)/len(sub)),2)}
    if label == "qat_replay":
        fold(m)
        pf, lf = ppl(m, N)
        row["ppl_folded_subset"] = round(pf,2)
    res["rows"].append(row)
    save()
    log(json.dumps(row))
    del m
    gc.collect()

# The saved benchmark artifact is the 0.3 BPW ITQ model; re-evaluate it to check evaluator consistency.
try:
    w = LittleBitModel.from_pretrained("/workspace/littlebit/artifacts/qwen2.5-0.5b-best",
                                        torch_dtype=torch.bfloat16, device="cpu", fold=False)
    saved = w.model if hasattr(w, "model") and isinstance(w.model, nn.Module) else w
    saved = saved.float()
    p, _ = ppl(saved, 64)
    res["saved_benchmark_0.3bpw_artifact"] = {"ppl_64":round(p,2), "recorded_ppl":36610.3346}
except Exception as e:
    res["saved_benchmark_0.3bpw_artifact"] = {"error":repr(e)}
save()
log(json.dumps(res["saved_benchmark_0.3bpw_artifact"]))
log("DONE")
