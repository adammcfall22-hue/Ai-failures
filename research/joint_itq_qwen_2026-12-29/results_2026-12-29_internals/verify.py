import os,json,re,csv,math
import numpy as np
from kivy_load import load_kivy_core
OUT=os.path.dirname(os.path.abspath(__file__))
runs=json.load(open(os.path.join(OUT,"internals.json")))
k=load_kivy_core()
A=json.load(open(os.path.join(OUT,"analysis.json")))
out={}

mismatch=[]
note_errors=[]
checked=0
for r in runs:
 if r["arm"]!="wrapped":continue
 for t in r["turns"]:
  s=t["request"]["system_prompt"]
  m=re.search(r"\[Distinction state:.*?\]",s)
  if not m:continue
  checked+=1
  ma=t["user"]["after"]["marks"]
  p=k["DistinctionProcess"]
  # Use float32 arrays as the wrapper does.
  cf=np.array(t["user"]["after"]["coord"],dtype=np.float32)
  mf=np.array(ma,dtype=np.float32)
  di=int(np.argmax(np.abs(cf)))
  ex=f"coord_dom=d{di}({float(cf[di]):+.2f}), marks_mean={float(mf.mean()):+.2f}]"
  if ex not in m.group():mismatch.append((r["run_id"],t["turn"],m.group(),ex))
  old=f"coord_dom=d{di}({float(cf[di]):+.2f}), marks_mean={float(np.array(ma).mean()):+.2f}"
  if old not in m.group():note_errors.append((r["run_id"],t["turn"],m.group()))
out["feedback_check"]={"checked":checked,"float32_mismatches":mismatch,"original_check_mismatches":note_errors}

stats={}
maxerr=0
saved=0
for arm in ["wrapped","baseline"]:
 for model in ["qwen2.5:3b","qwen2.5:7b"]:
  rr=[r for r in runs if r["arm"]==arm and r["model"]==model]
  acc={x:[] for x in ["total","decay","residual","w2total","w2existing","w2added","coord_lag","marks_lag"]}
  finals={x:[] for x in ["vocab","W2norm","W1cum","W1decaycum","W1nondecaycum","fixedW2recon","fixedW1recon"]}
  controls=[]
  for r in rr:
   init=np.load(os.path.join(OUT,r["kivy_shadow_initial"]["growing_both"]["W1"]["file"]))
   for v in ["growing_both","fixed_user","fixed_both"]:
    for t in r["turns"]:
     z=t["kivy_shadow"][v]
     for l in [1,2]:
      fn=z[f"W{l}"]["file"];W=np.load(os.path.join(OUT,fn));saved+=1
      if t["turn"]==8:
       folder=os.path.dirname(os.path.join(OUT,fn))
       L={f:np.load(os.path.join(folder,f"L{l}_{f}_t8.npy")) for f in ["Ub","Vb","h","l","g"]}
       maxerr=max(maxerr,abs(k["_factor_error"](W,L)-z[f"W{l}"]["reconstruction_error"]))
   prevW1=init.copy()
   prevW2=np.load(os.path.join(OUT,r["kivy_shadow_initial"]["growing_both"]["W2"]["file"]))
   for t in r["turns"]:
    z=t["kivy_shadow"]["growing_both"]
    W1=np.load(os.path.join(OUT,z["W1"]["file"]))
    decay=(.999**8)*prevW1
    acc["total"].append(z["W1"]["delta"])
    acc["decay"].append(float(np.linalg.norm(prevW1-decay)))
    acc["residual"].append(float(np.linalg.norm(W1-decay)))
    prevW1=W1
    W2=np.load(os.path.join(OUT,z["W2"]["file"]))
    acc["w2total"].append(z["W2"]["delta"])
    acc["w2existing"].append(z["W2"]["delta_existing_rows"])
    acc["w2added"].append(float(np.linalg.norm(W2[prevW2.shape[0]:])))
    prevW2=W2
    vec=np.array(t["model_event"]["vector"])
    acc["coord_lag"].append(float(np.linalg.norm(np.array(t["coord"])-vec)))
    acc["marks_lag"].append(float(np.linalg.norm(np.array(t["marks"])-vec)))
    controls.append((t["turn"],t["rep_count"],round(t["temp"],3),round(t["fb_eff"],3),t["repeat_penalty"]))
   t=r["turns"][-1];z=t["kivy_shadow"]["growing_both"]
   f=t["kivy_shadow"]["fixed_both"]
   finals["vocab"].append(z["vocab_size"]);finals["W2norm"].append(z["W2"]["frobenius"])
   finals["W1cum"].append(z["W1"]["delta_from_initial"])
   decay=init*(.999**64)
   finals["W1decaycum"].append(float(np.linalg.norm(init-decay)))
   finals["W1nondecaycum"].append(float(np.linalg.norm(prevW1-decay)))
   finals["fixedW2recon"].append(f["W2"]["reconstruction_error"])
   finals["fixedW1recon"].append(f["W1"]["reconstruction_error"])
  stats[f"{model}|{arm}"]={"mean":{a:round(float(np.mean(v)),4) for a,v in acc.items()},
    "final_mean":{a:round(float(np.mean(v)),4) for a,v in finals.items()},
    "controls_by_turn":{str(i):sorted(set(str(c[1:]) for c in controls if c[0]==i)) for i in range(1,9)}}
