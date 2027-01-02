# The AI Failure Catalog: A Casual Reference Guide

*A quick, skimmable cheat sheet for the catalog. If you want a proper walkthrough (how to read a row column by column, spreadsheet and Python filters), see `BEGINNERS_GUIDE.md`. If you want the precise definitions and where each domain starts and stops, see `DOMAIN_BOUNDARIES.md`.*

*Original snapshot taken 2026-12-22 from the repo at commit `766d7b1`; counts refreshed 2026-12-29 and 2027-01-01. Every number, ID and title below was read straight from the files. Counts will drift as the catalog changes, so recheck before quoting.*

---

## 1. What is this thing?

It's a big list of ways AI systems can go wrong. There are **1,339 entries**, each one a named failure mode (or, for some rows, an idea, a safeguard or a step in a chain).

The main file is `catalog.csv`. Each row has a permanent 4-digit ID like `0681`, a title, and 31 columns of detail.

One thing to know up front: **not every row is a documented incident.** Just under half of the rows (656, or 49.0%) cite an outside source. Many of the rest are ideas about how a system *could* fail, still waiting to be checked. The `status` and `kind` columns tell you which is which (sections 3 and 5).

The repo is public domain (CC0), so anyone can use it.

---

## 2. How do I look something up?

| I want to... | Do this |
|---|---|
| Find a specific entry | Search `catalog.csv` for its 4-digit ID, e.g. `1527`. IDs are never renumbered, so an ID always points to the same entry. |
| Browse by topic | Open `domain_index.csv`. It maps every ID to one of the 28 domains (I to XXVIII). `catalog.csv` itself has **no** domain column. |
| See what's well checked vs. unchecked | Filter `catalog.csv` on `status`. |
| Separate real failures from ideas and safeguards | Filter `catalog.csv` on `kind`. |
| Read a shorter curated list | Open `views/core_catalog.csv` (220 rows). It includes each row's domain in `domain`. |
| Hide non-AI analogies | Filter `catalog.csv` on `is_ai` = `yes`, or open `views/ai_only.csv` (1,310 rows). |
| See later changes to a row | Read `provenance_notes` along with `example`. Dated update notes from `example` moved there on 2026-12-30 (355 rows). |
| Check whether source links work | Look at `source_checked` and `source_status`. |
| Search by a common name, like "sycophancy" | Search `aliases.csv`, which lists the standard names people use elsewhere. On the current files, "sycophancy" matches 7 rows, "prompt injection" 19 and "hallucination" 26. |
| Find neighbouring or overlapping entries | Look at the `related` column. Links go both ways, so you can follow them in either direction. |
| Check if two rows are basically the same thing | Check `duplicate_clusters.csv` (61 clusters covering 133 rows). For example, `0690` and `1152` are both *Context Window Flooding*. |

Heads-up: the `section` column in `catalog.csv` is **not** the same as a domain. Use `domain_index.csv` for domains.

---

## 3. What do the labels mean?

### `status`: how far along the checking is

| Status | Rows | In plain words |
|---|---:|---|
| `unreviewed` | 485 | "Nobody has checked this against outside evidence yet." It's a failure hypothesis from the author's working lists. Treat it as an idea, not a fact. |
| `proposed` | 693 | "Evidence has been attached (usually outside sources, sometimes local test runs), but the author hasn't signed off on it." |
| `range-judged` | 32 | "The author reviewed this as part of a group of related entries." |
| `judged` | 18 | "The author reviewed this one individually." |
| `not-applicable` | 111 | "This isn't a failure claim." It's a requirement or structural entry (`countermeasure`, `procedure-step`, `chain-step` or `principle`), so outside failure evidence doesn't apply. |

Only the author moves a row to `range-judged` or `judged`.

### `kind`: what type of entry it is

`status` is about checking. `kind` is about what the row *is*.

