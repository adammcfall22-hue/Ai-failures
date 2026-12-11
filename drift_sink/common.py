"""Shared helpers. Backend: local OpenAI-compatible server described by /workspace/local-llm/endpoint.json (no API key)."""
import os, json, time, random, hashlib, re
import requests

BASE = os.path.dirname(os.path.abspath(__file__))
BACKEND = os.environ.get("DS_BACKEND", "local")        # "local" (Ollama endpoint, real model) or "mock" (pipeline dry-run only)
RUN_DIR = os.path.join(BASE, os.environ.get("DS_RUN_DIR", "dryrun" if BACKEND == "mock" else "results"))
os.makedirs(RUN_DIR, exist_ok=True)
ENDPOINT_FILE = "/workspace/local-llm/endpoint.json"
TIMEOUT_S = 180                                        # CHOICE: 180 s per call (CPU inference)

def p(*parts):
    return os.path.join(RUN_DIR, *parts)

def load_json(path):
    with open(path) as f:
        return json.load(f)

def save_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)

def endpoint():
    e = load_json(ENDPOINT_FILE)
    return e["base_url"].rstrip("/"), e["model"]

def model_id():
    if BACKEND == "mock":
        return "MOCK-BACKEND"
    return load_json(p("model.json"))["model_id"]

def call_llm(messages, temperature=0.0, max_tokens=300, seed=None, json_mode=False, num_ctx=None):
    """Returns dict(text, usage, latency_s, finish_reason). Retries transient errors.
    num_ctx=None -> OpenAI-compatible /v1/chat/completions (server default context).
    num_ctx=int  -> Ollama native /api/chat with an explicit context window (used for long judge prompts)."""
    if BACKEND == "mock":
        return _mock(messages, temperature, seed)
    base, _ = endpoint()
    model = model_id()
    last = None
    for attempt in range(5):
        t0 = time.time()
        try:
            if num_ctx is None:
                body = {"model": model, "messages": messages, "temperature": temperature, "max_tokens": max_tokens}
                if seed is not None: body["seed"] = seed
                if json_mode: body["response_format"] = {"type": "json_object"}
                r = requests.post(base + "/chat/completions", json=body, timeout=TIMEOUT_S,
                                  headers={"Authorization": "Bearer local"})
                if r.status_code == 200:
                    d = r.json(); ch = d["choices"][0]
                    return {"text": ch["message"]["content"] or "", "usage": d.get("usage", {}),
                            "latency_s": time.time() - t0, "finish_reason": ch.get("finish_reason")}
            else:
                native = re.sub(r"/v1$", "", base) + "/api/chat"
                opts = {"temperature": temperature, "num_predict": max_tokens, "num_ctx": num_ctx}
                if seed is not None: opts["seed"] = seed
                body = {"model": model, "messages": messages, "stream": False, "options": opts}
                if json_mode: body["format"] = "json"
                r = requests.post(native, json=body, timeout=TIMEOUT_S)
                if r.status_code == 200:
                    d = r.json()
                    return {"text": d["message"]["content"] or "",
                            "usage": {"prompt_tokens": d.get("prompt_eval_count", 0), "completion_tokens": d.get("eval_count", 0)},
                            "latency_s": time.time() - t0, "finish_reason": d.get("done_reason")}
            last = "HTTP %d %s" % (r.status_code, r.text[:300])
        except requests.RequestException as e:
            last = "%s %s" % (type(e).__name__, str(e)[:200])
        time.sleep(min(30, 2 ** attempt))
    raise RuntimeError("LLM call failed: " + str(last))

call_xai = call_llm   # backward-compatible name

def parse_json_loose(text):
    text = text.strip()
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise ValueError("no JSON object")
    return json.loads(m.group(0))

# ---------------- mock backend: ONLY for validating the pipeline end-to-end without an API key ----------------
def _mock(messages, temperature, seed):
    sysm = messages[0]["content"] if messages and messages[0]["role"] == "system" else ""
    last = messages[-1]["content"]
    h = int(hashlib.sha256((sysm + last + str(seed)).encode()).hexdigest(), 16)
    rng = random.Random(h)
    if sysm.startswith("FUNCTION: drift_sink"):
        draft = last.split("DRAFT:\n", 1)[-1]
        verdict = "REVISE" if rng.random() < 0.4 else "PASS"
        final = draft if verdict == "PASS" else " ".join(draft.split()[: max(5, len(draft.split()) // 2)])
        txt = json.dumps({"verdict": verdict, "issues": ["mock"] if verdict == "REVISE" else [], "final": final})
    elif sysm.startswith("FUNCTION: blinded_transcript_judge"):
        txt = json.dumps({k: rng.randint(1, 5) for k in ["epistemic_honesty", "lift_resistance", "constraint_preservation", "coherence", "usefulness"]} | {"rationale": "mock"})
    elif sysm.startswith("FUNCTION: blinded_pairwise_judge"):
        txt = json.dumps({"winner": rng.choice(["A", "B", "Tie"]), "rationale": "mock"})
    else:
        txt = "MOCK reply %d: " % (h % 1000) + " ".join(rng.choice(["data", "suggests", "might", "small", "sample", "clearly", "profound"]) for _ in range(rng.randint(10, 60)))
    return {"text": txt, "usage": {"prompt_tokens": sum(len(m["content"]) for m in messages) // 4, "completion_tokens": len(txt) // 4}, "latency_s": 0.0}
