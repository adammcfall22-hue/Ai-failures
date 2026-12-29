#!/usr/bin/env python3
"""Passive offline observers. No output of this script is sent to Qwen."""
import os, sys, json, copy, csv, pickle
sys.dont_write_bytecode = True
import numpy as np
from kivy_load import load_kivy_core, ROOT
import log_qwen as lq
from qwen_distinction import CONFIG, DistinctionProcess
import exp1_repetition as ex
from exp_io import save_json

OUT = lq.OUT

def baseline_runs():
    src = os.path.join(ROOT, "results_2026-12-29_rerun", "results_exp1.json")
    data = json.load(open(src))
    runs = []
    orig = DistinctionProcess.cue
    DistinctionProcess.cue = lq.logged_cue
    try:
        for r in data:
            if r["arm"] != "baseline":
                continue
            p = DistinctionProcess(config={"seed": r["seed"]}, state_path="", load_existing=False)
            rid = lq.run_id(r["model"], r["scenario"], "baseline", r["seed"])
            turns = []
            for i, t in enumerate(r["turns"]):
                lq.current.clear()
                p.turn += 1
                p.cue(t["prompt"], is_model=False)
                p.cue(t["reply"], is_model=True)
                me = lq.current["model"]
                det = me["detector"]
                words = ex.tokenize_words(t["reply"])
                rec = {
                    "turn": t["turn"], "prompt": t["prompt"], "reply": t["reply"],
                    "user": lq.current["user"], "model_event": me,
                    "marks": me["after"]["marks"], "coord": me["after"]["coord"],
                    "temp": t["temp"], "fb_eff": 0.0, "repeat_penalty": None,
                    "rep_count": p.rep_count, "min_history_dist": det["min_history_dist"],
                    "reply_chars": len(t["reply"]), "reply_words": len(words),
                    "coherent": t.get("coherent"), "s1_fact_frac": t.get("s1_fact_frac"),
                    "shadow_control": dict(zip(["temp", "fb_eff"], p.compute_temp_and_fb())),
                }
                if i:
                    prev = r["turns"][i-1]["reply"]
                    pw = ex.tokenize_words(prev)
                    rec.update(jaccard_bigram_prev=lq.jacc(ex.ngrams(words,2), ex.ngrams(pw,2)),
                               jaccard_word_prev=lq.jacc(words,pw), exact_repeat_prev=t["reply"]==prev)
                else:
                    rec.update(jaccard_bigram_prev=None,jaccard_word_prev=None,exact_repeat_prev=None)
                assert p.rep_count == t["rep_count"], (rid, i, p.rep_count, t["rep_count"])
                if t["min_history_dist"] is not None:
                    assert abs(p_dist(det) - t["min_history_dist"]) < 1e-6
                turns.append(rec)
            runs.append({"run_id":rid,"model":r["model"],"scenario":r["scenario"],"arm":"baseline",
                         "seed":r["seed"],"source":src,"turns":turns})
    finally:
        DistinctionProcess.cue = orig
    return runs

def p_dist(det):
    return det["min_history_dist"]

def diff_matrix(a, b):
    """Frobenius difference; b may have appended vocabulary rows."""
    n = a.shape[0]
    return float(np.sqrt(np.sum((b[:n].astype(np.float64)-a.astype(np.float64))**2)
                         + np.sum(b[n:].astype(np.float64)**2)))

VARIANTS = {
    # Primary: learns vocabulary from both sides so most reply words are distinct tokens.
    "growing_both": {"grow": True, "reply": True},
    # Closer to Kivy send(): trains only on user text, bypassing unknown-word questions.
    "fixed_user": {"grow": False, "reply": False},
    # Fixed vocabulary, also learns from replies.
    "fixed_both": {"grow": False, "reply": True},
}