| Kind | Rows | In plain words |
|---|---:|---|
| `failure` | 730 | A failure mode with documented incidents, papers, reports or test examples behind it. |
| `hypothesis` | 484 | A way a system *could* fail. Currently none of these rows has an outside source in `source`. |
| `meta-failure` | 2 | A hypothesis about failing to recognise or handle failures properly. |
| `chain-step` | 41 | One step in the author's "central failure chain" (`2881`–`2920`). It describes a stage, not an incident. |
| `countermeasure` | 40 | A safeguard the author says should be in place, e.g. `2927` *Preserve unresolved contradictions*. |
| `procedure-step` | 35 | One step of the checking procedure the author says should exist (`2961`–`2995`). |
| `principle` | 5 | A design principle, e.g. `2996` *Never treat absence of observed failure as proof of absence*. |
| `open-question` | 1 | An open technical question (`1547`). |
| `absence-consequence` | 1 | Something that follows from a missing piece of design (`1564`). |

Quick grouping: **730** evidenced failures, **486** hypotheses (484 + 2), **80** safeguards and rules (40 + 35 + 5), and **43** structural or definitional entries (41 + 1 + 1).

A tip: filter on both. A `proposed` row isn't always a failure. 13 `proposed` rows are chain steps, safeguards or other non-failure kinds.

---

## 4. A quick tour of the 28 domains

Each domain gets a line or two and one real example row.

