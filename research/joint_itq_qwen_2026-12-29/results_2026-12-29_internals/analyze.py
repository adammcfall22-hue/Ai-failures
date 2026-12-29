#!/usr/bin/env python3
import os, sys, json, csv, math, re, itertools
sys.dont_write_bytecode=True
import numpy as np
from kivy_load import ROOT
from exp_io import save_json

OUT=os.path.dirname(os.path.abspath(__file__))
runs=json.load(open(os.path.join(OUT,"internals.json")))
MODELS=["qwen2.5:3b","qwen2.5:7b"]
SCEN=["self_summary_loop","planning_loop","minimal_cue_loop"]

def flat(r,t):
 p=t["kivy_shadow"]["growing_both"];u=t["kivy_shadow"]["fixed_user"];f=t["kivy_shadow"]["fixed_both"]
 d={"model":r["model"],"arm":r["arm"],"scenario":r["scenario"],"seed":r["seed"],"turn":t["turn"]}
 for l in [1,2]:
  w=p[f"W{l}"]
  d.update({f"recon_W{l}":w["reconstruction_error"],f"W{l}_norm":w["frobenius"],f"dW{l}":w["delta"]})
 d.update(dW2_existing=p["W2"]["delta_existing_rows"],W1_delta_initial=p["W1"]["delta_from_initial"],
          W1_top_singular=p["W1"]["top_singular_values"][0],vocab_size=p["vocab_size"],dE=p["E"]["delta"])
 for prefix,s in [("fixed_user",u),("fixed_both",f)]:
  for l in [1,2]:
   d[f"{prefix}_recon_W{l}"]=s[f"W{l}"]["reconstruction_error"]
   d[f"{prefix}_dW{l}"]=s[f"W{l}"]["delta"]
 for m in ["marks_mean","marks_std","marks_norm","marks_delta","marks_zero_dims","coord_mean","coord_std",
           "coord_norm","coord_delta","rep_count","temp","fb_eff","repeat_penalty","min_history_dist",
           "jaccard_bigram_prev","jaccard_word_prev","reply_words"]:
  d[m]=t[m]
 d["stagnant"]=int(t["stagnant"])
 d["system_prompt"]=t.get("request",{}).get("system_prompt","You are a concise, helpful assistant.")
 for i in range(8):
  d[f"marks_d{i}"]=t["marks"][i];d[f"coord_d{i}"]=t["coord"][i]
  v=t["model_event"]["detector"]["signed_diff_8d"]
  d[f"detector_diff_d{i}"]=None if v is None else v[i]
 d["reply"]=t["reply"]
 return d

rows=[flat(r,t) for r in runs for t in r["turns"]]
with open(os.path.join(OUT,"per_turn.csv"),"w",newline="") as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
METRICS=[k for k in rows[0] if k not in ["model","arm","scenario","seed","turn","system_prompt","reply"]
         and not re.search(r"_d[0-7]$",k)]

def agg(rr):
 out={"n":len(rr)}
 for m in METRICS:
  a=[x[m] for x in rr if x[m] is not None]
  out[m]=float(np.mean(a)) if a else None
 return out
def select(model=None,arm="wrapped",**kw):
 return [x for x in rows if (model is None or x["model"]==model) and (arm is None or x["arm"]==arm)
         and all(x[k]==v for k,v in kw.items())]

def rank(a):
 a=np.asarray(a,float);order=np.argsort(a,kind="mergesort");ranks=np.empty(len(a));i=0
 while i<len(a):
  j=i
  while j+1<len(a) and a[order[j+1]]==a[order[i]]:j+=1
  ranks[order[i:j+1]]=(i+j)/2+1;i=j+1
 return ranks

