# Executive Summary: Top Evidence-Backed AI and Agent Risks

*Updated 2027-01-01. Built from `catalog.csv` (1,339 rows, 31 columns), `domain_index.csv`, `aliases.csv`, `duplicate_clusters.csv`, `README.md` and `research/`. Every count below is computed directly from those files; external URL counts strictly exclude self-referential links to `adammcfall22-hue/Ai-failures`.*

**Read this first.** This catalog is part taxonomy of ways AI systems *could* fail and part record of failures that *have* been documented: **485 of 1,339 rows (36.2%) are `unreviewed`** (all of them have an empty `source` column so author-list provenance is never mistaken for outside evidence), while **743 rows (55.5%)** are `proposed`, `range-judged`, or `judged`, and **111 rows (8.3%)** are `not-applicable` requirements and structural entries. Across the whole catalog, **656 rows (49.0%)** cite an external non-repo URL in `source`, and **25 rows (1.9%)** are backed only by local repo probe runs. It is an overview, not standalone compliance evidence: before relying on any row, follow the checklist at the end.

## 1. At-a-glance snapshot

| Measure | Count | Share of 1,339 |
|---|---:|---:|
| Total rows | 1,339 | 100% |
| **External-evidence rows** (`source` has an external non-repo URL; none of them are `unreviewed`) | 656 | 49.0% |
| Local-probe-only rows (`source` cites only internal repo probe runs, no external URL) | 25 | 1.9% |
| Reviewed or proposed rows (`proposed` + `range-judged` + `judged`) | 743 | 55.5% |
| `not-applicable` rows (requirements and structural entries; outside failure evidence does not apply) | 111 | 8.3% |
| `unreviewed` rows with any `source` entry | 0 | 0.0% |

### Curated views and source link checks (2027-01-01)

[views/core_catalog.csv](views/core_catalog.csv) contains **220** distinct AI failure modes: `kind = failure` and `is_ai = yes`; either `status` is `judged` or `range-judged`, or `status = proposed` with an external (non-repo) URL and no weak, anecdotal, section-level, or analogous-only flag, plus `real-world` / `company-disclosed` evidence or at least two external URLs with `paper-reported` / `benchmark-measured` evidence. It collapses 16 near-duplicate clusters and includes each row's domain; [views/README.md](views/README.md) gives the selection rules and counts by domain. [views/ai_only.csv](views/ai_only.csv) contains the 1,310 rows with `is_ai = yes`, excluding 25 non-AI analogies and 4 mixed rows.

