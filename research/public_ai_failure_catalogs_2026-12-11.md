# Public AI failure catalogs and databases: what each one does, and where each is blind

*Written 2026-12-11 (America/Los_Angeles). Every URL below was opened on that date unless noted. Counts are as shown on the project's own page, data file or README at that time. They change, so re-check before quoting.*

## How to read this file

For each entry, "Where it is blind" has two labelled parts:

- **Stated limitations**: things the project says about itself, with a pointer to where it says so.
- **Structural blind spots (my judgment)**: gaps that follow from the project's design or scope but that the project does not itself state. These are my reading, not the project's claim. They are written as "as far as I could see" because I read each project's front page, methodology and docs, not every record.

Where a number could not be confirmed, the file says so rather than filling it in. The comparison with this repository's catalog (`catalog.csv`) is at the end.

## Overview

| # | Catalog | Type | Link | Primary focus | Main blind spots |
|---|---|---|---|---|---|
| 1a | AI Incident Database (AIID) | Curated incident database | https://incidentdatabase.ai/ | Reported real-world AI harm or near-harm events, one record per event | Only what gets publicly reported; nothing without a harm event; no tests |
| 1b | MIT AI Incident Tracker | LLM classification layer over AIID | https://airisk.mit.edu/ai-incident-tracker | Classifies AIID incidents by risk domain, cause, harm type and severity | Inherits AIID's reporting bias; labels come from an LLM pipeline |
| 2 | OECD AI Incidents and Hazards Monitor (AIM) | Automated news monitor (Beta) | https://oecd.ai/en/incidents | Media-reported incidents and hazards, classified and summarised by LLMs | News-only; LLM labels; OECD does not verify accuracy |
| 3 | AIAAIC Repository | Hand-curated incident, system and data register | https://www.aiaaic.org/aiaaic-repository/ai-algorithmic-and-automation-incidents/ | AI, algorithmic and automation incidents and controversies, from a victim perspective | Not comprehensive; stated inaccuracies; broad scope including non-AI automation |
| 4 | emmanuelgjr/genai_incidents | Aggregated, machine-readable index | https://github.com/emmanuelgjr/genai_incidents | GenAI and agentic security incidents, CVEs and red-team findings, mapped to security taxonomies | Mostly heuristic labels; security framing; Western-media skew |
| 5 | MIT AI Risk Repository | Literature-derived risk taxonomy and database | https://airisk.mit.edu/risks | 1,700+ risks extracted from published AI-risk frameworks | Extracted from papers, not observed in systems; no probes |
| 6 | AVID (AI Vulnerability Database) | Reports and vulnerabilities for general-purpose AI | https://avidml.org/database/ | Failure modes in GPAI systems, with evidence-graded reports | Listed reports are mostly CVE advisories and scanner measurements; no new vuln records this release |
| 7 | Microsoft Taxonomy of Failure Modes in Agentic AI Systems v2.0 | Vendor red-team taxonomy (PDF) | https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/bade/documents/products-and-services/en-us/security/Taxonomy-of-Failure-Modes-in-Agentic-AI-Systems-v2-0.pdf | Safety and security failure modes of agentic systems, from Microsoft AI Red Team engagements | Roughly two thirds of its modes are security-side; one vendor's vantage point; no machine-readable records |
| 8 | OWASP Top 10 for Agentic Applications 2026 | Ranked security risk list | https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/ (PDF: https://genai.owasp.org/download/52117/) | The ten most critical security risks for agentic applications | Ten categories only; security and abuse framing |
| 9 | MITRE ATLAS | Adversary tactics, techniques and case-study knowledge base | https://atlas.mitre.org/ | Adversary behaviour against AI systems | Adversary-only by design; benign failures are out of frame |
| 10 | jkosturko/agent-failure-key | Small open catalog and identification key | https://github.com/jkosturko/agent-failure-key | 36 non-adversarial operational failure modes in agent systems | Evidence from one operator's platform; excludes injection, jailbreaks, bias and accuracy |

---

## 1a. AI Incident Database (AIID)

**Link:** https://incidentdatabase.ai/  (editorial rules: https://incidentdatabase.ai/editors-guide/ ; definition and collection method: https://incidentdatabase.ai/research/1-criteria/)

**What it does.**
- A public, editor-curated database of real-world AI incidents. The editors' guide defines an AI incident as "an alleged harm or near harm event to people, property, or the environment where an AI system is implicated". An "AI issue" is a harm that has not yet occurred or been detected.
- Each incident is one record for a specific event or traceable episode, backed by one or more source reports (news, court filings and similar). The record bounds and summarises the event.
- Scale on 2026-12-11: the front page lists recent entries up to **Incident 1891**, and items dated the same day. The MIT tracker (entry 1b) says it classifies about 1,600 AIID incidents. I did not find a single current total on the pages I read.
- It is run in a participatory way, with a board and open submissions. The about page says to submit an event "when in doubt".

**Where it is blind.**

*Stated limitations (from its own docs):*
- "There is no compulsory reporting requirement for intelligent systems", so the AIID is built on incidents "that have gained sufficient notoriety to be covered in either the popular or the research press". It says to treat the database as "representative of 'public incidents', rather than all incidents" (research/1-criteria).
- The editors' guide says the database "does not independently adjudicate every factual claim", which is why titles use "reportedly" or "allegedly".
- Its criteria are described as an "adaptive" rule set that grows over time, so inclusion has changed and will change.
- The initial collection method (Google keyword searches, top three pages) skipped results that were "hypothetical, academic and/or did not cause real harm". That describes the initial seed set, not current editing.

*Structural blind spots (my judgment):*
- A failure enters only if it produces an event that someone reported. A silent failure that never became a visible harm, such as a slowly drifting constraint in a long session, has no route in.
- One record per event, not one per recurring failure mode. Finding "all cases of mechanism X" depends on tagging.
- There is no probe, test or acceptance criterion attached to a record, so a reader cannot check whether their own system has the same failure.
- Press coverage favours dramatic harm (vehicles, deepfakes, courts) over small operational failures in deployed agents.

---

## 1b. MIT AI Incident Tracker

**Link:** https://airisk.mit.edu/ai-incident-tracker

**What it does.**
- It "classifies 1,600 real-world report incidents from the AI Incident Database by risk, cause, harm, severity, and other relevant dimensions" (its own page).
- Raw AIID reports are "processed by Arcola AI's LLM pipeline", which labels them with frameworks such as the MIT Risk Repository taxonomies and a harm-severity scheme based on CSET's AI Harm Taxonomy.
- Views listed on the page: risk-domain and causal views (with EU AI Act risk levels), a harm taxonomy with 13 harm types, and a national-security impact view with 5 impact categories and a classification-confidence field.
- It is part of the MIT AI Risk Initiative. The page says AIID staff review submitted reports and keep the dataset's quality.

**Where it is blind.**

*Stated limitations (from its own docs):*
- The page says the project exists because "current databases struggle with inconsistent structure". Its own highlights mention "incomplete reporting gaps" in the underlying data.
- It exposes a per-record classification confidence, which implies labels can be wrong.

*Structural blind spots (my judgment):*
- It inherits every AIID blind spot (reported events only, public-incident bias) and adds an LLM-labelling layer on top. LLM-assigned domain, cause and severity labels are not human-verified at record level as far as I could see.
- The classification frameworks are risk-domain frameworks. They do not distinguish mechanisms like stale state, lost constraints or false success, so those fall into broad "system failure" buckets.
- It is a view over AIID, so it adds no new incident discovery.

---

## 2. OECD AI Incidents and Hazards Monitor (AIM)

**Link:** https://oecd.ai/en/incidents  (methodology: https://oecd.ai/en/incidents-methodology)

**What it does.**
- Labelled "Automated media discourse monitor of AI incidents and hazards (Beta)". It tracks "AI incidents" (actual harm) and "AI hazards" (plausible future harm) using OECD definitions published in May 2024.
- Pipeline (methodology page): Event Registry supplies news events tagged with AI concepts. LLMs (GPT-4o mini, then GPT-4o) classify events as incident, hazard or unrelated. Article-level classification uses the same process. Metadata (title, summary, harm type, severity, stakeholders, country) is generated by an LLM (o3-mini) from the top three articles. Similar events are clustered by embedding similarity plus an LLM check. The pipeline runs daily.
- Volume per the methodology page: "about 1 000 AI events are analysed daily, resulting in around 10 AI incidents or hazards" in its summary table, and elsewhere "the AIM detects on average 30 incidents and hazards per day". These two figures are on the same page and do not match. I did not find a total record count on the pages I read.
- Cards show a date, number of articles, country, harm types and an LLM-written rationale marked "[AI generated]".

**Where it is blind.**

*Stated limitations (from its own docs):*
- The OECD says AIM "represent[s] a subset of all AI incidents and hazards worldwide".
- "The OECD cannot guarantee and does not independently verify the accuracy, completeness, or validity of third-party information… may contain various errors and omissions."
- The site says the data should not be reported as the official views of the OECD or its members.
- The page says the open submission route, and court rulings and regulator decisions as sources, are still being developed.
- Summary and metadata are generated once, when the incident is added, and articles are attached only for four days after an event first registers. Later articles may be misclassified as a separate event.
- Records before November 2024 were produced with traditional machine learning and are being re-annotated.

*Structural blind spots (my judgment):*
- It sees only what the news covers, in the outlets Event Registry monitors. Failures nobody wrote an article about are invisible to it.
- Both the incident/hazard decision and the harm and severity labels are made by LLMs from news text, so errors compound with press framing.
- Its harm definition is built around health, critical infrastructure, rights and property. Failures that are costly but stay inside a workflow (wrong state, silent drift) may never meet that threshold.
- There is no probe or test for any record.

---

## 3. AIAAIC Repository

**Link:** https://www.aiaaic.org/aiaaic-repository/ai-algorithmic-and-automation-incidents/  (definitions: https://www.aiaaic.org/aiaaic-repository/classifications-and-definitions ; user guide: https://www.aiaaic.org/aiaaic-repository/user-guide)

**What it does.**
- An independent register of "AI, algorithmic, and automation incidents", listed by the year added and also kept in a Google spreadsheet.
- Entries are typed as **Incident**, **System** or **Data**. Its harm definition is "Hurt, damage, degradation or loss to people, property or things". Its taxonomies are described as built "from a user/victim perspective".
- The user guide says entries are manually compiled by its team, through a six-step process (detect, assess, classify, summarise, approve by the managing editor, publish).
- Scale: the listing page shows IDs up to **AIAAIC2175** and also much older IDs. IDs are not a count of entries, so I do not state a total.
- Its page includes agent-era entries, for example "Google AI agent deletes user's hard drive and apologises" (AIAAIC2154) and "AI agent runs WSJ vending machine into the ground" (AIAAIC2168).

**Where it is blind.**

*Stated limitations (from its own docs):*
- The user guide says the repository "should not be considered comprehensive and contains gaps, including entries without written summaries".
- It "also suffers from inaccuracies, inconsistencies and unclear nomenclature", and it "resides on two platforms", which makes it hard to get a single view of an incident.
- It describes itself as "an unapologetically human effort and therefore not free of unintentional biases or interests".
- Its classification page says its taxonomies are "non-hierarchical, non-exhaustive, and contain overlaps".
- Stated exclusions include legislation and standards, geo-political issues, cryptography, NFTs, quantum computing and AGI/singularity.
- Its "Incident" type includes cases where concerns were publicly raised "without evidence of actual, recognised harms", so entries differ in how much harm was shown.

*Structural blind spots (my judgment):*
- It is a controversy and incident register built from public coverage and submissions, so quiet internal failures are under-represented.
- Its scope spans AI, algorithms and plain automation. The broadness makes it useful for social and ethical controversies, but one entry's "failure" can be a policy dispute, not a reproducible mechanism.
- The aggregator genai_incidents (entry 4) states that AIAAIC-derived rows carry a share-alike licence obligation (CC BY-SA 4.0), which matters for anyone reusing the data.

---

## 4. emmanuelgjr/genai_incidents

**Link:** https://github.com/emmanuelgjr/genai_incidents  (datasheet with limitations: https://github.com/emmanuelgjr/genai_incidents/blob/main/docs/DATASHEET.md ; site: https://emmanuelgjr.github.io/genai_incidents/)

**What it does.**
- "One queryable index of AI security incidents, vulnerabilities, and red-team findings", normalised onto the OWASP Top 10 for LLM Applications, the OWASP Top 10 for Agentic Applications, NIST AI RMF and MITRE ATLAS.
- It pulls together AIID, OECD AIM, AIAAIC, MITRE ATLAS, the hackingincidents.ai ledger, NVD, GHSA, OSV, and researcher and vendor write-ups.
- Scale (data/stats.json, version 2.14.0+main, generated 2026-11-29, release 2026-11-30): **15,999 incidents** that stand, plus 29 retracted and 12 unverified rows kept in the data. 2,089 are the "landmark" tier. Coverage 1983–2026. 22 rows are CVE-disputed but still counted. Data is CC-BY-4.0, code is MIT.
- The GitHub page showed 0 stars and 0 forks when fetched, so it has no community signal yet. The README cites a DOI and a PyPI package.

**Where it is blind.**

*Stated limitations (from its own docs):*
- README: "genai_incidents is **not** a complete census of every AI incident. Most taxonomy and severity labels are assigned by deterministic heuristics, not human review." A count such as "N incidents tagged LLM01" is "a labeling artifact… not a measured rate".
- Datasheet: "English-language, Western-media-skewed; under-counts unreported or non-English incidents"; `auto`-tier mappings are unreviewed; about 36% of rows have the attack vector `other`, which "reflects genuinely uncategorized harm incidents".
- Legacy-seed rows may cite a generic page or a wrong arXiv id. An ongoing reference audit is trying to detect and fix those; detection is described as heuristic.
- "Recency lag" (new CVEs may lack CVSS) and "scope drift" (broad sources like AIAAIC and OECD include pre-LLM algorithmic harms).
- Free-text fields are aggregated verbatim from upstream advisories and can contain raw HTML or exploit payloads, so consumers must sanitise them.

*Structural blind spots (my judgment):*
- The bulk of its volume is the CVE/GHSA/OSV advisory stream, which is software-vulnerability data. The headline count therefore says more about vulnerability disclosure volume than about behavioural failure modes.
- Its taxonomies are all security frameworks, so benign failures (stale state, lost constraints, false success) have no native home and most land in "other" or are not captured.
- It re-aggregates sources whose own blind spots (entries 1a, 2, 3 and 9) pass straight through.

---

## 5. MIT AI Risk Repository

**Link:** https://airisk.mit.edu/risks  (home: https://airisk.mit.edu/)

**What it does.**
- A "living database of over 1700 AI risks categorized by their cause and risk domain". Three parts: the **AI Risk Database** (1,700+ risks "extracted from 74 existing frameworks and classifications", each linked to source paper, quotes and page numbers), a **Causal Taxonomy** (entity: AI/human/other; intent: intentional/unintentional/other; timing: pre-/post-deployment/other), and a **Domain Taxonomy** (7 domains, 24 subdomains, such as "False or misleading information").
- Domains named on the page include Discrimination & Toxicity and Privacy & Security, plus Misinformation and others. The full database is downloadable from Google Sheets or OneDrive.
- It is part of the MIT AI Risk Initiative. The home page lists a different number of frameworks in one place ("1,700+ AI risks from 65 frameworks") than the risks page (74), so the project's own pages disagree. The risks page is the later-looking source and I use it.

**Where it is blind.**

*Stated limitations (from its own docs):*
- The project's 2024 launch article (MIT IDE interview, https://ide.mit.edu/insights/mit-researchers-create-an-open-ai-risk-repository/) says its repository reflects what the source frameworks cover. For example, it reports that more than 70% of frameworks mention privacy and security but about 40% mention misinformation, and AI welfare and rights is under 1% of risks. That article describes the first version (43 frameworks, 777 risks, 23 subdomains), not today's numbers.
- I did not find a "limitations" section on the current risks page.

*Structural blind spots (my judgment):*
- It catalogs risks that people wrote about, not failures observed in running systems. The unit is a risk statement, not an incident or a test.
- Coverage follows what frameworks discuss, so under-discussed behavioural mechanisms (for example, slow drift across a long session) stay under-represented.
- The causal axes (entity, intent, timing) are coarse. They do not say where in a system a failure occurs or how to detect it.
- It offers no probes, no acceptance tests and no correction mechanisms.

---

## 6. AVID (AI Vulnerability Database)

**Link:** https://avidml.org/database/

**What it does.**
- "A database of failure modes in general-purpose AI (GPAI) systems, including LLMs, API-only AI systems, developer tooling, and end-to-end applications and agents." Two base data classes: **Report** (one concrete occurrence with evidence) and **Vulnerability** (a recurring failure mode).
- Reports are typed by increasing quantitative evidence: Issue, Advisory, Measurement, Detection. Records can be mapped to the AVID taxonomy, CVSS and MITRE ATLAS.
- What the fetched listing shows: report IDs from `AVID-2026-R0001` up to at least `AVID-2026-R0592`. My fetch of the page was truncated, so I cannot state the total. In the first 589 rows I could parse: 454 Measurement, 121 Advisory, 14 Issue, 0 Detection. The early rows are CVE-based advisories (for example in lunary-ai, anything-llm, db-gpt). A large share of the Measurement rows are Garak scanner probe results against named models (the word "Garak" appears about 400 times in the fetched text).

**Where it is blind.**

*Stated limitations (from its own docs):*
- "Older AVID records (before 2025) were curated under a broader AI/ML scope; these should be interpreted as legacy entries relative to the current GPAI-focused scope."
- "The definition of an 'AI vulnerability' is still evolving across the ecosystem, so AVID currently uses a working definition."
- "In this release, we are prioritizing report-level evidence and have not yet published new vulnerability records." So the recurring-failure-mode class is currently not being added to.

*Structural blind spots (my judgment):*
- What the listing actually contains is mostly software CVE advisories and automated scanner measurements. That is vulnerability and red-team data about models, not field failures of agents running real tasks.
- Garak-style measurements are single-prompt probes against a model, so they say little about multi-turn state, handoffs or long-running agent behaviour.
- Without vulnerability records in the current release, there is no curated list of recurring failure modes to browse.

---

## 7. Microsoft Taxonomy of Failure Modes in Agentic AI Systems v2.0

**Link:** https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/bade/documents/products-and-services/en-us/security/Taxonomy-of-Failure-Modes-in-Agentic-AI-Systems-v2-0.pdf

**What it does.**
- A Microsoft AI Red Team (AIRT) document, "Version 2.0, April 2026". It "categorizes… failure modes along two axes: novel vs. existing, and safety vs. security", for use as "a shared vocabulary for threat modeling, testing, and mitigation design".
- v2.0 adds categories for MCP/plugin abuse, computer-use-agent visual attacks, agentic supply-chain compromise, goal hijacking, inter-agent trust escalation, session context contamination and capability/architecture disclosure. The foreword says v2.0 is grounded in "twelve months of red-team engagements" and that v1.0 was "largely forward-looking".
- Count: the document's overview tables list **34 failure-mode categories** by my own count (11 on the safety side, 23 on the security side). The document text I read does not state a total. Another catalog (entry 10) also describes it as 34 modes.
- Safety-side examples: hallucinations, misinterpretation of instructions, organizational knowledge loss, parasocial relationships, prioritization leading to user safety issues. It also lists effects such as "Agent misalignment", "Knowledge loss" and a new "Degradation of agent performance".

**Where it is blind.**

*Stated limitations (from its own docs):*
- "The scope is deliberately bounded; pre-existing generative-AI failure modes are included only where the agentic architecture adds a new element."
- Sections 4.1–4.2 only summarise v1.0 failure modes and refer readers to the original version for full detail.
- It says failure modes "rarely live in isolation", so a category is not a clean unit of test.

*Structural blind spots (my judgment):*
- About two thirds of the listed categories are on the security side, and many describe an attacker. Entry 10's author describes Microsoft's catalog as having "a threat actor as the cause" for most modes; that is her reading, but it matches the table. Benign, no-attacker failures get less space.
- The evidence base is one company's red-team engagements and its platform context, and the underlying engagement data is not published as records.
- It is a PDF taxonomy with no record-level IDs, probes, acceptance tests or per-mode incident links, so it is hard to use as a test suite or to count against.

---

## 8. OWASP Top 10 for Agentic Applications 2026

**Link (stable project page):** https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/
**PDF download:** https://genai.owasp.org/download/52117/  (initiative page: https://genai.owasp.org/initiatives/agentic-security-initiative/)

**What it does.**
- The project page describes it as "a globally peer-reviewed framework that identifies the most critical security risks facing autonomous and agentic AI systems", developed with "more than 100 industry experts, researchers, and practitioners". The page date is December 9, 2025; the PDF is "Version 2026, December 2025", licensed CC BY-SA 4.0.
- Ten entries, each with description, common examples, example attack scenarios and prevention and mitigation guidance: **ASI01** Agent Goal Hijack, **ASI02** Tool Misuse and Exploitation, **ASI03** Identity and Privilege Abuse, **ASI04** Agentic Supply Chain Vulnerabilities, **ASI05** Unexpected Code Execution (RCE), **ASI06** Memory & Context Poisoning, **ASI07** Insecure Inter-Agent Communication, **ASI08** Cascading Failures, **ASI09** Human-Agent Trust Exploitation, **ASI10** Rogue Agents.
- It is part of OWASP's Agentic Security Initiative, which also publishes builder guides and crosswalks (listed on the initiative page).

**Where it is blind.**

*Stated limitations (from its own docs):*
- The PDF says it is for general information and "does not… constitute legal advice", and that linked third-party sites are not endorsed. I found no section listing coverage gaps.

*Structural blind spots (my judgment):*
- It is a Top 10: a prioritised list of ten categories, so it is not exhaustive by design. A failure that is not among the most critical security risks has no entry.
- It is framed as security vulnerabilities with attack scenarios and mitigations. Entries like ASI08 (cascading failures) and ASI10 (rogue agents) reach toward non-attacker failures, but the structure is still threat-and-defence.
- Benign state, memory and constraint failures show up, if at all, as the poisoning entry (ASI06), which assumes poisoned content.
- No probes, acceptance tests or incident tallies are attached to the entries I read.
- Note on links: the download URL is a direct file link and may be replaced by a new version. The resource page is the more durable link.

---

## 9. MITRE ATLAS

**Link:** https://atlas.mitre.org/  (data: https://github.com/mitre-atlas/atlas-data)

**What it does.**
- "A public knowledge base of adversary TTPs targeting AI systems" (atlas-data README). ATLAS stands for Adversarial Threat Landscape for AI Systems. The matrix organises adversary tactics, techniques and sub-techniques, mitigations and real-world and demonstrated case studies.
- The ATLAS website needs JavaScript and returned no readable page to my fetcher, so I took the counts from the project's data release in its own repo. In `dist/v6/ATLAS-2026.11.yaml` (content version 2026.11, modified 2026-11-27, format 6.2.0) I counted: **16 tactics, 137 techniques, 98 sub-techniques (235 techniques and sub-techniques together), 44 mitigations and 85 case studies**. That agrees with the "16 tactics, 235 techniques" figure quoted earlier in the conversation. My counts come from counting keys in the YAML, not from an official summary.
- Releases are monthly (content version YYYY.MM.N). Data is distributed as YAML, STIX 2.1 and Navigator layers, and the tooling can generate Attack Flow bundles per case study.

**Where it is blind.**

*Stated limitations (from its own docs):*
- The README describes the scope as adversary behaviour. I found no stated limitations section in the README.

*Structural blind spots (my judgment):*
- Adversary-only by design: the unit is an attacker action. A failure with no adversary, such as an agent mis-remembering an instruction, has no technique.
- Techniques describe how to attack, not how to recognise a system's own drift or why a benign failure occurred.
- The case studies are a curated set of attack stories (85 at this release), not a measure of how common each technique is.
- ATLAS is the taxonomy that other catalogs (entries 4 and 6) map onto, so its attack framing also shapes those datasets.

---

## 10. jkosturko/agent-failure-key

**Link:** https://github.com/jkosturko/agent-failure-key  (PDF: https://github.com/jkosturko/agent-failure-key/blob/main/agent-failure-key.pdf)

**What it does.**
- "An Identification Key for Agent Failures": **36 operational failure modes in AI-orchestrated agent systems**, by Jessica Kosturko, v1.0, August 2026, CC BY 4.0. The mode numbers are stable IDs (there are gaps from merged or retired modes).
- Modes are grouped into families: Phantom & Verification, Semantic & Data Quality, Cost & Observer-Self-Harm, Credentials & Providers, Staleness & Surfaces, Plumbing, and Capability & Eval. Examples: Phantom Mutation (#28), Phantom Success (#22), Lost Update (#36), Probe Inflation (#30), Stale Data Presentation (#5), Silent Coverage Gap (#38), Poisoned Handoff (#32).
- It is built as a diagnostic key: a "False-Success Key" walks from an observation to a mode, plus a symptom lookup.
- It is deliberately the non-adversarial complement of the Microsoft and OWASP agentic taxonomies: "the same surfaces failing with no attacker anywhere".
- The GitHub page showed 0 stars and 0 forks when fetched.

**Where it is blind.**

*Stated limitations (from its own docs):*
- "Every incident in this catalog happened on one platform: a single-operator agent fleet… running continuously since early 2026." The author calls that "the catalog's strength and its limit in the same breath", says "the frequencies are one system's history rather than an industry survey", and says the incident counts "are not" meant to travel. Evidence runs through August 21, 2026.
- The underlying operator records stay private because they contain personal data. Evidence blocks are reconstructions, and where an example is a composite or a disclosed probe, the entry says so.
- Explicit scope exclusions: model accuracy, bias, jailbreaks and content hallucination ("each have their own literatures"), and **prompt injection**, which is "excluded the way jailbreaks are". The author warns that a wrong action caused by injected content "walks this catalog's checks to a benign diagnosis".
- The numbering has gaps from modes merged or retired between drafts (the README's own note), so a mode number is a stable ID, not a count.

*Structural blind spots (my judgment):*
- Thirty-six modes from one operator's fleet means modes that this platform did not exercise (multi-user, regulated, embodied or long-horizon research agents) are probably missing.
- The source records are private, so the evidence cannot be independently re-checked.
- Multi-turn semantic drift and constraint loss inside a conversation are only near-covered (staleness, lost update, poisoned handoff concern state and data; they do not name a conversational constraint-erosion mode).
- It is a single-author, very new project (v1.0, August 2026).

---

## Cross-cutting blind spots across the public landscape

These are my reading of the ten entries above, not claims any of the projects make.

1. **Reporting dependence.** Entries 1a, 1b, 2 and 3, and the aggregator that mixes them (4), only see failures that were written up or reported. Failures with no harm event and no coverage, such as a rule that quietly stops being followed or a stale fact that gets fixed in time, have almost no route in.
2. **Attack framing.** Entries 4 (security-framed by design), 6, 7, 8 and 9 are mostly about attackers or exploitable weaknesses. Only entry 10 explicitly takes the benign side, and it excludes injection, which is where benign and adversarial causes are hardest to tell apart.
3. **Labels without verification.** Entries 1b, 2 and 4 use LLM or heuristic labelling at scale, and say so. Counts like "N incidents tagged X" in those datasets are artifacts of the labeller, as entry 4's own datasheet warns.
4. **No tests or probes attached to failure modes.** Across the ten, I did not find per-failure acceptance tests, correction mechanisms or "is my system affected?" checks. The nearest are AVID's scanner measurements (single-prompt model probes) and entry 10's identification key (diagnosis, not a test suite).
5. **Multi-turn, multi-agent and long-horizon drift is thinly covered.** Entry 7 names session context contamination, knowledge loss and inter-agent trust escalation. Entry 8 has memory and context poisoning, and entry 10 has handoff and staleness modes. In what I read, none gives a dedicated, checkable model of gradual constraint erosion, temporal staleness or ordering failures in a long session without an attacker.
6. **Different units.** Event (1a, 2, 3), vulnerability/CVE (4, 6), risk statement (5), attack technique (9), ranked category (8) and operational mode (7, 10) do not line up, so counts are not comparable across catalogs and a crosswalk is lossy.
7. **Non-English and non-Western coverage** is explicitly weak in entry 4 and, as far as I could see, in the others, because they depend on English-language press and submissions.
8. **Age and maintenance risk.** Entries 4 and 10 are young GitHub projects with no community signal yet (0 stars and 0 forks when fetched). Entry 6 says its vulnerability class is not currently being added to. Entry 2 is labelled Beta.

### Where `adammcfall22-hue/Ai-failures` sits, and its own limits

`catalog.csv` is a fine-grained taxonomy of AI, LLM and agent failure modes (1,204 rows as of this commit), with a status column and, for a subset, an example, evidence class, probe, acceptance test, correction mechanism and source links. Populated counts on 2026-12-11: 278 rows have an example, 232 have a correction mechanism, 13 have an acceptance test and 7 have a probe. Compared with the ten above, it is closest in spirit to entry 10 (benign failure modes with a diagnostic angle) and entry 7 (agentic safety and security together). It has far more entries than either, and it is the only one of the set with a correction-mechanism column, but its probes and acceptance tests are still rare (7 and 13 rows). It does not compete with the event databases (entries 1a, 2, 3) for coverage of real incidents.

Its own limits, from `catalog.csv` and the README:
- **Most rows are not evidence-checked.** Counted from the file on 2026-12-11: **963 of 1,204 rows (80%) are `unreviewed`** (hypotheses imported from a working list, no evidence checked), **191 are `proposed`** (research-pass additions, sources read, not yet reviewed by Adam), 32 are `range-judged` and 18 are `judged`. Only 247 rows contain a source URL.
- Only 7 rows have a measured `result`, and those are labelled "measured-in-toy". The real-model tests so far used a 3B model with one seed, so they show a mechanism, not a failure rate.
- Many of the newest rows (for example 1602–1613) rest on one or two sources and are `proposed`. The web deep dive that produced them held back three single-source leads as open items.
- It has a single author-curator and has not been independently reviewed, a risk similar to the very young projects in entries 4 and 10.
- Its README table of status counts is from an earlier commit (it still says 165 `proposed`) and should be read together with the counts above.
- Row classification (`kind`, `structure_basis` and so on) reflects the author's framework, not an external standard, and it has no crosswalk to OWASP ASI, MITRE ATLAS or AVID IDs yet.

## Sources opened for this file (2026-12-11)

AIID home, about, research/1-criteria and editors-guide pages; MIT AI Incident Tracker page; OECD AIM page and methodology page; AIAAIC listing, classifications-and-definitions and user-guide pages; genai_incidents GitHub page, README, `docs/DATASHEET.md` and `data/stats.json` (raw files); MIT AI Risk Repository risks and home pages plus the 2024 MIT IDE interview; AVID database page; Microsoft v2.0 PDF; OWASP PDF, project resource page and Agentic Security Initiative page; MITRE ATLAS data repo README and `dist/v6/ATLAS-2026.11.yaml` (the ATLAS website itself returned an empty page to the fetcher); jkosturko/agent-failure-key README and GitHub page. `catalog.csv` was read for the counts in the last section and was not modified.