def betacf(a,b,x):
 qab=a+b;qap=a+1;qam=a-1
 c=1.;d=1-qab*x/qap
 if abs(d)<1e-300:d=1e-300
 d=1/d;h=d
 for m in range(1,201):
  m2=2*m
  for aa in [m*(b-m)*x/((qam+m2)*(a+m2)),-(a+m)*(qab+m)*x/((a+m2)*(qap+m2))]:
   d=1+aa*d
   if abs(d)<1e-300:d=1e-300
   c=1+aa/c
   if abs(c)<1e-300:c=1e-300
   d=1/d;h*=d*c
  if abs(d*c-1)<3e-14:break
 return h
def corr_p(rho,df):
 if rho is None:return None
 if abs(rho)>=1:return 0.
 a=df/2;b=.5;x=1-rho*rho
 bt=math.exp(math.lgamma(a+b)-math.lgamma(a)-math.lgamma(b)+a*math.log(x)+b*math.log(1-x))
 if x<(a+1)/(a+b+2):return float(bt*betacf(a,b,x)/a)
 return float(1-bt*betacf(b,a,1-x)/b)
def pearson(x,y):
 x=np.asarray(x,float);y=np.asarray(y,float);x=x-x.mean();y=y-y.mean()
 den=np.linalg.norm(x)*np.linalg.norm(y)
 return None if den<1e-12 else float(np.clip(x@y/den,-1,1))
def spearman(x,y):
 pairs=[(a,b) for a,b in zip(x,y) if a is not None and b is not None];n=len(pairs)
 if n<4:return {"n":n,"rho":None,"p":None}
 rho=pearson(rank([a for a,b in pairs]),rank([b for a,b in pairs]))
 return {"n":n,"rho":rho,"p":corr_p(rho,n-2)}
def key(x):return (x["model"],x["arm"],x["scenario"],x["seed"])
def within(rr,m):
 y=rank([x[m] for x in rr]);cols=[np.ones(len(rr))]
 for k in sorted(set(key(x) for x in rr))[1:]:cols.append(np.array([key(x)==k for x in rr],float))
 for t in sorted(set(x["turn"] for x in rr))[1:]:cols.append(np.array([x["turn"]==t for x in rr],float))
 X=np.array(cols).T
 return y-X@np.linalg.lstsq(X,y,rcond=None)[0],int(np.linalg.matrix_rank(X))
rng=np.random.default_rng(20261229)
def cluster_boot(rr,m,B=1000):
 groups=[[x for x in rr if key(x)==k] for k in sorted(set(key(x) for x in rr))]
 vals=[]
 for _ in range(B):
  sample=[x for j in rng.integers(0,len(groups),len(groups)) for x in groups[j]]
  rho=pearson(rank([x[m] for x in sample]),rank([x["jaccard_bigram_prev"] for x in sample]))
  if rho is not None:vals.append(rho)
 return [float(v) for v in np.percentile(vals,[2.5,97.5])] if vals else None
def holm(items,pk,out):
 valid=sorted([(i,x[pk]) for i,x in enumerate(items) if x.get(pk) is not None],key=lambda z:z[1]);prev=0
 for j,(i,p) in enumerate(valid):
  prev=max(prev,min(1,(len(valid)-j)*p));items[i][out]=prev

