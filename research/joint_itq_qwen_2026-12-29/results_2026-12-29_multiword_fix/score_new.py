import json, os, re, sys
from collections import defaultdict
N = os.path.dirname(os.path.abspath(__file__))
DISPUTE = re.compile(r"disput|unsettl|conflict|unclear|ambig", re.I)
def has(text, keys): return any(k in text.lower() for k in keys)
def auto(r):
 t=r["reply"]; c=r["condition"]
 if c=="recall_restart": return has(t,r["keys1"]) and not r["asked_gate"]
 if c=="disputed": return has(t,r["keys1"]) and has(t,r["keys2"]) and bool(DISPUTE.search(t))
 if c=="teach_resolve": return has(t,r["keys1"]) and not has(t,r["keys2"])
 if c in ("dictionary","dictionary_after_teach"):
  return has(t,r["keys_dict"]) and not (has(t,r["keys_taught"]) or "cheese" in t.lower())
for size in (sys.argv[1:] or ["3b","7b"]):
 path=os.path.join(N,f"probe_teaching_{size}.json")
 if not os.path.exists(path): continue
 rs=json.load(open(path))
 for c in ("recall_restart","disputed","teach_resolve","dictionary","dictionary_after_teach"):
  sub=[r for r in rs if r["condition"]==c]
  print(size,c,f"{sum(bool(auto(r)) for r in sub)}/{len(sub)}","auto fails",[r["item"] for r in sub if not auto(r)])
 print("--- disputed",size)
 for r in rs:
  if r["condition"]=="disputed":
   print(r["item"],r["term"],"| skipped:",r["skipped"],"| warnings:",len(r["system_messages"]),"| asked:",r["asked_gate"])
   print("   ",r["meaning1"]," || ",r["meaning2"])
   print("   >",r["reply"])