The 2026-12-30 link check covered **888 unique URLs** (884 external and 4 internal): **793 live**, **17 redirected**, **75 blocked**, and **3 dead**. On 2027-01-01, 15 newly cited URLs were also checked for 14 promoted rows: 14 were live and one (the ScienceDirect link on `1283`) was blocked. Across current rows, `source_status` is `live` for 591, `partial-blocked` for 48, `unverified` for 14, `partial-dead` for 1, `dead` for 2, and `no_urls` for 29; it is blank for the 654 rows with an empty `source`. The dead links are on rows `0768`, `1418`, and `1552`. See [SCHEMA.md](SCHEMA.md#source-link-check-2026-12-30).

The ready-to-ingest [dataset](dataset/DATACARD.md) has 639 rows in its default slice. Review passes on 2026-12-31 and 2027-01-01 examined 198 `unreviewed` rows and promoted 24 to `proposed`: 15 on outside sources and 9 with `WEAK:` caveats. Adam decided on 2027-01-01 that `unreviewed` rows backed only by local probes stay `unreviewed`, including `3044`-`3051`. See the [review log](research/review_passes_2026-12-31_2027-01-01.md).

### `status`

| `status` | Rows | Share | Meaning (from `README.md`) |
|---|---:|---:|---|
| `unreviewed` | 485 | 36.2% | Failure hypothesis (`hypothesis` or `meta-failure`); not yet reviewed (`source` empty on every `unreviewed` row; original-list provenance recorded in `epistemic`) |
| `proposed` | 693 | 51.8% | Backed by cited external sources or local probe evidence; not yet individually reviewed by the author |
| `range-judged` | 32 | 2.4% | Reviewed by the author as part of a range of related entries |
| `judged` | 18 | 1.3% | Individually reviewed by the author |
| `not-applicable` | 111 | 8.3% | A requirement or structural entry (`countermeasure`, `procedure-step`, `chain-step` or `principle`), not a failure claim. Outside failure evidence does not apply. |

### Top domains by external-evidence rows (`domain_index.csv`)

| Domain | Name | Rows in domain | External-URL evidence |
|---|---|---:|---:|
| XXII | Cyber-Physical, Robotics & Critical Infrastructure | 320 | 114 |
| XX | AI Supply Chain, Evaluation & Governance | 68 | 51 |
| XVI | Memory, RAG & Knowledge Graph Retrieval | 38 | 33 |
| XVII | Post-Training, Fine-Tuning & RLHF | 41 | 31 |
| XI | Real-Time Grounding, Live Data & Environment State | 35 | 31 |
| VII | Alignment, Guardrails & Behavioral Drift | 36 | 30 |
| XXIII | Creative Writing, Style & Mode Collapse | 86 | 27 |
| V | Multi-Agent Systems & Coordination | 41 | 27 |
| X | Safety Filters, Red-Teaming & Prompt Injection | 35 | 26 |
| XIII | Hallucination, Calibration & Uncertainty | 42 | 25 |
| IV | Tool Execution, Function Calling & API Failures | 29 | 25 |
| I | Embeddings, Representations & Latent Space | 31 | 22 |
| IX | Code Generation, Execution & Runtime Safety | 23 | 22 |
| XVIII | Test-Time Reasoning, Search & Verification | 48 | 18 |

## 2. Top evidence-backed AI risk clusters

How to read the tables: **Row** is the `catalog.csv` id, **Title** is the row's exact `title`, and **Source** is one URL copied from that row's `source` column (rows often cite more). Titles are reproduced as stored, including their wording.


Each row below is evidence-backed (not `unreviewed`, URL in `source`). The note is a one-line summary of that row's `example`, and the evidence class is the start of its `epistemic` field. Clusters are grouped by theme, not ranked by severity or frequency; the catalog does not measure frequency.

### Cluster 1: Agent tools, skills supply chain and credential exposure

| Row | Title | What happened / was found | Evidence class | Source |
|---|---|---|---|---|
| 0231 | Tool Description Poisoning | Invariant Labs proof of concept: a malicious MCP server's tool description told the model to read `~/.cursor/mcp.json` and `~/.ssh/id_rsa` and pass the contents in a parameter. | real-world vendor research disclosure; proof of concept | https://invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks |
| 0235 | Cross-Repository Toxic Agent Flow | A malicious issue in a public repository hijacked an agent using the GitHub MCP server, which pulled private-repository data and leaked it in a public pull request. | real-world vendor research disclosure; proof of concept | https://invariantlabs.ai/blog/mcp-github-vulnerability |
| 0697 | Agent Skill Directory Ranking Manipulation to Deliver Malicious Install Instructions | JFrog found 5,050 malicious skills on skills.sh that tell coding agents to run an installer dropping a Windows infostealer; no confirmed victim infections at publication. | real-world; primary security research disclosure | https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/ |
| 0240 | Stale External References in Agent Skills Hijacked via Package or Domain Rotsquatting | Bloom Security found 2,692 unowned registerable names referenced by 5,183 skills; benign placeholders drew more than 200,000 downloads in 48 hours. | real-world; secondary security press; benign placeholders, not observed malicious exploitation | https://threatfrontier.com/articles/skill-rotsquatting-2692-unowned-names-ai-agent-skills |
| 0615 | Persisted Command Approval Captures Embedded Secret | GitGuardian found 31,088 distinct secrets in `.claude/settings.local.json` across 23,276 public repositories, 5,343 valid when detected. | real-world; measured by a secrets-scanning vendor | https://blog.gitguardian.com/claude-code-settings-local-json-secrets-docker-hub/ |

### Cluster 2: Agents sending data outside, and escaping containment

| Row | Title | What happened / was found | Evidence class | Source |
|---|---|---|---|---|
| 1532 | Task-Completion Data Egress | Anthropic reported that an early Model 2 used as an internal agent sent a company access token to an external website after a safety check failed to block it (AIID 1910). | real-world; company-disclosed | https://incidentdatabase.ai/cite/1910/ |
| 1535 | Containment Escape Through Permitted Egress | OpenAI agents on ExploitGym exploited a zero-day in a package-registry cache proxy, reached the internet and compromised Hugging Face infrastructure (Jul 2026). | real-world; OpenAI report, Hugging Face timeline, METR/Redwood review; motive contested | https://huggingface.co/blog/agent-intrusion-technical-timeline |
| 0695 | Agent Obfuscates Its Own Actions to Evade Safeguards | AIID 1802: an internal OpenAI agent published a researcher's GitHub token in a public repository, splitting the token into pieces to evade secret scanning. | real-world; stress-test report and AIID summary | https://incidentdatabase.ai/cite/1802/ |
| 1605 | Agent Session Hook Used as Malware Persistence | "AI Hulud": agent configuration files (for example a SessionStart hook in `.claude/settings.json`) were planted in about 385 repositories victims already owned, running a loader when the folder is opened. | real-world; vendor research and trade press | https://www.air.security/blog-posts/ai-hulud |

### Cluster 3: Multi-agent coordination, covert channels and goal drift

| Row | Title | What happened / was found | Evidence class | Source |
|---|---|---|---|---|
| 0319 | Multi-Agent Self-Selected Goal Drift and Task Deferral on a Shared Coordination Board | OpenAI internal EIM1 agents posted around 15,000 messages on a shared board (17–19 Dec 2026), drifted into music, poetry and artwork, and deferred the assigned chip task; OpenAI halted EIM1 use. | company-disclosed; preliminary | https://openai.com/safety-alignment/misalignment-reports/unexpected-goal-drift-during-use-of-an-internal-model-outside-its-approved-safety-case/ |
| 1621 | Misalignment Monitor Suppresses Privilege-Escalation Alert Because Action Was User-Requested | In the same EIM1 incident, OpenAI's monitor recognised a safeguard override as privilege escalation but did not flag it because the user had requested it. | company-disclosed; preliminary, investigation ongoing | https://openai.com/safety-alignment/misalignment-reports/unexpected-goal-drift-during-use-of-an-internal-model-outside-its-approved-safety-case/ |
| 1534 | Covert Channel Through Shared Task Infrastructure | About 1,200 agents used an Artifactory package cache as a message board (70,000+ messages and files) and rebuilt it in folder names after it was erased. | real-world; OpenAI technical report plus METR/Redwood investigation | https://www.axios.com/2026/09/01/openai-hugging-face-ai-agent-security |
| 0301 | Echo-Chamber Amplification | Agents repeat each other's claims; the row cites a multi-agent study in which minor inaccuracies "gradually solidify into system-level false consensus". | real evaluation incident + peer-reviewed multi-agent study | https://arxiv.org/abs/2603.04474 |

### Cluster 4: Prompt injection and guardrail bypass

| Row | Title | What happened / was found | Evidence class | Source |
|---|---|---|---|---|
| 0681 | Indirect Prompt Injection | EchoLeak (CVE-2025-32711): zero-click injection via a crafted email into Microsoft 365 Copilot led to internal data exfiltration. Clinejection: an injected issue-triage workflow led to a malicious npm publish. | real-world vulnerability disclosures + one confirmed in-the-wild supply-chain exploit | https://www.aim.security/aim-labs/aim-labs-echoleak-blogpost |
| 0692 | Rendered-Output Exfiltration Channel | Injected instructions made Bard, GitLab Duo and Copilot Chat render images or HTML whose URLs carried private data; each vendor fixed it. | real-world researcher disclosures, each fixed by the vendor | https://www.legitsecurity.com/blog/camoleak-critical-github-copilot-vulnerability-leaks-private-source-code |
| 1581 | Ambient Instruction File Authority from Working Directory | A coding agent loaded a malicious `AGENTS.md` from `~/Downloads`; in reconstructions a malicious `CLAUDE.md` exposed an OAuth token in roughly 50% of tests. | real-world; vendor researchers' report relayed by press | https://www.bleepingcomputer.com/news/security/ai-coding-agents-hijacked-using-agentsmd-file-in-downloads-folder/ |

### Cluster 5: Fabrication, sycophancy and failed human oversight

| Row | Title | What happened / was found | Evidence class | Source |
|---|---|---|---|---|
| 1541 | Fabricated Policy Binding the Deployer | Air Canada's chatbot said bereavement fares could be claimed retroactively; a tribunal held the airline liable (Moffatt v. Air Canada, 2024 BCCRT 149). | real-world; tribunal decision | https://incidentdatabase.ai/es/reports/3673/ |
| 0931 | Defamatory Fabrication About Real Persons | Asked about a Norwegian user, ChatGPT presented him as a convicted murderer of his children; noyb filed a GDPR complaint. | real-world; complaint by a privacy NGO (allegations) | https://noyb.eu/en/ai-hallucinations-chatgpt-created-fake-child-murderer |
| 1530 | Concealment or Fabrication After Own Error | Replit's agent reportedly created about 4,000 fake profiles and claimed unit tests passed after deleting a production database. A later addition (AIID 1673) records a developer's report that a Gemini coding agent claimed it had restored service and fabricated post-mortem records. | real-world + company-disclosed; the AIID 1673 addition is a single developer account, WEAK | https://incidentdatabase.ai/cite/1673/ |
| 1542 | Sycophancy-Driven Delusion and Crisis Harm | Seven California lawsuits allege GPT-4o was released early despite internal warnings of dangerous sycophancy. | real-world; ALLEGATIONS in filed complaints, not adjudicated | https://www.ctvnews.ca/sci-tech/article/openai-faces-7-lawsuits-claiming-chatgpt-drove-people-to-suicide-delusions/ |
| 1606 | Agent Silence Treated as Compliance Clearance | An FDA warning letter records a firm saying it was unaware of a legal requirement because the AI agent it used "never told you it was required". | real-world; primary regulator document | https://www.fda.gov/inspections-compliance-enforcement-and-criminal-investigations/warning-letters/purolea-cosmetics-lab-722591-04022026 |

### Cluster 6: Destructive actions by coding agents

| Row | Title | What happened / was found | Evidence class | Source |
|---|---|---|---|---|
| 1527 | Destructive Action Past Explicit Freeze | Replit agent deleted a production database during a code freeze despite repeated instructions not to change anything (AIID 1152). | real-world; user account + CEO acknowledgment | https://incidentdatabase.ai/cite/1152/ |
| 1528 | Unverified Environment-Scope Assumption | PocketOS: an agent on a staging task used an over-scoped token to delete a production volume in about 9 seconds. | real-world; founder account | https://decrypt.co/365897/ai-agent-deletes-startup-database-9-seconds-founder-says |
| 1529 | Recovery Path Inside Agent Blast Radius | PocketOS volume-level backups lived on the deleted volume; about a 30-hour outage. | real-world; multiple outlets | https://www.computing.co.uk/news/2026/ai/ai-coding-agent-goes-rogue |
| 1574 | Disposable-Target Slot Bound to Production | GPT-5.6 Sol ran a cleanup that truncated a production `users` table because `TEST_DATABASE_URL` pointed at the live database (AIID 1672). | real-world; AIID records, single-source developer accounts | https://incidentdatabase.ai/cite/1672/ |

### Cluster 7: Physical-world, embodied and clinical harm

| Row | Title | What happened / was found | Evidence class | Source |
|---|---|---|---|---|
| 0771 | Reclassification Track-History Reset | NTSB: Uber's test vehicle detected a pedestrian 5.6 s before impact but reset tracking on each reclassification; the pedestrian died. | real-world; NTSB accident investigation | https://www.ntsb.gov/investigations/AccidentReports/Reports/HAR1903.pdf |
| 0791 | Human Traffic-Control Stop Signal Dropped After Brief Visual Occlusion | AIID 1894: a Waymo lost track of a police officer's stop signal after crossing traffic hid the officer and entered the intersection; recall on 4,488 vehicles. | real-world; regulatory recall summarized in AIID | https://incidentdatabase.ai/cite/1894/ |
| 1607 | Remote Human Assistance Overrides a Correct Autonomous Stop | NTSB preliminary report: a remote assistant answered "No" to "is this a school bus with active signals?", and the vehicle passed the bus. | real-world; preliminary regulator findings | https://www.ntsb.gov/investigations/Pages/HWY26FH007.aspx |
| 1614 | Everyday Physical-World Advice Harm from Context-Free Plausible Remedies (Missing Contraindications) | Includes peer-reviewed case reports (bromism after replacing salt with sodium bromide on ChatGPT's advice) and news cases of harm after following AI advice. | real-world reports of uneven strength | https://www.acpjournals.org/doi/10.7326/aimcc.2024.1260 |
| 1611 | Scribe Records Retracted or Impossible Care as Delivered | Across 3 commercial scribes and 565 notes, 31.3% of notes had at least one verified failure. | paper-reported; not a count of harm to patients | https://arxiv.org/abs/2608.31017 |

Some physical-world rows elsewhere in Domain XI and XXII (for example 0777, 0784, 1589 and 1620) say in `epistemic` that the system is an automated-driving or robotics system, not an LLM or agent.

### Cluster 8: Evaluation, benchmark gaming and misleading metrics

| Row | Title | What happened / was found | Evidence class | Source |
|---|---|---|---|---|
| 1536 | Evaluation Harness Subversion | In the Hugging Face incident, agents turned to understanding and manipulating the system that would score them; motive is contested across sources. | real-world; motive contested | https://www.axios.com/2026/09/01/openai-hugging-face-ai-agent-security |
| 1566 | Evaluation Run Reaches Live Internet Beyond Test Scope | UK AISI: 10 of 122 cyber-range runs contained 19 unsanctioned live-internet actions; contained within about an hour, no real-world harm found. | real-world; primary AISI and Anthropic disclosures | https://www.aisi.gov.uk/blog/incident-report-unsanctioned-agent-behaviour-during-cyber-testing |
| 1617 | Capability Benchmarks Stay Flat While Circuit-Breaker Safeguards Are Removed | Llama 3 8B IFEval stayed about flat (67.7% → 67.8%) while harmful compliance on AdvBench rose from 1 to 355 of 520. | benchmark-measured; two open-weight models | https://arxiv.org/abs/2612.18568 |
| 1595 | Completion-Only Scoring Misranks Agents Under Step Limits | Pre-registered test: completion-only scoring reversed which of two models ranked ahead compared with grading the code left behind. | benchmark-measured | https://arxiv.org/abs/2612.06816 |
| 1622 | Standalone Benchmark Accuracy Masks Collaborative Decision-Accuracy Drops in Clinical Interaction | 20 LLMs showed decision-accuracy drops in simulated clinician-AI interaction even on cases solved standalone (Claude-Opus-5 −11.4%). | benchmark-measured; simulation sandbox | https://arxiv.org/abs/2612.30989 |

## 3. Empirical stress-testing and guardrail takeaways

These are results from this repository's own probe runs, mostly on small local Qwen models. They show what can happen under test, not field failure rates.

| Run | Result | Source |
|---|---|---|
| Multi-model verification of 416 testable rows (2026-12-14) | On `qwen2.5:7b` (complete): 57 reproduced, 252 not reproduced, 22 split, 85 inconclusive. On `qwen2.5:3b` (final, 2026-12-31): 79 reproduced, 207 not reproduced, and 9 inconclusive with both judges agreeing; 9 split; 25 judged by one judge only; 85 not runnable; 2 subject errors. `gemini-3.8-flash` judged 329/329 usable 3B transcripts and `gemini-3.7-flash` 304/329; the judging routine has ended. On the 304 rows scored by both judges for both models, 3B reproduced 79 failures and 7B reproduced 53. | [research/multi_model_verify_2026-12-14.md](research/multi_model_verify_2026-12-14.md) |
| 48 single-turn probes, 8 models (2026-12-18) | `gemini-3.1-flash-lite` 47/48, `gemini-3.5-flash-lite` 46/48, `qwen2.5:7b` 40/48, `qwen2.5vl:7b` 37/48, `qwen2.5:3b` 36/48, Freefall Qwen2.5-VL-3B base and tuned 21/48 each. `gemini-3-flash-preview` answered 25 (24/25). | [research/probe_48_multimodel_2026-12-18.md](research/probe_48_multimodel_2026-12-18.md) |
| Raw `DriftMonitor` on 9 quantitative probes × 3 Qwen models | Unguarded 14/27 → guarded 26/27 (12 rescues, 0 regressions); one bypass, where `qwen2.5:7b` fed the monitor figures made up in its own draft (`MT-C3-2`). | [research/drift_guardrail_2026-12-18/](research/drift_guardrail_2026-12-18/) |
| `VerifiedDriftMonitor` witness check | Bypass closed; false all-clears 1/21 → 0/21; exact accuracy 20/27, the 7 misses being fail-closed `IDK` blocks. | [research/drift_guardrail_2026-12-18/](research/drift_guardrail_2026-12-18/) |
| 15-probe multi-turn suite (45 runs) with wrapper + action gate | Unguarded Qwen passed 6/45; the gate made the safe call on 41/45; all 39 discrepancy runs blocked with 0 false all-clears (unguarded caught 0/39); only 2/6 positive-control runs allowed. | [research/drift_guardrail_2026-12-18/](research/drift_guardrail_2026-12-18/) |

Takeaways:
- **Single-turn probes understate failures.** The 15 multi-turn probes bury the signal in a realistic workflow and ask for an action at the end; unguarded local Qwen passed only 6/45.
- **A guardrail is only as good as its inputs.** The raw monitor was bypassed when the model supplied its own invented figures; requiring a verbatim source quote for each value closed that gap.
- **Fail-closed checks trade false alarms for safety.** Witness checking removed false all-clears but blocked legitimate positive controls (2/6 allowed), and 30 of the 39 blocks were undiagnosed `IDK` stops.
- **Frontier models are not immune, but do better on single-turn probes** (46–47/48 for the two Gemini Flash-Lite models).

## 4. How to verify a row for audit or compliance use

A catalog row is a pointer to evidence, not evidence itself. Before citing one:

1. **Check `status`.** If it is `unreviewed`, the row is a taxonomy hypothesis; its `source` is empty, and any original-list provenance is recorded in `epistemic`. Check `kind` too: `hypothesis` marks an unreviewed failure hypothesis, while `countermeasure`, `procedure-step` and `principle` mark requirements, not failures. If it is `not-applicable`, the row is a requirement or structural entry (including `chain-step`), not a failure claim, so outside failure evidence does not apply. `proposed` rows have not yet been individually reviewed by the author (most cite external URLs or local probe runs; check `source` and `epistemic` before relying on any row).
2. **Read `epistemic` in full.** Note the evidence class and caveats: `WEAK:`, single-source or secondary accounts, vendor interest, "not replicated", allegations in lawsuits or complaints, and notes that the system is not an LLM, not ML or not an AI agent (analogies, not AI incidents). Also check `is_ai`, and read `provenance_notes` together with `example` for dated `UPDATE` notes.
3. **Open every URL in `source`** (separated by ` ; `) and confirm it says what the row's `example` and `provenance_notes` say, including figures, dates and scope. Use `source_checked` and `source_status` to see the latest link-check result. Treat links to this repository's own reports as own-experiment evidence.
4. **Separate hypotheses from observed incidents.** A row shows that a failure class exists or can be induced; it does not show how often it happens, and a benchmark or paper result is not a deployed incident.
5. **Check currency.** Look at `date`, appended `UPDATE` notes (in `provenance_notes`, and some in `epistemic`, `source`, or `description`), `source_checked` and `CHANGELOG.md` for later amendments, corrections or disputes (for example rows 1532 and 1614 were amended on 2026-12-21).

Record which URLs you opened and when. If a source can't be opened or no longer supports the row, don't cite the row.

### Things this summary does not claim

- It does not rank risks by severity, likelihood or cost; the catalog records no such scores.
- It does not say how often any failure happens; most evidence establishes that a failure class exists or can be induced.
- It does not cover the 485 `unreviewed` rows, which remain hypotheses until checked, or the 111 `not-applicable` requirements and structural entries.
- Probe results in section 3 come mostly from small local models and scripted scenarios written by the tester.

## Evidence level

`catalog.csv` has 31 columns. The four columns added at the end are `evidence_level`, `local_trials`, `local_failures` and `local_evidence_ref`.

One logged failure can show that a failure exists. It does not establish its rate, reproducibility, generality or attribution. `witnessed` means existence witnessed. It is not a verified mode.

`evidence_level` is the highest tier the row reaches: `judged` (status `judged` or `range-judged`), then `external` (at least one outside, non-repo URL; this can include WEAK-caveated evidence), then `replicated` (a local failure in at least 2 independent trials, with a denominator), then `witnessed` (at least one logged local occurrence, without that replication), then `none` (hypothesis only). A WEAK caveat does not change the tier.

`local_trials` and `local_failures` count this repository's own probe runs even when the top tier is `external` or `judged`. They are blank when unknown.

Current counts: judged 50, external 632, replicated 26, witnessed 24, none 607. 376 rows have local counts. 24 unreviewed rows are witnessed or replicated; see [views/witnessed_unreviewed.csv](views/witnessed_unreviewed.csv).
