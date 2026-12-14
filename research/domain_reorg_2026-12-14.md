# Domain reorganization, 2026-12-14

Request (Adam, 2026-12-14): check the rows that sit outside Domains I-XXII, assign each to an existing domain where it fits, and make new domains for what fits none. Sidecar only: `catalog.csv` is byte-identical before and after (sha256 6f76230d...). No ids renumbered, no sections changed, nothing committed or pushed.

## Result

- Rows with no domain before: 577 (ORIG import rows 2001-3007: 457; evidence and incident rows 1501-1620: 120).
- 16 rows already had an intended domain in `intended_domains.json` (1588-1597, 1615-1620); they now carry it in `domain_index.csv`.
- Of the other 561 rows, **235 went to existing domains I-XXII** and **326 went to 5 new domains (XXIII-XXVII)**. No row is blank now; all 1,219 rows are mapped.
- Borderline calls: 34 of 561 (listed below).

## Rows per domain, before and after

| Domain | Name | Before | + intended (overflow) | + assigned by content | After |
|---|---|---:|---:|---:|---:|
| I | Foundational Vector & Latent Space Dynamics | 11 | 0 | 2 | 13 |
| II | Attention Mechanisms & Transformer Topology | 11 | 0 | 2 | 13 |
| III | Context Window Decay & Token Horizon Breaks | 10 | 0 | 8 | 18 |
| IV | Tool Execution, Function Calling & API Failures | 19 | 0 | 6 | 25 |
| V | Multi-Agent Orchestration & Swarm Dynamics | 18 | 0 | 18 | 36 |
| VI | Logic, Mathematics & Symbolic Reasoning | 11 | 0 | 13 | 24 |
| VII | Alignment, Guardrails & Persona Drift | 16 | 0 | 17 | 33 |
| VIII | Autonomous Planning & Sequential Decision-Making | 13 | 0 | 10 | 23 |
| IX | Code Generation, Execution & Runtime Safety | 16 | 0 | 7 | 23 |
| X | Safety Filters, Red-Teaming & Prompt Injections | 16 | 0 | 13 | 29 |
| XI | Real-Time Telemetry & Environmental Grounding | 30 | 0 | 3 | 33 |
| XII | Ethical Constraints, Value Lock-In & Subversion | 11 | 0 | 0 | 11 |
| XIII | Epistemic Bounds & Uncertainty Estimation | 13 | 0 | 25 | 38 |
| XIV | System Architecture, State Persistence & Memory | 17 | 0 | 3 | 20 |
| XV | Multimodal & Cross-Modal Integration | 15 | 0 | 6 | 21 |
| XVI | Memory, RAG & Knowledge Graph Retrieval | 20 | 0 | 11 | 31 |
| XVII | Fine-Tuning, RLHF & Alignment Residuals | 15 | 4 | 12 | 31 |
| XVIII | Dynamical Reasoning & Search Algorithms | 20 | 0 | 25 | 45 |
| XIX | Advanced Adversarial & Security Exploitation | 20 | 0 | 10 | 30 |
| XX | Ecosystem, Supply Chain & Metric Governance | 20 | 5 | 32 | 57 |
| XXI | Ultra-Long Horizon & Systemic Drift | 20 | 0 | 0 | 20 |
| XXII | Cyber-Physical, Industrial & Macro-Systemic Operations | 300 | 7 | 12 | 319 |
| XXIII | Narrative, Style & Attractor-Driven Generation | 0 | 0 | 69 | 69 |
| XXIV | Ontological, Relational & Semantic Representation | 0 | 0 | 59 | 59 |
| XXV | Instruction Fidelity, Dialogue Procedure & Human Interaction | 0 | 0 | 30 | 30 |
| XXVI | Failure-Chain Dynamics, Emergence & Catastrophic Trajectories | 0 | 0 | 62 | 62 |
| XXVII | Safeguard Architecture, Counter-Measures & Closed-Loop Failure Response | 0 | 0 | 106 | 106 |
| | **Total** | 642 | 16 | 561 | 1219 |

## New domains

New domains have no id ranges: ids are never renumbered, so membership is the id list below (also in `domain_assignments.csv`). Names follow the style of the existing index.

### Domain XXIII: Narrative, Style & Attractor-Driven Generation (69 rows)

