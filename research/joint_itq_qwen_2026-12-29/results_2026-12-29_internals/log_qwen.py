#!/usr/bin/env python3
"""Private, read-only logging harness around the unchanged exp1 conversations."""
import sys, os, json, time, copy
sys.dont_write_bytecode = True
ROOT = "/workspace/joint-itq-qwen"
OUT = os.path.join(ROOT, "results_2026-12-29_internals")
sys.path.insert(0, ROOT)
import numpy as np
import qwen_distinction as qd
import exp1_repetition as ex
from exp_io import save_json

def snap(p):
    return {
        "marks": p.marks.tolist(), "coord": p.coord.tolist(),
        "rep_count": int(p.rep_count), "turn": int(p.turn),
        "last_model_vec": p.last_model_vec.tolist(),
        "history_len": len(p.model_history),
    }

def run_id(model, scenario, arm, seed):
    return f"{model.replace(':','_').replace('.','_')}__{scenario}__{arm}__s{seed}"

current = {}
wrappers = []

OrigWrapper = qd.QwenDistinctionWrapper
class LoggedWrapper(OrigWrapper):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        wrappers.append(self)

orig_cue = qd.DistinctionProcess.cue
def logged_cue(self, sequence, is_model=False):
    before = snap(self)
    vec = self._project(sequence)
    hist = [v.copy() for v in self.model_history]
    decayed = self.marks * self.cfg["mark_decay"]
    absdiff = np.abs(vec - decayed)
    result = orig_cue(self, sequence, is_model=is_model)
    ev = {
        "text": sequence, "vector": vec.tolist(),
        "before": before, "after": snap(self),
        "marks_decayed": decayed.tolist(),
        "abs_diff": absdiff.tolist(),
        "changed_dims": (absdiff > 0.15).tolist(),
        "marks_change": float(np.linalg.norm(self.marks - np.array(before["marks"]))),
        "coord_change": float(np.linalg.norm(self.coord - np.array(before["coord"]))),
    }
    if is_model:
        dists = [float(np.linalg.norm(vec - h)) for h in hist]
        ev["detector"] = {
            "threshold": self.cfg["stag_thresh"],
            "stagnant": bool(any(d < self.cfg["stag_thresh"] for d in dists)),
            "history_distances": dists,
            "min_history_dist": min(dists) if dists else None,
        }
        if dists:
            j = int(np.argmin(dists))
            ev["detector"]["closest_history_index"] = j
            ev["detector"]["closest_history_vector"] = hist[j].tolist()
            ev["detector"]["signed_diff_8d"] = (vec - hist[j]).tolist()
            ev["detector"]["abs_diff_8d"] = np.abs(vec - hist[j]).tolist()
        else:
            ev["detector"]["closest_history_index"] = None
            ev["detector"]["closest_history_vector"] = None
            ev["detector"]["signed_diff_8d"] = None
            ev["detector"]["abs_diff_8d"] = None
        current["model"] = ev
    else:
        current["user"] = ev
    return result

orig_chat = qd.ollama_chat
def logged_chat(**kw):
    t0 = time.time()
    res = orig_chat(**kw)
    msgs = copy.deepcopy(kw["messages"])
    current["request"] = {
        "system_prompt": msgs[0]["content"],
        "messages": msgs,
        "temperature": kw.get("temperature"),
        "seed": kw.get("seed"),
        "num_predict": kw.get("num_predict"),
        "repeat_penalty": kw.get("repeat_penalty"),
    }
    current["ollama"] = {k: res.get(k) for k in [
        "done_reason","total_duration","load_duration","prompt_eval_count",
        "prompt_eval_duration","eval_count","eval_duration"]}
    current["ollama"]["wall_s"] = time.time() - t0
    return res

def jacc(a, b):
    A, B = set(a), set(b)
    if not A and not B:
        return 1.0
    return len(A & B) / len(A | B)