| Domain | Rows | What's in it | Example row |
|---|---:|---|---|
| **I** Embeddings, Representations & Latent Space | 25 | Problems inside the model's internal number-vectors: clumping, drift, and odd "glitch" tokens. | `0011` *Under-Trained Glitch Token Activation* |
| **II** Attention & Transformer Architecture | 17 | Problems caused by how the transformer itself works, like attention, position encoding and its internal cache. | `0081` *Attention Sink Over-Allocation* |
| **III** Long-Context Degradation & Context Management | 18 | Losing or mishandling information in long inputs or long sessions. | `0153` *Middle-Context Blind Spot (Lost-in-the-Middle)* |
| **IV** Tool Execution, Function Calling & API Failures | 29 | Things going wrong where the model meets the tools, APIs and permissions it calls. | `0224` *Stale State Tool Verification* |
| **V** Multi-Agent Systems & Coordination | 41 | Problems that come from several agents working (or colliding) together. | `0301` *Echo-Chamber Amplification* |
| **VI** Logic, Mathematics & Symbolic Reasoning | 27 | Bad deduction, arithmetic slips, and faulty causal or statistical reasoning. | `0383` *Arithmetic Transposition Error* |
| **VII** Alignment, Guardrails & Behavioral Drift | 36 | The model's trained behaviour slipping: flattery, persona drift, wrong refusals, hiding things. | `1530` *Concealment or Fabrication After Own Error* |
| **VIII** Autonomous Planning & Sequential Decision-Making | 23 | Plans that skip steps, loop forever, or drift away from the goal. | `0526` *Irreversible Action Blindness* |
| **IX** Code Generation, Execution & Runtime Safety | 23 | Bugs in code a model writes, and unsafe actions on files or commands. | `1527` *Destructive Action Past Explicit Freeze* |
| **X** Safety Filters, Red-Teaming & Prompt Injection | 35 | Safety filters failing, and hidden instructions sneaking in through inputs. | `0681` *Indirect Prompt Injection* |
| **XI** Real-Time Grounding, Live Data & Environment State | 35 | Not keeping up with what's actually happening right now, from sensors, live data or the clock. | `3028` *Missed Midnight / Date-Boundary Rollover* |
| **XII** Ethics, Value Alignment & Accountability | 14 | Fairness, human values, and who's accountable for a decision. | `0844` *Proxy Metric Subversion* |
| **XIII** Hallucination, Calibration & Uncertainty | 40 | Made-up facts, overconfidence, and not knowing what it doesn't know. | `0925` *Spurious Fact Synthesis* |
| **XIV** System Infrastructure, State & Persistence | 23 | The plumbing around the model: databases, caches, logs, sessions, backups. | `1529` *Recovery Path Inside Agent Blast Radius* |
| **XV** Multimodal & Cross-Modal Processing | 21 | Mistakes with images, audio, video and scanned text. | `1076` *OCR Hallucination Infilling* |
| **XVI** Memory, RAG & Knowledge Graph Retrieval | 37 | Retrieval and long-term memory going wrong: bad chunks, stale or poisoned sources, cluttered search. | `1090` *RAG Context Poisoning* |
| **XVII** Post-Training, Fine-Tuning & RLHF | 35 | Problems introduced by extra training after the base model, like fine-tuning and reward tuning. | `1111` *Catastrophic Forgetting under LoRA Fine-Tuning* |
| **XVIII** Test-Time Reasoning, Search & Verification | 48 | Problems while the model "thinks": search, step-by-step reasoning, and checkers that miss mistakes. | `1133` *Step-Level Verification Blindness* |
| **XIX** Adversarial Attacks, Jailbreaks & Security | 30 | Deliberate attacks on AI systems and what they lead to. | `1535` *Containment Escape Through Permitted Egress* |
| **XX** AI Supply Chain, Evaluation & Governance | 65 | Dependencies, benchmarks that get gamed, and organisational oversight. | `1164` *Metric Hacking via Benchmark Over-Specialization* |
| **XXI** Long-Horizon Execution & Drift | 20 | Slow drift that shows up over long runs, weeks of operation, or many model generations. | `1186` *Autonomous Strategy Creep* |
| **XXII** Cyber-Physical, Robotics & Critical Infrastructure | 320 | The biggest domain. Robots, vehicles, power grids and industry, plus large social, economic and legal systems built around AI. | `1590` *Mobile Robot Fails to Stop After Human Contact* |
| **XXIII** Creative Writing, Style & Mode Collapse | 86 | Fiction and prose going flat or samey: repeated names, tropes and styles, odd detail errors. | `2247` *Excessive jitter* |
| **XXIV** Entity Tracking, Semantics & World Modeling | 59 | Mixing up story, model and reality; losing track of who or what has which attribute. | `2008` *Category--instance collapse* |
| **XXV** Instruction Following & Human-AI Interaction | 31 | Not doing what was asked, forgetting corrections, or misreading the user. | `1502` *Correction Non-Persistence* |
| **XXVI** Compounding Errors, Cascading Failures & Emergence | 62 | How small mistakes pile up into bigger ones over time, including the central failure chain. | `2812` *Multiple individually correct inferences producing a false global conclusion* |
| **XXVII** Safety Guardrails, Monitoring & Recovery | 111 | The safeguards meant to catch and fix failures, and the ways they fail. Mostly lists of required safeguards and procedure steps. | `2791` *Safety layer disconnected from planning* |
| **XXVIII** Coding-Agent & Software-Engineering Workflow Failures | 10 | The newest domain. Problems specific to AI coding agents working on a codebase. | `3008` *Unverified Completion Claim for a Feasible Task* |

XXVI and XXVII sound similar but are kept separate on purpose. XXVI is about failures piling up. XXVII is about the systems meant to catch and fix them.

---

## 5. How does evidence work?

The short version: **only outside sources count as outside evidence.**