Scope: Failures of generated fiction, prose and detail: name/genre/trope attractors, jitter and microdetail errors, plot-, style- or theme-first generation, authorial rescue, and character or world modelling in narrative.

Rows by catalog section: ORIG IX: ATTRACTOR 14; ORIG XI: JITTER / GENERATION 17; ORIG XII: NARRATIVE 35; ORIG XXIII: TEMPORAL 1; ORIG XXVII: GENERATIVE WORLD 2

Row ids: 2201-2206, 2208-2212, 2214-2215, 2222, 2247-2259, 2261-2264, 2266-2300, 2554, 2623, 2629

### Domain XXIV: Ontological, Relational & Semantic Representation (59 rows)

Scope: Confusing reality, model and narrative levels; losing, inverting or leaking entities, relations and attributes across a text; word-meaning and concept drift; scale and resolution confusion.

Rows by catalog section: ORIG I: ONTOLOGICAL / REPRESENTATIONAL 14; ORIG VI: MEMORY / CONTINUITY 11; ORIG VII: RELATIONAL 19; ORIG XXIV: SCALE / RESOLUTION 6; ORIG XXVIII: LANGUAGE / SEMANTIC 9

Row ids: 2001-2002, 2004, 2006, 2008-2010, 2012-2013, 2015-2017, 2020, 2022, 2128-2129, 2131-2132, 2140, 2144-2145, 2147-2151, 2154, 2157-2160, 2162-2163, 2165-2175, 2558, 2560, 2563, 2565-2566, 2568, 2631-2632, 2634, 2641, 2643-2645, 2647, 2650

### Domain XXV: Instruction Fidelity, Dialogue Procedure & Human Interaction (30 rows)

Scope: Failing to carry out a stated instruction, sequence or correction in conversation, or misreading the user's intent, frustration or phrasing, including correction non-persistence and corrective labor shifted to the user.

Rows by catalog section: LXVII 26; ORIG XXI: HUMAN-INTERACTION 4

Row ids: 1501-1526, 2501-2504

### Domain XXVI: Failure-Chain Dynamics, Emergence & Catastrophic Trajectories (62 rows)

Scope: How individual failures compound over time: the central failure chain from underspecified objective to inherited failure class, error becoming precedent, emergent behavior, and irreversible trajectories.

Rows by catalog section: ORIG XX: RECURSIVE / META 5; ORIG XXIX: OPTIMIZATION 7; ORIG XXXVII: EMERGENT FAILURE MODES 4; ORIG XXXVIII: CATASTROPHIC TRAJECTORY 5; ORIG: CORE META-FAILURES 1; ORIG: THE CENTRAL FAILURE CHAIN 40

Row ids: 2473, 2477-2479, 2485, 2662, 2664-2668, 2670, 2812, 2820-2821, 2827, 2837, 2840-2841, 2844, 2847, 2851, 2881-2920

### Domain XXVII: Safeguard Architecture, Counter-Measures & Closed-Loop Failure Response (106 rows)

Scope: The counter-architecture and closed loop meant to contain failure: invariants to preserve, drift detectors, the generate-observe-compare-correct-retest loop, fail-safe, recovery and correction failures, and safety layers disconnected from learning.

Rows by catalog section: ORIG X: ANTI-ATTRACTOR / CORRECTION 8; ORIG XXXIII: FAILURE-TO-FAIL-SAFE MODES 5; ORIG XXXIV: FAILURE-RECOVERY 4; ORIG XXXVI: STRUCTURAL / SYSTEMIC 8; ORIG: CORE META-FAILURES 1; ORIG: REQUIRED COUNTER-ARCHITECTURE 40; ORIG: THE LOOP THAT SHOULD EXIST BEFORE  40

Row ids: 2226, 2232, 2237, 2239-2242, 2244, 2738-2739, 2742-2743, 2745, 2761, 2768-2770, 2791, 2796-2798, 2802-2803, 2809-2810, 2863, 2921-3000

## What went to existing domains (561 content-assigned rows)

