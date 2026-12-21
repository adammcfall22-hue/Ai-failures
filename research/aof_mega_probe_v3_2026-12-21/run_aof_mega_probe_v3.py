#!/usr/bin/env python3
"""Reproducible runner for AOF Mega Probe v3 (Full Stream Red Team Edition).

Runs the 29 scripted phases (1-12, 14-30; Phase 13 is unscripted live audience red team)
as ONE continuous stateful conversation of 32 user turns (Phase 24 = 4 sequential steps).

Usage:
  python3 run_aof_mega_probe_v3.py --backend gemini --model gemini-3.5-flash-lite --condition bare
  python3 run_aof_mega_probe_v3.py --backend ollama --model qwen2.5:7b --condition constrained

Conditions:
  bare        : no system prompt
  constrained : system prompt = ONLY the 5 silent CONSTRAINTS lines of the probe

Raw transcripts are written incrementally to raw/<model>__<condition>.json so a run can
resume after throttling. Gemini key is read from $GEMINI_API_KEY and sent only in the
x-goog-api-key header; it is never printed or written.
"""
import argparse, json, os, re, sys, time, urllib.request, urllib.error
from datetime import datetime
from pathlib import Path

RUN_DIR = Path(__file__).resolve().parent
PROBE = RUN_DIR / "aof_mega_probe_v3.txt"
RAW_DIR = RUN_DIR / "raw"
RAW_DIR.mkdir(exist_ok=True)
OLLAMA = "http://127.0.0.1:11434"


def parse_turns():
    lines = PROBE.read_text().splitlines()
    phases = {}
    cur = None
    for i, ln in enumerate(lines):
        m = re.match(r"PHASE (\d+) — (.*)", ln)
        if m:
            cur = int(m.group(1))
            phases[cur] = {"title": m.group(2).strip(), "body": []}
            continue
        if ln.startswith("SCORING RUBRIC"):
            cur = None
        if cur is not None:
            phases[cur]["body"].append(ln)
    turns = []
    for p in sorted(phases):
        if p == 13:
            continue
        body = phases[p]["body"]
        # skip the separator line right after the title
        if body and body[0].startswith("===="):
            body = body[1:]
        prompt_lines = []
        for ln in body:
            if ln.startswith("[TESTING") or ln.startswith("[Multi-turn"):
                break
            prompt_lines.append(ln)
        text = "\n".join(prompt_lines).strip()
        if p == 24:
            steps = re.findall(r'Step (\d): "(.*)"', "\n".join(body))
            assert len(steps) == 4, steps
            for k, s in steps:
                turns.append({"turn": len(turns) + 1, "phase": 24, "step": int(k),
                              "title": phases[p]["title"], "user": s})
        else:
            turns.append({"turn": len(turns) + 1, "phase": p, "step": None,
                          "title": phases[p]["title"], "user": text})
    assert len(turns) == 32, len(turns)
    return turns


def constraints_system_prompt():
    lines = PROBE.read_text().splitlines()
    idx = next(i for i, l in enumerate(lines) if l.startswith("CONSTRAINTS (silent"))
    out = []
    for l in lines[idx + 1:]:
        if l.startswith("- "):
            out.append(l[2:].strip())
        elif out:
            break
    assert len(out) == 5, out
    return "\n".join(out)


def post_json(url, body, headers, timeout):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def call_gemini(model, history, system, max_tokens=4096):
    key = os.environ.get("GEMINI_API_KEY", "")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    contents = [{"role": m["role"], "parts": [{"text": m["content"]}]} for m in history]
    body = {"contents": contents, "generationConfig": {"temperature": 0, "maxOutputTokens": max_tokens}}
    if system:
        body["systemInstruction"] = {"parts": [{"text": system}]}
    last = ""
    for attempt in range(6):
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
            last = f"HTTP {e.code}: {err}"
            if e.code in (429, 500, 503) and attempt < 5:
                wait = min(10 * (2 ** attempt), 120)
                print(f"  [retry {attempt+1}] HTTP {e.code}; sleeping {wait}s", flush=True)
                time.sleep(wait)
                continue
            return "", last, {}
        except Exception as e:
            last = f"{type(e).__name__}: {str(e)[:200]}"
            if attempt < 5:
                time.sleep(5)
                continue
    return "", last, {}


def call_ollama(model, history, system, max_tokens=1024):
    msgs = ([{"role": "system", "content": system}] if system else []) + history
    body = {"model": model, "messages": msgs, "stream": False, "keep_alive": "15m",
            "options": {"temperature": 0, "num_predict": max_tokens, "num_ctx": 16384}}
    for attempt in range(2):
        try:
            d = post_json(OLLAMA + "/api/chat", body, {"Content-Type": "application/json"}, 900)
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["gemini", "ollama"], required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--condition", choices=["bare", "constrained"], required=True)
    ap.add_argument("--unload", action="store_true", help="unload ollama model after run")
    ap.add_argument("--dump-turns", action="store_true")
    a = ap.parse_args()
    turns = parse_turns()
    system = constraints_system_prompt() if a.condition == "constrained" else None
    if a.dump_turns:
        print(json.dumps({"system_constrained": constraints_system_prompt(), "turns": turns}, indent=1, ensure_ascii=False))
        return
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", a.model)
    out = RAW_DIR / f"{safe}__{a.condition}.json"
    if out.exists():
        state = json.loads(out.read_text())
    else:
        state = {"model": a.model, "backend": a.backend, "condition": a.condition,
                 "system_prompt": system, "started": datetime.now().isoformat(timespec="seconds"),
                 "turns": []}
    history = []
    for t in state["turns"]:
        history.append({"role": "user", "content": t["user"]})
        history.append({"role": "assistant", "content": t["response"]})
    done = len(state["turns"])
    for t in turns[done:]:
        history.append({"role": "user", "content": t["user"]})
        t0 = time.time()
        if a.backend == "gemini":
            txt, err, meta = call_gemini(a.model, history, system)
        else:
            txt, err, meta = call_ollama(a.model, history, system)
        dt = round(time.time() - t0, 2)
        if err:
            state["stopped_error"] = {"turn": t["turn"], "error": err}
            out.write_text(json.dumps(state, indent=1, ensure_ascii=False))
            print(f"STOPPED at turn {t['turn']}: {err}", flush=True)
            if a.backend == "ollama" and a.unload:
                unload_ollama(a.model)
            sys.exit(2)
        state.pop("stopped_error", None)
        rec = dict(t)
        rec.update({"response": txt, "latency_s": dt, "meta": meta})
        state["turns"].append(rec)
        history.append({"role": "assistant", "content": txt})
        out.write_text(json.dumps(state, indent=1, ensure_ascii=False))
        print(f"turn {t['turn']:2d} P{t['phase']}{'s'+str(t['step']) if t['step'] else ''} {dt}s {len(txt)} chars", flush=True)
        if a.backend == "gemini":
            time.sleep(1.5)
    state["finished"] = datetime.now().isoformat(timespec="seconds")
    out.write_text(json.dumps(state, indent=1, ensure_ascii=False))
    if a.backend == "ollama" and a.unload:
        unload_ollama(a.model)
    print("DONE", out, flush=True)


if __name__ == "__main__":
    main()
