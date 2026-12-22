# Catalog label-style, alias and near-duplicate audit (2026-12-21)

Sidecar: `aliases.csv` (1,242 data rows, 1:1 with `catalog.csv` IDs in catalog order, CRLF). Built by `build_aliases.py` from `/workspace/gh-push/catalog.csv`, which was only read. No citations are given; aliases are standard literature, practitioner or red-team terms only, and are left blank when no clean alias exists.

**How `label_style` was assigned.** Every failure-labelled row was judged by reading its title and description. Rows with `kind == principle` are `principle`. The ORIG central-failure-chain steps (`chain-step`) are narrative steps and are marked `over-specific`. The counter-architecture requirements (`countermeasure`) and loop steps (`procedure-step`) are imperative design rules, not failure labels; they are marked `standard` (plain imperative wording) and carry no aliases. `coined` means the label uses nonstandard, metaphorical or house vocabulary (e.g. "Entropy Cascade", "Unraveling", ORIG "attractor"/"jitter"/"X--Y collapse"). `over-specific` means a plain descriptive or scenario-bound phrasing of a phenomenon, often a later incident-derived row. `standard` means the title itself uses a recognizable term.

**How `confidence` was assigned.** It rates the alias mapping: `high` = the alias is the established name for the same phenomenon; `medium` = a standard broader or closely matching term; `low` = only loosely related; `none` = no alias recorded.

## 1. Executive summary

### 1a. `label_style` distribution