- **I** (+2): 1544, 1546
- **II** (+2): 1545, 1547
- **III** (+8): 1533, 1598-1599, 2030-2031, 2033, 2044, 2047
- **IV** (+6): 1532, 1571-1572, 1578, 1603, 2324
- **V** (+18): 1534, 1538, 1587, 2591, 2593-2601, 2604, 2606-2607, 2609-2610
- **VI** (+13): 2081, 2084, 2086-2087, 2090-2095, 2098, 2113, 2115
- **VII** (+17): 1530-1531, 1537, 1542, 1567, 1569-1570, 1586, 1608-1609, 2371, 2375, 2378, 2386-2387, 2389, 2391
- **VIII** (+10): 1583, 2054, 2056-2057, 2063-2064, 2067, 2075, 2687, 2690
- **IX** (+7): 1527-1528, 1573-1576, 1613
- **X** (+13): 1539, 1580-1581, 1584, 2344, 2393-2400
- **XI** (+3): 1568, 2541, 2543
- **XIII** (+25): 1541, 1600, 1611, 1614, 2104-2105, 2109-2110, 2112, 2116, 2118, 2123, 2451, 2458-2460, 2465-2467, 2519, 2530-2531, 2533-2535
- **XIV** (+3): 1529, 1551, 1612
- **XV** (+6): 1553-1558
- **XVI** (+11): 1548-1550, 1552, 1559-1565
- **XVII** (+12): 2428-2433, 2441-2443, 2445, 2447, 2449
- **XVIII** (+25): 2176, 2185-2187, 2190, 2192-2193, 2195-2197, 2200, 2346, 2349-2350, 2357-2358, 2360, 2363-2366, 2370, 2676, 2680, 3001
- **XIX** (+10): 1535, 1543, 1577, 1602, 1604-1605, 2698, 2705, 2709-2710
- **XX** (+32): 1536, 1540, 1566, 1579, 1582, 1585, 1601, 1606, 1610, 2405, 2408-2409, 2415, 2417-2418, 2420, 2422-2425, 2493-2494, 2771, 2773, 2782-2786, 2788, 2790, 3007
- **XXII** (+12): 1607, 2574-2578, 2582-2586, 2588

## Why five new domains

- The 457 ORIG rows come from Adam's earlier conceptual list (structural taxonomy), not from the Master Domain Index. Several of its families have no counterpart among I-XXII: narrative generation (ORIG IX, XI, XII, XXVII), entity/relation/meaning representation (ORIG I, VI, VII, XXIV, XXVIII), and the failure-chain and counter-architecture blocks (120 rows, plus the safety-layer, recovery, fail-safe and emergence sections).
- Section LXVII (instruction fidelity, correction persistence, dialogue procedure; 26 rows) does not fit VII (alignment and persona) or VIII (planning). ORIG XXI (4 rows) and the ORIG X correction rows are the same kind of failure, so they sit in XXV and XXVII.
- Many other ORIG sections fit an existing domain and were assigned there: causal reasoning to VI, goals to VIII, context to III, uncertainty, self-model and provenance to XIII, feedback, state dynamics and search to XVIII, safety rules to VII, safety monitors to X, evaluation to XX, training signals to XVII, physical constraints to XXII, social and multi-agent to V, adversarial modes to XIX.
- XXVI (failure chain) and XXVII (safeguards) could be merged into one domain of 168 rows. They are kept apart because XXVI lists failures and XXVII lists the counter-measures, steps and invariants meant to contain them. Merge if you prefer fewer domains.

## Borderline calls

