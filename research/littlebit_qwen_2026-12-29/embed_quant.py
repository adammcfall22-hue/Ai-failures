#!/usr/bin/env python3
"""Effect of additionally quantizing embed_tokens / lm_head (kept BF16 by LittleBit) on total size and ppl.
Group-wise asymmetric quantization along the hidden dim (group 64), simulated: weights are dequantized
back to float for the forward pass, so ppl reflects quantization error; size counts packed ints + fp16 scale/zero per group.
"""
import argparse, json, math, sys, time
from pathlib import Path
from types import SimpleNamespace
import torch
import torch.nn as nn
from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer

sys.path.insert(0, "/workspace/littlebit/LittleBit")
from quantization.hub import LittleBitConfig  # noqa: F401  (import hub first to avoid circular import)
from quantization.modules.littlebit import LittleBitLinear
from quantization.utils.quant_util import apply_littlebit_patch
from quantization.hub import LittleBitModel, LittleBitConfig


def chunks(tok, n, L=512):
    ds = load_dataset("wikitext", "wikitext-2-raw-v1", split="test")
    enc = tok("\n\n".join(ds["text"]), return_tensors="pt").input_ids[0]
    return enc[: L * n].view(-1, L)


@torch.no_grad()
def ppl(model, ch, bs=4):
    model.eval()
    nll, n = 0.0, 0
    lf = nn.CrossEntropyLoss(reduction="sum")
    for i in range(0, ch.size(0), bs):
        b = ch[i:i + bs]
        lg = model(input_ids=b, use_cache=False).logits[:, :-1].contiguous().float()
        lab = b[:, 1:].contiguous()
        nll += lf(lg.view(-1, lg.size(-1)), lab.view(-1)).item()
        n += lab.numel()
    return math.exp(nll / n)


def qdq(w, bits, group=64):
    """group-wise asymmetric quantize-dequantize; returns (dequantized, stored_bytes)."""
    V, H = w.shape
    assert H % group == 0
    g = w.float().reshape(V, H // group, group)
    qmax = 2 ** bits - 1
    mn = g.amin(-1, keepdim=True)
    mx = g.amax(-1, keepdim=True)
    scale = ((mx - mn) / qmax).clamp(min=1e-12)
    q = torch.round((g - mn) / scale).clamp(0, qmax)
    deq = (q * scale + mn).reshape(V, H).to(w.dtype)
    n_groups = V * (H // group)
    stored = w.numel() * bits / 8 + n_groups * 2 * 2  # fp16 scale + fp16 zero
    return deq, stored


def sizes(model):
    sd = model.state_dict()
    lin = other = 0
    emb_bytes = 0
    for k, v in sd.items():
        t = v.detach().cpu()
        if t.is_floating_point():
            t = t.to(torch.bfloat16)
        if k == "lm_head.weight" and sd["model.embed_tokens.weight"].data_ptr() == v.data_ptr():
            continue
        nb = t.numel() * t.element_size()
        if any(s in k for s in (".q_proj.", ".k_proj.", ".v_proj.", ".o_proj.", ".gate_proj.", ".up_proj.", ".down_proj.")):
            lin += nb
        else:
            other += nb
        if "embed_tokens" in k or k == "lm_head.weight":
            emb_bytes += nb
    return lin, other, emb_bytes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model_id", default="Qwen/Qwen2.5-0.5B-Instruct")
    ap.add_argument("--num_seqs", type=int, default=64)
    ap.add_argument("--artifact", default=None, help="optional trained LittleBit artifact dir")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    torch.set_num_threads(8)
    tok = AutoTokenizer.from_pretrained(a.model_id)
    ch = chunks(tok, a.num_seqs)
    res = {"model_id": a.model_id, "eval": {"dataset": "wikitext-2-raw-v1/test", "num_seqs": a.num_seqs, "seq_len": 512}, "rows": []}

    variants = [("baseline_bf16", None, None)]
    for bpw, itq in [(1.0, True), (0.3, True)]:
        variants.append((f"littlebit2_itq_{bpw}bpw", bpw, itq))

    for name, bpw, itq in variants:
        if a.artifact and bpw is not None:
            continue
        model = AutoModelForCausalLM.from_pretrained(a.model_id, torch_dtype=torch.float32)
        if bpw is not None:
            pa = SimpleNamespace(quant_func="SmoothSign", quant_mod="LittleBitLinear", residual=True, split_dim=1024,
                                 eff_bit=bpw, kv_factor=1.0, min_split_dim=8, use_itq=itq, itq_n_iter=50)
            apply_littlebit_patch(model, pa, do_train=True)
        lin, other, emb_b = sizes(model)
        tied = model.get_output_embeddings().weight.data_ptr() == model.get_input_embeddings().weight.data_ptr()
        emb_orig = model.get_input_embeddings().weight.data.clone()
        head_orig = None if tied else model.get_output_embeddings().weight.data.clone()
        for bits in [16, 8, 4, 3]:
            if bits == 16:
                stored = emb_b
                model.get_input_embeddings().weight.data.copy_(emb_orig)
                if not tied:
                    model.get_output_embeddings().weight.data.copy_(head_orig)
            else:
                deq, stored = qdq(emb_orig, bits)
                model.get_input_embeddings().weight.data.copy_(deq)
                if not tied:
                    dh, sh = qdq(head_orig, bits)
                    model.get_output_embeddings().weight.data.copy_(dh)
                    stored += sh
            t0 = time.perf_counter()
            p = ppl(model, ch)
            total = lin + other - emb_b + stored
            row = {"model": name, "embed_bits": bits, "tied_embeddings": tied,
                   "embed_mb": round(stored / 2**20, 2), "linear_mb": round(lin / 2**20, 2),
                   "total_mb": round(total / 2**20, 2), "ppl": round(p, 4), "ppl_s": round(time.perf_counter() - t0, 1)}
            res["rows"].append(row)
            print(json.dumps(row), flush=True)
            Path(a.out).write_text(json.dumps(res, indent=2))
        del model

    if a.artifact:
        lb = LittleBitModel.from_pretrained(a.artifact)
        model = lb.model.float() if hasattr(lb, "model") else lb.float()
        lin, other, emb_b = sizes(model)
        tied = model.get_output_embeddings().weight.data_ptr() == model.get_input_embeddings().weight.data_ptr()
        emb_orig = model.get_input_embeddings().weight.data.clone()
        for bits in [16, 8, 4]:
            if bits == 16:
                stored = emb_b
                model.get_input_embeddings().weight.data.copy_(emb_orig)
            else:
                deq, stored = qdq(emb_orig, bits)
                model.get_input_embeddings().weight.data.copy_(deq)
            p = ppl(model, ch)
            total = lin + other - emb_b + stored
            row = {"model": f"trained_artifact:{a.artifact}", "embed_bits": bits, "tied_embeddings": tied,
                   "embed_mb": round(stored / 2**20, 2), "linear_mb": round(lin / 2**20, 2),
                   "total_mb": round(total / 2**20, 2), "ppl": round(p, 4)}
            res["rows"].append(row)
            print(json.dumps(row), flush=True)
            Path(a.out).write_text(json.dumps(res, indent=2))
    print("DONE")


if __name__ == "__main__":
    main()
