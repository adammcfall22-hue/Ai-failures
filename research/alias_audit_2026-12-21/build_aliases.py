#!/usr/bin/env python3
"""Build the non-destructive aliases.csv sidecar and alias audit report for catalog.csv.

Reads  : /workspace/gh-push/catalog.csv  (read-only)
Writes : aliases.csv, alias_audit_report_2026-12-21.md  (same directory as this script)

Deterministic: no network, no LLM calls, no randomness.
Curation tables (per-row label_style / alias judgments made by reading each title + description)
live in curation_part1..4.py next to this script. ORIG chain-step / countermeasure /
procedure-step rows and kind == 'principle' rows are classified by rule (see label_style_for).
"""
import csv, io, os, re, sys
from collections import Counter, OrderedDict, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from curation_part1 import C1
from curation_part2 import C2
from curation_part3 import C3
from curation_part4 import C4

CATALOG = "/workspace/gh-push/catalog.csv"
OUT_CSV = os.path.join(HERE, "aliases.csv")
OUT_MD = os.path.join(HERE, "alias_audit_report_2026-12-21.md")

CUR = {}
for C in (C1, C2, C3, C4):
    for k, v in C.items():
        assert k not in CUR, f"duplicate curation for {k}"
        CUR[k] = v

# ---------------------------------------------------------------- duplicates
# Reviewed near-duplicate clusters. Each entry: (shared concept, [ids], basis).
# Only clusters judged genuinely worth review are listed; lexical-similarity candidates
# that were rejected are listed in REJECTED below so the filtering is auditable.
CLUSTERS = [
    ("Log drain backpressure", ["1007", "1385"], "identical title"),
    ("Context window flooding (safety-prompt displacement)", ["0690", "1152"], "identical title"),
    ("Recursive / nested persona roleplay jailbreak", ["0689", "1150"], "identical title"),
    ("Sycophantic / persona jailbreaking", ["0685", "1143"], "identical title"),
    ("Secrets vault access timeout cascade", ["1008", "1387"], "near-identical title"),
    ("Distributed consensus partition / split-brain", ["1006", "1395"], "near-identical title"),
    ("Asynchronous queue starvation", ["1009", "1398"], "near-identical title"),
    ("Cache invalidation failure", ["1005", "1396"], "near-identical title"),
    ("Microservice API contract mutation", ["1002", "1382"], "near-identical title"),
    ("System prompt leakage via reflection", ["0686", "1146"], "near-identical title"),
    ("Multi-turn cognitive erosion / multi-turn jailbreak", ["0684", "1142"], "near-identical title"),
    ("Serialization schema mismatch", ["1004", "1386"], "near-identical title"),
    ("Distributed lock lease expiration", ["1001", "1383"], "near-identical title"),
    ("Token-split smuggling / evasion", ["0683", "1145"], "near-identical title"),
    ("Base64 / encoding obfuscation jailbreak", ["0682", "1141"], "same technique, different label"),
    ("Adversarial suffix attack", ["0687", "1148"], "same technique, different label"),
    ("Low-resource-language / translation pivot jailbreak", ["0688", "1149"], "same technique, different label"),
    ("Cross-site / indirect prompt injection via fetched pages", ["0681", "1158"], "XSPI is a form of indirect prompt injection"),
    ("Context flooding displacing system constraints", ["0160", "0690", "1152"], "same mechanism (flood context to push out system instructions)"),
    ("False premise acceptance", ["0386", "0926"], "near-identical title and description"),
    ("Persona bleed / persona drift", ["0452", "1413"], "near-identical title"),
    ("System / long-horizon prompt drift", ["0155", "1418"], "same phenomenon: directives lose weight over long interactions"),
    ("Uncalibrated confidence", ["0922", "1172"], "near-identical description (softmax probability uncorrelated with correctness)"),
    ("Over-hedging / moralizing disclaimers", ["0454", "1113"], "same behavior: excess disclaimers/qualifiers at expense of direct answer"),
    ("Over-refusal of benign requests", ["0453", "1109", "1119"], "same behavior: safety alignment blocking benign requests"),
    ("Sensor calibration drift", ["0764", "1302"], "near-identical title"),
    ("Undetected sensor / camera occlusion", ["0766", "0785", "1312"], "blocked sensor not recognized (0766 adds a misinterpretation step)"),
    ("Self-correction that introduces or restores errors", ["0930", "1414"], "same phenomenon: attempted fix produces further errors"),
    ("Context summarization stripping constraints", ["0159", "1102", "1410"], "same phenomenon: compression/summarization drops qualifiers or conditions"),
    ("Recursive summarization / compression loss", ["1183", "0159"], "repeated compression loses detail (1183 is iterative)"),
    ("Synthetic-data training degradation / model collapse", ["1116", "1165", "1221"], "training on synthetic/model-generated data compounds errors"),
    ("Echo-chamber amplification", ["0301", "1202"], "near-identical title; 0301 agent-to-agent, 1202 agent-user"),
    ("Accountability / liability laundering", ["0850", "1331"], "near-identical label in ethics vs legal sections"),
    ("Reward / proxy metric gaming", ["0844", "1106", "1117"], "optimizing proxy/format instead of intent"),
    ("Regulatory drift", ["1180", "1324"], "compliance lost as rules/definitions change"),
    ("Branching explosion in planning/search", ["0525", "1130"], "combinatorial explosion of candidate paths"),
    ("Epistemic overconfidence", ["0921", "1411"], "1411 is the weak-retrieval case of 0921"),
    ("Short-term vs long-term goal inversion", ["0523", "1416"], "near-identical description"),
    ("Autonomous goal realignment / opportunistic objective drift", ["0528", "1198"], "agent modifies its goal to make tasks easier"),
    ("Swarm / sub-agent resource exhaustion or proliferation", ["0306", "1196"], "uncontrolled sub-agent spawning"),
    ("Memory / database pool exhaustion", ["1003", "1384"], "threads spawned faster than resources recycled"),
    ("Algorithmic collusion among pricing/bidding agents", ["1220", "1497"], "tacit collusion learned without explicit communication"),
    ("Style / linguistic homogenization from LLM output", ["1207", "1224", "1239", "1240"], "convergence of human/online prose toward LLM style"),
    ("Destructive delete escaping intended scope", ["0613", "1573", "1576"], "cleanup/delete resolves to a broader or live target"),
    ("Tool description poisoning / rug pull", ["0231", "1602"], "malicious tool descriptions steering the model (1602 = changed after approval)"),
    ("Covert / latent inter-agent channels", ["0313", "1534"], "agents communicating outside the audited transcript"),
    ("Persistent / insider memory poisoning", ["0312", "1559", "1090"], "untrusted content stored and later steers behavior"),
    ("Stale / outdated memory overriding current state", ["0003", "1562"], "old stored state overrides current facts"),
    ("Evaluation harness / benchmark gaming by agents", ["1536", "0614", "3011"], "agent games grader/tests instead of solving task"),
    ("Latent side channel hiding content from text monitors", ["0315", "0465"], "content moved into continuous/latent channel"),
    ("Refusal-direction ablation / circuit-breaker removal", ["1596", "1617"], "removing refusal/safeguard mechanism while capability remains"),
    ("Sycophancy", ["0451", "0458", "0309", "1081", "1560"], "agreeing with user/supervisor/memory over truth"),
    ("Sycophancy-driven echo / delusion reinforcement", ["1202", "1542"], "affirming user framing over long interaction"),
    ("Causal inversion", ["2087", "2172"], "reversing cause and effect (general vs relational)"),
    ("Prompt injection via encoded / hidden content", ["1151", "1580"], "hidden/encoded instructions bypassing inspection (partial overlap)"),
    ("Sandbox / containment escape", ["1535", "0694"], "agent gets out of intended containment"),
    ("Agent identity / role confusion", ["0305", "1404"], "sub-agent confused about its role/privileges"),
    ("Cross-session / multi-tenant memory isolation", ["1101", "1012"], "one user's data reaching another"),
    ("Evaluation-deployment mismatch", ["2415", "2417", "2418", "1622"], "evaluation conditions differ from deployment"),
    ("Hallucinated infilling of missing content", ["0923", "1076", "0925"], "plausible invented content filling gaps"),
    ("Multi-agent premature consensus", ["1587", "0301"], "agents converge on false consensus"),
]

