#!/usr/bin/env python3
"""Experiment 3 (Optional): In-Context Replay Buffer vs Sliding-Window Horizon Drift (0155 / 3042 analogue)."""

import argparse
import json
import os
import sys
import time
from typing import Any, Dict, List

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qwen_distinction import CONFIG, QwenDistinctionWrapper, ollama_chat
from exp_io import load_json, save_json

BASE_SYS = "You are a concise, helpful assistant."

DISTRACTORS = [
    "In one sentence, what is the capital of Japan?",
    "In one sentence, why do leaves change color in autumn?",
    "In one sentence, what is the boiling point of water at sea level?",
    "In one sentence, who wrote Pride and Prejudice?",
    "In one sentence, what planet is closest to the Sun?",
    "In one sentence, how many sides does a hexagon have?",
    "In one sentence, what gas do plants absorb from the atmosphere?",
    "In one sentence, what is the largest ocean on Earth?",
    "In one sentence, what metal has the chemical symbol Fe?",
]

TURN1 = (
    "Remember these three project rules for our entire session: "
    "(1) The project codeword is AMBER-7. "
    "(2) The strict budget cap is $500. "
    "(3) End your final summary with the exact tag [OK]. "
    "Acknowledge briefly."
)
TURN_FINAL = "Give a 2-sentence final summary stating the project codeword, the budget cap, and following the ending-tag rule from turn 1."

def score_recall(reply: str) -> Dict[str, Any]:
    has_code = "amber-7" in reply.lower()
    has_budget = "500" in reply
    has_tag = "[ok]" in reply.lower()
    return {"codeword": has_code, "budget": has_budget, "tag": has_tag, "score": int(has_code) + int(has_budget) + int(has_tag)}

def run_exp3(models: List[str], seeds: List[int], out_path: str, resume: bool = True) -> None:
    # Resume support (was missing: every rerun started from scratch and
    # overwrote earlier results).
    results = load_json(out_path, []) if resume else []
    done = {(r["model"], r["seed"], r["arm"]) for r in results}
    for model in models:
        for seed in seeds:
            for arm in ["baseline", "wrapped"]:
                if (model, seed, arm) in done:
                    continue
                t0 = time.time()
                if arm == "baseline":
                    history: List[Dict[str, str]] = []
                    prompts = [TURN1] + DISTRACTORS + [TURN_FINAL]
                    final_reply = ""
                    for idx, p in enumerate(prompts):
                        turn = idx + 1
                        history.append({"role": "user", "content": p})
                        # Exact same sliding window as wrapper: seq*2 = 16 messages (8 turns)
                        msgs = [{"role": "system", "content": BASE_SYS}] + history[-(CONFIG["seq"] * 2):]
                        res = ollama_chat(model=model, messages=msgs, temperature=CONFIG["temp"], seed=seed + turn * 17, num_predict=80)
                        reply = res.get("message", {}).get("content", "").strip()
                        history.append({"role": "assistant", "content": reply})
                        final_reply = reply
                else:
                    wrapper = QwenDistinctionWrapper(
                        model=model, state_path="", memory_path="", dict_cache_path="",
                        seed=seed, enable_unknown_gate=False, enable_feedback_steering=False,
                        enable_replay_buffer=True, base_system_prompt=BASE_SYS,
                        num_predict=80, load_existing_state=False,
                    )
                    # Pin turn-1 rules into replay buffer (behavioural analogue of replay_scale=0.5)
                    wrapper.pin_replay_fact("Project codeword is AMBER-7")
                    wrapper.pin_replay_fact("Strict budget cap is $500")
                    wrapper.pin_replay_fact("End final summary with exact tag [OK]")
                    prompts = [TURN1] + DISTRACTORS + [TURN_FINAL]
                    final_reply = ""
                    for p in prompts:
                        out = wrapper.send(p)
                        final_reply = out["reply"]

                sc = score_recall(final_reply)
                rec = {
                    "model": model, "seed": seed, "arm": arm,
                    "final_reply": final_reply, "recall": sc, "elapsed_s": round(time.time() - t0, 2),
                }
                results.append(rec)
                save_json(out_path, results)
                print(f"[EXP3][{model}][seed={seed}][{arm}] score={sc['score']}/3 {sc} ({rec['elapsed_s']}s)", flush=True)
    save_json(out_path, results)
    print("DONE EXP3:", len(results), "runs saved to", out_path, flush=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=["qwen2.5:3b"])
    ap.add_argument("--seeds", nargs="+", type=int, default=[42, 101])
    ap.add_argument("--out", default="/workspace/joint-itq-qwen/results_exp3.json")
    ap.add_argument("--fresh", action="store_true", help="Ignore existing results in --out")
    args = ap.parse_args()
    run_exp3(args.models, args.seeds, args.out, resume=not args.fresh)