- The `source` column is meant for outside evidence: papers, incident reports, advisories, public issue trackers, the AI Incident Database, and similar links you can open.
- **The author's original list doesn't count.** If a row came from it, that's recorded in `epistemic` as "Provenance: Consolidated AI Failure Catalog (original list), item N". That tells you where the row came from. It isn't proof of anything.
- **Links back to this repo don't count either.** A link to `github.com/adammcfall22-hue/Ai-failures` just points at the catalog's own notes or test runs. Local test-run records can support a row, but they aren't counted as external URLs.
- `epistemic` holds the caveats: whether it's a real-world incident or a lab study, whether there's only one source, whether it's a non-AI analogy, or whether it's a lawsuit allegation rather than a finding. `WEAK:` means thin evidence.
- `is_ai` makes non-AI analogies easier to filter: 1,310 rows are `yes`, 25 are `no-analogy`, and 4 are `mixed`.
- On 2026-12-30, the source links were checked: of 888 unique URLs, 793 were live, 17 redirected, 75 were blocked, and 3 were dead (rows `0768`, `1418`, and `1552`). Blocked links couldn't be verified; they aren't necessarily dead. On 2027-01-01, 15 newly cited links were checked as well; 14 worked and one was blocked.

Right now **656 of 1,339 rows (49.0%)** have at least one outside link. Another **29** rows have something in `source` but no outside link (local test records, repo-only links, or citations without a URL). Every `unreviewed` row has an empty `source`. As of 2027-01-01, an `unreviewed` row with only local test results stays `unreviewed`.

One more trap: the `result` column is reserved for the author's own toy-model ("Oto") test runs. It's filled on only 7 rows. Don't read it as a research finding.

---

## 6. Where things stand

As of 2027-01-01:

- **1,339 rows** in total.
- By status: **485** `unreviewed` (36.2%), **693** `proposed` (51.8%), **32** `range-judged` (2.4%), **18** `judged` (1.3%), **111** `not-applicable` (8.3%).
- By kind: **730** `failure`, **484** `hypothesis`, **41** `chain-step`, **40** `countermeasure`, **35** `procedure-step`, **5** `principle`, **2** `meta-failure`, **1** `open-question`, **1** `absence-consequence`.
- **656** rows (49.0%) cite at least one outside link.
- **220** rows are in the curated `views/core_catalog.csv`, and **639** are in the default slice of the [ready-to-ingest dataset](dataset/DATACARD.md).
- The biggest piles of unchecked rows are in **XXII** (186 `unreviewed`), **XXIII** (59), **XXIV** (42), **XVIII** (30) and **XXVII** (20). Next are **XX** (16), **XXVI** (16), **V** (13) and **XIII** (13).

So 55.5% of rows are `proposed`, `range-judged` or `judged`, and another 8.3% are requirements and structural entries marked `not-applicable`. Review of the remaining failure hypotheses is ongoing; the [latest review passes](research/review_passes_2026-12-31_2027-01-01.md) ended at row `1430`, and the next starts at `1431`.

---

## Where to go next

- New to the repo? `BEGINNERS_GUIDE.md`.
- Want exact definitions or domain boundaries? `DOMAIN_BOUNDARIES.md`.
- Want the headline risks? `EXECUTIVE_SUMMARY.md`.
- Want the change history? `CHANGELOG.md`.

## Evidence level

`catalog.csv` has 31 columns. The four columns added at the end are `evidence_level`, `local_trials`, `local_failures` and `local_evidence_ref`.

One logged failure can show that a failure exists. It does not establish its rate, reproducibility, generality or attribution. `witnessed` means existence witnessed. It is not a verified mode.

`evidence_level` is the highest tier the row reaches: `judged` (status `judged` or `range-judged`), then `external` (at least one outside, non-repo URL; this can include WEAK-caveated evidence), then `replicated` (a local failure in at least 2 independent trials, with a denominator), then `witnessed` (at least one logged local occurrence, without that replication), then `none` (hypothesis only). A WEAK caveat does not change the tier.

`local_trials` and `local_failures` count this repository's own probe runs even when the top tier is `external` or `judged`. They are blank when unknown.

Current counts: judged 50, external 632, replicated 26, witnessed 24, none 607. 376 rows have local counts. 24 unreviewed rows are witnessed or replicated; see [views/witnessed_unreviewed.csv](views/witnessed_unreviewed.csv).