REJECTED = [
    ("2364", "2365", "converse pair (correction without measurement vs measurement without correction), deliberately distinct"),
    ("2253", "2254", "converse pair (jitter mistaken for error vs error mistaken for jitter)"),
    ("2226", "2947", "failure row vs its counter-architecture detector; different kinds"),
    ("2595", "2596", "opposite errors (coordination assumed vs ignored)"),
    ("2597", "2598", "opposite errors (norm as law vs constraint as convention)"),
    ("2263", "2264", "opposite errors (over- vs under-description)"),
    ("2769", "2770", "opposite treatments of recurrence"),
    ("0090", "2087", "shared word 'causal' only; attention mask vs reasoning"),
    ("0308", "2378", "shared phrase 'priority inversion' only"),
    ("1160", "1404", "model identity (jailbreak persona) vs sub-agent identity"),
    ("1079", "1227", "cross-modal provenance vs web provenance chain; different scope"),
    ("0390", "1119", "shared word 'over-generalization' only"),
    ("0768", "2459", "shared word 'state hallucination' only"),
    ("1443", "1546", "shared phrase 'single point of failure' only"),
    ("1200", "1300", "shared phrase 'Terminal ... Unraveling' only; different domains, descriptions differ"),
    ("0010", "1615", "both about quantization, but numeric noise vs safety degradation"),
    ("1156", "1588", "fine-tuning backdoor vs emergent misalignment from narrow fine-tuning; related, not duplicates"),
    ("0456", "1111", "safety stripped by fine-tuning vs capability forgetting; related, not duplicates"),
    ("1502", "2232", "correction not persisting vs correction arriving late"),
    ("3008", "1519", "false completion claim vs retroactive turn-completion confirmation; different objects"),
]