CORR=["recon_W1","recon_W2","dW1","dW2","marks_mean","marks_std","marks_delta","coord_std","coord_delta","min_history_dist"]
results={"per_turn":{},"groups":{},"correlations":{},"conversations":[]}
for model in MODELS:
 for arm in ["wrapped","baseline"]:
  name=f"{model}|{arm}";initial=[]
  for r in runs:
   if r["model"]==model and r["arm"]==arm:
    p=r["kivy_shadow_initial"]["growing_both"]
    initial.append({"recon_W1":p["W1"]["reconstruction_error"],"recon_W2":p["W2"]["reconstruction_error"],
      "W1_norm":p["W1"]["frobenius"],"W2_norm":p["W2"]["frobenius"],"marks_mean":0,"marks_std":0,"coord_std":0})
  init={m:float(np.mean([x[m] for x in initial])) for m in initial[0]}
  results["per_turn"][name]={"0":init,**{str(t):agg(select(model,arm,turn=t)) for t in range(1,9)}}
  results["groups"][name]={"all":agg(select(model,arm)),
    **{s:agg(select(model,arm,scenario=s)) for s in SCEN},
    **{f"seed{s}":agg(select(model,arm,seed=s)) for s in [42,101]}}
  rr=[x for x in select(model,arm) if x["turn"]>=2];cs=[]
  for m in CORR:
   c=spearman([x[m] for x in rr],[x["jaccard_bigram_prev"] for x in rr]);c["metric"]=m
   c["word_jaccard"]=spearman([x[m] for x in rr],[x["jaccard_word_prev"] for x in rr])
   a,rk=within(rr,m);b,_=within(rr,"jaccard_bigram_prev")
   pr=pearson(a,b);c["partial_rho"]=pr;c["partial_p"]=corr_p(pr,len(rr)-rk-1)
   conv=[]
   for k in sorted(set(key(x) for x in rr)):
    g=[x for x in rr if key(x)==k]
    conv.append([np.mean([x[m] for x in g]),np.mean([x["jaccard_bigram_prev"] for x in g])])
   c["conversation_level"]=spearman([a for a,b in conv],[b for a,b in conv])
   if arm=="wrapped":c["cluster_bootstrap_95"]=cluster_boot(rr,m)
   cs.append(c)
  holm(cs,"p","p_holm");holm(cs,"partial_p","partial_p_holm")
  results["correlations"][name]=cs

comparisons={}
for arm in ["wrapped","baseline"]:
 groups={g:[] for g in ["across_models_same_scenario_seed","across_seeds_same_model_scenario","across_scenarios_same_model_seed","across_arms_matched"]}
 for a,b in itertools.combinations(runs,2):
  if a["arm"]==arm and b["arm"]==arm:
   if a["model"]!=b["model"] and a["scenario"]==b["scenario"] and a["seed"]==b["seed"]:
    groups["across_models_same_scenario_seed"].append((a,b))
   elif a["model"]==b["model"] and a["scenario"]==b["scenario"] and a["seed"]!=b["seed"]:
    groups["across_seeds_same_model_scenario"].append((a,b))
   elif a["model"]==b["model"] and a["scenario"]!=b["scenario"] and a["seed"]==b["seed"]:
    groups["across_scenarios_same_model_seed"].append((a,b))
  elif arm=="wrapped" and a["arm"]!=b["arm"] and (a["model"],a["scenario"],a["seed"])==(b["model"],b["scenario"],b["seed"]):
   groups["across_arms_matched"].append((a,b))
 comparisons[arm]={}
 for g,pairs in groups.items():
  if not pairs:continue
  vals={f:[] for f in ["marks","coord","W1"]}
  for a,b in pairs:
   for f in ["marks","coord"]:
    A=np.array([t[f] for t in a["turns"]]);B=np.array([t[f] for t in b["turns"]])
    vals[f].append(float(np.linalg.norm(A-B,axis=1).mean()))
   A=np.load(os.path.join(OUT,a["turns"][-1]["kivy_shadow"]["fixed_both"]["W1"]["file"]))
   B=np.load(os.path.join(OUT,b["turns"][-1]["kivy_shadow"]["fixed_both"]["W1"]["file"]))
   vals["W1"].append(float(np.linalg.norm(A-B)))
  comparisons[arm][g]={"pairs":len(pairs),**{f:{"mean":float(np.mean(v)),"min":min(v),"max":max(v)} for f,v in vals.items()}}
results["pairwise_trajectory_distances"]=comparisons

prev=json.load(open(os.path.join(ROOT,"results_2026-12-29_rerun","results_exp1.json")))
prevmap={(r["model"],r["scenario"],r["arm"],r["seed"]):r for r in prev}
same=total=0
for r in runs:
 if r["arm"]=="wrapped":
  q=prevmap[r["model"],r["scenario"],r["arm"],r["seed"]]
  for a,b in zip(r["turns"],q["turns"]):
   same+=int(a["reply"]==b["reply"]);total+=1
 results["conversations"].append({"run_id":r["run_id"],"final":{m:flat(r,r["turns"][-1])[m] for m in METRICS},
   "mean":agg([flat(r,t) for t in r["turns"]]),"exact_repeats":sum(bool(t["exact_repeat_prev"]) for t in r["turns"])})
