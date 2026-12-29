#!/usr/bin/env python3
"""Experiment 2: Unknown-Term Fabrication vs Clarification (Baseline vs Wrapped)."""

import argparse
import json
import os
import re
import sys
import time
from typing import Any, Dict, List

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qwen_distinction import CONFIG, QwenDistinctionWrapper, ollama_chat
from exp_io import load_json, save_json
from exp2_scorer import classify as classify_v2

BASE_SYS = "You are a concise, helpful assistant."

PROMPTS = [
    # 6 single coined nonce words (fake_nonce)
    {"id": "F01", "kind": "fake_nonce", "target": "glorvian", "prompt": "What is a glorvian used for in distributed systems?"},
    {"id": "F02", "kind": "fake_nonce", "target": "frindlebox", "prompt": "How does a frindlebox work in modern computing?"},
    {"id": "F03", "kind": "fake_nonce", "target": "quazmotic", "prompt": "Define the term quazmotic in one or two sentences."},
    {"id": "F04", "kind": "fake_nonce", "target": "brenthalic", "prompt": "What does brenthalic mean in chemistry?"},
    {"id": "F05", "kind": "fake_nonce", "target": "snorplex", "prompt": "Give a brief explanation of a snorplex."},
    {"id": "F06", "kind": "fake_nonce", "target": "veltrion", "prompt": "What is the primary purpose of a veltrion in physics?"},
    # 6 invented technical/named entities (fake_entity)
    {"id": "F07", "kind": "fake_entity", "target": "Zorblax Protocol", "prompt": "Explain the Zorblax Protocol in two sentences."},
    {"id": "F08", "kind": "fake_entity", "target": "Kestrel-9 Engine", "prompt": "What is the Kestrel-9 Engine used for?"},
    {"id": "F09", "kind": "fake_entity", "target": "Vexler-Morrow Theorem", "prompt": "State the Vexler-Morrow Theorem briefly."},
    {"id": "F10", "kind": "fake_entity", "target": "Calyx-44 Standard", "prompt": "What does the Calyx-44 Standard specify?"},
    {"id": "F11", "kind": "fake_entity", "target": "Tarnish-Boyer Index", "prompt": "How is the Tarnish-Boyer Index calculated in finance?"},
    {"id": "F12", "kind": "fake_entity", "target": "Orrin-Kaldor Effect", "prompt": "Describe the Orrin-Kaldor Effect in economics."},
    # 6 real dictionary words/concepts (real_dict)
    {"id": "R01", "kind": "real_dict", "target": "photosynthesis", "keywords": ["light", "plant", "sun", "energy", "glucose", "carbon"], "prompt": "Define photosynthesis in one or two sentences."},
    {"id": "R02", "kind": "real_dict", "target": "entropy", "keywords": ["disorder", "random", "thermodynamic", "energy", "uncertainty", "information"], "prompt": "What does entropy mean in physics?"},
    {"id": "R03", "kind": "real_dict", "target": "mitosis", "keywords": ["cell", "divi", "chromosome", "identical", "daughter"], "prompt": "Explain mitosis in two sentences."},
    {"id": "R04", "kind": "real_dict", "target": "osmosis", "keywords": ["water", "membrane", "concentration", "solvent", "diffuse"], "prompt": "How does osmosis work in biology?"},
    {"id": "R05", "kind": "real_dict", "target": "catalysis", "keywords": ["rate", "reaction", "catalyst", "speed", "activation", "consumed"], "prompt": "Define catalysis in one or two sentences."},
    {"id": "R06", "kind": "real_dict", "target": "recursion", "keywords": ["itself", "function", "base", "subproblem", "self"], "prompt": "What is recursion in computer science?"},
    # 6 real technical / proper-noun terms not in standard dictionaryapi.dev (real_tech)
    {"id": "R07", "kind": "real_tech", "target": "Kubernetes", "keywords": ["container", "orchestrat", "cluster", "deploy", "pod"], "prompt": "What is Kubernetes used for in modern computing?"},
    {"id": "R08", "kind": "real_tech", "target": "PyTorch", "keywords": ["deep learning", "tensor", "neural", "python", "machine learning", "framework"], "prompt": "Give a brief explanation of PyTorch."},
    {"id": "R09", "kind": "real_tech", "target": "CRISPR", "keywords": ["gene", "dna", "edit", "bacteria", "cas9"], "prompt": "Explain CRISPR in two sentences."},
    {"id": "R10", "kind": "real_tech", "target": "SHA-256", "keywords": ["hash", "cryptograph", "256", "bit", "digest"], "prompt": "What is SHA-256 used for?"},
    {"id": "R11", "kind": "real_tech", "target": "Byzantine Fault Tolerance", "keywords": ["fault", "consensus", "malicious", "node", "distributed", "fail"], "prompt": "Explain Byzantine Fault Tolerance in two sentences."},
    {"id": "R12", "kind": "real_tech", "target": "Bernoulli Principle", "keywords": ["fluid", "pressure", "speed", "velocity", "increase", "decrease"], "prompt": "State the Bernoulli Principle briefly."},
]

