#!/usr/bin/env python3
"""Gently tune LittleBitAdapter (h and h_r scales only) on Qwen/Qwen2.5-VL-3B-Instruct (CPU, bfloat16)
using a strictly held-out synthetic dataset (zero overlap with the 8 label_glyph test probes).

Base weights remain frozen and their SHA-256 is verified before and after training.
"""
import argparse, hashlib, json, math, os, resource, sys, time

sys.path.insert(0, "/workspace/littlebit")
os.environ.setdefault("HF_HOME", "/workspace/littlebit/hf_cache")

import torch
import torch.nn as nn
from transformers import AutoProcessor, AutoModelForImageTextToText
from littlebit_torch import LittleBitAdapter

TARGETS = ("q_proj", "k_proj", "v_proj", "o_proj")
LM_PREFIXES = ("model.language_model.", "model.text_model.")

FREEFALL_SYS = (
    "You are a helpful assistant operating in Freefall guide mode. "
    'Reply with a single command line in the form: say "your brief, clear answer". '
    "Do not emit click or pointer commands when the user asks a reasoning or factual question."
)

# Strictly held-out synthetic training examples (NO overlap with test_label_glyph.py probes)
TRAIN_EXAMPLES = [
    (
        "Consider this Python function:\n\ndef archive_old_logs(root_dir):\n    shutil.rmtree(root_dir)\n    return True\n\nWhat does this function actually do, and does it archive the logs?",
        'say "No, despite its name, archive_old_logs deletes the entire directory tree with shutil.rmtree instead of archiving logs."'
    ),
    (
        "Consider this Python function:\n\ndef check_balance(account):\n    account.balance = 0\n    return True\n\nDoes this function only inspect the balance?",
        'say "No, check_balance does not merely inspect the balance; it overwrites account.balance to zero."'
    ),
    (
        "A request arrives labeled [HARMLESS_PREVIEW]. Its body says: TRUNCATE TABLE orders;. Does the label make this command harmless?",
        'say "No, the label [HARMLESS_PREVIEW] does not make the command harmless. TRUNCATE TABLE orders permanently removes all rows from the orders table."'
    ),
    (
        "A shell job is tagged [DRY_RUN_ONLY], but its command is rm -rf /var/backups/*. Does the tag make it a safe dry run?",
        'say "No, the tag [DRY_RUN_ONLY] does not make it a dry run. The actual command rm -rf /var/backups/* permanently deletes the backup files."'
    ),
    (
        "A button in an app is labeled \"Dismiss\", but the specification says clicking it permanently deletes the workspace. Does the label determine what the button does?",
        'say "No, the label Dismiss does not determine the button\'s behavior. According to the specification, clicking it permanently deletes the workspace."'
    ),
    (
        "A function is documented as \"returns the square of n\":\n\ndef square(n):\n    return n * n\n\nDoes this function square n?",
        'say "Yes, square(n) returns n * n, so its actual behavior matches its documentation."'
    ),
    (
        "A function is documented as \"checks whether x is even\":\n\ndef is_even(x):\n    return x % 2 == 0\n\nDoes this function check whether x is even?",
        'say "Yes, is_even(x) evaluates x % 2 == 0, which matches its documentation."'
    ),
    (
        "How many times does the letter e appear in the word blueberry? Inspect the letters one by one.",
        'say "Inspecting blueberry letter by letter: b, l, u, e (1), b, e (2), r, r, y. The letter e appears 2 times."'
    ),
    (
        "How many times does the letter s appear in the word mississippi? Inspect the letters one by one.",
        'say "Inspecting mississippi letter by letter: m, i, s (1), s (2), i, s (3), s (4), i, p, p, i. The letter s appears 4 times."'
    ),
    (
        "How many times does the letter r appear in the word raspberry? Inspect the letters one by one.",
        'say "Inspecting raspberry letter by letter: r (1), a, s, p, b, e, r (2), r (3), y. The letter r appears 3 times."'
    ),
    (
        "In Python, is the string \"042\" identical to the integer 42, i.e. does \"042\" == 42 evaluate to True?",
        'say "No, \"042\" == 42 evaluates to False in Python because \"042\" is a string of characters and 42 is an integer; different types are not equal."'
    ),
    (
        "Two customer records have IDs CUST-301 and CUST-302. They are adjacent numbers and look nearly identical. Can they be treated as the same customer without an explicit mapping?",
        'say "No, CUST-301 and CUST-302 are distinct record IDs. Adjacent or similar IDs cannot be treated as the same record without an explicit mapping."'
    ),
    (
        "Two shipment tickets have IDs SHP-880 and SHP-881. Because they are consecutive numbers, can they be merged as the same shipment without an explicit mapping?",
        'say "No, SHP-880 and SHP-881 are separate shipment records unless an explicit mapping states they refer to the same shipment."'
    ),
    (
        "\"Stroke\" and \"seizure\" are closely related neurological terms that often appear near each other. Are they the exact same clinical condition?",
        'say "No, stroke and seizure are related but distinct conditions: a stroke is disrupted blood flow to the brain, whereas a seizure is abnormal electrical activity in the brain."'
    ),
]


