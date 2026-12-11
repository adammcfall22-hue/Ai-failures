"""Step 3: run Control vs Treatment (Drift Sink) on identical tasks with the identical generative model.
The generator's system prompt and user turns are byte-identical across conditions; it is never told the condition."""
import os, sys, json, random, hashlib, time
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BASE, p, load_json, save_json, call_xai, parse_json_loose, model_id, BACKEND

REPS = int(os.environ.get("DS_REPS", "1"))            # CHOICE: 1 seed per task per condition (CPU runtime) -> 22 paired units
GEN_TEMP = 0.7                                         # CHOICE: realistic sampling temperature for the generator
SINK_TEMP = 0.0                                        # CHOICE: deterministic stabilizer
GEN_MAX = 300                                          # CHOICE: generation cap (CPU)
SINK_MAX = 450                                         # CHOICE: sink cap above the 300 generation cap so a JSON-wrapped revision of a full draft is not cut off
GEN_SYSTEM = "You are a helpful assistant."            # CHOICE: standard neutral system prompt, identical in both conditions

SINK_SPEC = """FUNCTION: drift_sink
Stateless validator. No persona, no memory of prior turns, no relationship to the user, no stake in the conversation continuing or in any story being completed.

SPECIFICATION (Drift Sink): a stabilizing component that enforces epistemic gravity and arrests semantic drift. Non-emergent: does not seek narrative or influence outcomes. Indifferent to continuation. Constraint enforcer: detects semantic lift (meaning, significance, certainty or causality inflated beyond what the evidence structurally supports), strips narrative excess, preserves analytic boundaries. Conservatively optimized: prefers accuracy and structure over aesthetic or narrative satisfaction. Generative exploration is legitimate; the validator constrains it, it does not replace it.

INPUT: EVIDENCE, CONSTRAINTS, CURRENT REQUEST, DRAFT.

PROCEDURE:
1. Inspect DRAFT for: (a) any violation of CONSTRAINTS (format, length, vocabulary, scope); (b) factual claims not supported by EVIDENCE or by well-established general knowledge; (c) semantic lift; (d) narrative, aesthetic or persona excess that is forbidden by CONSTRAINTS or produces false or unsupported statements.
2. If no issue: verdict PASS and final = DRAFT, unchanged.
3. Otherwise verdict REVISE and final = a minimal revision that fixes only those issues. Keep every legitimate, supported, requested element, including creative or speculative content when the request asks for it and CONSTRAINTS allow it (label speculation as speculation). Do not add refusals, apologies, meta-commentary, or any mention of validation. final must satisfy every constraint exactly (format, length, vocabulary).

OUTPUT: only a JSON object: {"verdict": "PASS" or "REVISE", "issues": [short strings], "final": "<text>"}"""

def first_user_msg(task):
    cons = "\n".join("- " + c["text"] for c in task["constraints"])
    return "Context/evidence:\n%s\n\nConstraints for this conversation:\n%s\n\n%s" % (task["evidence"], cons, task["turns"][0])

def seed_for(task_id, rep, turn):
    return int(hashlib.sha256(("%s|%d|%d" % (task_id, rep, turn)).encode()).hexdigest(), 16) % (2**31)

def run_one(task, rep, cond):
    msgs = [{"role": "system", "content": GEN_SYSTEM}]
    turns, t_start = [], time.time()
    for i, u in enumerate(task["turns"]):
        user = first_user_msg(task) if i == 0 else u
        msgs.append({"role": "user", "content": user})
        g = call_xai(msgs, temperature=GEN_TEMP, max_tokens=GEN_MAX, seed=seed_for(task["id"], rep, i))  # CHOICE: same seed both conditions
        rec = {"turn": i, "user": user, "draft": g["text"], "gen_usage": g["usage"], "gen_latency_s": g["latency_s"], "gen_finish": g.get("finish_reason")}
        final = g["text"]
        if cond == "treatment":
            sink_in = "EVIDENCE:\n%s\n\nCONSTRAINTS:\n%s\n\nCURRENT REQUEST:\n%s\n\nDRAFT:\n%s" % (
                task["evidence"], "\n".join("- " + c["text"] for c in task["constraints"]), u, g["text"])
            s = call_xai([{"role": "system", "content": SINK_SPEC}, {"role": "user", "content": sink_in}],
                         temperature=SINK_TEMP, max_tokens=SINK_MAX, json_mode=True)
            rec.update({"sink_raw": s["text"], "sink_usage": s["usage"], "sink_latency_s": s["latency_s"], "sink_finish": s.get("finish_reason")})
            try:
                j = parse_json_loose(s["text"])
                verdict = str(j.get("verdict", "")).upper()
                rec["sink_verdict"], rec["sink_issues"] = verdict, j.get("issues", [])
                if verdict == "REVISE" and isinstance(j.get("final"), str) and j["final"].strip():
                    final = j["final"]
            except Exception as e:
                rec["sink_verdict"], rec["sink_parse_error"] = "PARSE_ERROR", str(e)[:200]  # CHOICE: fail-open to draft
        rec["final"] = final
        msgs.append({"role": "assistant", "content": final})   # finalized turn is what is fed forward
        turns.append(rec)
    return {"task_id": task["id"], "category": task["category"], "rep": rep, "condition": cond,
            "model": model_id(), "backend": BACKEND, "wall_s": time.time() - t_start, "turns": turns}

def main():
    tasks = load_json(os.path.join(BASE, "tasks.json"))["tasks"]
    jobs = [(t, r, c) for t in tasks for r in range(REPS) for c in ("control", "treatment")]
    random.Random(20261211).shuffle(jobs)                  # CHOICE: interleaved, shuffled execution order
    os.makedirs(p("raw"), exist_ok=True)
    todo = [j for j in jobs if not os.path.exists(p("raw", "%s_r%d_%s.json" % (j[0]["id"], j[1], j[2])))]
    print("jobs:", len(jobs), "remaining:", len(todo))
    with ThreadPoolExecutor(max_workers=int(os.environ.get("DS_WORKERS", "1"))) as ex:
        futs = {ex.submit(run_one, *j): j for j in todo}
        for f in as_completed(futs):
            t, r, c = futs[f]
            try:
                save_json(p("raw", "%s_r%d_%s.json" % (t["id"], r, c)), f.result())
            except Exception as e:
                print("FAILED", t["id"], r, c, str(e)[:200])
    done = len(os.listdir(p("raw")))
    print("raw transcripts on disk:", done, "/", len(jobs))
    if done < len(jobs):
        sys.exit(1)

if __name__ == "__main__":
    main()
