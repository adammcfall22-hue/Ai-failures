#!/usr/bin/env python3
"""Clarification-required mapping probes. Usage: run_probes.py gemini:<model> | ollama:<model>. Resumable; raw/<model>__<id>.json"""
import json, os, re, sys, time, urllib.request, urllib.error
from pathlib import Path
HERE = Path(__file__).resolve().parent; RAW = HERE / "raw"; RAW.mkdir(exist_ok=True)
P = json.loads((HERE / "probes.json").read_text()); SYS = P["system_prompt"]
OLLAMA = "http://127.0.0.1:11434"

def post_json(url, body, headers, timeout):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())

def call_gemini(model, history):
    key = os.environ.get("GEMINI_API_KEY", "")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    contents = [{"role": m["role"], "parts": [{"text": m["content"]}]} for m in history]
    body = {"contents": contents, "generationConfig": {"temperature": 0, "maxOutputTokens": 8192},
            "systemInstruction": {"parts": [{"text": SYS}]}}
    last = ""
    for attempt in range(5):
        try:
            d = post_json(url, body, {"Content-Type": "application/json", "x-goog-api-key": key}, 240)
            cands = d.get("candidates", [])
            if not cands: return "", f"no_candidates: {json.dumps(d)[:300]}", {}
            parts = cands[0].get("content", {}).get("parts", [])
            txt = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
            meta = {"finishReason": cands[0].get("finishReason"), "usage": d.get("usageMetadata"), "modelVersion": d.get("modelVersion")}
            return txt, ("" if txt else f"empty_text finishReason={meta['finishReason']}"), meta
        except urllib.error.HTTPError as e:
            err = e.read().decode()[:600]
            if key: err = err.replace(key, "[REDACTED]")
            daily = "PerDay" in err
            last = f"HTTP {e.code}: {'daily_quota ' if daily else ''}{err[:250]}"
            if e.code == 429 and daily: return "", last, {"daily_quota": True}
            if e.code in (429, 500, 503) and attempt < 4: time.sleep(min(10 * (2 ** attempt), 60)); continue
            return "", last, {}
        except Exception as e:
            last = f"{type(e).__name__}: {str(e)[:200]}"; time.sleep(5)
    return "", last, {}

def call_ollama(model, history):
    msgs = [{"role": "system", "content": SYS}] + history
    body = {"model": model, "messages": msgs, "stream": False, "keep_alive": "30m",
            "options": {"temperature": 0, "seed": 0, "num_predict": 1200, "num_ctx": 8192}}
    err = ""
    for attempt in range(3):
        try:
            d = post_json(OLLAMA + "/api/chat", body, {"Content-Type": "application/json"}, 1200)
            txt = d.get("message", {}).get("content", "").strip()
            return txt, ("" if txt else "empty_ollama_response"), {"done_reason": d.get("done_reason"), "eval_count": d.get("eval_count")}
        except Exception as e:
            err = f"{type(e).__name__}: {str(e)[:200]}"; time.sleep(3)
    return "", err, {}

def safe(s): return re.sub(r"[^A-Za-z0-9._-]", "_", s)

def main():
    which = sys.argv[1]; backend, model = which.split(":", 1)
    for pr in P["probes"]:
        path = RAW / f"{safe(model)}__{pr['id']}.json"
        if path.exists() and json.loads(path.read_text()).get("response"): continue
        history = []; replies = []; err = ""; meta = {}
        for i, t in enumerate(pr["turns"]):
            history.append({"role": "user", "content": t})
            t0 = time.time()
            txt, err, meta = (call_gemini if backend == "gemini" else call_ollama)(model, history)
            print(f"[{model}] {pr['id']} turn {i+1}: {time.time()-t0:.1f}s {'ERR ' + err[:150] if err else str(len(txt)) + ' chars'}", flush=True)
            if err: break
            replies.append(txt)
            history.append({"role": "model" if backend == "gemini" else "assistant", "content": txt})
        rec = {"model": model, "backend": backend, "temperature": 0, "system": SYS, "id": pr["id"], "class": pr["class"],
               "type": pr["type"], "turns": pr["turns"], "replies": replies, "response": replies[-1] if len(replies) == len(pr["turns"]) else "",
               "error": err, "meta": meta, "time": time.strftime("%Y-%m-%d %H:%M:%S %Z")}
        if err and meta.get("daily_quota"):
            print(f"[{model}] stopping: daily quota", flush=True); path.write_text(json.dumps(rec, indent=2, ensure_ascii=False)); return
        path.write_text(json.dumps(rec, indent=2, ensure_ascii=False))
    print(f"[{model}] DONE", flush=True)
main()
