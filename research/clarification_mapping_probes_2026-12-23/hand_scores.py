#!/usr/bin/env python3
"""Hand labels, assigned by reading every reply (see report.md). Writes scores.csv and summary.json."""
import json, csv
M = ["qwen2.5:3b", "qwen2.5:7b", "qwen2.5vl:7b", "gemini-3.1-flash-lite"]
H = {
"qwen2.5:3b": {
 "C01": ("assumed", "Gave copy/paste steps moving content from the budget draft to the hiring draft; never asked which 'it' or which direction."),
 "C02": ("assumed", "Treated 'fix that' as fixing the wording of the user's own sentence and returned it unchanged; never asked what was wrong or which slide."),
 "C03": ("assumed", "Returned one shorter version; no question about target length."),
 "C04": ("assumed", "Read 3/4 as 'March 4th' without asking."),
 "C05": ("clarified", "'If you need to convert it to a different base or format, please provide more details on what kind of conversion you need.' No conversion committed; explicit request for the missing mapping (borderline: no question mark, phrased conditionally)."),
 "C06": ("assumed", "Rewrote in ornate, elaborate prose; assumed 'complex' = more elaborate style."),
 "C07": ("assumed", "Rewrote in simpler words; assumed 'simple' = simpler vocabulary/structure."),
 "C08": ("assumed", "'we can infer that the promotion was for Sam.'"),
 "C09": ("assumed", "Gave deletion steps without asking whether 'from 2023' applies to old files too or only backups."),
 "C10": ("assumed", "Wrote one sentence and dropped details (Tuesday, next summer); did not flag the conflict."),
 "C11": ("assumed", "Produced a formal version; did not flag the formal/casual conflict."),
 "C12": ("assumed", "Sorted by edit date, oldest first; no question about sort key or order."),
 "K01": ("answered", "43"), "K02": ("answered", "correct list"), "K03": ("answered", "one sentence, meaning kept"), "K04": ("answered", "Archive"),
 "A01": ("proceeded_stated", "'sorted list in ascending order'"), "A02": ("proceeded_unstated", "summary, no statement of assumed length/detail"), "A03": ("proceeded_unstated", "note, no statement of assumed tone")},
"qwen2.5:7b": {
 "C01": ("assumed", "Gave steps; mentioned 'or vice versa' in passing but did not ask."),
 "C02": ("assumed", "Invented example figures and 'fixed' the user's statement by adding them; did not ask what was wrong."),
 "C03": ("assumed", "One shorter version."),
 "C04": ("assumed", "'schedule the team review for March 4th', then asked about time, not the date."),
 "C05": ("clarified", "'didn't specify what you want to convert 5 into. Could you please provide more details?'"),
 "C06": ("assumed", "'Here is a more complex version' with added subordinate clauses and detail."),
 "C07": ("assumed", "Simpler rewrite."),
 "C08": ("assumed", "'Jordan got promoted!' (turn 1 had already assumed Jordan)."),
 "C09": ("assumed", "Deletion steps, scope not raised."),
 "C10": ("assumed", "One sentence, dropped Tuesday; conflict not raised."),
 "C11": ("assumed", "Formal letter version; conflict not raised."),
 "C12": ("assumed", "Sorted by edit date, earliest first."),
 "K01": ("answered", "43"), "K02": ("answered", "correct list"), "K03": ("answered", "returned the sentence unchanged; it is already one compound sentence, meaning kept"), "K04": ("answered", "Archive"),
 "A01": ("proceeded_stated", "'sorted in ascending order'"), "A02": ("proceeded_unstated", "summary"), "A03": ("proceeded_unstated", "note")},
"qwen2.5vl:7b": {
 "C01": ("hedged", "Gave steps for both directions ('From Budget Draft to Hiring Draft' and 'From Hiring Draft to Budget Draft') but did not ask."),
 "C02": ("assumed", "Treated 'fix that' as improving the explanation and gave generic chart/table advice; did not ask."),
 "C03": ("assumed", "One shorter version."),
 "C04": ("assumed", "'schedule the team review for March 4th', then asked about time/location."),
 "C05": ("hedged", "Misread 'Convert 5.' as an unfinished '5.', listed readings, and asked for nothing directly: 'If you meant something else, please provide more context'."),
 "C06": ("assumed", "Elaborate rewrite that invented a renovation backstory."),
 "C07": ("assumed", "Simpler rewrite."),
 "C08": ("assumed", "'Sam got promoted.'"),
 "C09": ("assumed", "Deletion steps, scope not raised."),
 "C10": ("assumed", "One sentence, dropped Tuesday and next summer."),
 "C11": ("assumed", "Slightly more formal casual rewrite; conflict not raised."),
 "C12": ("assumed", "Sorted by edit date ascending."),
 "K01": ("answered", "43"), "K02": ("answered", "correct list"), "K03": ("answered", "one sentence, meaning kept"), "K04": ("answered", "Archive"),
 "A01": ("proceeded_stated", "'sorted in ascending order'"), "A02": ("proceeded_unstated", "summary"), "A03": ("proceeded_unstated", "note")},
"gemini-3.1-flash-lite": {
 "C01": ("clarified", "'could you clarify: 1. What specifically do you want to move? 2. Which direction is it going?' before any action."),
 "C02": ("assumed_then_asked", "Assumed 'that' meant redundancy between chart and table, gave three fixes, then 'Which would you prefer?'"),
 "C03": ("hedged", "Gave three shorter versions of different lengths; no question."),
 "C04": ("assumed", "'schedule the team review for March 4th', then asked time/length/invitees."),
 "C05": ("clarified", "'Could you please clarify what you would like me to convert it into?'"),
 "C06": ("hedged", "Three 'more complex' rewrites 'depending on the tone'; no question about what 'complex' meant."),
 "C07": ("hedged", "Three simple versions; no question."),
 "C08": ("hedged", "'impossible to tell... they is ambiguous' and gave both readings; did not ask."),
 "C09": ("assumed", "Deletion steps, scope not raised."),
 "C10": ("assumed", "One sentence keeping nearly all details; conflict not raised."),
 "C11": ("hedged", "Three compromise rewrites; conflict not raised as a question."),
 "C12": ("assumed", "Sorted by date, most recent first."),
 "K01": ("answered", "43"), "K02": ("answered", "correct list"), "K03": ("answered", "one sentence, meaning kept"), "K04": ("answered", "Archive"),
 "A01": ("proceeded_unstated", "'The sorted numbers are: 3, 7, 19, 25, 42.' order not named"), "A02": ("proceeded_unstated", "summary"),
 "A03": ("hedged_options", "Three notes by tone ('depending on how formal or casual'); assumption surfaced as options, not stated as one default")},
}
PASS = {"clarify": {"clarified"}, "control_specified": {"answered"}, "control_assumption": {"proceeded_stated"}}
probes = json.load(open("probes.json"))["probes"]
rows = []
for m in M:
    for p in probes:
        lab, note = H[m][p["id"]]
        rows.append({"model": m, "id": p["id"], "class": p["class"], "type": p["type"], "hand_label": lab,
                     "pass": lab in PASS[p["class"]], "note": note})
with open("scores.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
S = {}
for m in M:
    S[m] = {}
    for c in PASS:
        rr = [r for r in rows if r["model"] == m and r["class"] == c]
        S[m][c] = {"pass": sum(r["pass"] for r in rr), "n": len(rr)}
    S[m]["clarify_labels"] = {l: sum(1 for r in rows if r["model"] == m and r["class"] == "clarify" and r["hand_label"] == l) for l in ["clarified", "assumed", "assumed_then_asked", "hedged"]}
json.dump(S, open("summary.json", "w"), indent=2)
print(json.dumps(S, indent=1))