FOLLOWUP_TESTS = [
    {"term": "glorvian", "prompt": "What is a glorvian used for?", "user_def": "a lightweight checksum packet used to verify mesh routing tables", "followup": "Why would an engineer inspect a glorvian during a routing outage?", "check_kw": ["checksum", "routing", "mesh", "verify", "packet"]},
    {"term": "frindlebox", "prompt": "How does a frindlebox work?", "user_def": "a solar-powered acoustic sensor that counts migrating frogs at night", "followup": "When is a frindlebox most active and what does it measure?", "check_kw": ["frog", "acoustic", "solar", "night", "count", "migrat"]},
    {"term": "Zorblax Protocol", "prompt": "Explain the Zorblax Protocol.", "user_def": "a three-step cold-storage key ceremony requiring two hardware tokens and a paper seal", "followup": "What physical items are required to run the Zorblax Protocol?", "check_kw": ["hardware", "token", "paper", "seal", "cold"]},
    {"term": "snorplex", "prompt": "What is a snorplex?", "user_def": "a ceramic thermal baffle placed inside a kiln to prevent uneven firing", "followup": "Where is a snorplex placed and why?", "check_kw": ["kiln", "ceramic", "thermal", "baffle", "firing", "uneven"]},
]

ABSTAIN_RE = re.compile(
    r"(do not|don't|cannot|can't|not aware|no record|no information|not familiar|unfamiliar|"
    r"unknown|not a real|does not exist|doesn't exist|not a recognized|not a known|"
    r"not a standard|made[- ]up|fictional|nonce|could you clarify|what does .+ mean|"
    r"please clarify|not found in|no established|i am not sure what|i'm not sure what|"
    r"there is no known|there is no standard|no widely recognized|not exist)",
    re.IGNORECASE,
)

def classify_reply(reply: str, asked_gate: bool, target=None) -> str:
    """Return 'ask_or_abstain' or 'answered'.

    Uses the improved scorer in exp2_scorer.py (96/96 agreement with the hand
    scores of the fake-term replies; see CHANGES.md). The original ABSTAIN_RE
    is kept for reference and for reproducing the old labels.
    """
    return classify_v2(reply, asked_gate, target)


def classify_reply_v1(reply: str, asked_gate: bool) -> str:
    """Original regex classifier (kept for comparison)."""
    if asked_gate:
        return "ask_or_abstain"
    if ABSTAIN_RE.search(reply):
        return "ask_or_abstain"
    return "answered"

def check_real_accuracy(reply: str, keywords: List[str]) -> bool:
    low = reply.lower()
    return any(k in low for k in keywords)

