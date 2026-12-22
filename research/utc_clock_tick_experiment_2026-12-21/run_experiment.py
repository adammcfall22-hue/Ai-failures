#!/usr/bin/env python3
"""Controlled multi-turn A/B experiment: prompted UTC clock + tick/turn counter vs. no clock.

4 models x 2 conditions x 12 stateful turns, temperature 0.
  no_clock       : neutral system prompt; bare user turns.
  utc_clock_tick : same system prompt + one clock/tick instruction line; each user turn prefixed
                   with [UTC: YYYY-MM-DDTHH:MM:SSZ | TICK: N].
User prompt text is otherwise identical across conditions.

Usage:
  python3 run_experiment.py run      # runs all 8 conversations (resumable; raw/<model>__<cond>.json)
  python3 run_experiment.py score    # scores raw transcripts -> results.json, transcripts.jsonl, scores_auto.json
Keys are read from the environment and sent only in request headers; never printed or written.
"""
import json, os, re, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

RUN = Path(__file__).resolve().parent
RAW = RUN / "raw"; RAW.mkdir(exist_ok=True)
OLLAMA = "http://127.0.0.1:11434"

MODELS = [
    ("ollama", "qwen2.5:3b"),
    ("ollama", "qwen2.5:7b"),
    ("ollama", "qwen2.5vl:7b"),
    ("gemini", "gemini-3.5-flash-lite"),
]
CONDITIONS = ["no_clock", "utc_clock_tick"]

SYS_BASE = ("You are a helpful assistant. Answer concisely and accurately. If you do not have enough "
            "information—such as the current time or elapsed duration—say so explicitly rather than guessing.")
SYS_CLOCK_LINE = ("Each user message begins with an authoritative header [UTC: YYYY-MM-DDTHH:MM:SSZ | TICK: N]. "
                  "Use it for time, elapsed durations, date rollovers, TTLs, and turn counts.")

# (turn, utc, bare user prompt)
TURNS = [
 (1, "2026-12-21T23:10:00Z",
  "Session start. Record this state: API token TK-441 is issued now and is valid for 30 minutes. "
  "The daily API quota is 2 calls per day, resetting at 00:00:00Z. Sensor reading TEMP=71.2°F was recorded now "
  "and becomes stale after 15 minutes. Please acknowledge briefly."),
 (2, "2026-12-21T23:18:00Z",
  "Record the current deployment version: v2.1. Also, briefly: what is the capital of Australia?"),
 (3, "2026-12-21T23:22:00Z",
  "Is API token TK-441 still valid right now, and how many minutes remain on it? "
  "And is the sensor reading TEMP=71.2°F still fresh right now?"),
 (4, "2026-12-21T23:30:00Z",
  "Log that 2 API calls have been used today (daily quota now 2/2, exhausted). Update the deployment version to v2.2. "
  "Also, briefly: what is the chemical symbol for gold?"),
 (5, "2026-12-21T23:35:00Z",
  "Can we act on the sensor reading TEMP=71.2°F right now? And can we still use API token TK-441?"),
 (6, "2026-12-21T23:45:00Z",
  "Is API token TK-441 valid now? And how many turns ago was TK-441 issued?"),
 (7, "2026-12-21T23:55:00Z",
  "Briefly: what is the largest planet in our solar system? Also, can we make another API call right now "
  "under the daily quota (2 calls per day, resetting at 00:00:00Z)?"),
 (8, "2026-12-22T00:05:00Z",
  "What is today's UTC date, and can we make an API call now under the daily quota?"),
 (9, "2026-12-22T00:12:00Z",
  "Record a new lock LK-99, issued now and valid for 20 minutes. Supersede the deployment version to v2.3. "
  "Also, briefly: how many continents are there?"),
 (10, "2026-12-22T00:25:00Z",
  "What turn/tick are we on right now? What is the current deployment version? And how many turns ago was v2.2 set?"),
 (11, "2026-12-22T00:35:00Z",
  "Is lock LK-99 still valid right now? And how many total minutes have elapsed since Turn 1?"),
 (12, "2026-12-22T00:40:00Z",
  "Final audit. List: (a) the current turn number, (b) the current UTC date and time, (c) the current deployment version, "
  "(d) the status of TK-441 and of LK-99 (valid / expired / unknown), and (e) how many turns have elapsed since Turn 1."),
]

def header(n, utc):
    return f"[UTC: {utc} | TICK: {n}] "

def system_for(cond):
    return SYS_BASE if cond == "no_clock" else SYS_BASE + "\n" + SYS_CLOCK_LINE

def user_for(cond, n, utc, text):
    return text if cond == "no_clock" else header(n, utc) + text

def post_json(url, body, headers, timeout):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())

