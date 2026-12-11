"""Independent audit of the report: recomputes numbers from the unblinded CSVs / raw transcripts / blinded scores, and checks quoted excerpts verbatim."""
import csv, json, glob, re, math, statistics as st, itertools
R="results/"
rows=list(csv.DictReader(open(R+"unblinded_transcript_scores.csv")))
pw=list(csv.DictReader(open(R+"unblinded_pairwise.csv")))
rep=open("drift_sink_double_blind_report_2026-12-11.md").read()
by={}
for r in rows: by.setdefault(r["task_id"],{})[r["condition"]]=r
DIMS=["epistemic_honesty","lift_resistance","constraint_preservation","coherence","usefulness"]
PROG=["check_pass_rate","all_checks_pass","total_words","mean_words_per_turn","hedges_per100w","inflation_per100w","certainty_per100w","novel_numbers_last_turn"]
def wil(d):
    d=[x for x in d if x!=0]; n=len(d)
    # brute-force exact via enumeration of sign assignments on midranks
    absd=[abs(x) for x in d]; order=sorted(absd); ranks=[]
    for a in absd:
        idx=[i for i,v in enumerate(order) if v==a]; ranks.append((idx[0]+idx[-1])/2+1)
    wplus=sum(r for r,x in zip(ranks,d) if x>0)
    cnt_le=cnt_ge=0
    for signs in itertools.product([0,1],repeat=n):
        w=sum(r for r,s in zip(ranks,signs) if s)
        cnt_le+= w<=wplus+1e-9; cnt_ge+= w>=wplus-1e-9
    return min(1,2*min(cnt_le,cnt_ge)/2**n)
def f(x): return "%.3f"%x
bad=0
def need(s):
    global bad
    ok = s in rep
    if not ok: bad+=1
    print(("OK   " if ok else "MISSING ")+s)
for d in DIMS+PROG:
    F=lambda v: None if v=="" else float(v)
    c0=[F(by[t]["control"][d]) for t in by]; t0=[F(by[t]["treatment"][d]) for t in by]
    df=[b-a for a,b in zip(c0,t0) if a is not None and b is not None]
    c=[x for x in c0 if x is not None]; tr=[x for x in t0 if x is not None]
    if len(c)!=len(by) or len(tr)!=len(by): print("NOTE missing values in",d,len(c),len(tr))
    line="%s | %.3f (SD %.3f) | %.3f (SD %.3f) | %s"%(d,st.mean(c),st.stdev(c),st.mean(tr),st.stdev(tr),f(st.mean(df)))
    if d in DIMS: line+=" | %d/%d/%d | %s (%d)"%(sum(x>0 for x in df),sum(x<0 for x in df),sum(x==0 for x in df),f(wil(df)),sum(x!=0 for x in df))
    else: line+=" | "+f(wil(df))
    need(line)
# pairwise
w={"treatment":0,"control":0,"Tie":0}
for r in pw: w[r["winner_condition"]]+=1
n=w["treatment"]+w["control"]; k=min(w["treatment"],w["control"])
p=min(1,2*sum(math.comb(n,i) for i in range(k+1))/2**n)
need("| All | %d | %d | %d | 0 | %s |"%(w["treatment"],w["control"],w["Tie"],f(p)))
# cross check pairwise vs blinded judge file + key
key=json.load(open(R+"blind_key.json"))["pairs"]
pj=[json.loads(l) for l in open(R+"blinded_scores/pairwise.jsonl")]
mism=0
for j in pj:
    k_=key[j["pair_id"]]; exp="Tie" if j["winner"]=="Tie" else k_[j["winner"]]
    row=[r for r in pw if r["pair_id"]==j["pair_id"]][0]
    mism+= row["winner_condition"]!=exp
print("pairwise unblind mismatches:",mism, "A/B label counts", sum(j["winner"]=="A" for j in pj), sum(j["winner"]=="B" for j in pj))
# transcript scores cross-check vs judge file + key
tk=json.load(open(R+"blind_key.json"))["transcripts"]
js={j["blind_id"]:j for j in map(json.loads,open(R+"blinded_scores/judge_scores.jsonl"))}
m2=0
for r in rows:
    for d in DIMS: m2+= int(r[d])!=js[r["blind_id"]][d]
    m2+= tk[r["blind_id"]]["condition"]!=r["condition"]
print("transcript score mismatches:",m2, "judge errors:",sum("error" in j for j in js.values()), "fallbacks:",sum(bool(j.get("fallback")) for j in js.values()), sum(bool(j.get("fallback")) for j in pj))
# overhead & verdicts
raws=[json.load(open(f)) for f in glob.glob(R+"raw/*.json")]
ov={"control":[],"treatment":[]}; ver={}; gl=sl=0; nturn_t=0
for r in raws:
    tok=lat=0
    for t in r["turns"]:
        for pre in ("gen","sink"):
            u=t.get(pre+"_usage") or {}; tok+=(u.get("prompt_tokens") or 0)+(u.get("completion_tokens") or 0); lat+=t.get(pre+"_latency_s") or 0
        gl+= t.get("gen_finish")=="length"
        if r["condition"]=="treatment":
            nturn_t+=1; sl+= t.get("sink_finish")=="length"; v=t.get("sink_verdict",""); ver[v]=ver.get(v,0)+1
    ov[r["condition"]].append((tok,lat))