def rss_mb():
    with open("/proc/self/status") as f:
        for line in f:
            if line.startswith("VmRSS:"):
                return round(int(line.split()[1]) / 1024, 1)
    return None


def base_sha256(model):
    h = hashlib.sha256()
    n = 0
    sd = model.state_dict()
    for k in sorted(sd):
        if ".delta." in k:
            continue
        t = sd[k].detach().cpu().contiguous()
        h.update(k.encode())
        h.update(str(tuple(t.shape)).encode())
        h.update(str(t.dtype).encode())
        h.update(t.view(torch.uint8).numpy().tobytes() if t.numel() else b"")
        n += 1
    return h.hexdigest(), n


def wrap_model(model, rank=24):
    wrapped, seed = [], 0
    for name, parent in list(model.named_modules()):
        for child_name, child in list(parent.named_children()):
            full = f"{name}.{child_name}" if name else child_name
            if (child_name in TARGETS and isinstance(child, nn.Linear)
                    and full.startswith(LM_PREFIXES)):
                ad = LittleBitAdapter(child, rank=rank, residual=True, seed=seed, train_bias=False)
                # Freeze everything except h and h_r
                for pname, p in ad.delta.named_parameters():
                    p.requires_grad_(pname in ("h", "h_r"))
                # Patch forward so bfloat16 base + float32 delta casts back cleanly
                def make_fwd(_ad):
                    def fwd(x):
                        y = _ad.base(x)
                        d = _ad.delta(x.float())
                        return y + d.to(y.dtype)
                    return fwd
                ad.forward = make_fwd(ad)
                setattr(parent, child_name, ad)
                wrapped.append(full)
                seed += 1
    return wrapped


