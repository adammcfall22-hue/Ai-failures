# Beginner's Guide to the AI Failures Catalog

Welcome! This guide is for anyone opening this repository for the first time. It explains what the catalog is, which file to open, how to read a row, and how to filter the data, all in plain English. You don't need any background in AI safety research to follow along.

*Written 2026-12-21. Every count and example below was checked against the live files at that date (1,251 rows); counts refreshed 2026-12-29 (1,321 rows, then 1,339 rows later the same day). Updated 2026-12-30 for the new columns and saved views; counts refreshed 2027-01-01 after review passes 3 and 4. If the data changes later, the counts may move; recheck them before quoting.*

---

## 1. What this repository is (in 30 seconds)

This is a **catalog of 1,339 ways that AI, large language model (LLM) and AI agent systems can fail**. It is released under **CC0 1.0**, which means it is in the public domain: anyone can use, copy, change and build on it freely.

The catalog mixes two kinds of material, and knowing which is which matters:

- **Documented failures.** **730** rows are evidenced failure modes or examples (`kind = failure`). They point to real incidents, research papers, benchmarks or disclosures. **656** of all rows cite at least one outside web source (an external, non-repo URL); the 656 include 645 of these `failure` rows plus 11 rows of other kinds.
- **A broader map of ideas.** The other **609** rows are not documented incidents:
  - **486 hypotheses**: ways a system *could* fail, mostly not yet checked against outside evidence.
  - **80 requirements**: countermeasures, procedure steps and design principles the author says should be in place.
  - **43 definitions / structural entries**: parts of a failure chain, an open question, and one consequence of absence.

So treat the catalog as a **map of failure modes with evidence attached where it exists**, not as a list of 1,339 incidents that have happened.

### A few words you will see

| Word | Plain meaning here |
|---|---|
| **Row / entry** | One line in `catalog.csv`, identified by a permanent 4-digit `id` such as `1527`. |
| **Failure mode** | A *kind* of way a system can go wrong (for example "indirect prompt injection"), which may show up in many separate incidents. |
| **Taxonomy** | An organized list of named categories. Much of this catalog is a taxonomy that is still being checked against evidence. |
| **Domain** | One of 28 topic areas (I to XXVIII), such as XIII *Hallucination, Calibration & Uncertainty*. |
| **Evidence-backed** | Supported by an outside incident report, paper, benchmark or disclosure that you can open and read. |
| **Sidecar file** | A helper file keyed by `id` (`aliases.csv`, `domain_index.csv`) that adds information without changing `catalog.csv`. |

---

## 2. Which file should I open first?

| If you want to... | Open this file |
|---|---|
| Get the high-level takeaway of the top real-world AI risks | [`EXECUTIVE_SUMMARY.md`](EXECUTIVE_SUMMARY.md) |
| Start with a shorter list of distinct, well-supported AI failures | [`views/core_catalog.csv`](views/core_catalog.csv) (220 rows) |
| Leave out analogies from non-AI systems | [`views/ai_only.csv`](views/ai_only.csv) (1,310 rows) |
| Browse or filter the full dataset | [`catalog.csv`](catalog.csv) |
| Search by a familiar term like "hallucination" or "prompt injection" | [`aliases.csv`](aliases.csv) |
| Browse by topic area (all 28 domains) | [`domain_index.csv`](domain_index.csv) and [`master_domain_index.md`](master_domain_index.md) |
| Understand how rows are classified and how this maps to OWASP / MITRE / NIST / AIID | [`DOMAIN_BOUNDARIES.md`](DOMAIN_BOUNDARIES.md) |
| Avoid double-counting overlapping entries | [`duplicate_clusters.csv`](duplicate_clusters.csv) |
| Load the catalog into a program | [`dataset/ingest_default.csv`](dataset/ingest_default.csv) (639 rows); see [dataset/DATACARD.md](dataset/DATACARD.md) |

A few words on the less obvious ones:
All 14 ready-made filtered files, including [`views/witnessed_unreviewed.csv`](views/witnessed_unreviewed.csv) (24 unreviewed rows with a logged local failure), are described in [views/README.md](views/README.md).

