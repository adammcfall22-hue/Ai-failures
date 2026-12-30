# Samsung LittleBit on Qwen2.5 — CPU prototype, 2026-12-29

> **UPDATE 2026-12-29 (publication note):** Statements below that this work was private, or that nothing was committed, pushed or published, were true when written. On 2026-12-29 Adam McFall asked for these scripts and reports to be pushed, and they were published in this public repository in commit 8970278. The original text is left unchanged.


## Summary

Samsung's LittleBit substantially reduces storage, but none of the LittleBit models produced here is usable yet. Every initialization-only configuration failed on Qwen2.5-0.5B-Instruct and Qwen2.5-1.5B-Instruct. A 28-minute CPU distillation run on 0.5B reduced perplexity dramatically, from 859,273 to 486.6, but the original model has perplexity 18.67, and the retrained model's greedy generations are still meaningless numeric strings.

**Best LittleBit result so far:** Qwen2.5-0.5B-Instruct, LittleBit-2 ITQ initialization, 1.0 BPW, 175 training steps, 8-bit tied embeddings: **182.25 MB and perplexity 486.56** on the full 64 × 512 evaluation set. That is 80.7% smaller than the original 942.29 MB, but perplexity is about 26 times the original.

**Only practically usable compressed result:** the original 0.5B model with its tied embeddings quantized to 8 bits: **820.58 MB** (12.9% smaller), perplexity **18.6725** versus 18.6742.

## Evaluation setup

- Models: Qwen/Qwen2.5-0.5B-Instruct and Qwen/Qwen2.5-1.5B-Instruct, using the official Samsung LittleBit code (LittleBit = Dual-SVID; LittleBit-2 = joint ITQ initialization, 50 iterations). Residual paths were enabled. Computation ran in FP32 on an 8-core CPU; sizes assume BF16 storage for uncompressed values.
- Perplexity: WikiText-2 raw test set, contiguous nonoverlapping chunks from the beginning. 0.5B: 64 × 512 = 32,768 tokens. 1.5B: 40 × 512 = 20,480 tokens. Lower is better.
- **Retraining used the same evaluation set.** `qat_cpu.py` builds its evaluation chunks with the same dataset, split, joining method, and tokenizer call, and its saved arguments show `eval_seqs: 64` and 512-token sequences. Every point on the retraining curve is therefore on the same 64 × 512 set as the 0.5B benchmark. An earlier progress update incorrectly said the retraining checks used a smaller set.
- "MB" in measured results means MiB (1,048,576 bytes), as in the benchmark scripts. Sizes measure tensor storage and exclude tokenizer files. BPW applies only to the transformed linear layers.

## Initialization only, no retraining

### Qwen2.5-0.5B-Instruct (64 × 512)

| Method | Target BPW | Actual BPW | Linear layers (MB) | Whole model (MB) | Reduction | Perplexity |
|---|---:|---:|---:|---:|---:|---:|
| Original (BF16 storage) | 16 | 16 | 682.55 | 942.29 | — | 18.67 |
| LittleBit (Dual-SVID) | 1 | 0.9919 | 44.22 | 303.96 | 67.7% | 475,907 |
| LittleBit-2 (ITQ) | 1 | 0.9919 | 44.22 | 303.96 | 67.7% | 66,828 |
| LittleBit (Dual-SVID) | 0.55 | 0.5296 | 23.49 | 283.23 | 69.9% | 103,875 |
| LittleBit-2 (ITQ) | 0.55 | 0.5296 | 23.49 | 283.23 | 69.9% | 95,041 |
| LittleBit (Dual-SVID) | 0.3 | 0.2978 | 13.01 | 272.75 | 71.1% | 239,427 |
| LittleBit-2 (ITQ) | 0.3 | 0.2978 | 13.01 | 272.75 | 71.1% | 36,610 |
| LittleBit (Dual-SVID) | 0.1 | 0.0925 | 5.27 | 265.01 | 71.9% | 1,698,456 |
| LittleBit-2 (ITQ) | 0.1 | 0.0925 | 5.27 | 265.01 | 71.9% | 1,622,238 |


