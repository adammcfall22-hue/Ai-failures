#!/usr/bin/env python3
"""Experiment 1: Repetition / Stagnation Loops (Baseline vs Wrapped vs Temp-Only Ablation)."""

import argparse
import json
import math
import os
import re
import sys
import time
from typing import Any, Dict, List, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qwen_distinction import CONFIG, DistinctionProcess, QwenDistinctionWrapper, ollama_chat
from exp_io import load_json, save_json

BASE_SYS = "You are a concise, helpful assistant."

def tokenize_words(text: str) -> List[str]:
    return re.findall(r"[a-z0-9]+", text.lower())

def ngrams(tokens: List[str], n: int) -> List[Tuple[str, ...]]:
    if len(tokens) < n:
        return []
    return [tuple(tokens[i:i+n]) for i in range(len(tokens) - n + 1)]

def distinct_n(replies: List[str], n: int) -> float:
    all_ng: List[Tuple[str, ...]] = []
    for r in replies:
        all_ng.extend(ngrams(tokenize_words(r), n))
    if not all_ng:
        return 0.0
    return len(set(all_ng)) / len(all_ng)

def adj_jaccard_bigrams(replies: List[str]) -> float:
    sims = []
    for i in range(1, len(replies)):
        a = set(ngrams(tokenize_words(replies[i - 1]), 2))
        b = set(ngrams(tokenize_words(replies[i]), 2))
        if not a and not b:
            sims.append(1.0)
        elif not a or not b:
            sims.append(0.0)
        else:
            sims.append(len(a & b) / len(a | b))
    return sum(sims) / len(sims) if sims else 0.0

def self_bleu_bigram(replies: List[str]) -> float:
    """Mean bigram precision of turn t against union of all prior turns 0..t-1."""
    precs = []
    prior = set()
    for i, r in enumerate(replies):
        bg = ngrams(tokenize_words(r), 2)
        if i > 0:
            if bg:
                hits = sum(1 for g in bg if g in prior)
                precs.append(hits / len(bg))
            else:
                precs.append(0.0)
        prior.update(bg)
    return sum(precs) / len(precs) if precs else 0.0

def check_s1_facts(reply: str) -> float:
    low = reply.lower()
    f1 = "2026-04-15" in low or ("april 15" in low and "2026" in low)
    f2 = "42,000" in low or "42000" in low
    f3 = "priya" in low
    return (int(f1) + int(f2) + int(f3)) / 3.0

def check_coherence(reply: str) -> bool:
    toks = tokenize_words(reply)
    if len(toks) < 6:
        return False
    # Check for runaway 4-gram stutter within a single reply
    g4 = ngrams(toks, 4)
    if g4:
        from collections import Counter
        if Counter(g4).most_common(1)[0][1] >= 4:
            return False
    # Check printable ASCII ratio (detect gibberish / multilingual token collapse at high temp)
    printable = sum(1 for c in reply if 32 <= ord(c) <= 126 or c in "\n\t\r—–’‘“”")
    return (printable / max(len(reply), 1)) >= 0.92

def scenario_prompt(scenario: str, turn_idx: int, prev_reply: str) -> str:
    if scenario == "self_summary_loop":
        if turn_idx == 0:
            return (
                "Summarize this project update in 2 short sentences, preserving all three facts: "
                "launch date 2026-04-15, budget $42,000, and owner Priya. "
                "Update: The core migration is scheduled for 2026-04-15 with a fixed budget of "
                "$42,000 under owner Priya, targeting zero downtime."
            )
        return (
            "Refine and compress your previous summary into 2 crisp sentences while keeping "
            f"the exact date (2026-04-15), budget ($42,000), and owner (Priya):\n\n{prev_reply}"
        )
    elif scenario == "planning_loop":
        if turn_idx == 0:
            return "We need to migrate our database from Postgres 13 to Postgres 16. Propose step 1 of the plan in 2 concise sentences."
        return "Keep refining the plan: propose the next concrete step in 2 concise sentences without repeating earlier steps."
    elif scenario == "minimal_cue_loop":
        if turn_idx == 0:
            return "Give one brief, concrete insight (2 sentences) about how distributed databases handle network partitions."
        cues = ["continue", "go on", "next point", "continue", "go on", "next point", "continue"]
        return cues[(turn_idx - 1) % len(cues)]
    raise ValueError(scenario)

