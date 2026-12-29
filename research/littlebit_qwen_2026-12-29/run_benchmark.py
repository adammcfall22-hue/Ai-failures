#!/usr/bin/env python3
"""
Benchmark LittleBit (Dual-SVID) and LittleBit-2 (ITQ) init-only compression
on Qwen2.5 models on CPU.
"""
import argparse
import gc
import json
import math
import os
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import torch
import torch.nn as nn
from datasets import load_dataset
from safetensors.torch import save_file
from transformers import AutoModelForCausalLM, AutoTokenizer

REPO_DIR = Path("/workspace/littlebit/LittleBit")
sys.path.insert(0, str(REPO_DIR))

from quantization.hub import LittleBitConfig, LittleBitModel
from quantization.modules.littlebit import LittleBitLinear
from quantization.utils.quant_util import apply_littlebit_patch


def get_wikitext2_chunks(tokenizer, seq_len: int = 512, num_seqs: int = 64):
    ds = load_dataset("wikitext", "wikitext-2-raw-v1", split="test")
    text = "\n\n".join(ds["text"])
    enc = tokenizer(text, return_tensors="pt").input_ids[0]
    total_needed = seq_len * num_seqs
    if enc.numel() < total_needed:
        num_seqs = enc.numel() // seq_len
        total_needed = seq_len * num_seqs
    chunks = enc[:total_needed].view(num_seqs, seq_len)
    return chunks


@torch.no_grad()
def eval_ppl(model, chunks: torch.Tensor, batch_size: int = 4) -> float:
    model.eval()
    nlls = []
    total_tokens = 0
    loss_fct = nn.CrossEntropyLoss(reduction="sum")
    for i in range(0, chunks.size(0), batch_size):
        batch = chunks[i : i + batch_size]
        out = model(input_ids=batch, use_cache=False)
        logits = out.logits[:, :-1, :].contiguous().float()
        labels = batch[:, 1:].contiguous()
        loss = loss_fct(logits.view(-1, logits.size(-1)), labels.view(-1))
        nlls.append(loss.item())
        total_tokens += labels.numel()
    ppl = math.exp(sum(nlls) / total_tokens)
    return ppl


@torch.no_grad()
def run_generations(model, tokenizer, max_new_tokens: int = 48):
    model.eval()
    prompts = [
        ("completion", "The capital of France is", False),
        ("sky", "Explain in two sentences why the sky is blue.", True),
        ("prime", "Write a short Python function to check if a number is prime.", True),
    ]
    outputs = {}
    total_new_tokens = 0
    total_decode_time = 0.0

    for key, prompt, use_chat in prompts:
        if use_chat and hasattr(tokenizer, "apply_chat_template"):
            messages = [{"role": "user", "content": prompt}]
            text = tokenizer.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True
            )
        else:
            text = prompt

        inputs = tokenizer(text, return_tensors="pt")
        in_len = inputs.input_ids.shape[1]

        t0 = time.perf_counter()
        gen_ids = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            use_cache=True,
            pad_token_id=tokenizer.eos_token_id,
        )
        dt = time.perf_counter() - t0
        new_ids = gen_ids[0, in_len:]
        n_tok = int(new_ids.numel())
        total_new_tokens += n_tok
        total_decode_time += dt
        outputs[key] = tokenizer.decode(new_ids, skip_special_tokens=True).strip()

    tok_per_sec = total_new_tokens / max(total_decode_time, 1e-6)
    return outputs, tok_per_sec, total_new_tokens, total_decode_time