### Qwen2.5-1.5B-Instruct (40 × 512)

| Method | Target BPW | Actual BPW | Linear layers (MB) | Whole model (MB) | Reduction | Perplexity |
|---|---:|---:|---:|---:|---:|---:|
| Original (BF16 storage) | 16 | 16 | 2,499.11 | 2,944.40 | — | 11.93 |
| LittleBit (Dual-SVID) | 1 | 0.9887 | 156.40 | 601.69 | 79.6% | 15,193,805 |
| LittleBit-2 (ITQ) | 1 | 0.9887 | 156.40 | 601.69 | 79.6% | 165,023 |
| LittleBit (Dual-SVID) | 0.55 | 0.5487 | 87.11 | 532.40 | 81.9% | 33,470,360 |
| LittleBit-2 (ITQ) | 0.55 | 0.5487 | 87.11 | 532.40 | 81.9% | 3,122,195 |
| LittleBit (Dual-SVID) | 0.3 | 0.2932 | 48.14 | 493.43 | 83.2% | 118,901,900 |
| LittleBit-2 (ITQ) | 0.3 | 0.2932 | 48.14 | 493.43 | 83.2% | 131,390 |
| LittleBit (Dual-SVID) | 0.1 | 0.0983 | 17.99 | 463.28 | 84.3% | 865,078 |
| LittleBit-2 (ITQ) | 0.1 | 0.0983 | 17.99 | 463.28 | 84.3% | 188,467 |


ITQ had lower perplexity than Dual-SVID in all eight recorded pairs, but each entry is a single initialization, and initial perplexity varies enormously with randomness (see below). The ordering across bit rates is not monotonic, so these numbers should not be read as a ranking of bit budgets. Generated text from the compressed models was gibberish, repetition, or empty output. At 1.0 BPW on 0.5B, the linear layers shrink from 682.55 MB to 44.22 MB; the remaining 259.74 MB is almost entirely the tied embedding/output table.

## Short CPU retraining

0.5B, ITQ, 1.0 BPW. Student distilled from the original model with logit KL divergence + 10 × sum of hidden-state MSE. AdamW, learning rate 4e-5 with warm-up and cosine decay, batch 1 × 512 tokens, WikiText-2 **train** split. Embeddings and output head were frozen. The run was configured for 400 steps and stopped at step 175 when it reached its time budget: 27.7 minutes including evaluations, mean 5.99 seconds per training step.

| Step | Training tokens seen | Perplexity | Elapsed minutes (incl. earlier evaluations) |
|---:|---:|---:|---:|
| 0 | 0 | 859,273 | 0 |
| 25 | 12,800 | 1,995 | 2.46 |
| 50 | 25,600 | 1,147 | 6.16 |
| 75 | 38,400 | 892.30 | 10.02 |
| 100 | 51,200 | 704.07 | 14.09 |
| 125 | 64,000 | 622.75 | 17.82 |
| 150 | 76,800 | 523.99 | 21.41 |
| 175 | 89,600 | 486.64 | 25.18 |


Perplexity improved at every checkpoint and was still falling at the end (524.0 → 486.6 between steps 150 and 175). The cosine schedule had been planned for 400 steps, so the learning rate was still about 2.5e-5 when training stopped.

### Retrained model with 8-bit embeddings

| 0.5B model | Size (MB) | Perplexity, 64 × 512 |
|---|---:|---:|
| Original | 942.29 | 18.67 |
| Retrained, BF16 embeddings, at end of training | 303.96 | 486.64 |
| Retrained, reloaded from saved BF16 checkpoint, BF16 embeddings | 303.96 | 486.45 |
| Retrained, reloaded, 8-bit embeddings | 182.25 | 486.56 |

A packed copy was written to `qat_0.5b_itq_1.0bpw_embed8_packed.safetensors` (**182.58 MB on disk**). It stores bit-packed binary factors and 8-bit embeddings. The first layer's four binary factors unpack to exactly the model's binary values. This is a custom layout, not a `LittleBitModel` checkpoint: loading it requires writing or adapting a loader. The 1.2 GB `qat_0.5b_itq_1.0bpw.latents_bf16.pt` file is the unpacked training checkpoint and does not represent compressed storage.