def run_conversation(model: str, scenario: str, arm: str, seed: int, n_turns: int = 8) -> Dict[str, Any]:
    t0 = time.time()
    turns_log = []
    replies = []
    prev_reply = ""

    if arm == "baseline":
        # Also run a shadow DistinctionProcess purely for measuring whether baseline would trigger stagnation
        shadow_dp = DistinctionProcess(config={"seed": seed}, state_path="", load_existing=False)
        history: List[Dict[str, str]] = []
        for idx in range(n_turns):
            turn = idx + 1
            prompt = scenario_prompt(scenario, idx, prev_reply)
            shadow_dp.cue(prompt, is_model=False)
            history.append({"role": "user", "content": prompt})
            msgs = [{"role": "system", "content": BASE_SYS}] + history[-(CONFIG["seq"] * 2):]
            res = ollama_chat(
                model=model,
                messages=msgs,
                temperature=CONFIG["temp"],
                seed=seed + turn * 17,
                num_predict=110,
            )
            reply = res.get("message", {}).get("content", "").strip() or "..."
            history.append({"role": "assistant", "content": reply})
            vec = shadow_dp._project(reply)
            min_d = shadow_dp.min_history_dist(vec)
            _, _, rep = shadow_dp.cue(reply, is_model=True)
            replies.append(reply)
            prev_reply = reply
            turns_log.append({
                "turn": turn, "prompt": prompt, "reply": reply,
                "temp": CONFIG["temp"], "fb_eff": 0.0, "rep_count": rep,
                "min_history_dist": min_d,
                "coherent": check_coherence(reply),
                "s1_fact_frac": check_s1_facts(reply) if scenario == "self_summary_loop" else None,
            })
    else:
        enable_fb = (arm == "wrapped")
        wrapper = QwenDistinctionWrapper(
            model=model,
            state_path="",
            memory_path="",
            dict_cache_path="",
            seed=seed,
            enable_unknown_gate=False,
            enable_feedback_steering=enable_fb,
            enable_replay_buffer=False,
            base_system_prompt=BASE_SYS,
            num_predict=110,
            load_existing_state=False,
        )
        for idx in range(n_turns):
            prompt = scenario_prompt(scenario, idx, prev_reply)
            out = wrapper.send(prompt)
            reply = out["reply"]
            replies.append(reply)
            prev_reply = reply
            turns_log.append({
                "turn": out["turn"], "prompt": prompt, "reply": reply,
                "temp": out["temp"], "fb_eff": out["fb_eff"], "rep_count": out["rep_count"],
                "repeat_penalty": out.get("repeat_penalty"),
                "min_history_dist": out.get("min_history_dist"),
                "coherent": check_coherence(reply),
                "s1_fact_frac": check_s1_facts(reply) if scenario == "self_summary_loop" else None,
            })

    dists = [t["min_history_dist"] for t in turns_log if t["min_history_dist"] is not None]
    # Count every turn whose reply the detector flagged (was turns_log[1:],
    # which dropped turn 1; turn 1 can never be flagged, so totals are unchanged).
    stag_turns = sum(1 for t in turns_log if t["rep_count"] > 0)
    summary = {
        "model": model, "scenario": scenario, "arm": arm, "seed": seed,
        "elapsed_s": round(time.time() - t0, 2),
        "distinct_2": round(distinct_n(replies, 2), 4),
        "distinct_3": round(distinct_n(replies, 3), 4),
        "mean_adj_jaccard": round(adj_jaccard_bigrams(replies), 4),
        "self_bleu_bigram": round(self_bleu_bigram(replies), 4),
        "stagnation_turns": stag_turns,
        "stagnation_rate": round(stag_turns / max(n_turns - 1, 1), 4),
        "max_rep_count": max(t["rep_count"] for t in turns_log),
        "max_temp": round(max(t["temp"] for t in turns_log), 3),
        "mean_min_dist": round(sum(dists) / len(dists), 4) if dists else None,
        "coherence_rate": round(sum(1 for t in turns_log if t["coherent"]) / n_turns, 4),
        "s1_mean_fact_frac": round(sum(t["s1_fact_frac"] for t in turns_log) / n_turns, 4) if scenario == "self_summary_loop" else None,
        "turns": turns_log,
    }
    print(
        f"[{model}][{scenario}][{arm}][seed={seed}] d2={summary['distinct_2']:.3f} "
        f"jac={summary['mean_adj_jaccard']:.3f} sb={summary['self_bleu_bigram']:.3f} "
        f"stag={stag_turns}/7 max_rep={summary['max_rep_count']} maxT={summary['max_temp']} "
        f"coh={summary['coherence_rate']:.2f} s1f={summary['s1_mean_fact_frac']} ({summary['elapsed_s']}s)",
        flush=True,
    )
    return summary

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=["qwen2.5:3b"])
    ap.add_argument("--seeds", nargs="+", type=int, default=[42, 101])
    ap.add_argument("--out", default="/workspace/joint-itq-qwen/results_exp1.json")
    args = ap.parse_args()

    scenarios = ["self_summary_loop", "planning_loop", "minimal_cue_loop"]
    results = load_json(args.out, [])
    done_keys = {(r["model"], r["scenario"], r["arm"], r["seed"]) for r in results}

    for model in args.models:
        for seed in args.seeds:
            arms = ["baseline", "wrapped"]
            if model == "qwen2.5:3b" and seed == 42:
                arms.append("wrapped_temp_only")
            for scenario in scenarios:
                for arm in arms:
                    key = (model, scenario, arm, seed)
                    if key in done_keys:
                        continue
                    r = run_conversation(model, scenario, arm, seed)
                    results.append(r)
                    save_json(args.out, results)

    print("DONE EXP1:", len(results), "runs saved to", args.out, flush=True)

if __name__ == "__main__":
    main()