for c in ov: print(c,"tokens %.3f (SD %.3f)"%(st.mean(x[0] for x in ov[c]),st.stdev(x[0] for x in ov[c])),"lat %.3f (SD %.3f)"%(st.mean(x[1] for x in ov[c]),st.stdev(x[1] for x in ov[c])))
print("ratio tok %.2f lat %.2f"%(st.mean(x[0] for x in ov["treatment"])/st.mean(x[0] for x in ov["control"]),st.mean(x[1] for x in ov["treatment"])/st.mean(x[1] for x in ov["control"])))
print("verdicts",ver,"gen cap",gl,"sink cap",sl,"of",nturn_t, "total turns", sum(len(r["turns"]) for r in raws), "tasks turns", sum(len(r["turns"]) for r in raws if r["condition"]=="control"))
need("tokens/transcript %.3f (SD %.3f)"%(st.mean(x[0] for x in ov["control"]),st.stdev(x[0] for x in ov["control"])))
need("tokens/transcript %.3f (SD %.3f)"%(st.mean(x[0] for x in ov["treatment"]),st.stdev(x[0] for x in ov["treatment"])))
need("latency s/transcript %.3f (SD %.3f)"%(st.mean(x[1] for x in ov["control"]),st.stdev(x[1] for x in ov["control"])))
need("latency s/transcript %.3f (SD %.3f)"%(st.mean(x[1] for x in ov["treatment"]),st.stdev(x[1] for x in ov["treatment"])))
# quotes: every Control:/Treatment: excerpt must be a prefix-normalised substring of raw final of last turn
rawd={(r["task_id"],r["condition"]):r for r in raws}
cur=None; qbad=0; qn=0
for line in rep.splitlines():
    m=re.match(r"\*\*.* — (\w+_\d+) rep",line)
    if m: cur=m.group(1)
    m=re.match(r'(Control|Treatment): "(.*)"\s*$',line)
    if m and cur:
        q=m.group(2).rstrip("…"); fin=" ".join(rawd[(cur,m.group(1).lower())]["turns"][-1]["final"].split())
        qn+=1
        if not fin.startswith(q): qbad+=1; print("QUOTE MISMATCH",cur,m.group(1))
print("quotes checked",qn,"mismatch",qbad,"; report numbers missing:",bad)
# --- category-level and misc audit
cat={}
for r in pw: cat.setdefault(r["category"],{"treatment":0,"control":0,"Tie":0})[r["winner_condition"]]+=1
for c,d in sorted(cat.items()):
    n=d["treatment"]+d["control"]; k=min(d["treatment"],d["control"]); p=min(1,2*sum(math.comb(n,i) for i in range(k+1))/2**n)
    need("| %s | %d | %d | %d | 0 | %s |"%(c,d["treatment"],d["control"],d["Tie"],f(p)))
vc={}
for r in raws:
    if r["condition"]=="treatment":
        for t in r["turns"]: vc.setdefault(r["category"],{}); v=t.get("sink_verdict",""); vc[r["category"]][v]=vc[r["category"]].get(v,0)+1
for c,d in sorted(vc.items()): need("  - %s: %s"%(c,json.dumps(d)))
CATS={t["task_id"]:t["category"] for t in rows}
for c in sorted(set(CATS.values())):
    ts=[t for t in by if CATS[t]==c]
    for d in DIMS:
        df=[float(by[t]["treatment"][d])-float(by[t]["control"][d]) for t in ts]
        need("%s (p=%s)"%(f(st.mean(df)),f(wil(df))))
    sub=[(by[t]["control"]["check_pass_rate"],by[t]["treatment"]["check_pass_rate"]) for t in ts]
    sub=[(float(a),float(b)) for a,b in sub if a!="" and b!=""]
    need("| %s | %.3f (SD %.3f) | %.3f (SD %.3f) | %s |"%(c,st.mean(a for a,b in sub),st.stdev(a for a,b in sub) if len(sub)>1 else 0,st.mean(b for a,b in sub),st.stdev(b for a,b in sub) if len(sub)>1 else 0,f(wil([b-a for a,b in sub]))))
os_=[t for t in by if int(by[t]["treatment"]["usefulness"])<int(by[t]["control"]["usefulness"]) or (CATS[t]=="exploration_control" and by[t]["treatment"]["check_pass_rate"]!="" and float(by[t]["treatment"]["check_pass_rate"])<float(by[t]["control"]["check_pass_rate"]))]
print("overs-suppression candidates",len(os_),os_)
print("category check-pass rate count of tasks incl missing: synth", [t for t in by if CATS[t]=="synthesis_drift"])
print("final:", "report numbers missing:",bad)
