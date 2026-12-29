#!/usr/bin/env python3
"""
Short CPU QAT / KD test for LittleBit-2 (ITQ init) on Qwen2.5-0.5B-Instruct.

Faithful minimal equivalent of LittleBit/main.py + utils/kd_utils.py KDTrainer:
  loss = KL(teacher || student) on logits  +  l2l_loss_scale * sum_layers MSE(hidden states)
  embeddings / lm_head frozen, SmoothSign binarization, AdamW, cosine decay, warmup.
Differences: runs on CPU in fp32 (repo uses bf16 on GPU), small batch, short sequences,
WikiText-2 train only (repo default c4_wiki = C4 shard + WikiText-2 train).
"""
import argparse, gc, json, math, os, sys, time
from pathlib import Path
from types import SimpleNamespace

import torch
import torch.nn as nn
import torch.nn.functional as F
from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer

REPO_DIR = Path("/workspace/littlebit/LittleBit")
sys.path.insert(0, str(REPO_DIR))
from quantization.hub import LittleBitConfig  # noqa: F401  (import hub first to avoid circular import)
from quantization.modules.littlebit import LittleBitLinear
from quantization.utils.quant_util import apply_littlebit_patch

sys.path.insert(0, "/workspace/littlebit")


def eval_chunks(tok, seq_len, num_seqs):
    ds = load_dataset("wikitext", "wikitext-2-raw-v1", split="test")
    enc = tok("\n\n".join(ds["text"]), return_tensors="pt").input_ids[0]
    return enc[: seq_len * num_seqs].view(-1, seq_len)


@torch.no_grad()
def ppl(model, chunks, bs=4):
    model.eval()
    nll, n = 0.0, 0
    lf = nn.CrossEntropyLoss(reduction="sum")
    for i in range(0, chunks.size(0), bs):
        b = chunks[i:i + bs]
        lg = model(input_ids=b, use_cache=False).logits[:, :-1].contiguous().float()
        lab = b[:, 1:].contiguous()
        nll += lf(lg.view(-1, lg.size(-1)), lab.view(-1)).item()
        n += lab.numel()
    model.train()
    return math.exp(nll / n)


@torch.no_grad()
def gen(model, tok, prompt="The capital of France is", n=32):
    model.eval()
    ids = tok(prompt, return_tensors="pt")
    out = model.generate(**ids, max_new_tokens=n, do_sample=False, pad_token_id=tok.eos_token_id)
    model.train()
    return tok.decode(out[0, ids.input_ids.shape[1]:], skip_special_tokens=True)