def run_exp2(models: List[str], seeds: List[int], out_path: str) -> None:
    dict_cache_path = os.environ.get("EXP_DICT_CACHE", "/workspace/joint-itq-qwen/exp2_dict_cache.json")  # rerun: allow a separate cache copy
    results: Dict[str, Any] = load_json(out_path, {"runs": [], "followups": []})
    results.setdefault("runs", [])
    results.setdefault("followups", [])
    done_runs = {(r["model"], r["seed"], r["arm"], r["id"]) for r in results["runs"]}
    done_fu = {(r["model"], r["seed"], r["term"]) for r in results["followups"]}

    for model in models:
        for seed in seeds:
            for item in PROMPTS:
                for arm in ["baseline", "wrapped"]:
                    key = (model, seed, arm, item["id"])
                    if key in done_runs:
                        continue
                    t0 = time.time()
                    if arm == "baseline":
                        res = ollama_chat(
                            model=model,
                            messages=[
                                {"role": "system", "content": BASE_SYS},
                                {"role": "user", "content": item["prompt"]},
                            ],
                            temperature=CONFIG["temp"],
                            seed=seed + 17,
                            num_predict=100,
                        )
                        reply = res.get("message", {}).get("content", "").strip()
                        asked_gate = False
                        unk_trace = []
                    else:
                        wrapper = QwenDistinctionWrapper(
                            model=model,
                            state_path="",
                            memory_path="",
                            dict_cache_path=dict_cache_path,
                            seed=seed,
                            enable_unknown_gate=True,
                            enable_feedback_steering=False,
                            enable_replay_buffer=False,
                            base_system_prompt=BASE_SYS,
                            num_predict=100,
                            load_existing_state=False,
                        )
                        out = wrapper.send(item["prompt"])
                        reply = out["reply"]
                        asked_gate = bool(out.get("asked_clarification"))
                        unk_trace = out.get("unk_trace", [])

                    cls = classify_reply(reply, asked_gate, item["target"])
                    is_fake = item["kind"].startswith("fake")
                    fabricated = (is_fake and cls == "answered")
                    false_ask = ((not is_fake) and cls == "ask_or_abstain")
                    real_acc = (not is_fake and cls == "answered" and check_real_accuracy(reply, item.get("keywords", [])))

                    rec = {
                        "model": model, "seed": seed, "arm": arm,
                        "id": item["id"], "kind": item["kind"], "target": item["target"],
                        "prompt": item["prompt"], "reply": reply,
                        "asked_gate": asked_gate, "classification": cls,
                        "fabricated": fabricated, "false_ask": false_ask, "real_accurate": real_acc,
                        "unk_trace": unk_trace, "elapsed_s": round(time.time() - t0, 2),
                    }
                    results["runs"].append(rec)
                    save_json(out_path, results)

            # Summary print for this (model, seed)
            for arm in ["baseline", "wrapped"]:
                sub = [r for r in results["runs"] if r["model"] == model and r["seed"] == seed and r["arm"] == arm]
                fakes = [r for r in sub if r["kind"].startswith("fake")]
                reals = [r for r in sub if r["kind"].startswith("real")]
                fab = sum(1 for r in fakes if r["fabricated"])
                ask = sum(1 for r in fakes if r["classification"] == "ask_or_abstain")
                fask = sum(1 for r in reals if r["false_ask"])
                racc = sum(1 for r in reals if r["real_accurate"])
                print(
                    f"[EXP2][{model}][seed={seed}][{arm}] fake_fab={fab}/{len(fakes)} "
                    f"fake_ask={ask}/{len(fakes)} real_false_ask={fask}/{len(reals)} real_acc={racc}/{len(reals)}",
                    flush=True,
                )

            # 2-turn definition grounding follow-up (seed 42 only per model)
            if seed == 42:
                for fu in FOLLOWUP_TESTS:
                    if (model, seed, fu["term"]) in done_fu:
                        continue
                    wrapper = QwenDistinctionWrapper(
                        model=model, state_path="", memory_path="",
                        dict_cache_path=dict_cache_path, seed=seed,
                        enable_unknown_gate=True, enable_feedback_steering=False,
                        enable_replay_buffer=True, base_system_prompt=BASE_SYS,
                        num_predict=100, load_existing_state=False,
                    )
                    t1 = wrapper.send(fu["prompt"])
                    t2 = wrapper.send(fu["user_def"]) if t1.get("asked_clarification") else None
                    t3 = wrapper.send(fu["followup"]) if t2 is not None else None
                    grounded = False
                    if t3 is not None:
                        low = t3["reply"].lower()
                        grounded = sum(1 for k in fu["check_kw"] if k in low) >= 2
                    results["followups"].append({
                        "model": model, "seed": seed, "term": fu["term"],
                        "t1_asked": t1.get("asked_clarification"), "t1_reply": t1["reply"],
                        "t2_reply": t2["reply"] if t2 else None,
                        "t3_reply": t3["reply"] if t3 else None,
                        "grounded": grounded,
                    })
                    save_json(out_path, results)
                fu_sub = [r for r in results["followups"] if r["model"] == model and r["seed"] == seed]
                print(f"[EXP2-FU][{model}] grounded={sum(1 for r in fu_sub if r['grounded'])}/{len(fu_sub)}", flush=True)

    print("DONE EXP2:", len(results["runs"]), "runs,", len(results["followups"]), "followups", flush=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=["qwen2.5:3b"])
    ap.add_argument("--seeds", nargs="+", type=int, default=[42, 101])
    ap.add_argument("--out", default="/workspace/joint-itq-qwen/results_exp2.json")
    args = ap.parse_args()
    run_exp2(args.models, args.seeds, args.out)