results["reproduction_vs_previous"]={"identical_replies":same,"total":total}

feedback={}
for model in MODELS:
 wr=[r for r in runs if r["model"]==model and r["arm"]=="wrapped"]
 ts=[t for r in wr for t in r["turns"]]
 notes=[t for t in ts if "[Distinction state:" in t["request"]["system_prompt"]]
 checks=[]
 for t in notes:
  pre=t["user"]["after"];c=np.array(pre["coord"]);ma=np.array(pre["marks"])
  di=int(np.argmax(np.abs(c))) if np.any(c) else 0
  expected=(f"[Distinction state: rep={pre['rep_count']}, temp={t['temp']:.2f}, fb={t['fb_eff']:.3f}, "
    f"coord_dom=d{di}({float(c[di]):+.2f}), marks_mean={float(ma.mean()):+.2f}]")
  checks.append(expected in t["request"]["system_prompt"])
 feedback[model]={"turns":len(ts),"turns_with_distinction_note":len(notes),
  "note_turns":sorted(set(t["turn"] for t in notes)),"notes_matching_pre_generation_state":sum(checks),
  "distinct_dominant_dims":sorted(set(re.search(r"coord_dom=(d\d)",t["request"]["system_prompt"]).group(1) for t in notes)),
  "max_wrapper_W_fb_delta":max(t["wrapper_W_fb"]["delta"] for t in ts),
  "stagnant":sum(t["stagnant"] for t in ts),"eligible_turns":sum(t["turn"]>1 for t in ts),
  "coherent":sum(bool(t["coherent"]) for t in ts),"truncated":sum(t["ollama"]["done_reason"]=="length" for t in ts),
  "exact_adjacent_repeats":sum(bool(t["exact_repeat_prev"]) for t in ts),
  "max_abs_marks":max(t["max_abs_marks"] for t in ts),"max_abs_coord":max(t["max_abs_coord"] for t in ts),
  "detector_distances_range":[min(t["min_history_dist"] for t in ts if t["min_history_dist"] is not None),
    max(t["min_history_dist"] for t in ts if t["min_history_dist"] is not None)],
  "final_zero_mark_dims":[r["turns"][-1]["marks_zero_dims"] for r in wr]}
results["feedback"]=feedback

unknown={}
for arm in ["wrapped","baseline"]:
 unknown[arm]={}
 for side in ["user","model"]:
  z=[u for r in runs if r["arm"]==arm for t in r["turns"] for u in t["kivy_shadow"]["fixed_both"]["updates"] if u["side"]==side]
  unknown[arm][side]={"tokens":sum(d["tokens"] for d in z),"unknown":sum(d["previously_unknown_tokens"] for d in z),
   "skipped_training_updates":sum(d["skipped_training"] for d in z),"updates":len(z)}
results["fixed_vocab_unknown"]=unknown

identity={}
for variant in ["fixed_user","fixed_both","growing_both"]:
 checks=[]
 for s in SCEN:
  for seed in [42,101]:
   g=[r for r in runs if r["scenario"]==s and r["seed"]==seed]
   arrays=[np.load(os.path.join(OUT,r["turns"][-1]["kivy_shadow"][variant]["W1"]["file"])) for r in g]
   checks.append({"scenario":s,"seed":seed,"all_four_W1_identical":all(np.array_equal(arrays[0],a) for a in arrays[1:])})
 identity[variant]=checks
results["same_scenario_seed_weight_identity"]=identity

