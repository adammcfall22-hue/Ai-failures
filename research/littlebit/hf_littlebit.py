"""
hf_littlebit.py - wrap a Hugging Face causal LM (PyTorch nn.Module) with LittleBitAdapter and
keep every weight directly readable.

Default model: Qwen/Qwen2.5-0.5B-Instruct, loaded as float32 safetensors into a normal
transformers nn.Module (no GGUF, no merging). Cache: HF_HOME=/workspace/littlebit/hf_cache.

Open-view API
  inspect_weights(model)                          -> per wrapped layer: base W stats, adapter
                                                     g/ell/h/bias norms, exact delta-W stats, ratios, bits
  inspect_prompt_deltas(model, tok, prompt)       -> real forward pass with hooks: per layer
                                                     ||y_base||, ||delta_y||, ratio
  base_weight_fingerprint(model)                  -> sha256 over all non-adapter parameters/buffers
"""
import os, hashlib
os.environ.setdefault("HF_HOME", "/workspace/littlebit/hf_cache")
import torch
import torch.nn as nn

from littlebit_torch import LittleBitAdapter

DEFAULT_MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
DEFAULT_TARGETS = ("q_proj", "k_proj", "v_proj", "o_proj")


def load_model(model_id=DEFAULT_MODEL):
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForCausalLM.from_pretrained(model_id, dtype=torch.float32)
    model.eval()
    return model, tok


def wrap_targets(model, targets=DEFAULT_TARGETS, rank=24, residual=True, layers=None, train_bias=True):
    """Wrap every nn.Linear whose attribute name is in targets (optionally only in given
    decoder-layer indices). Base weights are frozen; everything else in the model is frozen too.
    Returns list of wrapped module names."""
    for p in model.parameters():
        p.requires_grad_(False)
    wrapped = []
    seed = 0
    for name, parent in list(model.named_modules()):
        for child_name, child in list(parent.named_children()):
            if child_name in targets and isinstance(child, nn.Linear):
                full = f"{name}.{child_name}" if name else child_name
                if layers is not None:
                    parts = full.split(".")
                    idx = next((int(parts[i + 1]) for i, p in enumerate(parts[:-1]) if p == "layers"), None)
                    if idx not in layers:
                        continue
                setattr(parent, child_name, LittleBitAdapter(child, rank=rank, residual=residual, seed=seed, train_bias=train_bias))
                wrapped.append(full)
                seed += 1
    return wrapped


def adapters(model):
    return [(n, m) for n, m in model.named_modules() if isinstance(m, LittleBitAdapter)]


def adapter_parameters(model):
    return [p for m in [a for _, a in adapters(model)] for p in m.delta.parameters() if p.requires_grad]


@torch.no_grad()
def delta_weight(d):
    """Exact effective delta weight W_delta (out, in) of a LittleBitLinear, without bias:
    W = diag(h) U diag(ell) V^T diag(g) [+ residual]."""
    W = (d.h[:, None] * d._basis("U")) @ torch.diag(d.ell) @ (d._basis("V") * d.g[:, None]).T
    if d.residual:
        W = W + (d.h_r[:, None] * d._basis("U_r")) @ torch.diag(d.ell_r) @ (d._basis("V_r") * d.g_r[:, None]).T
    return W


def _n(t):
    return float(torch.linalg.vector_norm(t.detach().float()))


@torch.no_grad()
def inspect_weights(model):
    rows = []
    for name, a in adapters(model):
        W = a.base.weight.detach()
        d = a.delta
        dW = delta_weight(d)
        base_bits = W.numel() * W.element_size() * 8 + (a.base.bias.numel() * a.base.bias.element_size() * 8 if a.base.bias is not None else 0)
        ad_bits = d.stored_bits()
        rows.append({
            "layer": name,
            "base_shape": list(W.shape), "base_dtype": str(W.dtype),
            "base_fro": _n(W), "base_min": float(W.min()), "base_max": float(W.max()),
            "base_bias": a.base.bias is not None,
            "adapter_g_norm": _n(d.g), "adapter_ell_norm": _n(d.ell), "adapter_h_norm": _n(d.h),
            "adapter_bias_norm": _n(d.bias),
            "adapter_g_r_norm": _n(d.g_r) if d.residual else None,
            "adapter_ell_r_norm": _n(d.ell_r) if d.residual else None,
            "adapter_h_r_norm": _n(d.h_r) if d.residual else None,
            "deltaW_fro": _n(dW),
            "deltaW_over_baseW": _n(dW) / _n(W) if _n(W) else None,
            "rank": d.rank, "residual": d.residual, "ste": d.ste,
            "adapter_trainable_params": d.trainable_params(),
            "base_bits": base_bits, "adapter_stored_bits": ad_bits,
            "adapter_bits_over_base_bits": ad_bits / base_bits,
        })
    base_params = sum(p.numel() for n, p in model.named_parameters() if ".delta." not in n)
    summ = {
        "wrapped_layers": len(rows),
        "base_model_params": base_params,
        "adapter_trainable_params": sum(p.numel() for p in adapter_parameters(model)),
        "adapter_stored_bits_total": sum(r["adapter_stored_bits"] for r in rows),
        "wrapped_base_bits_total": sum(r["base_bits"] for r in rows),
    }
    summ["adapter_trainable_fraction_of_base"] = summ["adapter_trainable_params"] / base_params if base_params else None
    summ["adapter_stored_MB"] = summ["adapter_stored_bits_total"] / 8 / 1024 / 1024
    return {"summary": summ, "layers": rows}


def encode_chat(tok, prompt, system=None):
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    return tok(text, return_tensors="pt")


@torch.no_grad()
def inspect_prompt_deltas(model, tok, prompt, system=None):
    stats = {}
    handles = []

    def mk(name):
        def hook(mod, inp, out):
            x = inp[0]
            yb = mod.base(x)
            dy = mod.delta(x)
            s = stats.setdefault(name, {"yb2": 0.0, "dy2": 0.0})
            s["yb2"] += float((yb.float() ** 2).sum())
            s["dy2"] += float((dy.float() ** 2).sum())
        return hook

    for name, a in adapters(model):
        handles.append(a.register_forward_hook(mk(name)))
    try:
        enc = encode_chat(tok, prompt, system)
        model(**enc)
    finally:
        for h in handles:
            h.remove()
    rows = []
    for name, _ in adapters(model):
        s = stats.get(name, {"yb2": 0.0, "dy2": 0.0})
        yb, dy = s["yb2"] ** 0.5, s["dy2"] ** 0.5
        rows.append({"layer": name, "y_base_norm": yb, "delta_y_norm": dy,
                     "delta_y_over_y_base": dy / yb if yb else None})
    return {"prompt": prompt, "n_tokens": int(enc["input_ids"].shape[1]), "layers": rows}


@torch.no_grad()
def base_weight_fingerprint(model):
    h = hashlib.sha256()
    n = 0
    for name, p in sorted(list(model.named_parameters()) + list(model.named_buffers()), key=lambda kv: kv[0]):
        if ".delta." in name:
            continue
        h.update(name.encode()); h.update(p.detach().cpu().contiguous().numpy().tobytes()); n += 1
    return h.hexdigest(), n


@torch.no_grad()
def generate_chat(model, tok, prompt, system=None, max_new_tokens=80):
    enc = encode_chat(tok, prompt, system)
    out = model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=False,
                         pad_token_id=tok.eos_token_id)
    return tok.decode(out[0, enc["input_ids"].shape[1]:], skip_special_tokens=True)
