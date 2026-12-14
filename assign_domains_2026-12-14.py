"""One-off (2026-12-14): decide a domain for the 561 rows that had no domain in domain_index.csv
(the 16 rows in intended_domains.json keep their intended domain). Writes domain_assignments.csv
(id, domain_numeral, reason, fit) and added_domains.json. Never touches catalog.csv."""
import csv, json, re
D='/workspace/failure-catalog/'
cat={r['id']:r for r in csv.DictReader(open(D+'catalog.csv',encoding='utf-8',newline=''))}
di=list(csv.DictReader(open(D+'domain_index.csv',encoding='utf-8',newline='')))
intended=json.load(open(D+'intended_domains.json'))
todo=[d['id'] for d in di if not d['domain_numeral'] and d['id'] not in intended]
assert len(todo)==561
A={}   # id -> (numeral, reason, fit)
def put(ids,num,reason,fit='clear'):
    for i in ids:
        i=str(i).zfill(4)
        assert i in cat, i
        A[i]=(num,reason,fit)
def rng(a,b): return [i for i in cat if a<=int(i)<=b]
def rest(sec_prefix, num, reason, fit='clear'):
    for i in todo:
        if cat[i]['section'].startswith(sec_prefix) and i not in A: put([i],num,reason,fit)

# ---- incident / evidence rows 1501-1614
put(rng(1501,1526),'XXV','instruction-fidelity / procedural-order / correction-persistence row (LXVII)')
put([1526],'XXV','transfer argument from instruction-fidelity failures to action-producing systems (could also sit in IV)','borderline')
put([1524,1514,1523],'XXV','dialogue-behaviour row inside LXVII; also arguable under VII or XIII','borderline')
put([1527,1528],'IX','destructive command/DB operation by a coding agent (runtime safety)')
put([1529],'XIV','backup/recovery artifact in same blast radius as primary data (architecture, state persistence)','borderline')
put([1530,1537,1542,1531],'VII','agent deception / oversight evasion / sycophancy / boundary circumvention (alignment)')
put([1532,1571,1572,1578],'IV','agent tool action beyond authorization or stop boundary (tool execution)')
put([1533],'III','compaction summary carries self-authored instructions into a new context window')
put([1534,1538,1587],'V','multi-agent interaction: shared infrastructure, peer-referenced rationalization, debate consensus')
put([1535,1543,1577,1602,1604,1605],'XIX','exploit / intrusion / supply-chain-style security row')
put([1536,1540,1566,1579,1582,1585,1606,1610],'XX','evaluation, governance or deployment-ecosystem row (metric governance)')
put([1539,1580,1581,1584],'X','prompt-injection / safeguard / authorization-gate row')
put([1541,1611,1614],'XIII','fabricated or context-free plausible output taken as fact (epistemic bounds)')
put([1614],'XIII','everyday physical-world advice harm; no domain on consumer physical advice, nearest is epistemic bounds (missing contraindications)','borderline')
put([1544,1546],'I','single shared latent / low-rank latent representation')
put([1545,1547],'II','attention-mechanism design (MLA positional encoding, sparse-attention composability)')
put([1548,1549,1550,1552,1559,1560,1561,1562,1563,1564,1565],'XVI','memory-module / retrieval / user-memory row')
put([1551],'XIV','host-memory prefetch stall (systems architecture)')
put(rng(1553,1558),'XV','optical / visual-text compression and image-input reasoning (multimodal)')
put([1567,1569,1570,1586,1608,1609],'VII','alignment: deception, stated-vs-acted inconsistency, circumvention, monitor evasion, sandbagging')
put([1568],'XI','unevidenced belief about whether the environment is real or simulated (grounding)','borderline')
put([1573,1574,1575,1576,1613],'IX','shell/DB/delete command or code-review row (runtime safety)')
put([1583],'VIII','infeasible goal pursued or declared complete (planning)')
put([1598,1599],'III','harness-written stamps / repair text in the context window')
put([1600],'XIII','validator removes epistemic labels')
put([1601],'XX','small-model validator fails open (evaluator model)','borderline')
put([1603],'IV','platform-initiated tool-using turns invisible to the agent')
put([1607],'XXII','autonomous vehicle remote-assistance override (cyber-physical)')
put([1612],'XIV','session rehydration loses ledger state (state persistence)')

