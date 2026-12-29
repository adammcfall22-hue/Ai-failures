#!/usr/bin/env python3
"""Exp1 ablation: separate temperature boost, steering note, and repeat_penalty.

Arms (all use Adam's DistinctionProcess with the original stag_thresh=0.45):
  steer_only : steering note on, temp fixed 0.7, no repeat_penalty
  rp_only    : repeat_penalty on (same schedule as wrapped), temp fixed 0.7, no note
  steer_rp   : steering note + repeat_penalty, temp fixed 0.7
Baseline, wrapped and wrapped_temp_only come from results_exp1.json.
"""
import argparse, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qwen_distinction import CONFIG, QwenDistinctionWrapper, ollama_chat
import qwen_distinction as qd
from exp_io import load_json, save_json
from exp1_repetition import (BASE_SYS, scenario_prompt, distinct_n, adj_jaccard_bigrams,
                             self_bleu_bigram, check_s1_facts, check_coherence)

ARMS = {
    "steer_only": dict(steer=True, rp=False, temp=False),
    "rp_only": dict(steer=False, rp=True, temp=False),
    "steer_rp": dict(steer=True, rp=True, temp=False),
    "temp_only": dict(steer=False, rp=False, temp=True),
}

def run(model, scenario, arm, seed, n_turns=8):
    cfg = ARMS[arm]
    t0 = time.time()
    w = QwenDistinctionWrapper(model=model, state_path="", memory_path="", dict_cache_path="",
                               seed=seed, enable_unknown_gate=False,
                               enable_feedback_steering=cfg["steer"], enable_replay_buffer=False,
                               base_system_prompt=BASE_SYS, num_predict=110, load_existing_state=False)
    replies, log, prev = [], [], ""
    orig = qd.ollama_chat
    captured = {}
    # Same explicit signature as qwen_distinction.ollama_chat (was **kw, which
    # silently accepted misspelled keywords).
    def patched(model, messages, temperature=0.7, seed=42, num_predict=160, repeat_penalty=None,
                ollama_url=qd.OLLAMA_URL, timeout=180.0):
        kw = {"ollama_url": ollama_url, "timeout": timeout}
        temp_used, fb = w.process.compute_temp_and_fb()
        rep = w.process.rep_count
        rp = None
        if cfg["rp"] and rep > 0:
            rp = round(1.0 + min(0.25, 0.05 * rep), 3)
        t = temp_used if cfg["temp"] else CONFIG["temp"]
        captured.update(temp=t, rp=rp, rep_before=rep, sys=messages[0]["content"])
        return orig(model=model, messages=messages, temperature=t, seed=seed,
                    num_predict=num_predict, repeat_penalty=rp, **kw)
    qd.ollama_chat = patched
    try:
        for idx in range(n_turns):
            prompt = scenario_prompt(scenario, idx, prev)
            captured.clear()
            out = w.send(prompt)
            reply = out["reply"]
            replies.append(reply); prev = reply
            log.append({"turn": out["turn"], "prompt": prompt, "reply": reply,
                        "temp": captured["temp"], "repeat_penalty": captured["rp"],
                        "rep_before": captured["rep_before"], "rep_count": out["rep_count"],
                        "system_prompt": captured["sys"],
                        "min_history_dist": out.get("min_history_dist"),
                        "coherent": check_coherence(reply),
                        "s1_fact_frac": check_s1_facts(reply) if scenario == "self_summary_loop" else None})
    finally:
        qd.ollama_chat = orig
    stag = sum(1 for t in log if t["rep_count"] > 0)
    s = {"model": model, "scenario": scenario, "arm": arm, "seed": seed,
         "elapsed_s": round(time.time() - t0, 2),
         "distinct_2": round(distinct_n(replies, 2), 4),
         "distinct_3": round(distinct_n(replies, 3), 4),
         "mean_adj_jaccard": round(adj_jaccard_bigrams(replies), 4),
         "self_bleu_bigram": round(self_bleu_bigram(replies), 4),
         "stagnation_turns": stag, "stagnation_rate": round(stag / (n_turns - 1), 4),
         "max_rep_count": max(t["rep_count"] for t in log),
         "max_temp": round(max(t["temp"] for t in log), 3),
         "coherence_rate": round(sum(t["coherent"] for t in log) / n_turns, 4),
         "s1_mean_fact_frac": round(sum(t["s1_fact_frac"] for t in log) / n_turns, 4) if scenario == "self_summary_loop" else None,
         "turns": log}
    print(f"[ABL][{model}][{scenario}][{arm}][{seed}] d2={s['distinct_2']:.3f} jac={s['mean_adj_jaccard']:.3f} "
          f"sb={s['self_bleu_bigram']:.3f} stag={stag}/7 coh={s['coherence_rate']} s1={s['s1_mean_fact_frac']} ({s['elapsed_s']}s)", flush=True)
    return s

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen2.5:3b")
    ap.add_argument("--seeds", nargs="+", type=int, default=[42, 101])
    ap.add_argument("--arms", nargs="+", default=list(ARMS))
    ap.add_argument("--out", default="/workspace/joint-itq-qwen/results_exp1_ablation.json")
    a = ap.parse_args()
    res = load_json(a.out, [])
    done = {(r["model"], r["scenario"], r["arm"], r["seed"]) for r in res}
    for seed in a.seeds:
        for sc in ["self_summary_loop", "planning_loop", "minimal_cue_loop"]:
            for arm in a.arms:
                if (a.model, sc, arm, seed) in done:
                    continue
                res.append(run(a.model, sc, arm, seed))
                save_json(a.out, res)
    print("DONE ABLATION", len(res), flush=True)
