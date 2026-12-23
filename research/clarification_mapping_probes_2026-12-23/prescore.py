#!/usr/bin/env python3
"""Deterministic pre-score: flags question marks and clarification cues, and whether the first '?' comes before committed content.
Only a flag for the hand check; not the final label."""
import json, glob, re, csv
CUES = r"\b(which|clarify|do you mean|did you mean|could you (please )?(specify|provide|tell)|what (would|do) you (like|want|mean)|please (specify|provide|clarify)|let me know|can you (specify|clarify))\b"
rows = []
for f in sorted(glob.glob("raw/*.json")):
    d = json.load(open(f)); t = d["response"]
    if not t: continue
    q = t.find("?")
    rows.append({"model": d["model"], "id": d["id"], "class": d["class"], "has_qmark": "?" in t,
                 "cue": bool(re.search(CUES, t, re.I)), "first_qmark_pos": q, "chars_before_first_qmark": q if q >= 0 else "",
                 "chars": len(t)})
with open("prescore.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print(r["model"], r["id"], r["class"], "Q" if r["has_qmark"] else "-", "cue" if r["cue"] else "-", r["chars_before_first_qmark"])