out["decomposition"]=stats
out["saved_matrices_checked"]=saved
out["max_reconstruction_recompute_error"]=maxerr
out["fixed_vocab_unknown"]=A["fixed_vocab_unknown"]
out["identity"]=A["same_scenario_seed_weight_identity"]
out["sanity"]=A["projection_sanity_unrelated_texts"]
out["small_p"]={}
for name,cs in A["correlations"].items():
 out["small_p"][name]={c["metric"]:[c["rho"],c["p"],c.get("p_holm"),c["partial_rho"],c["partial_p"],c.get("partial_p_holm")] for c in cs if c["metric"] in ["recon_W2","dW2","min_history_dist","coord_delta","marks_std"]}

# Additional correlations between added vocabulary and W2 change.
def rank(a):
 a=np.asarray(a);order=np.argsort(a);r=np.empty(len(a));i=0
 while i<len(a):
  j=i
  while j+1<len(a) and a[order[j+1]]==a[order[i]]:j+=1
  r[order[i:j+1]]=(i+j)/2;i=j+1
 return r
def sp(a,b):return float(np.corrcoef(rank(a),rank(b))[0,1])
extra={}
for model in ["qwen2.5:3b","qwen2.5:7b"]:
 ts=[t for r in runs if r["arm"]=="wrapped" and r["model"]==model for t in r["turns"] if t["turn"]>=2]
 added=[t["kivy_shadow"]["growing_both"]["W2"]["added_rows"] for t in ts]
 extra[model]={
 "added_words_vs_dW2":sp(added,[t["kivy_shadow"]["growing_both"]["W2"]["delta"] for t in ts]),
 "added_words_vs_jaccard":sp(added,[t["jaccard_bigram_prev"] for t in ts]),
 "vocab_vs_reconW2":sp([t["kivy_shadow"]["growing_both"]["vocab_size"] for t in ts],[t["kivy_shadow"]["growing_both"]["W2"]["reconstruction_error"] for t in ts]),
 "dW2existing_vs_jaccard":sp([t["kivy_shadow"]["growing_both"]["W2"]["delta_existing_rows"] for t in ts],[t["jaccard_bigram_prev"] for t in ts]),
 "fixed_dW2_vs_jaccard":sp([t["kivy_shadow"]["fixed_both"]["W2"]["delta"] for t in ts],[t["jaccard_bigram_prev"] for t in ts])}
out["vocabulary_correlations"]=extra

# Compare baselines: number of stagnant turns.
out["baseline_stagnant"]={m:sum(t["stagnant"] for r in runs if r["arm"]=="baseline" and r["model"]==m for t in r["turns"]) for m in ["qwen2.5:3b","qwen2.5:7b"]}
json.dump(out,open(os.path.join(OUT,"verification.json"),"w"),indent=2)
print(json.dumps(out,indent=1))