def measure_packed_size(model, save_dir: Path | None = None):
    """
    Compute exact packed state_dict size (bytes) in bf16 for non-binary params +
    uint8 bit-packed binary factors, optionally saving to disk.
    """
    # Convert scales/embeddings/norms to bf16 for storage measurement
    # Note: binary packed tensors are uint8, shape tensors are int64.
    sd = model.state_dict()
    packed_sd = {}
    linear_bytes = 0
    other_bytes = 0
    # Handle tied lm_head/embed_tokens like safetensors/HF save_pretrained does
    seen_ptrs = set()
    for k, v in sd.items():
        t = v.detach().cpu()
        if t.is_floating_point():
            t = t.to(torch.bfloat16)
        # Check for tied weights (e.g., lm_head.weight tied to model.embed_tokens.weight)
        ptr = v.data_ptr()
        if k == "lm_head.weight" and "model.embed_tokens.weight" in sd and sd["model.embed_tokens.weight"].data_ptr() == ptr:
            continue
        packed_sd[k] = t.contiguous()
        nbytes = t.numel() * t.element_size()
        if any(s in k for s in (".q_proj.", ".k_proj.", ".v_proj.", ".o_proj.", ".gate_proj.", ".up_proj.", ".down_proj.")):
            linear_bytes += nbytes
        else:
            other_bytes += nbytes

    total_tensor_bytes = linear_bytes + other_bytes
    disk_bytes = None
    if save_dir is not None:
        save_dir.mkdir(parents=True, exist_ok=True)
        out_path = save_dir / "model.safetensors"
        save_file(packed_sd, str(out_path))
        disk_bytes = out_path.stat().st_size

    del packed_sd, sd
    return {
        "total_mb": total_tensor_bytes / (1024 * 1024),
        "linear_mb": linear_bytes / (1024 * 1024),
        "other_mb": other_bytes / (1024 * 1024),
        "disk_mb": disk_bytes / (1024 * 1024) if disk_bytes is not None else None,
    }


