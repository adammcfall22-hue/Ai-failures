#!/usr/bin/env python3
"""Restore the 175-step QAT checkpoint without reinitializing, evaluate, generate, and test hooks."""
import sys, os, json, time, math, gc
sys.dont_write_bytecode = True
from pathlib import Path
from types import SimpleNamespace
import torch
import torch.nn as nn
from transformers import AutoModelForCausalLM, AutoTokenizer

D = Path("/workspace/littlebit/samsung_littlebit_2026-12-29")
sys.path[:0] = [str(D), "/workspace/littlebit/LittleBit", "/workspace/littlebit"]
from quantization.hub import LittleBitConfig
from quantization.modules.littlebit import LittleBitLinear
from quantization.utils.quant_util import apply_littlebit_patch
from quantization.utils.binary_packer import binary_unpacker
from run_benchmark import get_wikitext2_chunks, eval_ppl, run_generations
from embed_quant import qdq, sizes

torch.set_num_threads(8)
T0 = time.time()
OUT = D / "qat_final_eval.json"
res = {}
def save():
    OUT.write_text(json.dumps(res, indent=2, ensure_ascii=False))
def log(*a):
    print(f"[{time.time()-T0:.1f}s]", *a, flush=True)

mid = "Qwen/Qwen2.5-0.5B-Instruct"
tok = AutoTokenizer.from_pretrained(mid, local_files_only=True)
ch = get_wikitext2_chunks(tok, 512, 64)
model = AutoModelForCausalLM.from_pretrained(mid, torch_dtype=torch.float32, local_files_only=True)
pa = SimpleNamespace(quant_func="SmoothSign", quant_mod="LittleBitLinear", residual=True, split_dim=1024,
                     eff_bit=1.0, kv_factor=1.0, min_split_dim=8, use_itq=True, itq_n_iter=50)
apply_littlebit_patch(model, pa, do_train=False)
ck = torch.load(D / "qat_0.5b_itq_1.0bpw.latents_bf16.pt", map_location="cpu", weights_only=True, mmap=True)

consumed = set()
with torch.no_grad():
    for modname, mod in model.named_modules():
        for store in (mod._parameters, mod._buffers):
            for name, cur in list(store.items()):
                if cur is None:
                    continue
                key = f"{modname}.{name}" if modname else name
                if key not in ck:
                    if key == "lm_head.weight":
                        continue
                    if store is mod._buffers and name in mod._non_persistent_buffers_set and not cur.is_meta:
                        continue
                    raise KeyError(key)
                src = ck[key]
                assert tuple(src.shape) == tuple(cur.shape), (key, src.shape, cur.shape)
                new = src.float() if cur.is_floating_point() else src.clone()
                if store is mod._parameters:
                    store[name] = nn.Parameter(new, requires_grad=False)
                else:
                    store[name] = new
                consumed.add(key)
model.tie_weights()
assert model.get_output_embeddings().weight.data_ptr() == model.get_input_embeddings().weight.data_ptr()
extra = set(ck) - consumed - {"lm_head.weight"}
assert not extra, extra
assert all(not p.is_meta for p in model.parameters())
model.eval()
model.config.use_cache = False
del ck
gc.collect()
log("restored", len(consumed), "tensors")

lin, other, emb_b = sizes(model)
emb_orig = model.get_input_embeddings().weight.data.clone()
deq, stored = qdq(emb_orig, 8)

