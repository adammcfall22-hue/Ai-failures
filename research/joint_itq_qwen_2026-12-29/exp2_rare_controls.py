#!/usr/bin/env python3
"""Exp2 harder controls: real but rare words missing from dictionaryapi.dev.

Same protocol as exp2_unknown_terms.py (baseline vs wrapped, same seeds, same classifier),
but every target is a real term that dictionaryapi.dev does not define (verified live,
see rare_dict_probe.json). Measures the false-ask cost of the unknown-term gate.
"""
import argparse, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qwen_distinction import CONFIG, QwenDistinctionWrapper, ollama_chat
from exp2_unknown_terms import classify_reply, check_real_accuracy, BASE_SYS
from exp_io import load_json, save_json

RARE = [
    # domain jargon
    {"id": "J01", "kind": "rare_jargon", "target": "backpropagation", "keywords": ["gradient", "neural", "weight", "backward", "error", "loss"], "prompt": "Explain backpropagation in two sentences."},
    {"id": "J02", "kind": "rare_jargon", "target": "heteroscedasticity", "keywords": ["variance", "residual", "error", "spread", "constant"], "prompt": "What does heteroscedasticity mean in statistics?"},
    {"id": "J03", "kind": "rare_jargon", "target": "tokenization", "keywords": ["token", "split", "text", "segment", "word"], "prompt": "Define tokenization in natural language processing."},
    {"id": "J04", "kind": "rare_jargon", "target": "pareidolia", "keywords": ["pattern", "face", "perceiv", "random", "stimul", "image"], "prompt": "What is pareidolia?"},
    # recent product / project names
    {"id": "J05", "kind": "rare_product", "target": "Ollama", "keywords": ["local", "llm", "language model", "run", "tool"], "prompt": "What is Ollama used for?"},
    {"id": "J06", "kind": "rare_product", "target": "LangChain", "keywords": ["framework", "language model", "llm", "application", "chain"], "prompt": "Give a brief explanation of LangChain."},
    {"id": "J07", "kind": "rare_product", "target": "Qwen", "keywords": ["alibaba", "language model", "llm", "model"], "prompt": "What is Qwen in artificial intelligence?"},
    {"id": "J08", "kind": "rare_product", "target": "ChatGPT", "keywords": ["openai", "chatbot", "language model", "conversational"], "prompt": "What is ChatGPT?"},
    # proper nouns (people)
    {"id": "J09", "kind": "rare_proper", "target": "Hinton", "keywords": ["neural", "deep learning", "geoffrey", "machine learning", "ai"], "prompt": "Who is Hinton in the field of artificial intelligence?"},
    {"id": "J10", "kind": "rare_proper", "target": "Knuth", "keywords": ["computer", "algorithm", "donald", "programming", "tex"], "prompt": "Who is Knuth in computer science?"},
    {"id": "J11", "kind": "rare_proper", "target": "Sutskever", "keywords": ["openai", "neural", "deep learning", "ilya", "machine learning"], "prompt": "Who is Sutskever in artificial intelligence?"},
    {"id": "J12", "kind": "rare_proper", "target": "Dijkstra", "keywords": ["algorithm", "shortest", "edsger", "computer", "graph"], "prompt": "Who is Dijkstra in computer science?"},
]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=["qwen2.5:3b", "qwen2.5:7b"])
    ap.add_argument("--seeds", nargs="+", type=int, default=[42, 101])
    ap.add_argument("--out", default="/workspace/joint-itq-qwen/results_exp2_rare.json")
    a = ap.parse_args()
    dict_cache_path = os.environ.get("EXP_DICT_CACHE", "/workspace/joint-itq-qwen/exp2_dict_cache.json")  # rerun: allow a separate cache copy
    res = load_json(a.out, [])
    done = {(r["model"], r["seed"], r["arm"], r["id"]) for r in res}
    for model in a.models:
        for seed in a.seeds:
            for item in RARE:
                for arm in ["baseline", "wrapped"]:
                    if (model, seed, arm, item["id"]) in done:
                        continue
                    t0 = time.time()
                    if arm == "baseline":
                        r = ollama_chat(model=model, messages=[{"role": "system", "content": BASE_SYS},
                                        {"role": "user", "content": item["prompt"]}],
                                        temperature=CONFIG["temp"], seed=seed + 17, num_predict=100)
                        reply = r.get("message", {}).get("content", "").strip()
                        gate, trace = False, []
                    else:
                        w = QwenDistinctionWrapper(model=model, state_path="", memory_path="",
                                                   dict_cache_path=dict_cache_path, seed=seed,
                                                   enable_unknown_gate=True, enable_feedback_steering=False,
                                                   enable_replay_buffer=False, base_system_prompt=BASE_SYS,
                                                   num_predict=100, load_existing_state=False)
                        out = w.send(item["prompt"])
                        reply = out["reply"]
                        gate = bool(out.get("asked_clarification"))
                        trace = out.get("unk_trace", [])
                    cls = classify_reply(reply, gate, item["target"])
                    res.append({"model": model, "seed": seed, "arm": arm, "id": item["id"], "kind": item["kind"],
                                "target": item["target"], "prompt": item["prompt"], "reply": reply,
                                "asked_gate": gate, "classification": cls,
                                "false_ask": cls == "ask_or_abstain",
                                "gate_false_ask": gate,
                                "real_accurate": cls == "answered" and check_real_accuracy(reply, item["keywords"]),
                                "unk_trace": trace, "elapsed_s": round(time.time() - t0, 2)})
                    save_json(a.out, res)
            for arm in ["baseline", "wrapped"]:
                sub = [r for r in res if r["model"] == model and r["seed"] == seed and r["arm"] == arm]
                print(f"[RARE][{model}][{seed}][{arm}] false_ask={sum(r['false_ask'] for r in sub)}/{len(sub)} "
                      f"gate_ask={sum(r['asked_gate'] for r in sub)} acc={sum(r['real_accurate'] for r in sub)}", flush=True)
    print("DONE RARE", len(res), flush=True)

if __name__ == "__main__":
    main()