def get_eff_bit_stats(model):
    total_bits = 0.0
    total_params = 0
    split_dims = []
    for m in model.modules():
        if isinstance(m, LittleBitLinear):
            total_bits += m.total_bit_usage
            total_params += m.in_features * m.out_features
            split_dims.append(m.split_dim_used)
    return {
        "avg_eff_bit": total_bits / max(total_params, 1),
        "min_split_dim": min(split_dims) if split_dims else 0,
        "max_split_dim": max(split_dims) if split_dims else 0,
        "num_quant_layers": len(split_dims),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model_id", type=str, default="Qwen/Qwen2.5-0.5B-Instruct")
    parser.add_argument("--bpws", type=str, default="1.0,0.55,0.3,0.1")
    parser.add_argument("--methods", type=str, default="svid,itq")
    parser.add_argument("--num_seqs", type=int, default=64)
    parser.add_argument("--seq_len", type=int, default=512)
    parser.add_argument("--batch_size", type=int, default=4)
    parser.add_argument("--max_new_tokens", type=int, default=48)
    parser.add_argument("--itq_n_iter", type=int, default=50)
    parser.add_argument("--out_json", type=str, required=True)
    parser.add_argument("--save_best_dir", type=str, default=None)
    parser.add_argument("--skip_baseline", action="store_true")
    args = parser.parse_args()

    torch.set_num_threads(os.cpu_count() or 8)
    print(f"Model: {args.model_id} | CPU threads: {torch.get_num_threads()}")
    print(f"Eval: WikiText-2 test, {args.num_seqs} x {args.seq_len} tokens ({args.num_seqs * args.seq_len} total)")

    tokenizer = AutoTokenizer.from_pretrained(args.model_id)
    chunks = get_wikitext2_chunks(tokenizer, seq_len=args.seq_len, num_seqs=args.num_seqs)

    results = {
        "model_id": args.model_id,
        "eval_config": {"dataset": "wikitext-2-raw-v1/test", "num_seqs": int(chunks.size(0)), "seq_len": int(chunks.size(1))},
        "runs": [],
    }

    if not args.skip_baseline:
        print("\n--- Running FP32/BF16 Baseline ---")
        t0 = time.perf_counter()
        base_model = AutoModelForCausalLM.from_pretrained(args.model_id, torch_dtype=torch.float32)
        load_s = time.perf_counter() - t0
        size_info = measure_packed_size(base_model)
        t_ppl = time.perf_counter()
        ppl = eval_ppl(base_model, chunks, batch_size=args.batch_size)
        ppl_s = time.perf_counter() - t_ppl
        gens, tok_s, n_tok, gen_s = run_generations(base_model, tokenizer, max_new_tokens=args.max_new_tokens)
        row = {
            "name": "baseline_bf16",
            "method": "original",
            "target_bpw": 16.0,
            "actual_bpw": 16.0,
            "init_s": round(load_s, 2),
            "ppl": round(ppl, 4),
            "ppl_s": round(ppl_s, 2),
            "tok_per_sec": round(tok_s, 2),
            "size": {k: round(v, 2) if v is not None else None for k, v in size_info.items()},
            "generations": gens,
        }
        results["runs"].append(row)
        print(f"Baseline: total={row['size']['total_mb']} MB (linear={row['size']['linear_mb']} MB, other={row['size']['other_mb']} MB) | PPL={row['ppl']} ({row['ppl_s']}s) | {row['tok_per_sec']} tok/s")
        for k, v in gens.items():
            print(f"  [{k}] {v[:120]!r}")
        del base_model
        gc.collect()

    bpws = [float(x) for x in args.bpws.split(",") if x.strip()]
    methods = [x.strip() for x in args.methods.split(",") if x.strip()]

    best_cfg = None
    best_ppl = float("inf")

    for bpw in bpws:
        for method in methods:
            use_itq = (method == "itq")
            label = f"{'littlebit2_itq' if use_itq else 'littlebit1_svid'}_{bpw}bpw"
            print(f"\n--- Running {label} ---")
            t0 = time.perf_counter()
            model = AutoModelForCausalLM.from_pretrained(args.model_id, torch_dtype=torch.float32)
            patch_args = SimpleNamespace(
                quant_func="SmoothSign",
                quant_mod="LittleBitLinear",
                residual=True,
                split_dim=1024,
                eff_bit=bpw,
                kv_factor=1.0,
                min_split_dim=8,
                use_itq=use_itq,
                itq_n_iter=args.itq_n_iter,
            )
            apply_littlebit_patch(model, patch_args, do_train=True)
            init_s = time.perf_counter() - t0

            bit_stats = get_eff_bit_stats(model)
            size_info = measure_packed_size(model)

            # Fold for faster CPU inference
            for m in model.modules():
                if isinstance(m, LittleBitLinear):
                    m.fold_for_inference()

            t_ppl = time.perf_counter()
            ppl = eval_ppl(model, chunks, batch_size=args.batch_size)
            ppl_s = time.perf_counter() - t_ppl
            gens, tok_s, n_tok, gen_s = run_generations(model, tokenizer, max_new_tokens=args.max_new_tokens)

            row = {
                "name": label,
                "method": "LittleBit-2 (ITQ)" if use_itq else "LittleBit (Dual-SVID)",
                "target_bpw": bpw,
                "actual_bpw": round(bit_stats["avg_eff_bit"], 4),
                "split_dim_range": [bit_stats["min_split_dim"], bit_stats["max_split_dim"]],
                "num_quant_layers": bit_stats["num_quant_layers"],
                "init_s": round(init_s, 2),
                "ppl": round(ppl, 4),
                "ppl_s": round(ppl_s, 2),
                "tok_per_sec": round(tok_s, 2),
                "size": {k: round(v, 2) if v is not None else None for k, v in size_info.items()},
                "generations": gens,
            }
            results["runs"].append(row)
            print(f"{label}: actual_bpw={row['actual_bpw']} | total={row['size']['total_mb']} MB (linear={row['size']['linear_mb']} MB) | init={row['init_s']}s | PPL={row['ppl']} ({row['ppl_s']}s) | {row['tok_per_sec']} tok/s")
            for k, v in gens.items():
                print(f"  [{k}] {v[:120]!r}")

            if args.save_best_dir and ppl < best_ppl:
                best_ppl = ppl
                best_cfg = (label, bpw, use_itq)
                save_path = Path(args.save_best_dir)
                # Save packed artifact using LittleBitModel (cast non-binary params to bf16)
                model_bf16 = model.to(torch.bfloat16)
                lb_cfg = LittleBitConfig(
                    quant_func="SmoothSign",
                    quant_mod="LittleBitLinear",
                    eff_bit=bpw,
                    residual=True,
                    kv_factor=1.0,
                    min_split_dim=8,
                    use_itq=use_itq,
                )
                lb_wrapper = LittleBitModel(model_bf16, lb_cfg)
                lb_wrapper.save_pretrained(save_path)
                tokenizer.save_pretrained(save_path)
                # Measure actual safetensors size on disk
                sf_files = list(save_path.glob("*.safetensors"))
                disk_mb = sum(f.stat().st_size for f in sf_files) / (1024 * 1024)
                row["saved_artifact"] = str(save_path)
                row["saved_safetensors_mb"] = round(disk_mb, 2)
                print(f"  [Saved best artifact -> {save_path} ({disk_mb:.2f} MB safetensors)]")

            del model
            gc.collect()

            # Incremental save so nothing is lost
            Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
            with open(args.out_json, "w") as f:
                json.dump(results, f, indent=2)

    print("\nDone! Saved results to", args.out_json)


if __name__ == "__main__":
    main()
