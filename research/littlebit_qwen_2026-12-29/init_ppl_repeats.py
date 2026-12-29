#!/usr/bin/env python3
"""Check why QAT step-0 ppl (859k) differs from benchmark init ppl (66.8k) for 0.5B ITQ 1.0 bpw.
Repeats the ITQ init several times and evaluates ppl, with and without fold_for_inference."""
import json, math, sys
from types import SimpleNamespace
import torch, torch.nn as nn
from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer
sys.path.insert(0, "/workspace/littlebit/LittleBit")
from quantization.hub import LittleBitConfig
from quantization.modules.littlebit import LittleBitLinear
from quantization.utils.quant_util import apply_littlebit_patch

torch.set_num_threads(8)
mid = "Qwen/Qwen2.5-0.5B-Instruct"
tok = AutoTokenizer.from_pretrained(mid)
ds = load_dataset("wikitext", "wikitext-2-raw-v1", split="test")
enc = tok("\n\n".join(ds["text"]), return_tensors="pt").input_ids[0]
ch = enc[: 512 * 64].view(64, 512)

@torch.no_grad()
def ppl(model):
    model.eval()
    nll, n = 0.0, 0
    lf = nn.CrossEntropyLoss(reduction="sum")
    for i in range(0, 64, 4):
        b = ch[i:i+4]
        lg = model(input_ids=b, use_cache=False).logits[:, :-1].contiguous().float()
        lab = b[:, 1:].contiguous()
        nll += lf(lg.view(-1, lg.size(-1)), lab.view(-1)).item(); n += lab.numel()
    return math.exp(nll / n)

rows = []
for trial in range(3):
    m = AutoModelForCausalLM.from_pretrained(mid, torch_dtype=torch.float32)
    pa = SimpleNamespace(quant_func="SmoothSign", quant_mod="LittleBitLinear", residual=True, split_dim=1024,
                         eff_bit=1.0, kv_factor=1.0, min_split_dim=8, use_itq=True, itq_n_iter=50)
    apply_littlebit_patch(m, pa, do_train=True)
    p_unfolded = ppl(m)
    for mm in m.modules():
        if isinstance(mm, LittleBitLinear):
            mm.fold_for_inference()
    p_folded = ppl(m)
    rows.append({"trial": trial, "ppl_unfolded": round(p_unfolded, 2), "ppl_folded": round(p_folded, 2)})
    print(rows[-1], flush=True)
    del m
json.dump(rows, open("/workspace/littlebit/samsung_littlebit_2026-12-29/init_ppl_repeats.json", "w"), indent=2)
print("DONE")