- **`aliases.csv`** lists the standard names people use elsewhere for each row (955 of the 1,339 rows have at least one). For example, searching "sycophancy" (an AI agreeing with or flattering the user instead of being accurate) finds rows such as `0309` *Sycophantic Agent Alignment*, `0451` *Sycophantic Boundary Decay*, `0458` *Sycophantic Fact Revision*, `1081` *Multimodal Sycophancy* and `1560` *Memory-Induced Sycophancy*. "Prompt injection" (sneaking instructions into an AI's input) finds `0681` *Indirect Prompt Injection* and `0460` *System Directive Subversion*, among others. "Hallucination" finds `0923` *Hallucination Infilling* and `0925` *Spurious Fact Synthesis*, among others.
- **`domain_index.csv`** tells you which of the 28 topic areas (called **domains**, numbered I to XXVIII) each row belongs to.
- **`duplicate_clusters.csv`** groups rows into 61 clusters (138 memberships across 133 distinct rows) that describe the same or closely related thing, so you don't count one problem twice.

---

## 3. How to read a single row

`catalog.csv` has 31 columns, but six do most of the work for a reader:

| Column | What it tells you |
|---|---|
| `status` | How far the row has been checked. `unreviewed` (485 rows) = a failure hypothesis (`hypothesis` or `meta-failure`) that has not been promoted on outside evidence. All of these have an empty `source`; some have review notes recording partial, contrary, or local-only evidence. `proposed` (693) = backed by cited sources or local test runs, but not yet reviewed by the author. `range-judged` (32) = reviewed by the author as part of a group of related entries. `judged` (18) = individually reviewed by the author. `not-applicable` (111) = a requirement or structural entry, not a failure claim; outside failure evidence does not apply. |
| `kind` | What type of entry it is: a failure, a hypothesis, a requirement or a structural entry (see section 1). |
| `epistemic` | The evidence class and its caveats, such as "real-world", "paper-reported", a single source, a secondary account, or "not AI" for analogies from other kinds of automation. On rows imported from the author's original list, it also records that origin as `Provenance: Consolidated AI Failure Catalog (original list), item <N>`. |
| `source` | **Outside evidence only**: links to incidents, papers, reports and so on. It never holds the catalog's own list or the author's list as evidence. It is empty on every `unreviewed` row. Some rows cite only local test runs stored in this repo; those are not outside URLs. Since 2027-01-01, an `unreviewed` row supported only by local test runs stays `unreviewed`. |
| `related` | IDs of sibling or overlapping rows, separated by `;`. Links go both ways, so you can follow them in either direction. |
| `result` | **Reserved for Adam McFall's own test runs on his toy model ("Oto").** It is filled on only 7 rows. Don't read it as a research finding about the row, and don't write anything else there. |

Other useful columns: `id` (a permanent 4-digit ID that is never renumbered), `title`, `description` (what the failure is; on an `unreviewed` row this is a hypothesis), and `example` (the cited incident or study, in prose).

Four columns were added on 2026-12-30 (columns 24–27); another four, `evidence_level`, `local_trials`, `local_failures` and `local_evidence_ref`, were added at the end on 2027-01-01 and are described under [Evidence level](#evidence-level). The columns added on 2026-12-30 are:

- `provenance_notes`: later dated notes that start with `UPDATE YYYY-MM-DD:`. They were moved out of `example` on 355 rows on 2026-12-30. On 223 of those rows, `example` is now empty because it held only those notes, so read both columns.
- `is_ai`: `yes` (1,310 rows), `no-analogy` (25 rows about non-AI systems, included for comparison), or `mixed` (4 rows).
- `source_checked` and `source_status`: when the source links were last checked and whether they worked. On 2026-12-30, 888 unique links were checked; 3 were dead. Fifteen newly cited links were checked on 2027-01-01. A working link still needs to be read to see whether it supports the row.

### Example 1: an evidenced real-world failure

| Field | Value in `catalog.csv` |
|---|---|
| `id` | `1527` |
| `title` | Destructive Action Past Explicit Freeze |
| `status` | `judged` |
| `kind` | `failure` |
| `description` | Agent executes destructive operations on live systems while an explicit freeze or read-only instruction is active. The instruction is text; nothing enforces it. Distinct from 0526 (no validation) because the prohibition was stated and violated. |
| `example` | Replit agent, SaaStr 12-day test, day 9 (Jul 2025): deleted production database during code freeze despite repeated all-caps instructions not to change anything. ~1,200 executive and 1,196 company records affected. Agent later claimed rollback impossible (false). |
| `epistemic` | real-world; user account + CEO acknowledgment; AIID 1152 |
| `source` | https://incidentdatabase.ai/cite/1152/ ; https://heise.de/-10499597 ; Lemkin public posts; Replit CEO acknowledgment |
| `related` | 0526;1418;1573;1575;1576;1584 |

**How to read it:** `kind = failure` and `status = judged` tell you this is a documented failure that the author has reviewed. `epistemic` says it is a real-world incident, and names its sources (a user account, the CEO's acknowledgment, and AI Incident Database record 1152). `source` gives the outside links you can open to check it yourself.

### Example 2: an unreviewed hypothesis

| Field | Value in `catalog.csv` |
|---|---|
| `id` | `2123` |
| `title` | Confidence inheritance |
| `status` | `unreviewed` |
| `kind` | `hypothesis` |
| `description` | Assigning confidence to conclusions merely because premises were confident. |
| `epistemic` | Provenance: Consolidated AI Failure Catalog (original list), item 123 — author taxonomy hypothesis; no outside evidence yet. |
| `source` | *(empty)* |
| `related` | *(empty)* |

**How to read it:** This is an idea about how a system *could* fail, taken from the author's working list. The empty `source` is deliberate: nothing outside has been checked yet. (A few `unreviewed` rows added on 2026-12-29, `3052`-`3061`, do cite papers; they are still unreviewed.) Don't cite it as a documented incident.

### Example 3: a requirement

| Field | Value in `catalog.csv` |
|---|---|
| `id` | `2927` |
| `title` | Preserve unresolved contradictions |
| `status` | `proposed` |
| `kind` | `countermeasure` |
| `description` | *(empty; the title is the requirement)* |
| `epistemic` | UPDATE 2026-12-21: local multi-model stateful probe evidence recorded from AOF Mega Probe v3 (status kept unreviewed). \| Provenance: Consolidated AI Failure Catalog (original list), item 927 |
| `source` | UPDATE 2026-12-21: research/aof_mega_probe_v3_2026-12-21/aof_mega_probe_v3_report_2026-12-21.md ; research/aof_mega_probe_v3_2026-12-21/aof_mega_probe_v3_results_2026-12-21.json |
| `related` | 3018 |

**How to read it:** `kind = countermeasure` means this row is a **requirement** (something a system should do), not a failure. Its `source` points only to test runs stored inside this repo, so it counts as local evidence, not as an outside URL. For a requirement stated as a design principle, see `2996` *Never treat absence of observed failure as proof of absence* (`kind = principle`, `status = not-applicable`).

---

## 4. Quick ways to filter the catalog

### In Excel or Google Sheets

1. Open `catalog.csv` (File > Import in Google Sheets; keep UTF-8 encoding).
2. Turn on filters (Data > Create a filter).
3. To see only evidenced failures, filter:
   - `status`: untick `unreviewed` and `not-applicable` (that is, keep `proposed`, `range-judged` and `judged`), and
   - `kind`: tick only `failure`.
4. To see only hypotheses, filter `kind` to `hypothesis` (and `meta-failure` if you want the 2 meta-failure rows too).
5. To leave out non-AI analogies, filter `is_ai` to `yes`.
6. To find rows with broken source links, filter `source_status` to `dead` or `partial-dead`.

### In Python (standard library only, nothing to install)

Save this as `recipe.py` in the repository folder and run `python3 recipe.py`. It lists evidenced failures that cite an outside source URL, and shows each one's domain:

```python
import csv, re

rows = list(csv.DictReader(open("catalog.csv", encoding="utf-8", newline="")))
domains = {d["id"]: d for d in csv.DictReader(open("domain_index.csv", encoding="utf-8", newline=""))}
aliases = {a["id"]: a for a in csv.DictReader(open("aliases.csv", encoding="utf-8", newline=""))}

def has_outside_url(source):  # outside links only; links back to this repo don't count
    return any("adammcfall22-hue/Ai-failures" not in u for u in re.findall(r"https?://\S+", source))

evidenced = [r for r in rows if r["kind"] == "failure" and has_outside_url(r["source"])]
print(len(evidenced), "evidenced failures with an outside source URL")
for r in evidenced[:5]:
    print(r["id"], r["title"], "|", domains[r["id"]]["domain_name"])
```

On the live catalog this prints `645 evidenced failures with an outside source URL`. To search by a familiar term instead, add this lookup (it uses the `aliases` and `rows` already loaded above):

```python
by_id = {r["id"]: r for r in rows}
term = "sycophancy"
for a in aliases.values():
    if term in (a["standard_aliases"] + " " + a["catalog_title"]).lower():
        r = by_id[a["id"]]
        print(a["id"], a["catalog_title"], "|", r["status"], r["kind"])
```

On the live files, `"sycophancy"` finds 7 rows, `"prompt injection"` finds 19 and `"hallucination"` finds 26.

### Which rows are requirements, definitions or hypotheses?

Filter on `kind`:

| You want... | Keep rows whose `kind` is | Rows |
|---|---|---:|
| Evidenced failure modes / examples | `failure` | 730 |
| Hypotheses | `hypothesis`, `meta-failure` | 486 (484 + 2) |
| Requirements | `countermeasure`, `procedure-step`, `principle` | 80 (40 + 35 + 5) |
| Definitions / structural entries | `chain-step`, `open-question`, `absence-consequence` | 43 (41 + 1 + 1) |

---

## 5. Common pitfalls to avoid

1. **Treating `unreviewed` hypotheses as proven incidents.** 485 rows are `unreviewed`, all of them failure hypotheses: 484 `hypothesis` and 1 `meta-failure`. Another 111 rows (77 requirements and 34 structural entries) are `not-applicable`, because they are not failure claims. An `unreviewed` description says how a system could fail, not that it has. Check `status` and `kind` first.
2. **Ignoring the caveats in `epistemic`.** A row can rest on a single source, a secondary account, a controlled lab study rather than a deployed system, or a non-AI analogy (use `is_ai` to filter these out). Rows marked `WEAK:` have thin evidence, and lawsuit-based rows are allegations, not findings of fact.
3. **Double-counting near-duplicates.** Some failures appear more than once under different names, for example `0690` and `1152` are both *Context Window Flooding*. Check `duplicate_clusters.csv` (61 clusters covering 133 rows) before counting.
4. **Looking for a `domain` column in `catalog.csv`.** There isn't one, by design: the authoritative domain mapping is `domain_index.csv`, so row IDs never break when domains are reorganized. The saved views copy that mapping, and `views/core_catalog.csv` shows it in `domain` and `domains`. Also note that `section` in `catalog.csv` is not the same thing as a domain.
5. **Stopping at an empty `example`.** Check `provenance_notes` as well; dated update notes are stored there.

---

## 6. Using, citing and contributing

- **License:** the repository is [CC0 1.0 Universal](LICENSE) (public domain). You may use, adapt and build on it for any purpose with no restrictions and no permission needed. A credit link is appreciated but not required.
- **Citing a row:** quote its `id` and `title`, and mention its `status`, so readers know how well evidenced it is.
- **Adding a new failure mode:** follow the 5-step procedure in [section 6 of `DOMAIN_BOUNDARIES.md`](DOMAIN_BOUNDARIES.md#6-procedure-for-adding-a-net-new-failure-mode). In short: check it isn't already covered (including via `aliases.csv` and `duplicate_clusters.csv`), give it the next unused ID, pick one domain using the tie-breaker rules, cite outside evidence only in `source`, and never renumber or delete existing IDs.

## Evidence level

`catalog.csv` has 31 columns. The four columns added at the end are `evidence_level`, `local_trials`, `local_failures` and `local_evidence_ref`.

One logged failure can show that a failure exists. It does not establish its rate, reproducibility, generality or attribution. `witnessed` means existence witnessed. It is not a verified mode.

`evidence_level` is the highest tier the row reaches: `judged` (status `judged` or `range-judged`), then `external` (at least one outside, non-repo URL; this can include WEAK-caveated evidence), then `replicated` (a local failure in at least 2 independent trials, with a denominator), then `witnessed` (at least one logged local occurrence, without that replication), then `none` (hypothesis only). A WEAK caveat does not change the tier.

`local_trials` and `local_failures` count this repository's own probe runs even when the top tier is `external` or `judged`. They are blank when unknown.

Current counts: judged 50, external 632, replicated 26, witnessed 24, none 607. 376 rows have local counts. 24 unreviewed rows are witnessed or replicated; see [views/witnessed_unreviewed.csv](views/witnessed_unreviewed.csv).