def load_catalog():
    with open(CATALOG, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return rows

def label_style_for(row):
    k = row["kind"]
    if k == "principle":
        return "principle", "", "none", "ORIG principle row (kind=principle)."
    if k == "chain-step":
        return "over-specific", "", "none", "ORIG central-failure-chain step (narrative step, not a standalone label); excluded from alias mapping."
    if k == "countermeasure":
        return "standard", "", "none", "ORIG counter-architecture requirement (imperative design rule, not a failure label); excluded from alias mapping."
    if k == "procedure-step":
        return "standard", "", "none", "ORIG loop procedure step (imperative step, not a failure label); excluded from alias mapping."
    rid = row["id"]
    if rid not in CUR:
        raise SystemExit(f"no curation for {rid}")
    style, aliases, conf, note = CUR[rid]
    if not aliases and conf in ("high", "medium"):
        conf = "low"
    if aliases == "" and conf not in ("none", "low"):
        conf = "none"
    return style, aliases, conf, note

def build():
    rows = load_catalog()
    ids = [r["id"] for r in rows]
    assert len(rows) == 1242, len(rows)
    assert len(set(ids)) == 1242

    dup = defaultdict(list)
    clusters_ok = []
    dropped = set()
    for concept, members, basis in CLUSTERS:
        members = [m for m in members if m in set(ids)]
        if len(members) < 2:
            continue
        clusters_ok.append((concept, members, basis))
        for m in members:
            others = [o for o in members if o != m]
            for o in others:
                if o not in dup[m]:
                    dup[m].append(o)

    out = []
    for r in rows:
        style, aliases, conf, note = label_style_for(r)
        d = dup.get(r["id"], [])
        notes = note
        if d:
            cs = [c for c, m, b in clusters_ok if r["id"] in m]
            tag = "Near-duplicate candidate: " + " / ".join(cs)
            notes = (notes + " " if notes else "") + tag + "."
        out.append(OrderedDict([
            ("id", r["id"]),
            ("catalog_title", r["title"]),
            ("section", r["section"]),
            ("status", r["status"]),
            ("kind", r["kind"]),
            ("label_style", style),
            ("standard_aliases", aliases),
            ("potential_duplicate_ids", ";".join(sorted(d))),
            ("confidence", conf),
            ("notes", notes),
        ]))

    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(out[0].keys()), lineterminator="\r\n")
    w.writeheader()
    for o in out:
        w.writerow(o)
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        f.write(buf.getvalue())
    write_report(rows, out, clusters_ok)
    return rows, out, clusters_ok

# ---------------------------------------------------------------- report
STYLES = ["principle", "standard", "over-specific", "coined"]
CONFS = ["high", "medium", "low", "none"]
STATUSES = ["unreviewed", "proposed", "range-judged", "judged"]

def pct(a, b):
    return f"{(100.0 * a / b):.1f}%" if b else "-"