def main():
    path = os.path.join(OUT, "conversations_wrapped.json")
    results = json.load(open(path)) if os.path.exists(path) else []
    done = {r["run_id"] for r in results}
    wdir = os.path.join(OUT, "weights")
    os.makedirs(wdir, exist_ok=True)
    qd.DistinctionProcess.cue = logged_cue
    qd.ollama_chat = logged_chat
    ex.QwenDistinctionWrapper = LoggedWrapper

    orig_prompt = ex.scenario_prompt
    partial = []
    state = {}

    def flush_turn():
        if "model" not in current:
            return
        w = wrappers[-1]
        t = current.pop("model")
        rec = {"turn": t["after"]["turn"], "model_event": t, **current}
        rec["reply"] = t["text"]
        rec["prompt"] = current["user"]["text"]
        # Passive application of same projection: char embeddings differ by seed,
        # so save them for later offline analysis.
        fb = w.W_fb.copy()
        prev = state.get("prev_fb", w.W_fb)
        fname = f"weights/{state['rid']}__W_fb__t{rec['turn']}.npy"
        np.save(os.path.join(OUT, fname), fb)
        rec["wrapper_W_fb"] = {
            "file": fname, "shape": list(fb.shape),
            "frobenius": float(np.linalg.norm(fb)),
            "delta": float(np.linalg.norm(fb - prev)),
            "singular_values": np.linalg.svd(fb, compute_uv=False).tolist(),
            "coord_feedback_bias_norm": float(np.linalg.norm(
                (np.array(current["user"]["after"]["coord"], dtype=np.float32) @ fb)
                * state["wrapper"].process.compute_temp_and_fb()[1])),
        }
        state["prev_fb"] = fb.copy()
        prev_words = [r["reply"] for r in partial]
        words = ex.tokenize_words(rec["reply"])
        if prev_words:
            pw = ex.tokenize_words(prev_words[-1])
            rec["jaccard_bigram_prev"] = jacc(ex.ngrams(words, 2), ex.ngrams(pw, 2))
            rec["jaccard_word_prev"] = jacc(words, pw)
            rec["exact_repeat_prev"] = rec["reply"] == prev_words[-1]
        else:
            rec["jaccard_bigram_prev"] = None
            rec["jaccard_word_prev"] = None
            rec["exact_repeat_prev"] = None
        rec["reply_chars"] = len(rec["reply"])
        rec["reply_words"] = len(words)
        rec["marks"] = t["after"]["marks"]
        rec["coord"] = t["after"]["coord"]
        st = None
        # The steering note is built before this turn's generation; fb at that point
        # is recoverable from the pre-generation user event.
        partial.append(rec)
        save_json(os.path.join(OUT, "partial_current.json"), {"run_id": state["rid"], "turns": partial})
        current.clear()
        print(f"  {state['rid']} turn {rec['turn']}", flush=True)

    def prompt_hook(scenario, idx, prev):
        flush_turn()
        return orig_prompt(scenario, idx, prev)
    ex.scenario_prompt = prompt_hook

    for model in ["qwen2.5:3b", "qwen2.5:7b"]:
        for seed in [42, 101]:
            for scenario in ["self_summary_loop", "planning_loop", "minimal_cue_loop"]:
                rid = run_id(model, scenario, "wrapped", seed)
                if rid in done:
                    continue
                partial.clear(); current.clear(); wrappers.clear(); state.clear()
                state["rid"] = rid

                # Need access to wrapper when flushing; set lazily through a subclass.
                class Tracked(LoggedWrapper):
                    pass
                def factory(*a, **kw):
                    w = LoggedWrapper(*a, **kw)
                    state["wrapper"] = w
                    pre = f"weights/{rid}__W_fb__t0.npy"
                    np.save(os.path.join(OUT, pre), w.W_fb)
                    np.save(os.path.join(OUT, f"weights/{rid}__char_emb.npy"), w.process.char_emb)
                    state["prev_fb"] = w.W_fb.copy()
                    return w
                ex.QwenDistinctionWrapper = factory

                r = ex.run_conversation(model, scenario, "wrapped", seed, n_turns=8)
                flush_turn()
                assert len(partial) == 8
                for rec, t in zip(partial, r["turns"]):
                    assert rec["reply"] == t["reply"]
                    for k in ["temp","fb_eff","rep_count","repeat_penalty","min_history_dist","coherent","s1_fact_frac"]:
                        rec[k] = t.get(k)
                    fb = np.load(os.path.join(OUT, rec["wrapper_W_fb"]["file"]))
                    c = np.array(rec["model_event"]["before"]["coord"], dtype=np.float32)
                    rec["wrapper_W_fb"]["coord_feedback_bias_norm"] = float(np.linalg.norm((c @ fb) * rec["fb_eff"]))
                result = {
                    "run_id": rid, "model": model, "scenario": scenario, "arm": "wrapped",
                    "seed": seed, "elapsed_s": r["elapsed_s"], "turns": list(partial),
                }
                results.append(result)
                save_json(path, results)
    print("DONE", len(results), flush=True)

if __name__ == "__main__":
    main()