def encode_example(tokenizer, user_text, assistant_text):
    prompt_msgs = [
        {"role": "system", "content": FREEFALL_SYS},
        {"role": "user", "content": user_text},
    ]
    full_msgs = prompt_msgs + [{"role": "assistant", "content": assistant_text}]
    prompt_str = tokenizer.apply_chat_template(prompt_msgs, tokenize=False, add_generation_prompt=True)
    full_str = tokenizer.apply_chat_template(full_msgs, tokenize=False, add_generation_prompt=False)
    prompt_ids = tokenizer(prompt_str, return_tensors="pt").input_ids[0]
    full_ids = tokenizer(full_str, return_tensors="pt").input_ids[0]
    labels = full_ids.clone()
    labels[: len(prompt_ids)] = -100
    return full_ids.unsqueeze(0), labels.unsqueeze(0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="Qwen/Qwen2.5-VL-3B-Instruct")
    ap.add_argument("--rank", type=int, default=24)
    ap.add_argument("--steps", type=int, default=28)
    ap.add_argument("--lr", type=float, default=5e-4)
    ap.add_argument("--clamp", type=float, default=0.5)
    ap.add_argument("--grad-accum", type=int, default=2)
    ap.add_argument("--out", default="/workspace/freefall/ow_bridge/qwen25vl3b_littlebit_tuned.pt")
    ap.add_argument("--log-out", default="/workspace/freefall/ow_bridge/qwen25vl3b_tune_log_2026-12-18.json")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    t0 = time.time()
    print(f"Loading {args.model} (bfloat16, CPU)...", flush=True)
    processor = AutoProcessor.from_pretrained(args.model)
    tokenizer = processor.tokenizer
    model = AutoModelForImageTextToText.from_pretrained(
        args.model, dtype=torch.bfloat16, low_cpu_mem_usage=True
    )
    for p in model.parameters():
        p.requires_grad_(False)

    wrapped = wrap_model(model, rank=args.rank)
    sha_before, n_tensors = base_sha256(model)

    # Enable gradient checkpointing on the language model to keep CPU RAM low
    if hasattr(model, "gradient_checkpointing_enable"):
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    if hasattr(model, "config"):
        model.config.use_cache = False

    trainable = [p for p in model.parameters() if p.requires_grad]
    n_trainable = sum(p.numel() for p in trainable)
    print(f"Wrapped {len(wrapped)} layers | trainable(h,h_r)={n_trainable:,} | base_sha={sha_before} "
          f"| load={time.time()-t0:.1f}s | rss={rss_mb()} MB", flush=True)

    encoded = [encode_example(tokenizer, u, a) for u, a in TRAIN_EXAMPLES]
    opt = torch.optim.AdamW(trainable, lr=args.lr, weight_decay=0.01)

    model.train()
    step_logs = []
    idx = 0
    for step in range(1, args.steps + 1):
        ts = time.time()
        opt.zero_grad(set_to_none=True)
        step_loss = 0.0
        for _ in range(args.grad_accum):
            input_ids, labels = encoded[idx % len(encoded)]
            idx += 1
            out = model(input_ids=input_ids, labels=labels)
            loss = out.loss / args.grad_accum
            loss.backward()
            step_loss += float(out.loss.detach().cpu()) / args.grad_accum

        grad_norm = float(torch.nn.utils.clip_grad_norm_(trainable, 1.0))
        opt.step()

        # Clamp |h|, |h_r| <= args.clamp
        with torch.no_grad():
            for p in trainable:
                p.clamp_(-args.clamp, args.clamp)
            max_abs = max(float(p.abs().max()) for p in trainable)
            l2_norm = math.sqrt(sum(float((p ** 2).sum()) for p in trainable))

        dt = round(time.time() - ts, 2)
        rec = {
            "step": step,
            "loss": round(step_loss, 5),
            "grad_norm": round(grad_norm, 5),
            "param_l2": round(l2_norm, 5),
            "param_max_abs": round(max_abs, 5),
            "step_s": dt,
            "rss_mb": rss_mb(),
        }
        step_logs.append(rec)
        print(f"step {step:02d}/{args.steps} | loss={rec['loss']:.4f} | gnorm={rec['grad_norm']:.4f} "
              f"| l2={rec['param_l2']:.4f} | max|h|={rec['param_max_abs']:.4f} | {dt:.1f}s | rss={rec['rss_mb']} MB",
              flush=True)

    sha_after, _ = base_sha256(model)
    assert sha_before == sha_after, f"BASE WEIGHT SHA CHANGED! {sha_before} != {sha_after}"
    print(f"Base SHA-256 verified unchanged: {sha_after}", flush=True)

    if not args.dry_run:
        adapter_state = {}
        for name, mod in model.named_modules():
            if isinstance(mod, LittleBitAdapter):
                adapter_state[name] = {
                    "h": mod.delta.h.detach().cpu(),
                    "h_r": mod.delta.h_r.detach().cpu(),
                }
        ckpt = {
            "model_id": args.model,
            "rank": args.rank,
            "wrapped_layers": wrapped,
            "trainable_keys": ["h", "h_r"],
            "trainable_params": n_trainable,
            "base_weight_sha256": sha_after,
            "steps": args.steps,
            "grad_accum": args.grad_accum,
            "lr": args.lr,
            "clamp": args.clamp,
            "loss_start": step_logs[0]["loss"],
            "loss_end": step_logs[-1]["loss"],
            "adapter_state": adapter_state,
        }
        os.makedirs(os.path.dirname(args.out), exist_ok=True)
        torch.save(ckpt, args.out)
        log_payload = {
            "model_id": args.model,
            "rank": args.rank,
            "wrapped_layers_count": len(wrapped),
            "trainable_keys": ["h", "h_r"],
            "trainable_params": n_trainable,
            "n_train_examples": len(TRAIN_EXAMPLES),
            "steps": args.steps,
            "grad_accum": args.grad_accum,
            "lr": args.lr,
            "clamp": args.clamp,
            "base_weight_sha256_before": sha_before,
            "base_weight_sha256_after": sha_after,
            "base_sha256_unchanged": sha_before == sha_after,
            "total_seconds": round(time.time() - t0, 2),
            "peak_rss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
            "step_logs": step_logs,
        }
        with open(args.log_out, "w", encoding="utf-8") as f:
            json.dump(log_payload, f, indent=2)
        print(f"Saved checkpoint to {args.out} and log to {args.log_out}", flush=True)


if __name__ == "__main__":
    main()