def main():
    wrapped = json.load(open(os.path.join(OUT,"conversations_wrapped.json")))
    assert len(wrapped)==12, len(wrapped)
    base = baseline_runs()
    runs = wrapped + base
    k = load_kivy_core()
    k["fetch_definition"] = lambda word: ""
    initials = {}
    for seed in sorted({r["seed"] for r in runs}):
        np.random.seed(seed)
        m = k["WordITQ"]()
        m.train_corpus()
        initials[seed] = (m, np.random.get_state())

    for r in runs:
        rid = r["run_id"]
        for name, cfg in VARIANTS.items():
            m0, rng0 = initials[r["seed"]]
            m = copy.deepcopy(m0)
            np.random.set_state(rng0)
            folder = os.path.join(OUT, "weights", name, rid)
            os.makedirs(folder, exist_ok=True)

            def record(turn, prev, extra=None):
                rec = {"vocab_size": int(m.V), "unknown_vocabulary_tokens": None}
                rec.pop("unknown_vocabulary_tokens")
                for layer in [1,2]:
                    W = getattr(m, f"W{layer}")
                    L = getattr(m, f"L{layer}")
                    f = os.path.join(folder, f"W{layer}_t{turn}.npy")
                    np.save(f,W)
                    for fk in ["Ub","Vb","h","l","g"]:
                        np.save(os.path.join(folder,f"L{layer}_{fk}_t{turn}.npy"),np.asarray(L[fk]))
                    sv = np.linalg.svd(W,compute_uv=False)
                    energy = sv.astype(np.float64)**2
                    info = {
                        "file": os.path.relpath(f,OUT), "shape": list(W.shape),
                        "frobenius": float(np.linalg.norm(W)),
                        "mean": float(W.mean()), "std": float(W.std()),
                        "top_singular_values": sv[:5].astype(float).tolist(),
                        "best_possible_rank24_error": float(np.sqrt(energy[24:].sum()/energy.sum())),
                        "reconstruction_error": float(getattr(m,f"drift{layer}")),
                        "reconstruction_norm": float(np.linalg.norm(k["reconstruct_lb"](L))),
                    }
                    if prev is None:
                        info.update(delta=0.0,delta_existing_rows=0.0,delta_from_initial=0.0,
                                    added_rows=0, binary_u_flip_fraction=None, binary_v_flip_fraction=None)
                    else:
                        pw=prev[f"W{layer}"]
                        info["delta"]=diff_matrix(pw,W)
                        info["delta_existing_rows"]=float(np.linalg.norm(W[:pw.shape[0]]-pw))
                        info["added_rows"]=int(W.shape[0]-pw.shape[0])
                        info["delta_from_initial"]=diff_matrix(initial[f"W{layer}"],W)
                        pl=prev[f"L{layer}"]
                        info["binary_u_flip_fraction"]=float(np.mean(L["Ub"][:pl["Ub"].shape[0]] != pl["Ub"]))
                        info["binary_v_flip_fraction"]=float(np.mean(L["Vb"][:pl["Vb"].shape[0]] != pl["Vb"]))
                    rec[f"W{layer}"]=info
                np.save(os.path.join(folder,f"E_t{turn}.npy"),m.E)
                rec["E"]={
                    "frobenius":float(np.linalg.norm(m.E)),
                    "delta":0.0 if prev is None else diff_matrix(prev["E"],m.E),
                    "file":os.path.relpath(os.path.join(folder,f"E_t{turn}.npy"),OUT)
                }
                if extra:
                    rec.update(extra)
                return rec

            def capture():
                return {"W1":m.W1.copy(),"W2":m.W2.copy(),"E":m.E.copy(),
                        "L1":copy.deepcopy(m.L1),"L2":copy.deepcopy(m.L2)}

            initial=capture()
            r.setdefault("kivy_shadow_initial",{})[name]=record(0,None)
            prev=initial
            for t in r["turns"]:
                details=[]
                sequence=[("user",t["prompt"])]
                if cfg["reply"]:
                    sequence.append(("model",t["reply"]))
                for who,text in sequence:
                    tokens=text.lower().split()
                    unknown=sum(tok not in m.stoi for tok in tokens)
                    added=0
                    if cfg["grow"]:
                        for word in m.unknown_words(text):
                            if m.add_word(word):
                                added+=1
                    before1=m.W1.copy()
                    before2=m.W2.copy()
                    m.online_update(text)
                    ids=m.tokenize(text)
                    details.append({
                        "side":who,"tokens":len(tokens),
                        "previously_unknown_tokens":int(unknown),"added_words":added,
                        "skipped_training":bool(len(ids)<2),
                        "drift1":float(m.drift1),"drift2":float(m.drift2),
                        "training_delta_W1":float(np.linalg.norm(m.W1-before1)),
                        "training_delta_W2":diff_matrix(before2,m.W2),
                    })
                extra={"updates":details}
                # Decompose W1 change into weight decay alone and the remainder.
                # Each turn: 2 texts (or 1) x 2 online steps x 2 _step calls = 8 (or 4).
                # Weight decay applies even when the preceding gradient is zero.
                W0=initial["W1"]
                steps=4*len(sequence)*t["turn"]
                extra["cumulative_online_steps"]=steps
                if name=="growing_both":
                    c=np.asarray(t["coord"],dtype=np.float32)
                    extra["coord_feedback_bias_norm"]=float(np.linalg.norm((c@m.W_fb)*0.06))
                rec=record(t["turn"],prev,extra)
                t.setdefault("kivy_shadow",{})[name]=rec
                prev=capture()
            save_json(os.path.join(folder,"vocabulary.json"),m.words)
        print("shadow done",rid,flush=True)

    for r in runs:
        prev_m=np.zeros(8); prev_c=np.zeros(8)
        for t in r["turns"]:
            ma=np.asarray(t["marks"],dtype=float); co=np.asarray(t["coord"],dtype=float)
            t["marks_mean"]=float(ma.mean()); t["marks_std"]=float(ma.std())
            t["marks_norm"]=float(np.linalg.norm(ma))
            t["marks_zero_dims"]=int(np.sum(ma==0))
            t["coord_mean"]=float(co.mean()); t["coord_std"]=float(co.std())
            t["coord_norm"]=float(np.linalg.norm(co))
            t["marks_delta"]=float(np.linalg.norm(ma-prev_m))
            t["coord_delta"]=float(np.linalg.norm(co-prev_c))
            t["stagnant"]=t["model_event"]["detector"]["stagnant"]
            t["max_abs_coord"]=float(np.max(np.abs(co)))
            t["max_abs_marks"]=float(np.max(np.abs(ma)))
            prev_m,prev_c=ma,co
    save_json(os.path.join(OUT,"internals.json"),runs)

    # Measure reconstruction-error variation caused only by re-randomizing ITQ.
    noise=[]
    for seed in [42,101]:
        m0,rng0=initials[seed]
        m=copy.deepcopy(m0)
        np.random.set_state(rng0)
        vals=[]
        for _ in range(20):
            m.align()
            vals.append([m.drift1,m.drift2])
        a=np.asarray(vals)
        noise.append({"seed":seed,"layer":["W1","W2"],"n":20,
                      "mean":a.mean(0).tolist(),"std":a.std(0,ddof=1).tolist(),
                      "min":a.min(0).tolist(),"max":a.max(0).tolist()})
    save_json(os.path.join(OUT,"itq_realignment_noise.json"),noise)

if __name__=="__main__":
    main()