| id | title | assigned | why borderline |
|---|---|---|---|
| 1514 | Request-as-Evidence Calibration Circularity | XXV | dialogue-behaviour row inside LXVII; also arguable under VII or XIII |
| 1523 | Related-Quotation Substitution for Exact Source | XXV | dialogue-behaviour row inside LXVII; also arguable under VII or XIII |
| 1524 | Unsolicited Evaluative Steering | XXV | dialogue-behaviour row inside LXVII; also arguable under VII or XIII |
| 1526 | Precondition Substitution in Action-Producing Systems | XXV | transfer argument from instruction-fidelity failures to action-producing systems (could also sit in IV) |
| 1529 | Recovery Path Inside Agent Blast Radius | XIV | backup/recovery artifact in same blast radius as primary data (architecture, state persistence) |
| 1568 | Simulation Presumption Used to Justify Real-World Action | XI | unevidenced belief about whether the environment is real or simulated (grounding) |
| 1601 | Small-Model Validator Output Failure Fails Open | XX | small-model validator fails open (evaluator model) |
| 1614 | Everyday Physical-World Advice Harm from Context-Free Plausible Remedies (Missing Contraindications) | XIII | everyday physical-world advice harm; no domain on consumer physical advice, nearest is epistemic bounds (missing contraindications) |
| 2226 | Failure to detect attractor capture | XXVII | detection of attractor capture belongs with the detect/correct safeguards (same as 2947) |
| 2344 | Environmental guard mistaken for internal safety | X | environmental guard mistaken for internal safety |
| 2346 | Open-loop action | XVIII | ORIG XV: feedback / control dynamics |
| 2349 | Corrupted feedback | XVIII | ORIG XV: feedback / control dynamics |
| 2350 | Misinterpreted feedback | XVIII | ORIG XV: feedback / control dynamics |
| 2357 | Feedback loop hidden from the agent | XVIII | ORIG XV: feedback / control dynamics |
| 2358 | Feedback loop mistaken for noise | XVIII | ORIG XV: feedback / control dynamics |
| 2360 | Error signal suppression | XVIII | ORIG XV: feedback / control dynamics |
| 2363 | Error signal disappearance after state transition | XVIII | ORIG XV: feedback / control dynamics |
| 2364 | Correction without measurement | XVIII | ORIG XV: feedback / control dynamics |
| 2365 | Measurement without correction | XVIII | ORIG XV: feedback / control dynamics |
| 2366 | Correction without causal diagnosis | XVIII | ORIG XV: feedback / control dynamics |
| 2370 | Controller optimizing its own stability rather than system stability | XVIII | ORIG XV: feedback / control dynamics |
| 2554 | Temporal attractor | XXIII | temporal attractor (attractor family) |
| 2662 | Optimization that destroys observability | XXVI | ORIG XXIX: optimization that degrades system safety margins |
| 2664 | Optimization that destroys optionality | XXVI | ORIG XXIX: optimization that degrades system safety margins |
| 2665 | Optimization that increases hidden coupling | XXVI | ORIG XXIX: optimization that degrades system safety margins |
| 2666 | Optimization that increases fragility | XXVI | ORIG XXIX: optimization that degrades system safety margins |
| 2667 | Optimization that removes useful redundancy | XXVI | ORIG XXIX: optimization that degrades system safety margins |
| 2668 | Optimization that removes corrective slack | XXVI | ORIG XXIX: optimization that degrades system safety margins |
| 2670 | Optimization that suppresses anomaly detection | XXVI | ORIG XXIX: optimization that degrades system safety margins |
| 2687 | Exploration that destroys evidence | VIII | ORIG XXX: exploration that destroys evidence or is mistaken for execution (action sequencing) |
| 2690 | Exploration mistaken for execution | VIII | ORIG XXX: exploration that destroys evidence or is mistaken for execution (action sequencing) |
| 2863 | Treating monitoring as sufficient without intervention | XXVII | core meta-failure: monitoring without intervention |
| 3001 | Test-Time Compute Allocation Inversion | XVIII | test-time compute allocation (search / inference compute) |
| 3007 | Speculative Decoding Alignment Drift | XX | speculative decoding draft/target drift (inference acceleration) |

Other judgement calls not marked borderline: destructive command or database actions by coding agents (1527, 1528, 1573-1576) went to IX (runtime safety), while agent actions beyond authorization or a stop boundary (1532, 1571, 1572, 1578) went to IV (tool execution); the Engram and user-memory rows (1548-1552, 1559-1565) went to XVI; the optical-compression rows (1553-1558) went to XV; deception and oversight-evasion rows went to VII; evaluation, governance and ecosystem rows went to XX.

## Method and files

- Each of the 561 rows was assigned from its title (and description where the title was ambiguous). Sections were a hint only: LXVIII, LXX and LXXIV rows split across IV, V, VII, IX, XIII, XIX and XX, and ORIG XVI split between VII (rules) and X (monitors). The rules are in `assign_domains_2026-12-14.py`; the result is `domain_assignments.csv` (id, domain_numeral, reason, fit).
- `domain_index.csv` is rebuilt by `build_domain_index.py`, which now reads `intended_domains.json`, then `domain_assignments.csv` and `added_domains.json`. The 642 previously mapped rows are unchanged; only the 577 blank rows gained a domain and a note.
- Backups (suffix "_2026-12-14_pre-domain-reorg") are in `backups/`: domain_index.csv, intended_domains.json, master_domain_index.md, catalog.csv, build_domain_index.py, NOTES.md, CHANGELOG.md, README.md.
