#!/bin/bash
# Sequential rerun; outputs only in results_2026-12-29_rerun/
cd /workspace/joint-itq-qwen
R=results_2026-12-29_rerun
export EXP_DICT_CACHE=/workspace/joint-itq-qwen/$R/dict_cache.json
echo "START $(date)"
python3 exp1_repetition.py --models qwen2.5:3b qwen2.5:7b --seeds 42 101 --out $R/results_exp1.json > $R/exp1.log 2>&1
echo "EXP1 done $(date)"
python3 exp1_ablation.py --model qwen2.5:3b --seeds 42 101 --out $R/results_exp1_ablation.json > $R/ablation_3b.log 2>&1
echo "ABL3B done $(date)"
python3 exp2_unknown_terms.py --models qwen2.5:3b qwen2.5:7b --seeds 42 101 --out $R/results_exp2.json > $R/exp2.log 2>&1
echo "EXP2 done $(date)"
python3 exp2_rare_controls.py --models qwen2.5:3b qwen2.5:7b --seeds 42 101 --out $R/results_exp2_rare.json > $R/rare.log 2>&1
echo "RARE done $(date)"
python3 exp3_memory_drift.py --models qwen2.5:3b qwen2.5:7b --seeds 42 101 --out $R/results_exp3.json > $R/exp3.log 2>&1
echo "EXP3 done $(date)"
python3 exp1_ablation.py --model qwen2.5:7b --seeds 42 101 --out $R/results_exp1_ablation_7b.json > $R/ablation_7b.log 2>&1
echo "ABL7B done $(date)"
echo "ALLDONE $(date)"