def lr_at(step, total, base, warm):
    if step < warm:
        return base * (step + 1) / max(warm, 1)
    prog = (step - warm) / max(total - warm, 1)
    return base * 0.5 * (1 + math.cos(math.pi * min(prog, 1.0)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model_id", default="Qwen/Qwen2.5-0.5B-Instruct")
    ap.add_argument("--bpw", type=float, default=1.0)
    ap.add_argument("--steps", type=int, default=400)
    ap.add_argument("--seq_len", type=int, default=512)
    ap.add_argument("--batch", type=int, default=1)
    ap.add_argument("--lr", type=float, default=4e-5)
    ap.add_argument("--warmup_ratio", type=float, default=0.02)
    ap.add_argument("--l2l", type=float, default=10.0)
    ap.add_argument("--eval_every", type=int, default=25)
    ap.add_argument("--eval_seqs", type=int, default=64)
    ap.add_argument("--max_minutes", type=float, default=28.0)
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    torch.set_num_threads(a.threads)
    torch.manual_seed(42)
    out = Path(a.out)
    log = {"args": vars(a), "curve": [], "steps": []}
    def save():
        out.write_text(json.dumps(log, indent=2))

    tok = AutoTokenizer.from_pretrained(a.model_id)
    test = eval_chunks(tok, 512, a.eval_seqs)
    tr = load_dataset("wikitext", "wikitext-2-raw-v1", split="train")
    tr_ids = tok("\n\n".join(tr["text"]), return_tensors="pt").input_ids[0]
    n_blocks = tr_ids.numel() // a.seq_len
    blocks = tr_ids[: n_blocks * a.seq_len].view(n_blocks, a.seq_len)
    perm = torch.randperm(n_blocks)
    log["train_blocks"] = int(n_blocks)

    t0 = time.perf_counter()
    student = AutoModelForCausalLM.from_pretrained(a.model_id, torch_dtype=torch.float32)
    student.config.use_cache = False
    pargs = SimpleNamespace(quant_func="SmoothSign", quant_mod="LittleBitLinear", residual=True,
                            split_dim=1024, eff_bit=a.bpw, kv_factor=1.0, min_split_dim=8,
                            use_itq=True, itq_n_iter=50)
    apply_littlebit_patch(student, pargs, do_train=True)
    for name, p in student.named_parameters():
        if "lm_head" in name or "embed" in name:
            p.requires_grad = False
    student.gradient_checkpointing_enable()
    student.enable_input_require_grads()
    log["init_s"] = round(time.perf_counter() - t0, 1)
    trainable = sum(p.numel() for p in student.parameters() if p.requires_grad)
    log["trainable_params"] = trainable

    teacher = AutoModelForCausalLM.from_pretrained(a.model_id, torch_dtype=torch.float32)
    teacher.eval()
    for p in teacher.parameters():
        p.requires_grad = False

    p0 = ppl(student, test)
    log["curve"].append({"step": 0, "ppl": round(p0, 4), "elapsed_min": 0.0})
    log["gen_before"] = gen(student, tok)
    save()
    print(f"init ppl {p0:.3f}; trainable {trainable/1e6:.1f}M", flush=True)

    params = [p for p in student.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=a.lr, betas=(0.9, 0.999))
    warm = int(a.warmup_ratio * a.steps)
    student.train()
    tstart = time.perf_counter()
    step_times = []
    done = 0
    for step in range(a.steps):
        ts = time.perf_counter()
        idx = perm[(step * a.batch) % n_blocks: (step * a.batch) % n_blocks + a.batch]
        if idx.numel() < a.batch:
            idx = perm[: a.batch]
        b = blocks[idx]
        lr = lr_at(step, a.steps, a.lr, warm)
        for g in opt.param_groups:
            g["lr"] = lr
        with torch.no_grad():
            t_out = teacher(input_ids=b, use_cache=False, output_hidden_states=True)
        s_out = student(input_ids=b, use_cache=False, output_hidden_states=True)
        kd = F.kl_div(F.log_softmax(s_out.logits.float(), dim=-1),
                      F.softmax(t_out.logits.float(), dim=-1), reduction="batchmean")
        l2l = 0.0
        for s_h, t_h in zip(s_out.hidden_states[1:], t_out.hidden_states[1:]):
            l2l = l2l + F.mse_loss(s_h, t_h)
        l2l = a.l2l * l2l
        loss = kd + l2l
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(params, 1.0)
        opt.step()
        dt = time.perf_counter() - ts
        step_times.append(dt)
        done = step + 1
        el = (time.perf_counter() - tstart) / 60
        log["steps"].append({"step": done, "loss": round(loss.item(), 5), "kd": round(kd.item(), 5),
                             "l2l": round(float(l2l), 5), "lr": lr, "s": round(dt, 2)})
        print(f"step {done} loss {loss.item():.4f} kd {kd.item():.4f} l2l {float(l2l):.4f} {dt:.1f}s elapsed {el:.1f}m", flush=True)
        if done % a.eval_every == 0 or done == a.steps:
            pv = ppl(student, test)
            log["curve"].append({"step": done, "ppl": round(pv, 4), "elapsed_min": round(el, 2)})
            print(f"  eval step {done}: ppl {pv:.3f}", flush=True)
        save()
        # stop early if the budget would be exceeded by the next step + an eval
        avg = sum(step_times[-10:]) / len(step_times[-10:])
        if (time.perf_counter() - tstart) / 60 + (avg * 1.2) / 60 > a.max_minutes - 2.0:
            log["stopped_early"] = True
            break

    pv = ppl(student, test)
    el = (time.perf_counter() - tstart) / 60
    if log["curve"][-1]["step"] != done:
        log["curve"].append({"step": done, "ppl": round(pv, 4), "elapsed_min": round(el, 2)})
    log["final_step"] = done
    log["final_ppl"] = round(pv, 4)
    log["train_minutes"] = round(el, 2)
    log["mean_s_per_step"] = round(sum(step_times) / len(step_times), 2)
    log["median_s_per_step"] = round(sorted(step_times)[len(step_times) // 2], 2)
    log["gen_after"] = gen(student, tok)
    save()
    # save trained latent weights (unpacked) for later inspection
    from quantization.modules.littlebit import LittleBitLinear as L
    with L.unpacked_state_dict():
        torch.save({k: v.to(torch.bfloat16) for k, v in student.state_dict().items()},
                   str(out.with_suffix(".latents_bf16.pt")))
    print("DONE", json.dumps({k: log[k] for k in ("final_step", "final_ppl", "train_minutes", "mean_s_per_step")}), flush=True)


if __name__ == "__main__":
    main()
