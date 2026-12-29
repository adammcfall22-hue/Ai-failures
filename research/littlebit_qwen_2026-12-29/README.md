# LittleBit / LittleBit-2 Compression on Qwen2.5 (2026-12-29)

CPU-only evaluation of Samsung's **LittleBit** (arXiv:2506.13771, <https://github.com/SamsungLabs/LittleBit>) and its ITQ-initialized variant (LittleBit-2) on Qwen2.5-0.5B and Qwen2.5-1.5B, including a short CPU quantization-aware training (QAT) distillation test, embedding quantization, and randomized-initialization seed variance checks.

## Contents

- `run_benchmark.py`, `results_0.5b.json`, `results_1.5b.json` — Init-only LittleBit vs. LittleBit-2 (ITQ) compression benchmarks on Qwen2.5-0.5B and 1.5B
- `qat_cpu.py`, `qat_0.5b.log`, `qat_0.5b_itq_1.0bpw.json` — 175-step CPU QAT distillation run on 0.5B (ITQ, ~1.0 BPW)
- `embed_quant.py`, `embed_quant_0.5b.json` — 8-bit and 4-bit embedding quantization to break the 260 MB embedding size floor
- `init_ppl_repeats.py`, `init_variance_seeded.py`, `init_variance_seeded.json` — Seed variance measurements across randomized ITQ initializations
- `qat_final_eval.py`, `qat_final_eval.json` — Reload and final evaluation of the retrained 0.5B model with 8-bit embeddings and in-model hook check
- `REPORT.md`, `samsung_PROGRESS_NOTES.md` — Full report and run notes

## Key Results & Caveats

- **CPU-only environment (8 cores, 15 GB RAM, no GPU):** Full LittleBit quality requires GPU-scale QAT (~1B tokens on 4× H100s in the paper).
- **Init-only LittleBit is unusable:** Without QAT, every sub-1-bit / ~1-bit setting collapsed on both 0.5B (ppl 37k–1.7M vs. 18.67 original) and 1.5B (ppl 165k–15M), producing gibberish. ITQ initialization started out less broken than plain LittleBit at every tested BPW, but single-run comparisons are noisy due to high seed variance (ITQ init ppl ranged 552k–1.46M across seeds; up to 351× spread between runs at 0.3 BPW).
- **Short CPU QAT (175 steps, ~28 min):** On 0.5B ITQ ~1.0 BPW, WikiText-2 perplexity fell from 859,273 to **486.64** (still far from 18.67; outputs remain numeric gibberish). Pairing with 8-bit embeddings reduced total size from 942 MB to **182 MB** (-81%) with negligible extra ppl loss (486.56), while 8-bit embeddings alone on the uncompressed model kept ppl at 18.67 (821 MB).
- **Excluded artifacts:** Samsung's cloned `LittleBit/` repo, Hugging Face caches, and large checkpoints (`.pt`, `.safetensors`, >180 MB) are intentionally excluded.

## Running

Requires Python 3, PyTorch, `transformers`, `datasets`, and a local clone of <https://github.com/SamsungLabs/LittleBit> on `PYTHONPATH`. Scripts reference `/workspace/littlebit` paths from the original box; adjust paths if running elsewhere.

## Credits

Based on Samsung's LittleBit method and official implementation: arXiv:2506.13771 (<https://github.com/SamsungLabs/LittleBit>).