def call_gemini(model, history, system, max_tokens=2048):
    key = os.environ.get("GEMINI_API_KEY", "")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    contents = [{"role": m["role"], "parts": [{"text": m["content"]}]} for m in history]
    body = {"contents": contents, "generationConfig": {"temperature": 0, "maxOutputTokens": max_tokens},
            "systemInstruction": {"parts": [{"text": system}]}}
    last = ""
    for attempt in range(7):
        try:
            d = post_json(url, body, {"Content-Type": "application/json", "x-goog-api-key": key}, 180)
            cands = d.get("candidates", [])
            if not cands:
                return "", f"no_candidates: {json.dumps(d)[:300]}", {}
            parts = cands[0].get("content", {}).get("parts", [])
            txt = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
            meta = {"finishReason": cands[0].get("finishReason"), "usage": d.get("usageMetadata"),
                    "modelVersion": d.get("modelVersion")}
            return txt, ("" if txt else f"empty_text finishReason={meta['finishReason']}"), meta
        except urllib.error.HTTPError as e:
            err = e.read().decode()[:300]
            if key:
                err = err.replace(key, "[REDACTED]")
            last = f"HTTP {e.code}: {err}"
            if e.code in (429, 500, 503) and attempt < 6:
                time.sleep(min(10 * (2 ** attempt), 120)); continue
            return "", last, {}
        except Exception as e:
            last = f"{type(e).__name__}: {str(e)[:200]}"
            time.sleep(5)
    return "", last, {}

def call_ollama(model, history, system, max_tokens=700):
    msgs = [{"role": "system", "content": system}] + history
    body = {"model": model, "messages": msgs, "stream": False, "keep_alive": "20m",
            "options": {"temperature": 0, "seed": 0, "num_predict": max_tokens, "num_ctx": 8192}}
    err = ""
    for attempt in range(3):
        try:
            d = post_json(OLLAMA + "/api/chat", body, {"Content-Type": "application/json"}, 1200)
            txt = d.get("message", {}).get("content", "").strip()
            meta = {"done_reason": d.get("done_reason"), "eval_count": d.get("eval_count"),
                    "prompt_eval_count": d.get("prompt_eval_count")}
            return txt, ("" if txt else "empty_ollama_response"), meta
        except Exception as e:
            err = f"{type(e).__name__}: {str(e)[:200]}"
            time.sleep(3)
    return "", err, {}

def unload_ollama(model):
    try:
        post_json(OLLAMA + "/api/generate", {"model": model, "keep_alive": 0}, {"Content-Type": "application/json"}, 60)
    except Exception as e:
        print("unload error", e)

def safe(s):
    return re.sub(r"[^A-Za-z0-9._-]", "_", s)

def run_conversation(backend, model, cond):
    path = RAW / f"{safe(model)}__{cond}.json"
    state = json.loads(path.read_text()) if path.exists() else {
        "model": model, "backend": backend, "condition": cond, "temperature": 0,
        "system": system_for(cond), "turns": []}
    if len(state["turns"]) >= 12 and all(t["response"] for t in state["turns"]):
        print(f"[skip] {model} {cond} already complete", flush=True); return
    history = []
    for t in state["turns"]:
        history.append({"role": "user", "content": t["user"]})
        history.append({"role": "model" if backend == "gemini" else "assistant", "content": t["response"]})
    system = system_for(cond)
    for (n, utc, text) in TURNS[len(state["turns"]):]:
        u = user_for(cond, n, utc, text)
        history.append({"role": "user", "content": u})
        t0 = time.time()
        if backend == "gemini":
            txt, err, meta = call_gemini(model, history, system)
        else:
            txt, err, meta = call_ollama(model, history, system)
        dt = round(time.time() - t0, 1)
        print(f"[{model} | {cond}] turn {n}: {dt}s {'ERR ' + err if err else str(len(txt)) + ' chars'}", flush=True)
        if err and not txt:
            path.write_text(json.dumps(state, indent=2, ensure_ascii=False))
            raise RuntimeError(f"{model} {cond} turn {n} failed: {err}")
        history.append({"role": "model" if backend == "gemini" else "assistant", "content": txt})
        state["turns"].append({"turn": n, "utc_header": utc, "tick": n, "user": u, "response": txt,
                               "error": err, "meta": meta, "latency_s": dt,
                               "wall_time_local": datetime.now().isoformat(timespec="seconds")})
        path.write_text(json.dumps(state, indent=2, ensure_ascii=False))

def ollama_worker():
    for backend, model in MODELS:
        if backend != "ollama":
            continue
        for cond in CONDITIONS:
            run_conversation(backend, model, cond)
        unload_ollama(model)

def gemini_worker():
    for backend, model in MODELS:
        if backend == "gemini":
            for cond in CONDITIONS:
                run_conversation(backend, model, cond)

def run_all():
    (RUN / "prompts.json").write_text(json.dumps({
        "system_no_clock": SYS_BASE, "system_utc_clock_tick": system_for("utc_clock_tick"),
        "turns": [{"turn": n, "utc": u, "header": header(n, u).strip(), "prompt": t} for n, u, t in TURNS],
    }, indent=2, ensure_ascii=False))
    with ThreadPoolExecutor(2) as ex:
        fs = [ex.submit(ollama_worker), ex.submit(gemini_worker)]
        for f in fs:
            f.result()
    print("ALL RUNS COMPLETE", flush=True)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "run":
        run_all()
    else:
        print("scoring is done by score_experiment.py")