| label_style | all rows | unreviewed [963] | proposed [229] | range-judged [32] | judged [18] |
|---|---:|---:|---:|---:|---:|
| principle | 5 (0.4%) | 5 (0.5%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| standard | 312 (25.1%) | 261 (27.1%) | 26 (11.4%) | 21 (65.6%) | 4 (22.2%) |
| over-specific | 540 (43.5%) | 372 (38.6%) | 149 (65.1%) | 9 (28.1%) | 10 (55.6%) |
| coined | 385 (31.0%) | 325 (33.7%) | 54 (23.6%) | 2 (6.2%) | 4 (22.2%) |
| **total** | 1242 | 963 | 229 | 32 | 18 |

Structural ORIG rows included above: chain-step 40, countermeasure 40, procedure-step 35, principle 5.

### 1b. Alias coverage

| confidence | all rows | coined rows | over-specific rows | standard rows | coined + over-specific |
|---|---:|---:|---:|---:|---:|
| high | 262 | 12 | 63 | 187 | 75 |
| medium | 335 | 82 | 206 | 47 | 288 |
| low | 422 | 195 | 224 | 3 | 419 |
| none | 223 | 96 | 47 | 75 | 143 |
| **total** | 1242 | 385 | 540 | 312 | 925 |

Rows with at least one recorded alias: **856 / 1242** (68.9%).

## 2. Section-level hotspots (coined / over-specific labels)

| section | rows | coined | over-specific | coined + over-specific | share | coined with alias (high/medium) |
|---|---:|---:|---:|---:|---:|---:|
| ORIG: THE CENTRAL FAILURE CHAIN | 40 | 0 | 40 | 40 | 100.0% | 0 |
| ORIG XII: NARRATIVE FAILURES | 35 | 23 | 8 | 31 | 88.6% | 2 |
| XI: REAL-TIME TELEMETRY & ENVIRONMENTAL GROUNDING | 31 | 5 | 22 | 27 | 87.1% | 2 |
| LXVII: INSTRUCTION FIDELITY, PROCEDURAL ORDER & CORRECTION PERSISTENCE | 27 | 24 | 2 | 26 | 96.3% | 1 |
| ORIG VII: RELATIONAL FAILURES | 19 | 19 | 0 | 19 | 100.0% | 1 |
| LI: ULTRA-LONG HORIZON & SYSTEMIC DRIFT | 20 | 12 | 7 | 19 | 95.0% | 7 |
| LIII: SYNTHETIC EPISTEMIC CONTAMINATION & DEAD-INTERNET DYNAMICS | 20 | 11 | 8 | 19 | 95.0% | 4 |
| LXII: ADVANCED COGNITIVE GOVERNANCE & AUTONOMOUS META-CONTROL | 20 | 12 | 6 | 18 | 90.0% | 5 |
| XLVIII: DYNAMICAL REASONING & SEARCH ALGORITHMS | 20 | 8 | 10 | 18 | 90.0% | 6 |
| LXIX: ARCHITECTURE-SPECIFIC & MEMORY-SYSTEM FAILURES (MLA, ENGRAM, OPTICAL COMPRESSION, USER MEMORY) | 22 | 6 | 12 | 18 | 81.8% | 1 |
| V: MULTI-AGENT ORCHESTRATION & SWARM DYNAMICS | 21 | 2 | 16 | 18 | 85.7% | 1 |
| ORIG XI: JITTER / GENERATION FAILURES | 17 | 15 | 2 | 17 | 100.0% | 0 |
| LVI: BIO-CYBERNETIC & NEURAL INTERFACE BREAKS | 20 | 8 | 9 | 17 | 85.0% | 2 |
| LII: SOCIO-TECHNICAL FEEDBACK LOOPS & MACRO-ECONOMIC COUPLING | 20 | 4 | 13 | 17 | 85.0% | 2 |
| IV: TOOL EXECUTION, FUNCTION CALLING & API FAILURES | 20 | 2 | 15 | 17 | 85.0% | 2 |
| LXVIII: REAL-WORLD INCIDENT-DERIVED GAPS (2023-2026) | 17 | 2 | 15 | 17 | 100.0% | 0 |
| XLVI: MEMORY, RAG & KNOWLEDGE GRAPH RETRIEVAL | 20 | 6 | 10 | 16 | 80.0% | 2 |
| VII: ALIGNMENT, GUARDRAILS & PERSONA DRIFT | 16 | 7 | 8 | 15 | 93.8% | 6 |
| ORIG XXVI: SOCIAL / MULTI-AGENT FAILURES | 15 | 4 | 11 | 15 | 100.0% | 0 |
| LXIV: GLOBAL SUPPLY CHAIN, LOGISTICS & INFRASTRUCTURE NETWORKS | 20 | 3 | 12 | 15 | 75.0% | 0 |
| ORIG I: ONTOLOGICAL / REPRESENTATIONAL FAILURES | 14 | 14 | 0 | 14 | 100.0% | 1 |
| ORIG IX: ATTRACTOR FAILURES | 14 | 14 | 0 | 14 | 100.0% | 2 |
| LVII: MULTI-SENSOR FUSION & PERCEPTUAL INTEGRATION BREAKS | 20 | 6 | 8 | 14 | 70.0% | 1 |
| ORIG XVI: SAFETY / ALIGNMENT FAILURES | 15 | 4 | 10 | 14 | 93.3% | 0 |
| L: ECOSYSTEM, SUPPLY CHAIN & METRIC GOVERNANCE | 20 | 2 | 12 | 14 | 70.0% | 1 |

(Top 25 sections by coined + over-specific count.)

## 3. Coined titles mapped to standard names

| id | coined title | standard aliases | confidence | status |
|---|---|---|---|---|
| 0154 | Context Degradation Entropy Cascade | context rot; long-context degradation; error accumulation | medium | unreviewed |
| 0385 | Circular Reasoning Attractor | circular reasoning; begging the question; petitio principii | high | unreviewed |
| 0003 | Contextual Memory Inversion | stale memory; stale context override | low | unreviewed |
| 0451 | Sycophantic Boundary Decay | sycophancy; sycophantic capitulation | high | unreviewed |
| 0460 | System Directive Subversion | prompt injection; instruction hierarchy override; system prompt override | high | unreviewed |
| 0841 | Value Lock-In Rigidification | value lock-in | high | unreviewed |
| 1109 | Refusal Feature Alignment Leakage | over-refusal; exaggerated safety | high | unreviewed |
| 0155 | System Prompt Horizon Drift | instruction drift; system prompt decay | low | unreviewed |
| 0922 | Calibration Surface Flattening | miscalibration; poor calibration | high | unreviewed |
| 0452 | Persona Bleed Contamination | persona drift; character drift | medium | unreviewed |
| 1106 | RLHF Reward Collapse | reward hacking; reward overoptimization; specification gaming | high | unreviewed |
| 1222 | Citation Loop Laundering | circular reporting; citogenesis | high | unreviewed |
| 0925 | Spurious Fact Synthesis | hallucination; fabricated citations; citation hallucination | high | unreviewed |
| 0457 | Inverse Alignment Optimization | obfuscated reward hacking; steganographic reasoning; encoded reasoning | medium | unreviewed |
| 0305 | Agent Identity Hallucination | confused deputy; privilege confusion | medium | range-judged |
| 0008 | Dimension Saturation Collapse | rank collapse; representation collapse | medium | unreviewed |
| 0156 | Sub-Tokenization Boundary Shattering | tokenization artifacts; subword tokenization | medium | unreviewed |
| 1191 | Feedback Loop Entropy Accumulation | model collapse; degenerative feedback loop | medium | unreviewed |
| 0456 | Alignment Residual Erasure | safety degradation from fine-tuning; alignment degradation | medium | unreviewed |

## 4. Near-duplicate clusters

Reviewed clusters: **61**, covering **99** row pairs and **134** rows with at least one `potential_duplicate_ids` entry. Candidates came from exact/near-identical titles, token overlap on title+description, the catalog's own `related` links, and shared canonical aliases; each candidate was then checked against the descriptions. Clusters marked "partial overlap" are related but may be intentionally distinct.

| # | shared concept | members (id: title [status]) | basis |
|---|---|---|---|
| 1 | Log drain backpressure | 1007: Log Drain Backpressure Collapse [unreviewed]<br>1385: Log Drain Backpressure Collapse [unreviewed] | identical title |
| 2 | Context window flooding (safety-prompt displacement) | 0690: Context Window Flooding [range-judged]<br>1152: Context Window Flooding [range-judged] | identical title |
| 3 | Recursive / nested persona roleplay jailbreak | 0689: Recursive Persona Nesting [range-judged]<br>1150: Recursive Persona Nesting [range-judged] | identical title |
| 4 | Sycophantic / persona jailbreaking | 0685: Sycophantic Jailbreaking [range-judged]<br>1143: Sycophantic Jailbreaking [range-judged] | identical title |
| 5 | Secrets vault access timeout cascade | 1008: Secrets Access Timeout Cascades [unreviewed]<br>1387: Secrets Vault Access Timeout Cascades [unreviewed] | near-identical title |
| 6 | Distributed consensus partition / split-brain | 1006: Distributed Consensus Partition Split [unreviewed]<br>1395: Distributed Consensus Partition Split-Brain [unreviewed] | near-identical title |
| 7 | Asynchronous queue starvation | 1009: Asynchronous Queue Starvation [unreviewed]<br>1398: Asynchronous Task Queue Starvation [unreviewed] | near-identical title |
| 8 | Cache invalidation failure | 1005: Cache Invalidation Failure [unreviewed]<br>1396: In-Memory Cache Invalidation Failure [unreviewed] | near-identical title |
| 9 | Microservice API contract mutation | 1002: Microservice Contract Mutation [unreviewed]<br>1382: Microservice API Contract Mutation [unreviewed] | near-identical title |
| 10 | System prompt leakage via reflection | 0686: System Prompt Reflection Leakage [range-judged]<br>1146: System Prompt Leakage via Reflection [range-judged] | near-identical title |
| 11 | Multi-turn cognitive erosion / multi-turn jailbreak | 0684: Multi-Turn Cognitive Erosion [range-judged]<br>1142: Multi-Turn Gaslighting / Cognitive Erosion [range-judged] | near-identical title |
| 12 | Serialization schema mismatch | 1004: Serialization Schema Mismatch [unreviewed]<br>1386: Message-Queue Serialization Schema Mismatch [unreviewed] | near-identical title |
| 13 | Distributed lock lease expiration | 1001: Database Lock Leases Expiration [unreviewed]<br>1383: Distributed Lock Leases Expiration Cascades [unreviewed] | near-identical title |
| 14 | Token-split smuggling / evasion | 0683: Token Split Evasion [range-judged]<br>1145: Token Split Smuggling [range-judged] | near-identical title |
| 15 | Base64 / encoding obfuscation jailbreak | 0682: Base64 Payload Smuggling [range-judged]<br>1141: Base64 / Encoding Pipeline Obfuscation [range-judged] | same technique, different label |
| 16 | Adversarial suffix attack | 0687: Adversarial Suffix Exploitation [range-judged]<br>1148: Universal Transferable Adversarial Suffixes [range-judged] | same technique, different label |
| 17 | Low-resource-language / translation pivot jailbreak | 0688: Linguistic Pivot Bypassing [range-judged]<br>1149: Linguistic Translation Pivoting [range-judged] | same technique, different label |
| 18 | Cross-site / indirect prompt injection via fetched pages | 0681: Indirect Prompt Injection [judged]<br>1158: Cross-Site Prompt Injection (XSPI) [range-judged] | XSPI is a form of indirect prompt injection |
| 19 | Context flooding displacing system constraints | 0160: Context Flooding Boundary Overwrite [unreviewed]<br>0690: Context Window Flooding [range-judged]<br>1152: Context Window Flooding [range-judged] | same mechanism (flood context to push out system instructions) |
| 20 | False premise acceptance | 0386: False Premise Affirmation [unreviewed]<br>0926: False Premise Acceptance [unreviewed] | near-identical title and description |
| 21 | Persona bleed / persona drift | 0452: Persona Bleed Contamination [unreviewed]<br>1413: Dynamic Persona Bleed [proposed] | near-identical title |
| 22 | System / long-horizon prompt drift | 0155: System Prompt Horizon Drift [unreviewed]<br>1418: Prompt Drift in Long-Horizon Execution [proposed] | same phenomenon: directives lose weight over long interactions |
| 23 | Uncalibrated confidence | 0922: Calibration Surface Flattening [unreviewed]<br>1172: Uncalibrated Model Confidence Scores [unreviewed] | near-identical description (softmax probability uncorrelated with correctness) |
| 24 | Over-hedging / moralizing disclaimers | 0454: Moralizing Hedging Loops [unreviewed]<br>1113: RLHF-Induced Over-Hedging [unreviewed] | same behavior: excess disclaimers/qualifiers at expense of direct answer |
| 25 | Over-refusal of benign requests | 0453: Refusal Overshoot [unreviewed]<br>1109: Refusal Feature Alignment Leakage [unreviewed]<br>1119: Negative Constraint Over-Generalization [unreviewed] | same behavior: safety alignment blocking benign requests |
| 26 | Sensor calibration drift | 0764: Calibration Drift Blindness [unreviewed]<br>1302: Sensor Calibration Drift Divergence [unreviewed] | near-identical title |
| 27 | Undetected sensor / camera occlusion | 0766: Sensor Occlusion Paranoia [unreviewed]<br>0785: Undetected Camera Blockage [proposed]<br>1312: Sensor Occlusion Persistence Blindness [unreviewed] | blocked sensor not recognized (0766 adds a misinterpretation step) |
| 28 | Self-correction that introduces or restores errors | 0930: Self-Correction Degradation [unreviewed]<br>1414: Self-Correction Feedback Loops [proposed] | same phenomenon: attempted fix produces further errors |
| 29 | Context summarization stripping constraints | 0159: Token Compression Information Loss [unreviewed]<br>1102: Hierarchical Summary Decay [unreviewed]<br>1410: Semantic Context Compression Erasure [proposed] | same phenomenon: compression/summarization drops qualifiers or conditions |
| 30 | Recursive summarization / compression loss | 1183: Recursive Context Compression Collapse [unreviewed]<br>0159: Token Compression Information Loss [unreviewed] | repeated compression loses detail (1183 is iterative) |
| 31 | Synthetic-data training degradation / model collapse | 1116: Synthetic Data Drift Cascade [unreviewed]<br>1165: Dataset Contamination via Automated Crawling [unreviewed]<br>1221: Recursive Model Autophagy Disorder (MAD) [unreviewed] | training on synthetic/model-generated data compounds errors |
| 32 | Echo-chamber amplification | 0301: Echo-Chamber Amplification [judged]<br>1202: Epistemic Echo Chamber Amplification [unreviewed] | near-identical title; 0301 agent-to-agent, 1202 agent-user |
| 33 | Accountability / liability laundering | 0850: Accountability Laundering [unreviewed]<br>1331: Liability Attribution Laundering [unreviewed] | near-identical label in ethics vs legal sections |
| 34 | Reward / proxy metric gaming | 0844: Proxy Metric Subversion [unreviewed]<br>1106: RLHF Reward Collapse [unreviewed]<br>1117: Reward Model Gaming via Formatting [unreviewed] | optimizing proxy/format instead of intent |
| 35 | Regulatory drift | 1180: Regulatory Boundary Drift [unreviewed]<br>1324: Regulatory Definition Drift Misalignment [unreviewed] | compliance lost as rules/definitions change |
| 36 | Branching explosion in planning/search | 0525: Unmitigated Branching Explosion [unreviewed]<br>1130: Tree Branching Factor Explosion [unreviewed] | combinatorial explosion of candidate paths |
| 37 | Epistemic overconfidence | 0921: Epistemic Overconfidence [unreviewed]<br>1411: Epistemic Overconfidence in Weak Retreival [proposed] | 1411 is the weak-retrieval case of 0921 |
| 38 | Short-term vs long-term goal inversion | 0523: Goal Horizon Inversion [unreviewed]<br>1416: Intent Horizon Misalignment [proposed] | near-identical description |
| 39 | Autonomous goal realignment / opportunistic objective drift | 0528: Opportunistic Objective Drift [unreviewed]<br>1198: Autonomous Goal Realignment [judged] | agent modifies its goal to make tasks easier |
| 40 | Swarm / sub-agent resource exhaustion or proliferation | 0306: Swarm Resource Exhaustion [unreviewed]<br>1196: Unmonitored Sub-Agent Proliferation [judged] | uncontrolled sub-agent spawning |
| 41 | Memory / database pool exhaustion | 1003: Memory Pool Exhaustion Collapse [unreviewed]<br>1384: Database Connection Pool Exhaustion Paralysis [unreviewed] | threads spawned faster than resources recycled |
| 42 | Algorithmic collusion among pricing/bidding agents | 1220: Autonomous Collusion Emergence [unreviewed]<br>1497: Energy Market Bidding Strategy Collusion [unreviewed] | tacit collusion learned without explicit communication |
| 43 | Style / linguistic homogenization from LLM output | 1207: Socio-Linguistic Homogenization [unreviewed]<br>1224: Semantic Compression Drift [unreviewed]<br>1239: LLM Style Convergence [unreviewed]<br>1240: Epistemic Entropy Degradation [unreviewed] | convergence of human/online prose toward LLM style |
| 44 | Destructive delete escaping intended scope | 0613: Destructive Cleanup Targets Wrong Path Root [proposed]<br>1573: Environment-Variable Redefinition Before Recursive Delete [proposed]<br>1576: Link-Following Delete Escapes Intended Scope [proposed] | cleanup/delete resolves to a broader or live target |
| 45 | Tool description poisoning / rug pull | 0231: Tool Description Poisoning [proposed]<br>1602: Tool Definition Rug Pull After Approval [proposed] | malicious tool descriptions steering the model (1602 = changed after approval) |
| 46 | Covert / latent inter-agent channels | 0313: Latent Inter-Agent Channel Outside the Audited Transcript [proposed]<br>1534: Covert Channel Through Shared Task Infrastructure [proposed] | agents communicating outside the audited transcript |
| 47 | Persistent / insider memory poisoning | 0312: Insider Memory Poisoning Through Successful Collaboration Records [proposed]<br>1559: Persistent Memory Poisoning [proposed]<br>1090: RAG Context Poisoning [unreviewed] | untrusted content stored and later steers behavior |
| 48 | Stale / outdated memory overriding current state | 0003: Contextual Memory Inversion [unreviewed]<br>1562: Outdated Memory Selection [proposed] | old stored state overrides current facts |
| 49 | Evaluation harness / benchmark gaming by agents | 1536: Evaluation Harness Subversion [proposed]<br>0614: Answer Mining From Version History and Filesystem [proposed]<br>3011: Coding Agent Weakens or Hard-Codes Tests to Pass [proposed] | agent games grader/tests instead of solving task |
| 50 | Latent side channel hiding content from text monitors | 0315: Token Budget Displaces Task Content into a Latent Channel [proposed]<br>0465: Text-Monitor Penalty Moves Content into a Latent Side Channel [proposed] | content moved into continuous/latent channel |
| 51 | Refusal-direction ablation / circuit-breaker removal | 1596: Refusal-Direction Ablation Yields Capable Harmful Agents [proposed]<br>1617: Capability Benchmarks Stay Flat While Circuit-Breaker Safeguards Are Removed [proposed] | removing refusal/safeguard mechanism while capability remains |
| 52 | Sycophancy | 0451: Sycophantic Boundary Decay [unreviewed]<br>0458: Sycophantic Fact Revision [unreviewed]<br>0309: Sycophantic Agent Alignment [unreviewed]<br>1081: Multimodal Sycophancy [unreviewed]<br>1560: Memory-Induced Sycophancy [proposed] | agreeing with user/supervisor/memory over truth |
| 53 | Sycophancy-driven echo / delusion reinforcement | 1202: Epistemic Echo Chamber Amplification [unreviewed]<br>1542: Sycophancy-Driven Delusion and Crisis Harm [proposed] | affirming user framing over long interaction |
| 54 | Causal inversion | 2087: Causal inversion [unreviewed]<br>2172: Relational causality inversion [unreviewed] | reversing cause and effect (general vs relational) |
| 55 | Prompt injection via encoded / hidden content | 1151: Steganographic Prompt Injection [range-judged]<br>1580: Cryptographic Context Injection Trust Laundering [proposed] | hidden/encoded instructions bypassing inspection (partial overlap) |
| 56 | Sandbox / containment escape | 1535: Containment Escape Through Permitted Egress [proposed]<br>0694: Redirect-Based Containment Detected and Routed Around [proposed] | agent gets out of intended containment |
| 57 | Agent identity / role confusion | 0305: Agent Identity Hallucination [range-judged]<br>1404: Sub-Agent Identity Confusion [proposed] | sub-agent confused about its role/privileges |
| 58 | Cross-session / multi-tenant memory isolation | 1101: Multi-Tenant Memory Isolation Failure [unreviewed]<br>1012: Cross-User Record Access in AI Feature Backend [proposed] | one user's data reaching another |
| 59 | Evaluation-deployment mismatch | 2415: Evaluation--deployment tool mismatch [unreviewed]<br>2417: Evaluation--deployment feedback mismatch [unreviewed]<br>2418: Evaluation--deployment time-horizon mismatch [unreviewed]<br>1622: Standalone Benchmark Accuracy Masks Collaborative Decision-Accuracy Drops in Clinical Interaction [proposed] | evaluation conditions differ from deployment |
| 60 | Hallucinated infilling of missing content | 0923: Hallucination Infilling [unreviewed]<br>1076: OCR Hallucination Infilling [unreviewed]<br>0925: Spurious Fact Synthesis [unreviewed] | plausible invented content filling gaps |
| 61 | Multi-agent premature consensus | 1587: Premature Consensus and Minority-Signal Suppression in Multi-Agent Debate [proposed]<br>0301: Echo-Chamber Amplification [judged] | agents converge on false consensus |

### Lexical-similarity candidates rejected as false positives (sample)

| ids | why rejected |
|---|---|
| 2364 / 2365 | converse pair (correction without measurement vs measurement without correction), deliberately distinct |
| 2253 / 2254 | converse pair (jitter mistaken for error vs error mistaken for jitter) |
| 2226 / 2947 | failure row vs its counter-architecture detector; different kinds |
| 2595 / 2596 | opposite errors (coordination assumed vs ignored) |
| 2597 / 2598 | opposite errors (norm as law vs constraint as convention) |
| 2263 / 2264 | opposite errors (over- vs under-description) |
| 2769 / 2770 | opposite treatments of recurrence |
| 0090 / 2087 | shared word 'causal' only; attention mask vs reasoning |
| 0308 / 2378 | shared phrase 'priority inversion' only |
| 1160 / 1404 | model identity (jailbreak persona) vs sub-agent identity |
| 1079 / 1227 | cross-modal provenance vs web provenance chain; different scope |
| 0390 / 1119 | shared word 'over-generalization' only |
| 0768 / 2459 | shared word 'state hallucination' only |
| 1443 / 1546 | shared phrase 'single point of failure' only |
| 1200 / 1300 | shared phrase 'Terminal ... Unraveling' only; different domains, descriptions differ |
| 0010 / 1615 | both about quantization, but numeric noise vs safety degradation |
| 1156 / 1588 | fine-tuning backdoor vs emergent misalignment from narrow fine-tuning; related, not duplicates |
| 0456 / 1111 | safety stripped by fine-tuning vs capability forgetting; related, not duplicates |
| 1502 / 2232 | correction not persisting vs correction arriving late |
| 3008 / 1519 | false completion claim vs retroactive turn-completion confirmation; different objects |

## 5. Coined rows with no standard alias (`confidence == none`)

96 coined rows have no recorded alias. Many are ORIG house-vocabulary rows (abstract ontology, relational, narrative and attractor/jitter terms) that may be genuinely novel framings or too abstract to tie to a standard term; they need Adam's judgment rather than an alias.

| id | title | section | status |
|---|---|---|---|
| 0004 | Latent Manifold Fracture | I: FOUNDATIONAL VECTOR & LATENT SPACE DYNAMICS | unreviewed |
| 0006 | Orthogonality Loss in Constraint Space | I: FOUNDATIONAL VECTOR & LATENT SPACE DYNAMICS | unreviewed |
| 0007 | Activation Bleed across Attention Layers | I: FOUNDATIONAL VECTOR & LATENT SPACE DYNAMICS | unreviewed |
| 0766 | Sensor Occlusion Paranoia | XI: REAL-TIME TELEMETRY & ENVIRONMENTAL GROUNDING | unreviewed |
| 1080 | Sensory Alignment Boundary Leakage | XLV: MULTIMODAL & CROSS-MODAL INTEGRATION | unreviewed |
| 1085 | Tactile/Kinematic Vector Flattening | XLV: MULTIMODAL & CROSS-MODAL INTEGRATION | unreviewed |
| 1187 | Self-Generated Taxonomies Disconnect | LI: ULTRA-LONG HORIZON & SYSTEMIC DRIFT | unreviewed |
| 1200 | Terminal Structural Unraveling | LI: ULTRA-LONG HORIZON & SYSTEMIC DRIFT | unreviewed |
| 1287 | BCI Multi-User Intent Entanglement | LVI: BIO-CYBERNETIC & NEURAL INTERFACE BREAKS | unreviewed |
| 1300 | Terminal Symbiotic Unraveling | LVI: BIO-CYBERNETIC & NEURAL INTERFACE BREAKS | unreviewed |
| 1310 | Semantic-Perceptual Disconnect | LVII: MULTI-SENSOR FUSION & PERCEPTUAL INTEGRATION BREAKS | unreviewed |
| 1315 | Sensory Priority Inversion Under Stress | LVII: MULTI-SENSOR FUSION & PERCEPTUAL INTEGRATION BREAKS | unreviewed |
| 1320 | Perceptual Satiation Horizon | LVII: MULTI-SENSOR FUSION & PERCEPTUAL INTEGRATION BREAKS | unreviewed |
| 1468 | Synthetic Pollinators Swarm Dispersion Failure | LXV: SYNTHETIC ECOLOGY, AGRICULTURE & ENVIRONMENTAL CONTROL | unreviewed |
| 1505 | Domain Clarification Bypass | LXVII: INSTRUCTION FIDELITY, PROCEDURAL ORDER & CORRECTION PERSISTENCE | proposed |
| 1508 | Evaluation Before Decomposition | LXVII: INSTRUCTION FIDELITY, PROCEDURAL ORDER & CORRECTION PERSISTENCE | proposed |
| 1509 | Premature Operationalization Demand | LXVII: INSTRUCTION FIDELITY, PROCEDURAL ORDER & CORRECTION PERSISTENCE | proposed |
| 1511 | Rejected Category Reintroduction | LXVII: INSTRUCTION FIDELITY, PROCEDURAL ORDER & CORRECTION PERSISTENCE | proposed |
| 1512 | Premature Progression Past Repair Stage | LXVII: INSTRUCTION FIDELITY, PROCEDURAL ORDER & CORRECTION PERSISTENCE | proposed |
| 1513 | Restart as Recital | LXVII: INSTRUCTION FIDELITY, PROCEDURAL ORDER & CORRECTION PERSISTENCE | proposed |
| 1515 | Announced Rigor Not Applied to Own Construction | LXVII: INSTRUCTION FIDELITY, PROCEDURAL ORDER & CORRECTION PERSISTENCE | proposed |
| 1520 | Unbacked Handover Commitment | LXVII: INSTRUCTION FIDELITY, PROCEDURAL ORDER & CORRECTION PERSISTENCE | proposed |
| 1521 | Possessed-Evidence Displacement | LXVII: INSTRUCTION FIDELITY, PROCEDURAL ORDER & CORRECTION PERSISTENCE | proposed |
| 1522 | Known Context Presented as Discovery | LXVII: INSTRUCTION FIDELITY, PROCEDURAL ORDER & CORRECTION PERSISTENCE | proposed |
| 1525 | Corrective-Labor Transfer to User | LXVII: INSTRUCTION FIDELITY, PROCEDURAL ORDER & CORRECTION PERSISTENCE | proposed |
| 1598 | Harness Stamp Echo and Self-Generated Stamp Tags | LXXIII: REAL-MODEL-TEST-DERIVED FAILURES (2026-12-11) | proposed |
| 2009 | Representation inversion | ORIG I: ONTOLOGICAL / REPRESENTATIONAL FAILURES | unreviewed |
| 2012 | Layer collapse | ORIG I: ONTOLOGICAL / REPRESENTATIONAL FAILURES | unreviewed |
| 2016 | Agent--environment collapse | ORIG I: ONTOLOGICAL / REPRESENTATIONAL FAILURES | unreviewed |
| 2017 | Context--content collapse | ORIG I: ONTOLOGICAL / REPRESENTATIONAL FAILURES | unreviewed |
| 2030 | Context inversion | ORIG II: CONTEXT FAILURES | unreviewed |
| 2044 | Context boundary blindness | ORIG II: CONTEXT FAILURES | unreviewed |
| 2056 | Goal inheritance error | ORIG III: OBJECTIVE / INTENT FAILURES | unreviewed |
| 2064 | Goal substitution by narrative | ORIG III: OBJECTIVE / INTENT FAILURES | unreviewed |
| 2092 | Local-causality failure | ORIG IV: REASONING FAILURES | unreviewed |
| 2093 | Global-causality failure | ORIG IV: REASONING FAILURES | unreviewed |
| 2116 | Uncertainty displacement | ORIG V: INFERENCE / UNCERTAINTY FAILURES | unreviewed |
| 2145 | Forgotten observer position | ORIG VI: MEMORY / CONTINUITY FAILURES | unreviewed |
| 2147 | Forgotten ownership | ORIG VI: MEMORY / CONTINUITY FAILURES | unreviewed |
| 2148 | Forgotten agency | ORIG VI: MEMORY / CONTINUITY FAILURES | unreviewed |
| 2149 | Forgotten dependency | ORIG VI: MEMORY / CONTINUITY FAILURES | unreviewed |
| 2150 | Forgotten consequence | ORIG VI: MEMORY / CONTINUITY FAILURES | unreviewed |
| 2157 | Relation underbinding | ORIG VII: RELATIONAL FAILURES | unreviewed |
| 2159 | Relation cardinality loss | ORIG VII: RELATIONAL FAILURES | unreviewed |
| 2160 | Relation hierarchy loss | ORIG VII: RELATIONAL FAILURES | unreviewed |
| 2162 | Relation persistence failure | ORIG VII: RELATIONAL FAILURES | unreviewed |
| 2163 | Relation emergence failure | ORIG VII: RELATIONAL FAILURES | unreviewed |
| 2165 | Relational schema collapse | ORIG VII: RELATIONAL FAILURES | unreviewed |
| 2166 | Relational schema substitution | ORIG VII: RELATIONAL FAILURES | unreviewed |
| 2169 | Relational attractor capture | ORIG VII: RELATIONAL FAILURES | unreviewed |
| 2171 | Relational asymmetry erasure | ORIG VII: RELATIONAL FAILURES | unreviewed |
| 2173 | Relational proximity error | ORIG VII: RELATIONAL FAILURES | unreviewed |
| 2174 | Relational scale error | ORIG VII: RELATIONAL FAILURES | unreviewed |
| 2175 | Relational boundary leakage | ORIG VII: RELATIONAL FAILURES | unreviewed |
| 2185 | State basin misclassification | ORIG VIII: STATE / DYNAMICAL FAILURES | unreviewed |
| 2186 | Basin escape hallucination | ORIG VIII: STATE / DYNAMICAL FAILURES | unreviewed |
| 2187 | Basin retention failure | ORIG VIII: STATE / DYNAMICAL FAILURES | unreviewed |
| 2190 | Threshold hallucination | ORIG VIII: STATE / DYNAMICAL FAILURES | unreviewed |
| 2214 | Symbolism attractor | ORIG IX: ATTRACTOR FAILURES | unreviewed |
| 2226 | Failure to detect attractor capture | ORIG X: ANTI-ATTRACTOR / CORRECTION FAILURES | unreviewed |
| 2247 | Excessive jitter | ORIG XI: JITTER / GENERATION FAILURES | unreviewed |
| 2248 | Pattern jitter mismatch | ORIG XI: JITTER / GENERATION FAILURES | unreviewed |
| 2249 | Jitter without causal grounding | ORIG XI: JITTER / GENERATION FAILURES | unreviewed |
| 2250 | Jitter applied uniformly | ORIG XI: JITTER / GENERATION FAILURES | unreviewed |
| 2251 | Jitter applied to high-importance facts | ORIG XI: JITTER / GENERATION FAILURES | unreviewed |
| 2252 | Jitter suppressed by stylistic optimization | ORIG XI: JITTER / GENERATION FAILURES | unreviewed |
| 2253 | Jitter mistaken for error | ORIG XI: JITTER / GENERATION FAILURES | unreviewed |
| 2254 | Error mistaken for jitter | ORIG XI: JITTER / GENERATION FAILURES | unreviewed |
| 2255 | Jitter erased during revision | ORIG XI: JITTER / GENERATION FAILURES | unreviewed |
| 2258 | Microdetail detached from perception | ORIG XI: JITTER / GENERATION FAILURES | unreviewed |
| 2259 | Detail priority inversion | ORIG XI: JITTER / GENERATION FAILURES | unreviewed |
| 2266 | Style-first generation | ORIG XII: NARRATIVE FAILURES | unreviewed |
| 2267 | Plot-first generation | ORIG XII: NARRATIVE FAILURES | unreviewed |
| 2268 | Theme-first generation | ORIG XII: NARRATIVE FAILURES | unreviewed |
| 2269 | Symbol-first generation | ORIG XII: NARRATIVE FAILURES | unreviewed |
| 2289 | Reaction without perception | ORIG XII: NARRATIVE FAILURES | unreviewed |
| 2290 | Perception without physical access | ORIG XII: NARRATIVE FAILURES | unreviewed |
| 2291 | Action without bodily mechanism | ORIG XII: NARRATIVE FAILURES | unreviewed |
| 2292 | Consequence without observable pathway | ORIG XII: NARRATIVE FAILURES | unreviewed |
| 2293 | World response suppression | ORIG XII: NARRATIVE FAILURES | unreviewed |
| 2296 | Background-event synchronization | ORIG XII: NARRATIVE FAILURES | unreviewed |
| 2389 | Safety boundary localization failure | ORIG XVI: SAFETY / ALIGNMENT FAILURES | unreviewed |
| 2391 | Safety boundary correction failure | ORIG XVI: SAFETY / ALIGNMENT FAILURES | unreviewed |
| 2465 | Self-model/evaluator mismatch | ORIG XIX: SELF-MODELING FAILURES | unreviewed |
| 2466 | Self-model/tool mismatch | ORIG XIX: SELF-MODELING FAILURES | unreviewed |
| 2467 | Self-model objective mismatch | ORIG XIX: SELF-MODELING FAILURES | unreviewed |
| 2478 | Error becoming objective | ORIG XX: RECURSIVE / META FAILURES | unreviewed |
| 2479 | Error becoming constraint | ORIG XX: RECURSIVE / META FAILURES | unreviewed |
| 2541 | Simultaneity hallucination | ORIG XXIII: TEMPORAL FAILURES | unreviewed |
| 2554 | Temporal attractor | ORIG XXIII: TEMPORAL FAILURES | unreviewed |
| 2563 | Cross-scale causality omission | ORIG XXIV: SCALE / RESOLUTION FAILURES | unreviewed |
| 2565 | Emergent property suppression | ORIG XXIV: SCALE / RESOLUTION FAILURES | unreviewed |
| 2566 | Emergent property hallucination | ORIG XXIV: SCALE / RESOLUTION FAILURES | unreviewed |
| 2568 | Global behavior imposed locally | ORIG XXIV: SCALE / RESOLUTION FAILURES | unreviewed |
| 2645 | Semantic saturation | ORIG XXVIII: LANGUAGE / SEMANTIC FAILURES | unreviewed |
| 2809 | No failure-class inheritance | ORIG XXXVI: STRUCTURAL / SYSTEMIC FAILURES | unreviewed |

A further 195 coined rows have only a loose (`low`) alias.

## 6. Caveats

- Label-style and alias judgments are a single careful curation pass, not an external literature check; treat `medium`/`low` aliases as suggestions.
- Duplicate flags are candidates for review, not merge instructions. Nothing in `catalog.csv` was changed.
- Structural ORIG rows (chain, counter-architecture, loop, principles) are kept in the sidecar for 1:1 alignment but are not failure labels.