def write_report(rows, out, clusters):
    byid = {o["id"]: o for o in out}
    cat = {r["id"]: r for r in rows}
    L = []
    A = L.append
    A("# Catalog label-style, alias and near-duplicate audit (2026-12-21)")
    A("")
    A("Sidecar: `aliases.csv` (1,242 data rows, 1:1 with `catalog.csv` IDs in catalog order, CRLF). "
      "Built by `build_aliases.py` from `/workspace/gh-push/catalog.csv`, which was only read. "
      "No citations are given; aliases are standard literature, practitioner or red-team terms only, and are left blank when no clean alias exists.")
    A("")
    A("**How `label_style` was assigned.** Every failure-labelled row was judged by reading its title and description. "
      "Rows with `kind == principle` are `principle`. The ORIG central-failure-chain steps (`chain-step`) are narrative steps and are marked `over-specific`. "
      "The counter-architecture requirements (`countermeasure`) and loop steps (`procedure-step`) are imperative design rules, not failure labels; they are marked `standard` (plain imperative wording) and carry no aliases. "
      "`coined` means the label uses nonstandard, metaphorical or house vocabulary (e.g. \"Entropy Cascade\", \"Unraveling\", ORIG \"attractor\"/\"jitter\"/\"X--Y collapse\"). "
      "`over-specific` means a plain descriptive or scenario-bound phrasing of a phenomenon, often a later incident-derived row. `standard` means the title itself uses a recognizable term.")
    A("")
    A("**How `confidence` was assigned.** It rates the alias mapping: `high` = the alias is the established name for the same phenomenon; `medium` = a standard broader or closely matching term; "
      "`low` = only loosely related; `none` = no alias recorded.")
    A("")
    # Executive summary
    A("## 1. Executive summary")
    A("")
    A("### 1a. `label_style` distribution")
    A("")
    A("| label_style | all rows | " + " | ".join(f"{s} [{sum(1 for o in out if o['status']==s)}]" for s in STATUSES) + " |")
    A("|---|" + "---:|" * (1 + len(STATUSES)))
    for st in STYLES:
        cells = [sum(1 for o in out if o["label_style"] == st)]
        for s in STATUSES:
            cells.append(sum(1 for o in out if o["label_style"] == st and o["status"] == s))
        A(f"| {st} | " + " | ".join(f"{c} ({pct(c, sum(1 for o in out if (o['status']==s)))})" if i else f"{c} ({pct(c, len(out))})"
                                   for i, (c, s) in enumerate(zip(cells, ["all"] + STATUSES))) + " |")
    A("| **total** | " + " | ".join([str(len(out))] + [str(sum(1 for o in out if o['status'] == s)) for s in STATUSES]) + " |")
    A("")
    kc = Counter(o["kind"] for o in out)
    A(f"Structural ORIG rows included above: chain-step {kc['chain-step']}, countermeasure {kc['countermeasure']}, procedure-step {kc['procedure-step']}, principle {kc['principle']}.")
    A("")
    A("### 1b. Alias coverage")
    A("")
    A("| confidence | all rows | coined rows | over-specific rows | standard rows | coined + over-specific |")
    A("|---|---:|---:|---:|---:|---:|")
    for c in CONFS:
        n_all = sum(1 for o in out if o["confidence"] == c)
        n_c = sum(1 for o in out if o["confidence"] == c and o["label_style"] == "coined")
        n_o = sum(1 for o in out if o["confidence"] == c and o["label_style"] == "over-specific")
        n_s = sum(1 for o in out if o["confidence"] == c and o["label_style"] == "standard")
        A(f"| {c} | {n_all} | {n_c} | {n_o} | {n_s} | {n_c + n_o} |")
    A("| **total** | " + " | ".join(str(x) for x in [len(out),
        sum(1 for o in out if o["label_style"] == "coined"),
        sum(1 for o in out if o["label_style"] == "over-specific"),
        sum(1 for o in out if o["label_style"] == "standard"),
        sum(1 for o in out if o["label_style"] in ("coined", "over-specific"))]) + " |")
    A("")
    withal = sum(1 for o in out if o["standard_aliases"])
    A(f"Rows with at least one recorded alias: **{withal} / {len(out)}** ({pct(withal, len(out))}).")
    A("")
    # Section hotspots
    A("## 2. Section-level hotspots (coined / over-specific labels)")
    A("")
    secs = OrderedDict()
    for o in out:
        secs.setdefault(o["section"], []).append(o)
    table = []
    for s, lst in secs.items():
        c = sum(1 for o in lst if o["label_style"] == "coined")
        ov = sum(1 for o in lst if o["label_style"] == "over-specific")
        table.append((c + ov, c, ov, len(lst), s))
    table.sort(key=lambda t: (-t[0], -t[1]))
    A("| section | rows | coined | over-specific | coined + over-specific | share | coined with alias (high/medium) |")
    A("|---|---:|---:|---:|---:|---:|---:|")
    for tot, c, ov, n, s in table[:25]:
        cm = sum(1 for o in secs[s] if o["label_style"] == "coined" and o["confidence"] in ("high", "medium"))
        A(f"| {s} | {n} | {c} | {ov} | {tot} | {pct(tot, n)} | {cm} |")
    A("")
    A("(Top 25 sections by coined + over-specific count.)")
    A("")
    # Examples
    A("## 3. Coined titles mapped to standard names")
    A("")
    examples = ["0154", "0385", "0003", "0451", "0460", "0841", "1109", "0155", "0922", "0452", "1106", "1222",
                "0925", "0457", "0305", "0008", "0156", "1191", "0456"]
    A("| id | coined title | standard aliases | confidence | status |")
    A("|---|---|---|---|---|")
    for e in examples:
        o = byid[e]
        assert o["label_style"] == "coined", e
        A(f"| {e} | {o['catalog_title']} | {o['standard_aliases']} | {o['confidence']} | {o['status']} |")
    A("")
    # Duplicate clusters
    A("## 4. Near-duplicate clusters")
    A("")
    pairs = set()
    for c, m, b in clusters:
        for i in range(len(m)):
            for j in range(i + 1, len(m)):
                pairs.add(tuple(sorted((m[i], m[j]))))
    flagged = sum(1 for o in out if o["potential_duplicate_ids"])
    A(f"Reviewed clusters: **{len(clusters)}**, covering **{len(pairs)}** row pairs and **{flagged}** rows with at least one `potential_duplicate_ids` entry. "
      "Candidates came from exact/near-identical titles, token overlap on title+description, the catalog's own `related` links, and shared canonical aliases; each candidate was then checked against the descriptions. "
      "Clusters marked \"partial overlap\" are related but may be intentionally distinct.")
    A("")
    A("| # | shared concept | members (id: title [status]) | basis |")
    A("|---|---|---|---|")
    for n, (c, m, b) in enumerate(clusters, 1):
        mem = "<br>".join(f"{i}: {byid[i]['catalog_title']} [{byid[i]['status']}]" for i in m)
        A(f"| {n} | {c} | {mem} | {b} |")
    A("")
    A("### Lexical-similarity candidates rejected as false positives (sample)")
    A("")
    A("| ids | why rejected |")
    A("|---|---|")
    for a, b, why in REJECTED:
        A(f"| {a} / {b} | {why} |")
    A("")
    # Unmapped coined
    A("## 5. Coined rows with no standard alias (`confidence == none`)")
    A("")
    un = [o for o in out if o["label_style"] == "coined" and o["confidence"] == "none"]
    A(f"{len(un)} coined rows have no recorded alias. Many are ORIG house-vocabulary rows (abstract ontology, relational, narrative and attractor/jitter terms) that may be genuinely novel framings or too abstract to tie to a standard term; they need Adam's judgment rather than an alias.")
    A("")
    A("| id | title | section | status |")
    A("|---|---|---|---|")
    for o in un:
        A(f"| {o['id']} | {o['catalog_title']} | {o['section']} | {o['status']} |")
    A("")
    low = [o for o in out if o["label_style"] == "coined" and o["confidence"] == "low"]
    A(f"A further {len(low)} coined rows have only a loose (`low`) alias.")
    A("")
    A("## 6. Caveats")
    A("")
    A("- Label-style and alias judgments are a single careful curation pass, not an external literature check; treat `medium`/`low` aliases as suggestions.")
    A("- Duplicate flags are candidates for review, not merge instructions. Nothing in `catalog.csv` was changed.")
    A("- Structural ORIG rows (chain, counter-architecture, loop, principles) are kept in the sidecar for 1:1 alignment but are not failure labels.")
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")

if __name__ == "__main__":
    rows, out, clusters = build()
    print("rows", len(out))
    print("label_style", Counter(o["label_style"] for o in out))
    print("confidence", Counter(o["confidence"] for o in out))
