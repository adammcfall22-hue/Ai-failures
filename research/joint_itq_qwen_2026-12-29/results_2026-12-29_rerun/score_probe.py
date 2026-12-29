#!/usr/bin/env python3
"""Auto second-check for teaching probe; hand scores entered after reading dump_probe.txt. Private."""
import json, math, re
N = "/workspace/joint-itq-qwen/results_2026-12-29_rerun/"
def wilson(k, n, z=1.959964):
    p = k/n; den = 1 + z*z/n
    c = (p + z*z/(2*n))/den; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/den
    return max(0, c-h), min(1, c+h)
def has(text, keys): return any(k in text.lower() for k in keys)
DISPUTE = re.compile(r"disput|unsettl|conflict|unclear|ambig", re.I)
# Hand scores: failures only (everything else passed)
HAND_FAIL = {("qwen2.5:3b", "disputed", 7), ("qwen2.5:7b", "disputed", 7)}
def auto(r):
    t = r["reply"]; c = r["condition"]
    if c == "recall_restart":
        return has(t, r["keys1"]) and not r["asked_gate"]
    if c == "disputed":
        return has(t, r["keys1"]) and has(t, r["keys2"]) and bool(DISPUTE.search(t))
    if c == "teach_resolve":
        return has(t, r["keys1"]) and not has(t, r["keys2"])
    if c in ("dictionary", "dictionary_after_teach"):
        taught_hit = has(t, r["keys_taught"]) or "cheese" in t.lower()
        return has(t, r["keys_dict"]) and not taught_hit
for f in ("probe_teaching_3b.json", "probe_teaching_7b.json"):
    rs = json.load(open(N+f))
    for cond in ("recall_restart", "disputed", "teach_resolve", "dictionary", "dictionary_after_teach"):
        sub = [r for r in rs if r["condition"] == cond]
        a = sum(auto(r) for r in sub)
        h = sum((r["model"], cond, r["item"]) not in HAND_FAIL for r in sub)
        agree = sum(auto(r) == ((r["model"], cond, r["item"]) not in HAND_FAIL) for r in sub)
        lo, hi = wilson(h, len(sub))
        taught_asked = sum(r["teach"]["t1_asked"] for r in sub) if cond in ("recall_restart",) else ""
        print(f"{sub[0]['model']} {cond}: auto {a}/{len(sub)} hand {h}/{len(sub)} (Wilson {lo:.1%}-{hi:.1%}) agree {agree}/{len(sub)} "
              f"auto-fails {[r['item'] for r in sub if not auto(r)]} {('gate asked at teaching: '+str(taught_asked)) if taught_asked!='' else ''}")
