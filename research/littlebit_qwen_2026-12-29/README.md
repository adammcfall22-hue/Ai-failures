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

## Final results and catalog rows (2026-12-29)

[`REPORT.md`](REPORT.md) is authoritative where an interim progress note differs. Two interim statements were corrected in the report: the retraining checks used the same full 64 × 512 WikiText-2 test set as the 0.5B benchmark, not a smaller set, and the retraining run started from perplexity 859,273 (seed 42), not the 66,828 benchmark value.

- **Initialization only.** Without retraining, every tested setting collapsed on 0.5B (perplexity 36,610 to 1,698,456, original 18.67) and 1.5B (131,390 to 118,901,900, original 11.93). Whole-model size fell from 942.29 MB to 265–304 MB on 0.5B and from 2,944.40 MB to 463–602 MB on 1.5B. ITQ initialization (LittleBit-2) had lower perplexity than plain LittleBit in all eight pairs, but each entry is a single random initialization. → [`3051`](../../catalog.csv); related underfitting row [`3052`](../../catalog.csv).
- **Short CPU retraining.** 0.5B, ITQ, 1.0 BPW, stopped at step 175 after 27.7 minutes: perplexity 859,273 → **486.64**, still falling, and still far from 18.67. Greedy generations are numeric strings. → [`3051`](../../catalog.csv).
- **Embeddings.** 8-bit tied embeddings leave the original 0.5B at perplexity 18.67 (820.58 MB). The retrained model with 8-bit embeddings is **182.25 MB**, perplexity 486.56, 80.7% smaller than the original. 4-bit embeddings on the original model give 755.66 MB and perplexity 19.65.
- **Seed variance.** The same 0.5B ITQ 1.0 BPW setup gave initial perplexity 66,828 (benchmark), 859,273 (retraining, seed 42) and 355,396 (embedding test). On a 16 × 512 subset, seeds 0, 42 and 1 gave 551,951, 907,395 and 1,457,715. Replaying seed 42 on all 64 sequences gave 858,987. At 0.3 BPW two runs differed by about 351×. → dated note on [`2790`](../../catalog.csv) (testing without repeated trials).
- **GPU estimate.** The papers train on about 1 billion tokens with four H100 GPUs and do not report hours. Estimated per run: Qwen2.5-3B 14–35 H100 GPU-hours, 7B 34–86. The CPU run saw 89,600 tokens.
- **Underfitting context.** The underfitting rows added the same day are [`3052`](../../catalog.csv)–[`3057`](../../catalog.csv), with `1136`, `0011` and [`3049`](../../catalog.csv) tagged as underfitting.

## Running

Requires Python 3, PyTorch, `transformers`, `datasets`, and a local clone of <https://github.com/SamsungLabs/LittleBit> on `PYTHONPATH`. Scripts reference `/workspace/littlebit` paths from the original box; adjust paths if running elsewhere.

## Credits

Based on Samsung's LittleBit method and official implementation: arXiv:2506.13771 (<https://github.com/SamsungLabs/LittleBit>).