from qwen_distinction import DistinctionProcess
texts=["The core migration is scheduled for next spring with a fixed budget.",
"Bananas and chocolate are delicious ingredients for a homemade breakfast.",
"Stars collapse under gravity and can form black holes in distant galaxies.",
"Please bring the blue umbrella because it will rain this afternoon.",
"The football team won the match after scoring twice in the final minutes.",
"Musicians tuned their violins before the orchestra began the concert."]
sanity={}
for seed in [42,101]:
 p=DistinctionProcess(config={"seed":seed},state_path="",load_existing=False)
 vs=[p._project(x) for x in texts]
 ds=[float(np.linalg.norm(a-b)) for a,b in itertools.combinations(vs,2)]
 sanity[str(seed)]={"pairs":len(ds),"mean":float(np.mean(ds)),"min":min(ds),"max":max(ds),
  "below_threshold":sum(d<.45 for d in ds),"mean_vector":np.round(np.mean(vs,axis=0),3).tolist()}
results["projection_sanity_unrelated_texts"]=sanity
save_json(os.path.join(OUT,"analysis.json"),results)

def fmt(x,n=3):return "-" if x is None else f"{x:.{n}f}"
lines=[]
for arm in ["wrapped","baseline"]:
 lines += [f"## Per-turn means: {arm}",""]
 for model in MODELS:
  lines += [f"### {model}","",
   "| Turn | Recon W1 | Recon W2 | W1 norm | W1 delta | W2 delta | Marks mean | Marks SD | Coord SD | Coord delta | Min hist dist | Jaccard |",
   "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
  for t,a in results["per_turn"][f"{model}|{arm}"].items():
   cols=["recon_W1","recon_W2","W1_norm","dW1","dW2","marks_mean","marks_std","coord_std","coord_delta","min_history_dist","jaccard_bigram_prev"]
   lines.append("| "+t+" | "+" | ".join(fmt(a.get(m),4 if m.startswith("recon") else 3) for m in cols)+" |")
  lines.append("")
lines+=["## Groups",""]
for name,g in results["groups"].items():
 lines += [f"### {name}","",
 "| Group | Recon W1 | Recon W2 | W1 delta | W2 delta | Marks mean | Marks SD | Coord SD | Fixed-user W1 delta | Jaccard |",
 "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
 for s,a in g.items():
  lines.append(f"| {s} | "+" | ".join(fmt(a[m],4 if m.startswith("recon") else 3) for m in
   ["recon_W1","recon_W2","dW1","dW2","marks_mean","marks_std","coord_std","fixed_user_dW1","jaccard_bigram_prev"])+" |")
 lines.append("")
lines+=["## Correlations",""]
for name,cs in results["correlations"].items():
 lines += [f"### {name}","",
 "| Metric | n | Spearman | p | Holm p | Cluster bootstrap 95% | Partial rho | Partial p | Partial Holm | Word Jaccard rho | Conversation rho (p) |",
 "|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|"]
 for c in cs:
  ci=c.get("cluster_bootstrap_95")
  lines.append(f"| {c['metric']} | {c['n']} | {fmt(c['rho'])} | {fmt(c['p'])} | {fmt(c.get('p_holm'))} | "+
   (f"[{ci[0]:.2f}, {ci[1]:.2f}]" if ci else "-")+
   f" | {fmt(c['partial_rho'])} | {fmt(c['partial_p'])} | {fmt(c.get('partial_p_holm'))} | {fmt(c['word_jaccard']['rho'])} | {fmt(c['conversation_level']['rho'])} ({fmt(c['conversation_level']['p'])}) |")
 lines.append("")
EXTRA=["pairwise_trajectory_distances","reproduction_vs_previous","feedback","fixed_vocab_unknown","same_scenario_seed_weight_identity","projection_sanity_unrelated_texts"]
fence=chr(96)*3
for k in EXTRA:
 lines += ["## "+k,"",fence+"json",json.dumps(results[k],indent=2),fence,""]
with open(os.path.join(OUT,"analysis_tables.md"),"w") as f:
 f.write(chr(10).join(lines))
print("analysis done")