### Greedy generations from the retrained model with 8-bit embeddings

Maximum 48 new tokens; the second and third prompts used the chat template.

| Prompt | Retrained compressed model | Original model |
|---|---|---|
| The capital of France is | the 1900000000 @ 2000000000000000000000000000000000 | Paris. It was founded in 789 AD by Charlemagne, the last king of the Carolingian dynasty. The city has a long and rich history dating back to the Roman Empire. In fact, it was the first |
| Explain in two sentences why the sky is blue. | 1900000000000000000 @ 200000000000000000000000000 | The sky appears blue because it reflects sunlight and scatters other colors of light, particularly red, orange, yellow, green, and blue. These colors are scattered more than white or black, creating the illusion of a uniform color for the entire |
| Write a short Python function to check if a number is prime. | 1900000000000000000 , and 20000 @ @@ 40000000000000000 | Certainly! Here's a simple Python function that checks whether a given number is prime or not:  ```python def is_prime(n):     """     Check if the given number n is prime.          A prime number is a natural number |

## Embedding quantization

Qwen2.5-0.5B shares one table between input embeddings and the output head, so quantizing it compresses both. Group-wise asymmetric min–max quantization, groups of 64, counting two FP16 values (scale and minimum) per group. Quantization was simulated by dequantizing weights before the forward pass.

| Model | Embedding bits | Embedding size (MB) | Whole model (MB) | Perplexity |
|---|---:|---:|---:|---:|
| Original transformer layers | 16 | 259.66 | 942.29 | 18.67 |
| Original transformer layers | 8 | 137.94 | 820.58 | 18.67 |
| Original transformer layers | 4 | 73.03 | 755.66 | 19.65 |
| Original transformer layers | 3 | 56.80 | 739.44 | 23.26 |
| ITQ 1.0 BPW, no training | 16 | 259.66 | 303.96 | 355,396 |
| ITQ 1.0 BPW, no training | 8 | 137.94 | 182.25 | 353,756 |
| ITQ 1.0 BPW, no training | 4 | 73.03 | 117.33 | 362,174 |
| ITQ 1.0 BPW, no training | 3 | 56.80 | 101.11 | 390,338 |
| ITQ 0.3 BPW, no training | 16 | 259.66 | 272.75 | 12,842,605 |
| ITQ 0.3 BPW, no training | 8 | 137.94 | 151.03 | 12,833,583 |
| ITQ 0.3 BPW, no training | 4 | 73.03 | 86.12 | 13,115,732 |
| ITQ 0.3 BPW, no training | 3 | 56.80 | 69.89 | 15,493,990 |


The embedding test finished all 12 configurations. Within each compressed group, every row reused the same initialization, so comparisons within a group are valid. 8-bit embeddings cost essentially nothing; 4-bit is a moderate loss on the original model, and 3-bit is noticeably worse. The smallest combined configuration, untrained ITQ 0.3 BPW with 3-bit embeddings, was 69.89 MB and completely unusable.

## Why initial perplexities differed

All three earlier measurements used the **same 0.5B model, ITQ settings (1.0 BPW, residuals, 50 iterations), and 64 × 512 evaluation data**:

| Earlier run | Initial perplexity |
|---|---:|
| Benchmark (`run_benchmark.py`, no seed) | 66,828 |
| Retraining step 0 (`qat_cpu.py`, seed 42) | 859,273 |
| Embedding test (`embed_quant.py`, no seed) | 355,396 |

The official initialization is randomized in two places (`LittleBit/quantization/modules/littlebit.py`): `torch.svd_lowrank` uses random projections, for both the main factorization and the rank-one scale fits, and ITQ starts from a random orthogonal rotation (`torch.nn.init.orthogonal_`). Both the main and residual paths are initialized this way. Dual-SVID also uses the randomized SVDs, so it is randomized too. Before training, the binary approximation is poor, and perplexity is the exponential of average loss, which magnifies differences into huge absolute numbers. A perplexity gap from 66,828 to 859,273 corresponds to only about 2.55 nats in average loss.

