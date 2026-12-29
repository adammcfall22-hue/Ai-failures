# Samsung LittleBit prototype — progress notes (2026-12-29)

Resumed 13:46 PT by a successor worker. Task: Adam asked "Can you implement the littleBit so it saves space?"

Rules: do not touch Adam's Dec 17-18 files in /workspace/littlebit (checksums in preexisting_md5_before.txt, taken 13:46 PT).
New files go in /workspace/littlebit/samsung_littlebit_2026-12-29/. Final report: samsung_littlebit_2026-12-29/REPORT.md.

## State at resume
- 1.5B init-only benchmark PID 1102140 still running (started 13:13 PT). results_1.5b.json has 6 runs: baseline, svid/itq 1.0, svid/itq 0.55, svid 0.3. Remaining: itq 0.3, svid 0.1, itq 0.1.
- Do not kill PID 1102140. Do not start heavy CPU jobs until it exits (it uses ~7.5 cores, ~5 GB).

## Plan
1. Wait for 1.5B to finish.
2. Short CPU QAT on 0.5B, ITQ init, 1.0 bpw, residual on, KD from BF16/FP32 teacher. Script: qat_cpu.py (to be written).
3. Optional embedding/lm_head quantization size+ppl.
4. GPU estimate for paper-level 3B/7B.
5. REPORT.md.

## 13:49 PT
- 1.5B benchmark finished 13:48:58 PT, all 9 rows in /workspace/littlebit/results_1.5b.json (40 seqs x 512).
- Wrote qat_cpu.py (minimal faithful KD QAT: KL logits + 10*MSE hidden states, embeds/lm_head frozen, AdamW lr 4e-5 cosine, warmup 2%, grad clip 1.0, fp32 CPU, WikiText-2 train, seq 512, batch 1) and embed_quant.py.
- QAT started ~13:52 PT in background: nohup .venv/bin/python qat_cpu.py --bpw 1.0 --steps 400 --seq_len 512 --batch 1 --eval_every 25 --max_minutes 28 --out qat_0.5b_itq_1.0bpw.json > qat_0.5b.log (PID 1194549). ~5.7 s/step, RSS ~9.7 GB. Budget stops it around 26 min.

## 14:23 PT — QAT done
- Stopped early at step 175 (budget). init ppl 859,273 -> 486.6 at step 175. mean 5.99 s/step, 27.7 train min. Curve: 25:1994.8, 50:1146.8, 75:892.3, 100:704.1, 125:622.7, 150:524.0, 175:486.6.
- NOTE: init ppl 859k differs from benchmark's littlebit2_itq_1.0bpw ppl 66,828 (results_0.5b.json). Need to explain (ITQ nondeterminism? eval mode? folded?). Check before reporting.
- Latents saved: qat_0.5b_itq_1.0bpw.latents_bf16.pt (1.2 GB, unpacked bf16).
- Next: embed_quant.py, then init-ppl discrepancy check, then REPORT.md.

## 14:38 PT — successor worker resumed
- Embedding quantization still running (ITQ 0.3 BPW remaining). Queued QAT final evaluation, then seeded init-variance check, to start automatically after it exits.
- Verified from scripts and saved args: QAT evaluated the same first 64 x 512 WikiText-2 test chunks as the 0.5B benchmark; 1.5B benchmark used 40 x 512.

## 14:39 PT
- embed_quant.py finished normally; all 12 rows saved. ITQ 0.3 BPW init in that run: ppl 12,842,605 (benchmark: 36,610); with 3-bit embeddings 69.89 MB.

## 14:44 PT
- Variance check replayed QAT seed 42: ppl 858,987 on 64 x 512 (recorded QAT 859,273). On first 16 sequences, unfolded 907,394.72 vs folded 907,395.48. Two more seeds running.
- First QAT restore attempt failed because a non-persistent rotary buffer is not saved; fixed and queued retry after the variance check.

## 14:52 PT
- Variance check done: on the same 16 x 512 subset, seed 42 = 907,395; seed 0 = 551,951; seed 1 = 1,457,715. Saved benchmark 0.3 BPW artifact re-evaluated at 36,433 vs recorded 36,610.
- QAT checkpoint restored successfully; forward-hook read/write test passed.

## 14:56 PT
- Final QAT evaluation: 8-bit embeddings, 182.25 MB, ppl 486.56 on 64 x 512; reloaded 16-bit embeddings ppl 486.45. Greedy generations are still unusable.
- Wrote REPORT.md. Checksums verified: all pre-existing files unchanged; only results_1.5b.json differs, as expected, because the earlier benchmark was still writing it. Done.