# Write a packed inference artifact: bit-packed binary factors, INT8 embeddings.
with torch.no_grad():
    sd = model.state_dict()
    packed = {}
    for k, v in sd.items():
        if k in ("model.embed_tokens.weight", "lm_head.weight"):
            continue
        t = v.detach().cpu()
        packed[k] = (t.to(torch.bfloat16) if t.is_floating_point() else t).contiguous().clone()
    g = emb_orig.reshape(emb_orig.shape[0], -1, 64)
    mn, mx = g.amin(-1, keepdim=True), g.amax(-1, keepdim=True)
    scale = ((mx - mn) / 255).clamp(min=1e-12)
    q = torch.round((g - mn) / scale).clamp(0, 255).to(torch.uint8)
    packed["model.embed_tokens.weight_q8"] = q.contiguous()
    packed["model.embed_tokens.scale_fp16"] = scale.half().contiguous()
    packed["model.embed_tokens.min_fp16"] = mn.half().contiguous()
    from safetensors.torch import save_file
    packed_path = D / "qat_0.5b_itq_1.0bpw_embed8_packed.safetensors"
    save_file(packed, str(packed_path), metadata={
        "model_id": mid, "method": "LittleBit-2 ITQ", "bpw": "1.0", "residual": "true",
        "qat_steps": "175", "lm_head": "tied to model.embed_tokens",
        "embedding_format": "uint8 groups of 64; value = q * scale_fp16 + min_fp16"})
    # Verify the stored binary factors decode to the model's current binary factors.
    checked = 0
    for name, m in model.named_modules():
        if isinstance(m, LittleBitLinear):
            for f in ("U", "V", "U_R", "V_R"):
                bits = binary_unpacker(packed[f"{name}.{f}_packed"], tuple(packed[f"{name}.{f}_shape"].tolist()))
                # Compare sign content below, tolerant of unpacker encoding is not assumed.
                ref = m.quantize(getattr(m, f)).to(torch.int8)
                if torch.equal(bits.to(torch.int8).reshape(ref.shape), ref):
                    checked += 1
                else:
                    res["unpack_mismatch_example"] = {"key": f"{name}.{f}", "values": bits.unique().tolist()}
            break
    storage = lambda ts: sum(t.numel()*t.element_size() for t in ts)
    rounded = q.float() * scale.half().float() + mn.half().float()
    res["packed_artifact"] = {
        "path": str(packed_path), "bytes": packed_path.stat().st_size,
        "mb": packed_path.stat().st_size / 2**20,
        "first_layer_binary_factors_verified": checked,
        "embedding_fp16_metadata_max_abs_diff": float((rounded.reshape(emb_orig.shape) - deq).abs().max()),
    }
    del packed, sd, g, mn, mx, scale, q, rounded
    gc.collect()

model.get_input_embeddings().weight.data.copy_(deq)
total = lin + other - emb_b + stored
res["eval"] = {"dataset": "wikitext-2-raw-v1/test", "num_seqs": 64, "seq_len": 512}
res["qat_embed8"] = {
    "model": "Qwen2.5-0.5B-Instruct ITQ 1.0 BPW, QAT 175 steps",
    "embed_bits": 8, "total_mb": round(total/2**20, 2), "linear_mb": round(lin/2**20, 2),
    "embed_mb": round(stored/2**20, 2),
}
save()

# Hook smoke test on a middle decoder layer.
layer = model.model.layers[12]
captured = {}
def reader(mod, inp, out):
    h = out[0] if isinstance(out, tuple) else out
    captured["read"] = h.detach().clone()
    return None
def writer(mod, inp, out):
    h = out[0] if isinstance(out, tuple) else out
    gen = torch.Generator().manual_seed(0)
    v = torch.randn(h.shape[-1], generator=gen)
    v = v / v.norm()
    h2 = h + 0.1 * h.norm(dim=-1, keepdim=True) * v
    return (h2,) + tuple(out[1:]) if isinstance(out, tuple) else h2

with torch.no_grad():
    x = tok("The capital of France is", return_tensors="pt")
    l0 = model(**x, use_cache=False).logits
    hr = layer.register_forward_hook(reader)
    l1 = model(**x, use_cache=False).logits
    hr.remove()
    hw = layer.register_forward_hook(writer)
    l2 = model(**x, use_cache=False).logits
    hw.remove()
    l3 = model(**x, use_cache=False).logits
    h = captured["read"][0]
    proj = torch.randn(h.shape[-1], 32, generator=torch.Generator().manual_seed(1))
    codes = torch.sign(h @ proj)
    res["hook_test"] = {
        "layer": "model.model.layers[12]", "hidden_shape": list(captured["read"].shape),
        "read_only_max_logit_diff": float((l0-l1).abs().max()),
        "write_max_logit_diff": float((l0-l2).abs().max()),
        "after_removal_max_logit_diff": float((l0-l3).abs().max()),
        "binary_code_shape": list(codes.shape),
    }
    del l0, l1, l2, l3, captured
log("hooks", res["hook_test"])
save()

t = time.time()
res["qat_embed8"]["ppl"] = round(eval_ppl(model, ch, batch_size=4), 4)
res["qat_embed8"]["ppl_s"] = round(time.time()-t, 1)
save()
log("8bit", res["qat_embed8"])

gens, tps, ntok, dts = run_generations(model, tok, max_new_tokens=48)
res["generations_embed8"] = gens
res["generation_decode"] = "greedy, max 48 new tokens; completion is plain text; sky and prime use chat template"
res["generation_tok_per_sec"] = round(tps, 2)
save()
log("generations", json.dumps(gens, ensure_ascii=False))

# Compare with bf16-stored (fp32 restored) embeddings on the same full set.
model.get_input_embeddings().weight.data.copy_(emb_orig)
t = time.time()
res["qat_embed16"] = {"embed_bits": 16, "total_mb": round((lin+other)/2**20, 2),
                      "ppl": round(eval_ppl(model, ch, batch_size=4), 4)}
res["qat_embed16"]["ppl_s"] = round(time.time()-t, 1)
save()
log("16bit", res["qat_embed16"])
log("DONE")