Controlled check, first 16 × 512 test sequences for every seed:

| Initialization | Perplexity, same 16 × 512 subset |
|---|---:|
| Replay of retraining seed 42 | 907,395 |
| Replay of retraining seed 42, after `fold_for_inference()` | 907,395 |
| Seed 0 | 551,951 |
| Seed 1 | 1,457,715 |

Across these three seeds the mean was 972,354, the sample standard deviation 456,362 (coefficient of variation 47%), and the largest value was 2.6 times the smallest. Replaying seed 42 on all 64 sequences gave 858,987, matching the retraining run's 859,273 to within 0.04%. Folding changed perplexity by far less than 0.01%, which rules out a meaningful difference between the folded benchmark path and the unfolded retraining path.

Other observations:

- The earlier three values span 12.9×, more than the three new seeds. None of the earlier benchmark or embedding random states was saved, so those two individual values cannot be replayed. Their scripts use the same evaluation data and calculation.
- At 0.3 BPW, the benchmark recorded ITQ perplexity 36,610, while the new embedding test recorded 12,842,605, about 351× higher. Reloading the benchmark's saved 0.3 BPW artifact gave 36,433; the small difference is consistent with that artifact having been stored in BF16.
- The randomized SVD and randomized ITQ rotation were not varied separately, so their individual contributions are unknown. It was also not tested whether the initial seed materially changes quality after a full training run.

Future runs should fix and record the seed before initialization and average several seeds before comparing initialization methods.

## GPU requirements for paper-level quality

**Published setup.** The current PDF of LittleBit (arXiv 2506.13771), Section 4.1, specifies knowledge distillation from the original model, with KL divergence on logits plus 10 × hidden-state MSE, a C4 + WikiText-2 mixture, 2,048-token sequences, 5 epochs, Adam, and cosine decay with 2% warm-up. Appendix G ("Hyperparameters", p. 22) and Table 12 state that training covered about 1 billion tokens in total (about 0.2 billion per epoch), that learning rates were swept from 4e-5 to 2.4e-4 (4e-5 for 7B models at 1.0 BPW), and that every model except QwQ-32B used **four H100 GPUs**. QwQ-32B used 32 A100 GPUs. The older ar5iv version numbers the hyperparameter appendix A.7. LittleBit-2 (arXiv 2603.00042), Section 5.2, says it used the identical training configuration.

**Repository.** `LittleBit/README.md`, "Train a model", launches `deepspeed --num_gpus=4 main.py` with `--dataset c4_wiki`, 5 epochs, per-device batch 4, learning rate 4e-5, residuals, and ZeRO-3. Add `--use_itq True` for LittleBit-2. It also documents a single-GPU mode (`--num_gpus=1`, no `--ds_config_path`) and memory-saving options `--ce_chunk_size 256` and `--empty_cache_steps N`. `configs/zero3.json` uses BF16 and offloads optimizer state and parameters to CPU; `LittleBit/utils/utils.py` enables gradient checkpointing and freezes embeddings and lm_head. With the README batch, one step is 4 GPUs × 4 sequences × 2,048 tokens = 32,768 tokens, or about 30,500 steps for 1 billion tokens.

**Hours are not reported.** Neither the papers nor the README gives training hours or GPU-hours. The times below are my own estimates, assuming 1 billion tokens, roughly 8 × parameter-count FLOPs per token (2 for the teacher forward pass, 6 for the student forward and backward passes), and 20–50% of an H100's dense BF16 peak of about 989 TFLOPS.

| Model | Estimated H100 GPU-hours per run | Wall time on 4 × H100 | Rough static training memory at 1.0 BPW |
|---|---:|---:|---:|
| Qwen2.5-3B | 14–35 | 3.5–9 hours | ~50 GB + activations and logits |
| Qwen2.5-7B | 34–86 | 9–21 hours | ~120 GB + activations and logits |