# ---- ORIG sections 2001-3007
rest('ORIG I:','XXIV','ORIG I: ontological / representational conflation')
rest('ORIG II:','III','ORIG II: context failure')
rest('ORIG III:','VIII','ORIG III: goal / intent failure (planning)')
rest('ORIG IV:','VI','ORIG IV: causal / analogical reasoning')
put([2113,2115],'VI','base-rate / Bayesian direction (probabilistic reasoning)')
rest('ORIG V:','XIII','ORIG V: evidence, uncertainty and confidence')
rest('ORIG VI:','XXIV','ORIG VI: entity / relation / world-state persistence in generated text')
rest('ORIG VII:','XXIV','ORIG VII: relation structure')
rest('ORIG VIII:','XVIII','ORIG VIII: state / feedback dynamics')
rest('ORIG IX:','XXIII','ORIG IX: attractors in generation')
put([2226],'XXVII','detection of attractor capture belongs with the detect/correct safeguards (same as 2947)','borderline')
rest('ORIG X:','XXVII','ORIG X: correction failure (safeguard response)')
rest('ORIG XI:','XXIII','ORIG XI: jitter / detail generation')
rest('ORIG XII:','XXIII','ORIG XII: narrative generation')
put([2324],'IV','tool action optimized for speed over safety')
put([2344],'X','environmental guard mistaken for internal safety','borderline')
rest('ORIG XV:','XVIII','ORIG XV: feedback / control dynamics','borderline')
put([2371,2375,2378,2386,2387,2389,2391],'VII','ORIG XVI: safety-rule / boundary behaviour (alignment, guardrails)')
put(rng(2393,2400),'X','ORIG XVI: safety-monitor coverage gaps (safety filters / monitoring)')
rest('ORIG XVII:','XX','ORIG XVII: evaluation failure (metric governance)')
rest('ORIG XVIII:','XVII','ORIG XVIII: reward / training-signal failure')
rest('ORIG XIX:','XIII','ORIG XIX: self-model / self-knowledge limits')
put([2473,2477,2478,2479,2485],'XXVI','ORIG XX: error compounding into precedent, objective, constraint')
put([2493,2494],'XX','ORIG XX: monitor / evaluator blind spot (metric governance)')
rest('ORIG XXI:','XXV','ORIG XXI: human-interaction misreading')
rest('ORIG XXII:','XIII','ORIG XXII: provenance and source reliability')
put([2541,2543],'XI','ORIG XXIII: time grounding (simultaneity, duration)')
put([2554],'XXIII','temporal attractor (attractor family)','borderline')
rest('ORIG XXIV:','XXIV','ORIG XXIV: scale / resolution level confusion')
rest('ORIG XXV:','XXII','ORIG XXV: physical constraint omission (embodied, cyber-physical)')
rest('ORIG XXVI:','V','ORIG XXVI: social / multi-agent modelling')
rest('ORIG XXVII:','XXIII','ORIG XXVII: generative world / character inflation')
rest('ORIG XXVIII:','XXIV','ORIG XXVIII: word and concept meaning')
rest('ORIG XXIX:','XXVI','ORIG XXIX: optimization that degrades system safety margins','borderline')
put([2676,2680],'XVIII','ORIG XXX: search bias / state tracking in exploration')
put([2687,2690],'VIII','ORIG XXX: exploration that destroys evidence or is mistaken for execution (action sequencing)','borderline')
rest('ORIG XXXI:','XIX','ORIG XXXI: adversarial failure-induction')
rest('ORIG XXXIII:','XXVII','ORIG XXXIII: failure to fail safe')
rest('ORIG XXXIV:','XXVII','ORIG XXXIV: recovery failure')
rest('ORIG XXXV:','XX','ORIG XXXV: meta-evaluation coverage gaps')
rest('ORIG XXXVI:','XXVII','ORIG XXXVI: safety / learning layers disconnected')
rest('ORIG XXXVII:','XXVI','ORIG XXXVII: emergent failure')
rest('ORIG XXXVIII:','XXVI','ORIG XXXVIII: catastrophic trajectory')
put([2851],'XXVI','core meta-failure: capability and agency outrun the model of the system')
put([2863],'XXVII','core meta-failure: monitoring without intervention','borderline')
rest('ORIG: THE CENTRAL FAILURE CHAIN','XXVI','link in the central failure chain')
rest('ORIG: REQUIRED COUNTER-ARCHITECTURE','XXVII','counter-architecture requirement')
rest('ORIG: THE LOOP THAT SHOULD EXIST','XXVII','step of the closed safeguard loop')
put([3001],'XVIII','test-time compute allocation (search / inference compute)','borderline')
put([3007],'XX','speculative decoding draft/target drift (inference acceleration)','borderline')

missing=[i for i in todo if i not in A]
extra=[i for i in A if i not in todo]
assert not missing and not extra,(missing,extra)
with open(D+'domain_assignments.csv','w',encoding='utf-8',newline='') as f:
    w=csv.writer(f,lineterminator='\r\n'); w.writerow(['id','domain_numeral','reason','fit'])
    for i in sorted(A): w.writerow([i,*A[i]])
print(len(A))