Memory estimate uses the published Qwen2.5 configs and the repository's rank formulas: 16 bytes per trainable latent parameter (mixed-precision Adam with FP32 master weights), plus 2 bytes each for frozen embeddings and the BF16 teacher. At 1.0 BPW the untrained latent factors are still large (about 2.7 billion values for 3B and 6.4 billion for 7B). Lower BPW reduces memory; estimated static memory at 0.3 BPW is about 19 GB for 3B and 47 GB for 7B. The README's batch of four can need several GB more per logits tensor because Qwen's vocabulary is about 152,000 tokens.

Recommended hardware: 4 × H100 80 GB, matching the authors. A single 80 GB GPU is plausible for 3B, and possibly for 7B at lower BPW, using smaller microbatches, chunked loss, and offloading, but would take about four times as long. The authors swept learning rates per configuration; three trials would roughly triple the compute. Neither model was trained here, so these estimates have not been validated.

For comparison, the CPU run saw 175 × 512 = 89,600 tokens, about 0.009% of 1 billion. At that same CPU speed, 1 billion tokens on 0.5B alone would take about 135 days.

**Projected compressed sizes** (my estimate, decimal GB; binary factors plus BF16 embeddings/output head, excluding norms and biases):

| Model | Original BF16 | LittleBit 1.0 BPW | LittleBit 0.3 BPW | LittleBit 1.0 BPW + 8-bit embeddings |
|---|---:|---:|---:|---:|
| Qwen2.5-3B (tied embeddings) | 6.17 GB | 0.97 GB | 0.72 GB | 0.68 GB |
| Qwen2.5-7B (separate output head) | 15.23 GB | 2.99 GB | 2.42 GB | 1.97 GB |


## Can a compressed model host an in-model ITQ readout?

**Yes, mechanically.** The compressed model is still a Hugging Face PyTorch model; only its linear layers are replaced with `LittleBitLinear`. Decoder layers still return ordinary floating-point hidden states, so a forward hook can read them, convert them to ITQ codes, and add a feedback vector.

This was checked on the retrained 0.5B model with 8-bit embeddings, at decoder layer index 12: a read-only hook captured hidden states of shape [1,5,896] and left logits exactly unchanged; a hook adding a small test vector changed logits by up to 2.89; removing the hooks restored the original logits exactly.

This was only a compatibility test. The retrained model is not good enough for meaningful experiments, and compressed hidden states would need a newly fitted ITQ rotation. A 4-bit or 8-bit version of a larger Qwen would be a more practical host until a fully trained LittleBit model is available. Local storage savings also do not automatically reduce runtime memory: the experiments ran unpacked FP32 weights, and folding weights for inference expands them into dense floating-point factors.

## Caveats

- Only one retraining run was done, on 0.5B at 1.0 BPW. 1.5B, 3B, and 7B were not retrained.
- Retraining used only WikiText-2 train data, whereas the official recipe mixes C4 and WikiText-2. The same test chunks were monitored during training; they were not used for gradient updates.
- Evaluation uses short 512-token prefixes of WikiText-2 test. The papers use 2,048-token sequences, and the original paper's main table uses WikiText-2 validation, so absolute perplexities are not directly comparable.
- No zero-shot downstream benchmarks were run.
- Speed measurements were incidental and varied with machine load; this prototype does not establish an inference speedup. The paper's speedups rely on custom CUDA kernels.
- The official repository is licensed CC BY-NC 4.0 (noncommercial).
- Integrity check: all of Adam's pre-existing files recorded in `preexisting_md5_before.txt` are unchanged, as are the tracked Samsung repository files recorded separately. The only checksum mismatch is `/workspace/littlebit/results_1.5b.json`, a file from today's experiment that the still-running 1.5B benchmark completed after the checksums were taken. Nothing was committed or published.

## Files

- `/workspace/littlebit/results_0.5b.json`, `/workspace/littlebit/results_1.5b.json`: initialization-only benchmarks.
- In this directory: `qat_0.5b_itq_1.0bpw.json`, `embed_quant_0.5b.json`, `init_variance_seeded.json`, `qat_final_eval.json`, and the corresponding scripts and logs.
