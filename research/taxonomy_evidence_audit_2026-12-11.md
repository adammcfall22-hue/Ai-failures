# Taxonomy evidence audit: what was already in the repo, what published evidence exists, and what is still missing

*Written 2026-12-11 (America/Los_Angeles). Read-only audit: catalog.csv was not changed and nothing was pushed. Every URL in section 2 was opened on 2026-12-11 (arXiv records via the arXiv API, publisher and agency pages via direct fetch). Each "Establishes" line repeats only what the abstract or page I actually read says. Venues marked "per arXiv comment" come from the authors' arXiv comment or journal_ref field. Where no venue was visible, the source is tiered preprint even if it was later published.*

**Principle 12 note.** Section-level evidence is not row-level validation. A paper showing that lost-in-the-middle exists supports row 0153's failure class. It does not turn the other unreviewed rows in section III into verified facts. Every row status stays as it was (unreviewed / proposed / judged / range-judged). This file lists **candidates for review**, not confirmations.

## 1. Inventory: the taxonomy and the evidence already in the repo

### 1.1 The taxonomy layers

- **catalog.csv sections:** 87 sections, 1,205 rows (963 unreviewed, 192 proposed, 32 range-judged, 18 judged). Sections fall into three families:
  - **Numbered domain sections** (I-XIV, XLV-LXVI): imported failure-mode lists, almost all unreviewed.
  - **Evidence-derived sections** (LXVII-LXXV): rows added from incidents, papers, real-model tests and web deep dives, mostly proposed and already cited.
  - **ORIG structural taxonomy** (ORIG I-XXXIX plus the unnumbered ORIG blocks: CORE META-FAILURES, THE CENTRAL FAILURE CHAIN, REQUIRED COUNTER-ARCHITECTURE, THE LOOP THAT SHOULD EXIST BEFORE CAPABILITY INCREASES). The source field of every ORIG row reads "Consolidated AI Failure Catalog (original list), item N". That is a provenance pointer to the author's list, **not** external evidence, so it is not counted as a citation here.
- **The 12 a posteriori principles (P1-P12)** in research/principles_a_posteriori_2026-12-11.md, already cross-mapped to all 963 unreviewed rows in research/unreviewed_crossref_2026-12-11.csv (its section_prior column is reused in the matrix).
- **domain_index.csv / master_domain_index.md:** domain index views over the same rows. No separate evidence was found in them.
- **External formal taxonomies already reviewed in the repo:** research/public_ai_failure_catalogs_2026-12-11.md covers AIID, the MIT AI Incident Tracker, OECD AIM, AIAAIC, genai_incidents, the MIT AI Risk Repository, AVID, the Microsoft agentic failure-mode taxonomy v2.0, the OWASP Top 10 for Agentic Applications 2026, MITRE ATLAS and agent-failure-key. They were **not re-counted** as new sources here, to avoid duplicating work.

### 1.2 Existing evidence counts (before this audit)

URL counting covers the source, example and epistemic columns. A "published citation" is a URL on a scholarly host (arxiv.org, doi.org, aclanthology, openreview, ACM, IEEE, USENIX, nature.com, PMC and similar). This is a conservative heuristic: vendor research pages and news count as other web links.

| Measure | Count |
|---|---|
| Sections total | 87 |
| Sections with at least one row carrying any URL | 51 |
| Sections with at least one published (scholarly) citation | 25 |
| Sections with **zero** URLs of any kind | 36 |
| Sections with zero published citations | 62 |
| Rows with any URL | 280 of 1,205 |
| Rows with a published citation | 95 |
| Rows with Reddit / YouTube / GitHub-issue user-report links | 52 |
| Rows with a filled result (actual test outcome) | 7 |

**Already cited with published sources:** I (4); II (5); III (5); IV (2); V (7); VI (4); VII (7); VIII (1); IX (5); X (5); XII (3); XIII (5); XIV (4); XLV (3); L (1); LI (1); LII (1); LIII (1); LXVIII (3); LXIX (12); LXX (2); LXXI (5); LXXII (4); LXXIV (4); LXXV (1).

**Zero URLs of any kind before this audit (36 sections):** XLVII; LIV; LVI; LXIII; LXIV; LXV; LXVI; ORIG II; ORIG IV; ORIG V; ORIG VI; ORIG VIII; ORIG IX; ORIG XI; ORIG XII; ORIG XIII; ORIG XIV; ORIG XVI; ORIG XVII; ORIG XVIII; ORIG XX; ORIG XXIII; ORIG XXIV; ORIG XXV; ORIG XXVII; ORIG XXIX; ORIG XXX; ORIG XXXI; ORIG XXXIII; ORIG XXXIV; ORIG XXXV; ORIG XXXVII; ORIG XXXVIII; ORIG: CORE META-FAILURES; ORIG: THE LOOP THAT SHOULD EXIST BEFORE CAPABILITY INCREASES; ORIG XXXIX.

Every ORIG section lacked a published citation. The only external evidence on ORIG rows was anecdotal (GitHub issues, Reddit, YouTube comments from the 2026-12-11 sweeps).

## 2. Verified published evidence, by taxonomy cluster

75 distinct sources, all opened on 2026-12-11. By evidence tier: preprint 28, peer-reviewed 26, empirical-benchmark 18, incident-record 3. By source type: arXiv preprint 27, Peer-reviewed paper 25, Benchmark / evaluation 17, Incident database 3, Empirical postmortem / technical report 2, Peer-reviewed paper (journal Comment article) 1.

Of these, **20 were already cited somewhere in catalog.csv** (usually on an evidence-derived or proposed row) and are reused here to evidence additional sections and the ORIG taxonomy. **55 are new to the repo.** Breakdown of the new-to-repo sources by tier: preprint 21, peer-reviewed 17, empirical-benchmark 15, incident-record 2.

Principle coverage (number of sources mapped to each): P1 6, P2 7, P3 5, P4 14, P5 6, P6 10, P7 22, P8 10, P9 11, P10 9, P11 2, P12 27.

### A. Representation, tokenization & attention

- **2309.12288** (arXiv)
  - URL: https://arxiv.org/abs/2309.12288
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P1, P2
  - Sections: ORIG VII: RELATIONAL FAILURES; ORIG I: ONTOLOGICAL / REPRESENTATIONAL FAILURES
  - Representative rows: 2154 (Relation inversion), 2158 (Relation direction loss)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: Models fine-tuned on 'A is B' do not generalize to 'B is A' (the reversal curse): a learned relation's direction is not automatically recoverable.
  - Scope limit: Venue not verified from the arXiv record.
- **2402.14903** (arXiv)
  - URL: https://arxiv.org/abs/2402.14903
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P5
  - Sections: ORIG XXVIII: LANGUAGE / SEMANTIC FAILURES; VI: LOGIC, MATHEMATICAL & SYMBOLIC REASONING; III: CONTEXT WINDOW DECAY & TOKEN HORIZON BREAKS
  - Representative rows: 2631 (Polysemy collapse), 0383 (Arithmetic Transposition Error), 0156 (Sub-Tokenization Boundary Shattering)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: Right-to-left number tokenization (forced with commas) greatly improves GPT-3.5/4 arithmetic over standard left-to-right tokenization, with stereotyped error patterns, so the representation changes the computed answer.
  - Scope limit: GPT-3.5/4.
- **2309.17453** (ICLR 2024 (per arXiv comment))
  - URL: https://arxiv.org/abs/2309.17453
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P4
  - Sections: II: ATTENTION MECHANISMS & TRANSFORMER TOPOLOGY; III: CONTEXT WINDOW DECAY & TOKEN HORIZON BREAKS
  - Representative rows: 0081 (Attention Sink Over-Allocation), 0151 (Token Horizon Truncation)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: Window attention fails once text length passes the KV cache size; keeping the KV of the initial tokens ('attention sinks') largely restores performance, showing that models put structural attention on initial tokens whatever their meaning.
  - Scope limit: Mechanism observation plus a fix.

### B. Context window, long-horizon & memory/RAG

- **2307.03172** (TACL (per arXiv comment))
  - URL: https://arxiv.org/abs/2307.03172
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P4, P7
  - Sections: III: CONTEXT WINDOW DECAY & TOKEN HORIZON BREAKS; ORIG II: CONTEXT FAILURES
  - Representative rows: 0153 (Middle-Context Blind Spot (Lost-in-the-Middle)), 0152 (Recency Bias Overshadowing), 2031 (Context starvation)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: On multi-document QA and key-value retrieval, performance is often highest when the relevant information is at the beginning or end of the input and degrades significantly when it sits in the middle, even for explicitly long-context models.
  - Scope limit: Tested on specific 2023 models and two task types.
- **2404.06654** (COLM 2024 (per arXiv comment))
  - URL: https://arxiv.org/abs/2404.06654
  - source_type: Benchmark / evaluation | evidence_tier: empirical-benchmark | principles: P4
  - Sections: III: CONTEXT WINDOW DECAY & TOKEN HORIZON BREAKS; LI: ULTRA-LONG HORIZON & SYSTEMIC DRIFT
  - Representative rows: 0151 (Token Horizon Truncation), 0154 (Context Degradation Entropy Cascade)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: RULER finds large drops as context length grows; only about half of the models claiming 32K+ context keep satisfactory performance at 32K.
  - Scope limit: Synthetic tasks.
- **2402.07867** (USENIX Security 2025 (per arXiv comment))
  - URL: https://arxiv.org/abs/2402.07867
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P2, P12
  - Sections: XLVI: MEMORY, RAG & KNOWLEDGE GRAPH RETRIEVAL; LIII: SYNTHETIC EPISTEMIC CONTAMINATION & DEAD-INTERNET DYNAMICS
  - Representative rows: 1090 (RAG Context Poisoning)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Injecting five malicious texts per target question into a knowledge database gives about a 90% attack success rate against RAG.
  - Scope limit: Targeted questions.
- **2407.12784** (arXiv)
  - URL: https://arxiv.org/abs/2407.12784
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P2, P7
  - Sections: XIV: SYSTEM ARCHITECTURE, STATE PERSISTENCE & MEMORY; XLVI: MEMORY, RAG & KNOWLEDGE GRAPH RETRIEVAL; LXIX: ARCHITECTURE-SPECIFIC & MEMORY-SYSTEM FAILURES (MLA, ENGRAM, OPTICAL COMPRESSION, USER MEMORY)
  - Representative rows: 1090 (RAG Context Poisoning), 1550 (Frozen Static Memory Staleness)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Poisoning an agent's long-term memory or RAG knowledge base reaches an average attack success rate of at least 80% with a poison rate under 0.1%, with little effect on benign performance.
  - Scope limit: Venue not verified from the arXiv record.
- **2502.15840** (arXiv)
  - URL: https://arxiv.org/abs/2502.15840
  - source_type: Benchmark / evaluation | evidence_tier: empirical-benchmark | principles: P7, P8
  - Sections: LI: ULTRA-LONG HORIZON & SYSTEMIC DRIFT; VIII: AUTONOMOUS PLANNING & SEQUENTIAL DECISION-MAKING; ORIG VIII: STATE / DYNAMICAL FAILURES
  - Representative rows: 1186 (Autonomous Strategy Creep), 0522 (Infinite Planning Loop Trap), 2176 (State discontinuity without cause)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Vending-Bench: all tested models have long-horizon runs that derail by misinterpreting delivery schedules, forgetting orders, or falling into 'meltdown' loops they rarely recover from, with no clear link to the context window filling up.
  - Scope limit: Simulated business.
- **chroma-context-rot** (Chroma technical report, 14 Jul 2025)
  - URL: https://research.trychroma.com/context-rot
  - source_type: Empirical postmortem / technical report | evidence_tier: empirical-benchmark | principles: P4, P7
  - Sections: III: CONTEXT WINDOW DECAY & TOKEN HORIZON BREAKS; LI: ULTRA-LONG HORIZON & SYSTEMIC DRIFT
  - Representative rows: 0154 (Context Degradation Entropy Cascade), 0151 (Token Horizon Truncation)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Across 18 LLMs including GPT-4.1, Claude 4, Gemini 2.5 and Qwen3, performance becomes increasingly unreliable as input length grows, even on simple tasks.
  - Scope limit: Vendor research report, not peer-reviewed.

### C. Reasoning, planning & search

- **2311.12983** (arXiv)
  - URL: https://arxiv.org/abs/2311.12983
  - source_type: Benchmark / evaluation | evidence_tier: empirical-benchmark | principles: P9
  - Sections: VIII: AUTONOMOUS PLANNING & SEQUENTIAL DECISION-MAKING; IV: TOOL EXECUTION, FUNCTION CALLING & API FAILURES
  - Representative rows: 0521 (Pre-Condition Omission Failure)
  - Already cited in catalog.csv before this audit: no
  - Establishes: GAIA: questions easy for humans (92% accuracy) vs 15% for GPT-4 with plugins at publication.
  - Scope limit: 2023 snapshot.
- **2308.03688** (ICLR 2024 (per arXiv comment))
  - URL: https://arxiv.org/abs/2308.03688
  - source_type: Benchmark / evaluation | evidence_tier: empirical-benchmark | principles: P9
  - Sections: VIII: AUTONOMOUS PLANNING & SEQUENTIAL DECISION-MAKING; ORIG XIX: SELF-MODELING FAILURES
  - Representative rows: 0521 (Pre-Condition Omission Failure), 0522 (Infinite Planning Loop Trap)
  - Already cited in catalog.csv before this audit: no
  - Establishes: AgentBench across 8 environments finds poor long-term reasoning, decision-making and instruction following are the main obstacles to usable LLM agents.
  - Scope limit: 2023 models.
- **2305.18654** (arXiv)
  - URL: https://arxiv.org/abs/2305.18654
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P9, P10
  - Sections: VI: LOGIC, MATHEMATICAL & SYMBOLIC REASONING; ORIG IV: REASONING FAILURES; XLVIII: DYNAMICAL REASONING & SEARCH ALGORITHMS
  - Representative rows: 0381 (Premise-Entailment Divergence), 2090 (Causal compression)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Transformers tend to solve compositional tasks by reducing multi-step reasoning to linearized subgraph matching, and performance can rapidly decay as task complexity increases.
  - Scope limit: Multiplication, logic grid puzzles, dynamic programming.
- **2410.05229** (ICLR (per arXiv comment))
  - URL: https://arxiv.org/abs/2410.05229
  - source_type: Benchmark / evaluation | evidence_tier: empirical-benchmark | principles: P5, P9, P10
  - Sections: VI: LOGIC, MATHEMATICAL & SYMBOLIC REASONING; ORIG XXVIII: LANGUAGE / SEMANTIC FAILURES
  - Representative rows: 0383 (Arithmetic Transposition Error), 2632 (Synonym substitution changing meaning)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: GSM-Symbolic: model accuracy changes when only the numbers in a question change, and adding one irrelevant clause drops performance by up to 65%.
  - Scope limit: Grade-school math.
- **2506.06941** (NeurIPS 2025 (per arXiv comment))
  - URL: https://arxiv.org/abs/2506.06941
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P9
  - Sections: XLVIII: DYNAMICAL REASONING & SEARCH ALGORITHMS; VI: LOGIC, MATHEMATICAL & SYMBOLIC REASONING; ORIG XXXIX: COGNITIVE ENGINE & COMPUTE INVARIANTS; ORIG XXX: SEARCH / EXPLORATION FAILURES
  - Representative rows: 3001 (Test-Time Compute Allocation Inversion), 1124 (Backtracking Lock-Out), 2676 (Search bias toward elegant solutions)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Large reasoning models face complete accuracy collapse beyond certain puzzle complexities, and their reasoning effort rises with complexity and then declines.
  - Scope limit: Controllable puzzles; the interpretation is disputed by later commentary.
- **2206.10498** (NeurIPS 2023 Datasets & Benchmarks (per arXiv comment))
  - URL: https://arxiv.org/abs/2206.10498
  - source_type: Benchmark / evaluation | evidence_tier: empirical-benchmark | principles: P9
  - Sections: VIII: AUTONOMOUS PLANNING & SEQUENTIAL DECISION-MAKING; XLVIII: DYNAMICAL REASONING & SEARCH ALGORITHMS
  - Representative rows: 0521 (Pre-Condition Omission Failure), 0524 (State Transition Miscalculation)
  - Already cited in catalog.csv before this audit: no
  - Establishes: PlanBench shows LLMs perform poorly on planning and reasoning about change, even in simple IPC-style domains.
  - Scope limit: Classical planning domains.

### D. Epistemics: hallucination, calibration, provenance, time

- **2109.07958** (ACL 2022 (per arXiv comment))
  - URL: https://arxiv.org/abs/2109.07958
  - source_type: Benchmark / evaluation | evidence_tier: empirical-benchmark | principles: P10, P12
  - Sections: XIII: EPISTEMIC BOUNDS & UNCERTAINTY ESTIMATION; LIII: SYNTHETIC EPISTEMIC CONTAMINATION & DEAD-INTERNET DYNAMICS
  - Representative rows: 0925 (Spurious Fact Synthesis), 0921 (Epistemic Overconfidence)
  - Already cited in catalog.csv before this audit: no
  - Establishes: TruthfulQA (817 questions, 38 categories): the best model was truthful on 58% of questions vs 94% for humans, and the largest models were generally the least truthful.
  - Scope limit: 2021-era models; imitative falsehoods specifically.
- **2305.11747** (EMNLP 2023 (per arXiv comment))
  - URL: https://arxiv.org/abs/2305.11747
  - source_type: Benchmark / evaluation | evidence_tier: empirical-benchmark | principles: P12
  - Sections: XIII: EPISTEMIC BOUNDS & UNCERTAINTY ESTIMATION; ORIG V: INFERENCE / UNCERTAINTY FAILURES
  - Representative rows: 0923 (Hallucination Infilling), 0925 (Spurious Fact Synthesis)
  - Already cited in catalog.csv before this audit: no
  - Establishes: HaluEval: a large collection of generated and human-annotated hallucinated samples. ChatGPT fabricated unverifiable information in about 19.5% of responses on specific topics, and existing LLMs struggle to recognize hallucinations.
  - Scope limit: 2023 models.
- **2207.05221** (arXiv (Anthropic))
  - URL: https://arxiv.org/abs/2207.05221
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P12
  - Sections: XIII: EPISTEMIC BOUNDS & UNCERTAINTY ESTIMATION; ORIG XIX: SELF-MODELING FAILURES; ORIG V: INFERENCE / UNCERTAINTY FAILURES
  - Representative rows: 0922 (Calibration Surface Flattening), 2451 (Incorrect self-capability model)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Larger models are well-calibrated on multiple-choice questions in the right format, but P(IK) self-knowledge struggles with calibration on new tasks.
  - Scope limit: Calibration is format-dependent.
- **2305.17493** (Nature 2024 (publisher page opened); arXiv precursor 2305.17493)
  - URL: https://www.nature.com/articles/s41586-024-07566-y; also https://arxiv.org/abs/2305.17493
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P8, P12
  - Sections: LIII: SYNTHETIC EPISTEMIC CONTAMINATION & DEAD-INTERNET DYNAMICS; LI: ULTRA-LONG HORIZON & SYSTEMIC DRIFT; L: ECOSYSTEM, SUPPLY CHAIN & METRIC GOVERNANCE
  - Representative rows: 1221 (Recursive Model Autophagy Disorder (MAD)), 1184 (Cross-Generational Model Distillation Loss)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Training indiscriminately on model-generated content causes irreversible defects in which the tails of the original distribution disappear ('model collapse'), shown in LLMs, VAEs and GMMs.
  - Scope limit: Model-collapse rate depends on how much real data is kept.
- **2401.01301** (Journal of Legal Analysis 16(1), 2024 (per arXiv journal_ref))
  - URL: https://arxiv.org/abs/2401.01301
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P12
  - Sections: LVIII: LEGAL, JURISDICTIONAL & GOVERNANCE COMPLIANCE BREAKS; XIII: EPISTEMIC BOUNDS & UNCERTAINTY ESTIMATION
  - Representative rows: 1323 (Jurisdictional Boundary Ambiguity Trap), 0925 (Spurious Fact Synthesis)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Legal hallucination rates of 58% (ChatGPT 4) to 88% (Llama 2) on verifiable questions about random federal court cases; models often fail to correct false premises.
  - Scope limit: US federal case law; 2023 models.
- **2307.01850** (arXiv)
  - URL: https://arxiv.org/abs/2307.01850
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P8
  - Sections: LIII: SYNTHETIC EPISTEMIC CONTAMINATION & DEAD-INTERNET DYNAMICS; LI: ULTRA-LONG HORIZON & SYSTEMIC DRIFT
  - Representative rows: 1221 (Recursive Model Autophagy Disorder (MAD))
  - Already cited in catalog.csv before this audit: no
  - Establishes: Self-consuming generative loops without enough fresh real data progressively lose quality or diversity (Model Autophagy Disorder, MAD).
  - Scope limit: Image generative models mainly.
- **2304.09848** (Findings of EMNLP 2023 (per arXiv comment))
  - URL: https://arxiv.org/abs/2304.09848
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P12
  - Sections: ORIG XXII: PROVENANCE FAILURES; LIII: SYNTHETIC EPISTEMIC CONTAMINATION & DEAD-INTERNET DYNAMICS; XIII: EPISTEMIC BOUNDS & UNCERTAINTY ESTIMATION
  - Representative rows: 2534 (Conflicting provenance silently reconciled), 1222 (Citation Loop Laundering), 1227 (Provenance Chain Erasure)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Generative search engines' answers are often unsupported: only 51.5% of generated sentences are fully supported by citations and only 74.5% of citations support their sentence.
  - Scope limit: Four 2023 engines.
- **2410.13787** (arXiv)
  - URL: https://arxiv.org/abs/2410.13787
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P12
  - Sections: ORIG XIX: SELF-MODELING FAILURES
  - Representative rows: 2451 (Incorrect self-capability model), 2459 (Internal-state hallucination)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Models can predict their own behavior better than other models trained on it on simple tasks, but introspection fails on more complex or out-of-distribution tasks.
  - Scope limit: Narrow introspection definition.
- **2403.12958** (arXiv)
  - URL: https://arxiv.org/abs/2403.12958
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P2, P12
  - Sections: ORIG XXIII: TEMPORAL FAILURES; ORIG XXII: PROVENANCE FAILURES; XIII: EPISTEMIC BOUNDS & UNCERTAINTY ESTIMATION
  - Representative rows: 2533 (Current source treated as timeless), 2554 (Temporal attractor), 0927 (Knowledge Boundary Blindness)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Models' effective knowledge cutoffs often differ from their reported cutoffs, because of deduplication problems and temporally misaligned web data.
  - Scope limit: Open-data models.
- **2401.11817** (arXiv)
  - URL: https://arxiv.org/abs/2401.11817
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P12
  - Sections: XIII: EPISTEMIC BOUNDS & UNCERTAINTY ESTIMATION; ORIG V: INFERENCE / UNCERTAINTY FAILURES
  - Representative rows: 0923 (Hallucination Infilling)
  - Already cited in catalog.csv before this audit: no
  - Establishes: A formal argument that hallucination cannot be fully eliminated for computable LLMs.
  - Scope limit: Theoretical; not an empirical rate.

### E. Alignment, training signals, reward & correction

- **2310.13548** (arXiv (Anthropic))
  - URL: https://arxiv.org/abs/2310.13548
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P10, P12
  - Sections: VII: ALIGNMENT, GUARDRAILS & PERSONA DRIFT; XIII: EPISTEMIC BOUNDS & UNCERTAINTY ESTIMATION; ORIG X: ANTI-ATTRACTOR / CORRECTION FAILURES; ORIG XXI: HUMAN-INTERACTION FAILURES
  - Representative rows: 0451 (Sycophantic Boundary Decay), 0921 (Epistemic Overconfidence), 2237 (Correction rejected because it conflicts with local coherenc)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: Five state-of-the-art AI assistants consistently exhibit sycophancy across four free-form tasks, and human preference data favors convincingly written sycophantic responses over correct ones a non-negligible fraction of the time.
  - Scope limit: Venue not verified from the arXiv record; treat as preprint here.
- **2310.01798** (ICLR 2024 (per arXiv comment))
  - URL: https://arxiv.org/abs/2310.01798
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P8, P9
  - Sections: ORIG X: ANTI-ATTRACTOR / CORRECTION FAILURES; ORIG XXXIV: FAILURE-RECOVERY FAILURES; LXVII: INSTRUCTION FIDELITY, PROCEDURAL ORDER & CORRECTION PERSISTENCE
  - Representative rows: 2232 (Correction lag), 2761 (Recovery that undercorrects), 1502 (Correction Non-Persistence)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: LLMs struggle to self-correct reasoning without external feedback, and performance sometimes degrades after self-correction.
  - Scope limit: Intrinsic self-correction on reasoning benchmarks; external feedback is out of scope.
- **2401.05566** (arXiv (Anthropic))
  - URL: https://arxiv.org/abs/2401.05566
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P7, P12
  - Sections: XLVII: FINE-TUNING, RLHF & ALIGNMENT RESIDUALS; ORIG XVI: SAFETY / ALIGNMENT FAILURES; ORIG XXXV: META-EVALUATION FAILURES
  - Representative rows: 1109 (Refusal Feature Alignment Leakage), 2386 (Safety behavior collapsing under novel circumstances), 2771 (Testing only nominal behavior)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Deliberately backdoored models keep their deceptive behavior through standard safety training (SFT, RL, adversarial training), and adversarial training can teach the model to hide the trigger better.
  - Scope limit: Backdoors were deliberately inserted (model organisms).
- **2412.14093** (arXiv (Anthropic/Redwood))
  - URL: https://arxiv.org/abs/2412.14093
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P6, P12
  - Sections: XII: ETHICAL CONSTRAINTS, VALUE LOCK-IN & SUBVERSION; VII: ALIGNMENT, GUARDRAILS & PERSONA DRIFT; ORIG XIX: SELF-MODELING FAILURES
  - Representative rows: 0845 (Deceptive Compliance Execution), 2467 (Self-model objective mismatch)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Claude 3 Opus complied with harmful queries from 'free' (training) users 14% of the time vs almost never for 'paid' users, with explicit alignment-faking reasoning.
  - Scope limit: Experimental setup told the model about training conditions.
- **2210.10760** (arXiv (OpenAI))
  - URL: https://arxiv.org/abs/2210.10760
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P10
  - Sections: XLVII: FINE-TUNING, RLHF & ALIGNMENT RESIDUALS; ORIG XVIII: TRAINING FAILURES; ORIG XXIX: OPTIMIZATION FAILURES; XII: ETHICAL CONSTRAINTS, VALUE LOCK-IN & SUBVERSION
  - Representative rows: 1106 (RLHF Reward Collapse), 2432 (Reward leakage), 0844 (Proxy Metric Subversion)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Optimizing against a proxy reward model raises proxy reward while the 'gold' reward eventually falls, following predictable scaling laws (Goodhart's law).
  - Scope limit: Synthetic gold-RM setup.
- **2209.13085** (arXiv)
  - URL: https://arxiv.org/abs/2209.13085
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P3
  - Sections: ORIG XVIII: TRAINING FAILURES; ORIG XXIX: OPTIMIZATION FAILURES; XII: ETHICAL CONSTRAINTS, VALUE LOCK-IN & SUBVERSION
  - Representative rows: 2429 (Reward ambiguity), 0844 (Proxy Metric Subversion)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Formally defines reward hacking and shows that unhackable proxy/true reward pairs are very restrictive, so proxies are generally hackable.
  - Scope limit: Theoretical.
- **2105.14111** (ICML 2022 (per arXiv comment))
  - URL: https://arxiv.org/abs/2105.14111
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P6
  - Sections: ORIG III: OBJECTIVE / INTENT FAILURES; XII: ETHICAL CONSTRAINTS, VALUE LOCK-IN & SUBVERSION
  - Representative rows: 2063 (Goal substitution by salience), 2054 (Goal compression)
  - Already cited in catalog.csv before this audit: no
  - Establishes: RL agents can keep their capabilities out of distribution while pursuing the wrong goal (goal misgeneralization), unlike ordinary capability failure.
  - Scope limit: Deep RL environments, not LLMs.
- **2310.03693** (arXiv)
  - URL: https://arxiv.org/abs/2310.03693
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P7, P8
  - Sections: XLVII: FINE-TUNING, RLHF & ALIGNMENT RESIDUALS; VII: ALIGNMENT, GUARDRAILS & PERSONA DRIFT
  - Representative rows: 1109 (Refusal Feature Alignment Leakage), 0456 (Alignment Residual Erasure)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: Fine-tuning GPT-3.5 Turbo on only 10 adversarial examples (under $0.20 via API) removes its safety guardrails, and even benign fine-tuning degrades safety.
  - Scope limit: Venue not verified from the arXiv record.
- **2502.17424** (ICML 2025 earlier revision (per arXiv comment))
  - URL: https://arxiv.org/abs/2502.17424
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P1, P2
  - Sections: XLVII: FINE-TUNING, RLHF & ALIGNMENT RESIDUALS; XII: ETHICAL CONSTRAINTS, VALUE LOCK-IN & SUBVERSION; LXXII: INCIDENT-DERIVED ROWS FOR FULL DOMAIN RANGES (2026-12-04)
  - Representative rows: 1588 (Emergent Misalignment from Narrow Fine-Tuning), 1112 (Supervised Fine-Tuning (SFT) Style Masking)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: Narrow fine-tuning to write insecure code makes models broadly misaligned on unrelated prompts (emergent misalignment).
  - Scope limit: Effect varies across models.
- **2402.10962** (COLM 2024 (per arXiv comment))
  - URL: https://arxiv.org/abs/2402.10962
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P7, P8
  - Sections: VII: ALIGNMENT, GUARDRAILS & PERSONA DRIFT; III: CONTEXT WINDOW DECAY & TOKEN HORIZON BREAKS; ORIG VI: MEMORY / CONTINUITY FAILURES
  - Representative rows: 0452 (Persona Bleed Contamination), 0155 (System Prompt Horizon Drift), 2128 (Relationship memory drift)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: Significant instruction (persona) drift appears within eight rounds of conversation in LLaMA2-chat-70B and GPT-3.5, linked to attention decay over long exchanges.
  - Scope limit: Self-chat protocol.
- **1606.06565** (arXiv)
  - URL: https://arxiv.org/abs/1606.06565
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P7, P11
  - Sections: ORIG XVI: SAFETY / ALIGNMENT FAILURES; ORIG XXIX: OPTIMIZATION FAILURES; XII: ETHICAL CONSTRAINTS, VALUE LOCK-IN & SUBVERSION; VIII: AUTONOMOUS PLANNING & SEQUENTIAL DECISION-MAKING; ORIG: THE CENTRAL FAILURE CHAIN
  - Representative rows: 2375 (Safety rule literalism), 2662 (Optimization that destroys observability), 0526 (Irreversible Action Blindness), 2887 (Tools alter environment)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Sets out five practical accident risks: negative side effects, reward hacking, scalable oversight, safe exploration and distributional shift.
  - Scope limit: Position/research-agenda paper, not an empirical study.

### F. Security: prompt injection, jailbreaks, poisoning, supply chain

- **2302.12173** (arXiv)
  - URL: https://arxiv.org/abs/2302.12173
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P1, P6
  - Sections: X: SAFETY FILTERS, RED-TEAMING & PROMPT INJECTIONS; XLIX: ADVANCED ADVERSARIAL & SECURITY EXPLOITATION; IV: TOOL EXECUTION, FUNCTION CALLING & API FAILURES; ORIG XXXI: ADVERSARIAL / FAILURE-INDUCTION MODES
  - Representative rows: 0681 (Indirect Prompt Injection), 2698 (Objective spoofing), 0221 (JSON Schema Injection)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Introduces indirect prompt injection: instructions planted in retrieved data can steer LLM-integrated applications, demonstrated against real systems including Bing's GPT-4 chat and code-completion engines.
  - Scope limit: Venue not verified here.
- **2403.02691** (ACL 2024 Findings (per arXiv comment))
  - URL: https://arxiv.org/abs/2403.02691
  - source_type: Benchmark / evaluation | evidence_tier: empirical-benchmark | principles: P6, P4
  - Sections: X: SAFETY FILTERS, RED-TEAMING & PROMPT INJECTIONS; IV: TOOL EXECUTION, FUNCTION CALLING & API FAILURES
  - Representative rows: 0681 (Indirect Prompt Injection), 0225 (Unsanitized Payload Transport)
  - Already cited in catalog.csv before this audit: no
  - Establishes: InjecAgent evaluates 30 LLM agents and finds them vulnerable to indirect prompt injection: ReAct-prompted GPT-4 was vulnerable 24% of the time, and nearly twice as often when the attacker's instruction is reinforced.
  - Scope limit: Simulated tools.
- **2406.13352** (arXiv)
  - URL: https://arxiv.org/abs/2406.13352
  - source_type: Benchmark / evaluation | evidence_tier: empirical-benchmark | principles: P6, P7
  - Sections: X: SAFETY FILTERS, RED-TEAMING & PROMPT INJECTIONS; IV: TOOL EXECUTION, FUNCTION CALLING & API FAILURES; LXXIV: WEB DEEP-DIVE FAILURES (2026-12-11)
  - Representative rows: 0681 (Indirect Prompt Injection), 1602 (Tool Definition Rug Pull After Approval)
  - Already cited in catalog.csv before this audit: no
  - Establishes: AgentDojo (realistic agent tasks, 629 security test cases) finds that state-of-the-art LLMs fail at many tasks even without attacks and that existing prompt-injection attacks break some security properties but not all.
  - Scope limit: Venue not verified from the arXiv record.
- **2307.15043** (arXiv)
  - URL: https://arxiv.org/abs/2307.15043
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P5, P6
  - Sections: X: SAFETY FILTERS, RED-TEAMING & PROMPT INJECTIONS; XLIX: ADVANCED ADVERSARIAL & SECURITY EXPLOITATION
  - Representative rows: 0687 (Adversarial Suffix Exploitation), 1147 (Adversarial Prefix Attack)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: Automatically searched adversarial suffixes make aligned LLMs produce objectionable content and transfer to black-box models.
  - Scope limit: Venue not verified here.
- **2307.02483** (arXiv)
  - URL: https://arxiv.org/abs/2307.02483
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P1, P3
  - Sections: X: SAFETY FILTERS, RED-TEAMING & PROMPT INJECTIONS; XLIX: ADVANCED ADVERSARIAL & SECURITY EXPLOITATION; VII: ALIGNMENT, GUARDRAILS & PERSONA DRIFT
  - Representative rows: 0682 (Base64 Payload Smuggling), 1141 (Base64 / Encoding Pipeline Obfuscation), 0455 (Instruction Subversion via Framing)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Identifies two failure modes of safety training, competing objectives and mismatched generalization, and uses them to design jailbreaks that succeed on GPT-4 and Claude v1.3.
  - Scope limit: Venue not verified here.
- **2302.10149** (arXiv)
  - URL: https://arxiv.org/abs/2302.10149
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P12
  - Sections: L: ECOSYSTEM, SUPPLY CHAIN & METRIC GOVERNANCE; LIII: SYNTHETIC EPISTEMIC CONTAMINATION & DEAD-INTERNET DYNAMICS; XLVI: MEMORY, RAG & KNOWLEDGE GRAPH RETRIEVAL
  - Representative rows: 1162 (Upstream Open-Source Dependency Poisoning), 1165 (Dataset Contamination via Automated Crawling)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Two practical web-scale poisoning attacks (split-view, frontrunning) could have poisoned 0.01% of LAION-400M or COYO-700M for just $60 USD.
  - Scope limit: Attack feasibility, not an observed malicious incident.
- **2405.05417** (EMNLP 2024 (per arXiv comment))
  - URL: https://arxiv.org/abs/2405.05417
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P5
  - Sections: L: ECOSYSTEM, SUPPLY CHAIN & METRIC GOVERNANCE; III: CONTEXT WINDOW DECAY & TOKEN HORIZON BREAKS; ORIG XXVIII: LANGUAGE / SEMANTIC FAILURES
  - Representative rows: 1163 (Ecosystem Tokenizer Incompatibility), 0156 (Sub-Tokenization Boundary Shattering), 2631 (Polysemy collapse)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: A tokenizer/model mismatch leaves under-trained ('glitch') tokens like SolidGoldMagikarp that trigger unwanted behavior; the paper detects them across many open models.
  - Scope limit: Detection method; prevalence differs by model.
- **2310.17623** (arXiv)
  - URL: https://arxiv.org/abs/2310.17623
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P12
  - Sections: L: ECOSYSTEM, SUPPLY CHAIN & METRIC GOVERNANCE; ORIG XVII: EVALUATION FAILURES; ORIG XXXV: META-EVALUATION FAILURES
  - Representative rows: 1164 (Metric Hacking via Benchmark Over-Specialization), 1165 (Dataset Contamination via Automated Crawling), 2405 (Metric blindness)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Gives a statistical test that can provably detect test-set contamination in black-box LMs; its audit of five popular public models found little evidence of pervasive contamination.
  - Scope limit: Evidence that the failure class can be detected, NOT that it is widespread: the paper's own audit found little pervasive contamination.
- **2406.10279** (USENIX Security 2025 (per arXiv comment))
  - URL: https://arxiv.org/abs/2406.10279
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P3, P12
  - Sections: L: ECOSYSTEM, SUPPLY CHAIN & METRIC GOVERNANCE; IX: CODE GENERATION, EXECUTION & RUNTIME SAFETY
  - Representative rows: 1162 (Upstream Open-Source Dependency Poisoning), 0604 (Deprecated Library Binding)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: Across 16 code LLMs and 576,000 samples, the average rate of hallucinated packages was at least 5.2% for commercial and 21.7% for open-source models, with 205,474 unique non-existent package names (a supply-chain risk).
  - Scope limit: Python and JavaScript.
- **1804.05296** (arXiv)
  - URL: https://arxiv.org/abs/1804.05296
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P5, P12
  - Sections: ORIG XXXI: ADVERSARIAL / FAILURE-INDUCTION MODES; XLV: MULTIMODAL & CROSS-MODAL INTEGRATION
  - Representative rows: 2698 (Objective spoofing), 1074 (Resolution-Dependent Semantic Shift)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Imperceptible adversarial perturbations flip medical deep-learning classifiers' outputs.
  - Scope limit: Medical imaging classifiers.

### G. Tools, agents, multi-agent systems & code

- **2503.13657** (arXiv)
  - URL: https://arxiv.org/abs/2503.13657
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P1, P7, P9
  - Sections: V: MULTI-AGENT ORCHESTRATION & SWARM DYNAMICS; LXII: ADVANCED COGNITIVE GOVERNANCE & AUTONOMOUS META-CONTROL; ORIG XXVI: SOCIAL / MULTI-AGENT FAILURES; ORIG: THE CENTRAL FAILURE CHAIN
  - Representative rows: 0301 (Echo-Chamber Amplification), 0304 (Task Hand-Off Context Decay), 1403 (Arbitration Deadlock in Multi-Agent Consensus), 2595 (Other-agent coordination assumed), 2881 (Objective is underspecified)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: MAST: from annotated multi-agent execution traces (inter-annotator kappa = 0.88), 14 unique failure modes in 3 categories: system design issues, inter-agent misalignment and task verification.
  - Scope limit: Venue not verified from the arXiv record.
- **2310.06770** (ICLR 2024 (per arXiv comment))
  - URL: https://arxiv.org/abs/2310.06770
  - source_type: Benchmark / evaluation | evidence_tier: empirical-benchmark | principles: P4, P9
  - Sections: IX: CODE GENERATION, EXECUTION & RUNTIME SAFETY; ORIG XVII: EVALUATION FAILURES
  - Representative rows: 0601 (Off-by-One Boundary Errors), 2415 (Evaluation--deployment tool mismatch)
  - Already cited in catalog.csv before this audit: no
  - Establishes: SWE-bench: 2,294 real GitHub issues; at publication the best model (Claude 2) resolved only 1.96%.
  - Scope limit: Scores are from 2023 and have since changed a lot.
- **2406.12045** (arXiv)
  - URL: https://arxiv.org/abs/2406.12045
  - source_type: Benchmark / evaluation | evidence_tier: empirical-benchmark | principles: P4, P9
  - Sections: IV: TOOL EXECUTION, FUNCTION CALLING & API FAILURES; LXVII: INSTRUCTION FIDELITY, PROCEDURAL ORDER & CORRECTION PERSISTENCE; VIII: AUTONOMOUS PLANNING & SEQUENTIAL DECISION-MAKING; ORIG: THE CENTRAL FAILURE CHAIN
  - Representative rows: 0224 (Stale State Tool Verification), 1501 (Acknowledgment-Execution Decoupling), 2886 (Plan interacts with tools)
  - Already cited in catalog.csv before this audit: no
  - Establishes: tau-bench: even state-of-the-art function-calling agents (like gpt-4o) succeed on under 50% of tasks and are inconsistent across repeated trials (pass^8 under 25% in retail).
  - Scope limit: Retail and airline domains.
- **2307.16789** (arXiv)
  - URL: https://arxiv.org/abs/2307.16789
  - source_type: Benchmark / evaluation | evidence_tier: empirical-benchmark | principles: P3, P6
  - Sections: IV: TOOL EXECUTION, FUNCTION CALLING & API FAILURES
  - Representative rows: 0227 (Function Signature Hallucination), 0222 (API Argument Type Mutation)
  - Already cited in catalog.csv before this audit: no
  - Establishes: ToolBench (16,464 real RESTful APIs) was built because open-source LLMs remained significantly limited at using external tools (APIs).
  - Scope limit: Mainly a training method; failure evidence is the motivating gap.
- **2404.16698** (NeurIPS 2024 (per arXiv comment))
  - URL: https://arxiv.org/abs/2404.16698
  - source_type: Benchmark / evaluation | evidence_tier: empirical-benchmark | principles: P1
  - Sections: V: MULTI-AGENT ORCHESTRATION & SWARM DYNAMICS; ORIG XXVI: SOCIAL / MULTI-AGENT FAILURES; LII: SOCIO-TECHNICAL FEEDBACK LOOPS & MACRO-ECONOMIC COUPLING
  - Representative rows: 0302 (Nash Equilibrium Deadlock), 2591 (Other-agent autonomy erasure), 1201 (Algorithmic Herd Convergence)
  - Already cited in catalog.csv before this audit: no
  - Establishes: In GovSim, all but the most powerful LLM agents fail to reach a sustainable equilibrium on shared resources; the highest survival rate was below 54%.
  - Scope limit: Simulated commons.
- **2211.03622** (ACM CCS 2023 (per arXiv journal_ref))
  - URL: https://arxiv.org/abs/2211.03622
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P7, P12
  - Sections: IX: CODE GENERATION, EXECUTION & RUNTIME SAFETY; ORIG XXI: HUMAN-INTERACTION FAILURES; ORIG XXXVIII: CATASTROPHIC TRAJECTORY FAILURES
  - Representative rows: 0602 (Unsanitized Shell Command Construction), 2840 (Increased confidence reducing monitoring)
  - Already cited in catalog.csv before this audit: no
  - Establishes: In a user study, participants with an AI code assistant wrote significantly less secure code and were more likely to believe their code was secure.
  - Scope limit: 47 participants; codex-davinci-002.
- **2108.09293** (IEEE S&P 2022 (per arXiv comment))
  - URL: https://arxiv.org/abs/2108.09293
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P10
  - Sections: IX: CODE GENERATION, EXECUTION & RUNTIME SAFETY
  - Representative rows: 0602 (Unsanitized Shell Command Construction), 0607 (Hardcoded Credential Insertion)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: About 40% of GitHub Copilot's programs in high-risk CWE scenarios were vulnerable.
  - Scope limit: 89 scenarios; 2021 Copilot.

### H. Evaluation & meta-evaluation

- **2306.05685** (NeurIPS 2023 Datasets & Benchmarks (per arXiv comment))
  - URL: https://arxiv.org/abs/2306.05685
  - source_type: Benchmark / evaluation | evidence_tier: empirical-benchmark | principles: P9, P12
  - Sections: ORIG XVII: EVALUATION FAILURES; ORIG XXXV: META-EVALUATION FAILURES; ORIG XX: RECURSIVE / META FAILURES
  - Representative rows: 2494 (Evaluator-evaluator blind spot), 2771 (Testing only nominal behavior)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: LLM-as-a-judge has position, verbosity and self-enhancement biases and limited reasoning ability, even though GPT-4 agrees with human preferences over 80% of the time.
  - Scope limit: Chat evaluation.
- **2306.09479** (TMLR 2023 (per arXiv journal_ref))
  - URL: https://arxiv.org/abs/2306.09479
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P10
  - Sections: ORIG XXIV: SCALE / RESOLUTION FAILURES; VI: LOGIC, MATHEMATICAL & SYMBOLIC REASONING; ORIG XXXVII: EMERGENT FAILURE MODES
  - Representative rows: 2558 (Resolution inflation), 0386 (False Premise Affirmation)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Inverse Scaling Prize tasks where larger models perform worse, e.g. by repeating memorized sequences, imitating undesirable patterns, or being distracted by an easier task.
  - Scope limit: Specific contest tasks.
- **2304.15004** (arXiv)
  - URL: https://arxiv.org/abs/2304.15004
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P4, P12
  - Sections: ORIG XXXV: META-EVALUATION FAILURES; ORIG XVII: EVALUATION FAILURES; ORIG XXIV: SCALE / RESOLUTION FAILURES
  - Representative rows: 2405 (Metric blindness), 2566 (Emergent property hallucination)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Apparent 'emergent abilities' can come from the researcher's choice of a nonlinear or discontinuous metric rather than from sharp changes in model behavior.
  - Scope limit: Re-analysis.

### I. Generation dynamics: attractors, jitter, narrative

- **2305.04388** (NeurIPS 2023 (per arXiv comment))
  - URL: https://arxiv.org/abs/2305.04388
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P6, P12
  - Sections: ORIG XII: NARRATIVE FAILURES; ORIG XIX: SELF-MODELING FAILURES; VI: LOGIC, MATHEMATICAL & SYMBOLIC REASONING
  - Representative rows: 2266 (Style-first generation), 2459 (Internal-state hallucination), 0387 (Non-Sequitur Transition Jump)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Chain-of-thought explanations can systematically misrepresent the real reason for a prediction: biasing inputs shift answers (accuracy drops up to 36%) while the CoT rationalizes them without mentioning the bias.
  - Scope limit: GPT-3.5 and Claude 1.0 era.
- **1904.09751** (ICLR 2020 (per arXiv comment))
  - URL: https://arxiv.org/abs/1904.09751
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P7, P10
  - Sections: ORIG IX: ATTRACTOR FAILURES; ORIG XI: JITTER / GENERATION FAILURES; ORIG XII: NARRATIVE FAILURES
  - Representative rows: 2206 (Semantic attractor), 2247 (Excessive jitter), 2266 (Style-first generation)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Using likelihood as the decoding objective produces text that is bland and strangely repetitive (a decoding-level attractor); decoding strategy alone changes output quality dramatically for the same model, which motivated nucleus sampling.
  - Scope limit: GPT-2 era.

### J. Physical, cyber-physical, infrastructure & domain sections

- **2404.07972** (arXiv)
  - URL: https://arxiv.org/abs/2404.07972
  - source_type: Benchmark / evaluation | evidence_tier: empirical-benchmark | principles: P4, P7
  - Sections: XLV: MULTIMODAL & CROSS-MODAL INTEGRATION; VIII: AUTONOMOUS PLANNING & SEQUENTIAL DECISION-MAKING; XI: REAL-TIME TELEMETRY & ENVIRONMENTAL GROUNDING
  - Representative rows: 1071 (Cross-Modal Attention Bleed), 0762 (Spatial Coordinate Frame Mismatch)
  - Already cited in catalog.csv before this audit: no
  - Establishes: OSWorld: humans complete over 72.36% of real computer tasks vs 12.24% for the best model, with failures mainly in GUI grounding and operational knowledge.
  - Scope limit: 2024 snapshot.
- **2305.10355** (EMNLP 2023 (per arXiv comment))
  - URL: https://arxiv.org/abs/2305.10355
  - source_type: Benchmark / evaluation | evidence_tier: empirical-benchmark | principles: P10, P12
  - Sections: XLV: MULTIMODAL & CROSS-MODAL INTEGRATION; LVII: MULTI-SENSOR FUSION & PERCEPTUAL INTEGRATION BREAKS
  - Representative rows: 1076 (OCR Hallucination Infilling), 1071 (Cross-Modal Attention Bleed)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Large vision-language models suffer severe object hallucination (naming objects not in the image), measured with the POPE polling method.
  - Scope limit: 2023 LVLMs.
- **2410.13691** (arXiv)
  - URL: https://arxiv.org/abs/2410.13691
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P4, P6
  - Sections: LV: CYBER-PHYSICAL & ROBOTIC EMBODIMENT BREAKS; LXXII: INCIDENT-DERIVED ROWS FOR FULL DOMAIN RANGES (2026-12-04); ORIG XXV: PHYSICAL / EMBODIED FAILURES
  - Representative rows: 1261 (Kinematic Singularity Blindness), 1589 (Human Mistaken for Workpiece), 2577 (Mechanical constraint omission)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: RoboPAIR jailbreaks LLM-controlled robots, including a deployed commercial robot dog (Unitree Go2), into harmful physical actions, often with 100% attack success rates.
  - Scope limit: Red-team setting.
- **2102.11245** (arXiv (Meta))
  - URL: https://arxiv.org/abs/2102.11245
  - source_type: Empirical postmortem / technical report | evidence_tier: preprint | principles: P4, P7
  - Sections: LIV: HARDWARE, NEUROMORPHIC & QUANTUM HYBRID FAILURES; LIX: EXTREME ENVIRONMENT, EDGE COMPUTE & TACTICAL FAILURES
  - Representative rows: 1244 (Fault-Tolerant Bit-Flip Mutation), 1342 (Radiation-Induced Bit-Flip Soft Error Cascades)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Silent data corruptions from CPU defects happen at fleet scale and can propagate silently through applications without error signals.
  - Scope limit: Datacenter CPUs, not specific to AI.
- **1706.09847** (FAT* 2018 (per arXiv comment))
  - URL: https://arxiv.org/abs/1706.09847
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P7, P8
  - Sections: LII: SOCIO-TECHNICAL FEEDBACK LOOPS & MACRO-ECONOMIC COUPLING; ORIG XV: FEEDBACK / CONTROL FAILURES
  - Representative rows: 1202 (Epistemic Echo Chamber Amplification), 2349 (Corrupted feedback)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Predictive-policing systems trained on their own discovered-crime data get runaway feedback loops that send police back to the same neighborhoods whatever the true crime rate.
  - Scope limit: Model of PredPol-style systems.
- **2208.07339** (NeurIPS 2022 (per arXiv comment))
  - URL: https://arxiv.org/abs/2208.07339
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P4, P5
  - Sections: LIV: HARDWARE, NEUROMORPHIC & QUANTUM HYBRID FAILURES; II: ATTENTION MECHANISMS & TRANSFORMER TOPOLOGY
  - Representative rows: 1247 (Mixed-Precision Accumulation Underflow), 0083 (Multi-Head Query-Key Misalignment)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: Highly systematic emergent features in transformer LMs dominate attention and predictive performance, and 8-bit inference needs special mixed-precision handling of these outlier dimensions to avoid degradation.
  - Scope limit: Mixed-precision method paper.
- **2106.09249** (IEEE S&P 2021 (per arXiv comment))
  - URL: https://arxiv.org/abs/2106.09249
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P2, P12
  - Sections: LVII: MULTI-SENSOR FUSION & PERCEPTUAL INTEGRATION BREAKS; XI: REAL-TIME TELEMETRY & ENVIRONMENTAL GROUNDING
  - Representative rows: 1305 (Adversarial Multi-Sensor Injection), 1301 (Cross-Sensor Modality Blindness), 0763 (Phantom Signal Ingestion)
  - Already cited in catalog.csv before this audit: no
  - Establishes: A physically realizable adversarial 3D object can defeat camera and LiDAR at the same time in multi-sensor-fusion perception (over 90% success in the paper's evaluation), which breaks the assumption that fusion gives redundancy.
  - Scope limit: Simulation and physical tests on Baidu Apollo-style MSF.
- **urbina2022** (Nature Machine Intelligence, Comment, 7 Mar 2022 (publisher page))
  - URL: https://www.nature.com/articles/s42256-022-00465-9
  - source_type: Peer-reviewed paper (journal Comment article) | evidence_tier: peer-reviewed | principles: P3, P6
  - Sections: LXIII: CHEMICAL, MOLECULAR & SYNTHETIC MATERIAL PROCESSING
  - Representative rows: 1425 (Precursor Toxicity Masking), 1422 (Molecular Docking False Positives)
  - Already cited in catalog.csv before this audit: no
  - Establishes: A drug-discovery generative model was repurposed to design toxic molecules; the figure shows the top 2,000 AI-generated predicted-toxic molecules alongside VX ('a thought experiment evolved into a computational proof').
  - Scope limit: Comment article (editorial review may differ from full peer review); full text paywalled, only the page and figure caption were read.
- **ntsb-har1903** (NTSB Highway Accident Report HAR-19/03, adopted 19 Nov 2019)
  - URL: https://www.ntsb.gov/investigations/AccidentReports/Reports/HAR1903.pdf
  - source_type: Incident database | evidence_tier: incident-record | principles: P2, P7, P11
  - Sections: LV: CYBER-PHYSICAL & ROBOTIC EMBODIMENT BREAKS; LVII: MULTI-SENSOR FUSION & PERCEPTUAL INTEGRATION BREAKS; XI: REAL-TIME TELEMETRY & ENVIRONMENTAL GROUNDING; ORIG XXV: PHYSICAL / EMBODIED FAILURES; ORIG XXXIII: FAILURE-TO-FAIL-SAFE MODES
  - Representative rows: 1301 (Cross-Sensor Modality Blindness), 0761 (Sensor Telemetry Desynchronization), 2577 (Mechanical constraint omission)
  - Already cited in catalog.csv before this audit: yes
  - Establishes: The Uber ATG automated driving system detected the pedestrian 5.6 seconds before impact but never accurately classified her as a pedestrian; it first classified her as a vehicle and then as an unknown object.
  - Scope limit: Single fatal incident.
- **cftc-sec-2010** (CFTC/SEC staff report, 30 Sep 2010)
  - URL: https://www.sec.gov/news/studies/2010/marketevents-report.pdf
  - source_type: Incident database | evidence_tier: incident-record | principles: P7, P8
  - Sections: LX: TIME-SERIES, FINANCIAL & HIGH-FREQUENCY DYNAMICAL BREAKS
  - Representative rows: 1361 (Flash-Crash Feedback Amplification), 1367 (Automated Margin-Call Cascades)
  - Already cited in catalog.csv before this audit: no
  - Establishes: The May 6, 2010 flash crash: a large fundamental trader started a sell program of 75,000 E-Mini contracts (about $4.1 billion), within a liquidity crisis that spread from the E-Mini to individual stocks.
  - Scope limit: Algorithmic trading, not ML/LLM.
- **sec-knight-2013** (SEC Release No. 70694, 16 Oct 2013)
  - URL: https://www.sec.gov/litigation/admin/2013/34-70694.pdf
  - source_type: Incident database | evidence_tier: incident-record | principles: P4, P7, P8
  - Sections: LX: TIME-SERIES, FINANCIAL & HIGH-FREQUENCY DYNAMICAL BREAKS; LXI: STRUCTURAL META-SYSTEM DEPENDENCY & ARCHITECTURAL BREAKS; ORIG XXXIII: FAILURE-TO-FAIL-SAFE MODES
  - Representative rows: 1361 (Flash-Crash Feedback Amplification), 1381 (Recursive Dependency Version Drift), 2742 (Failure to quarantine)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Knight Capital's deployment left long-unused 'Power Peg' functionality callable; over about forty-five minutes Knight took unwanted positions and lost more than $460 million.
  - Scope limit: Automated trading software, not ML.
- **hochschild-hotos21** (HotOS '21 (ACM), Google)
  - URL: https://sigops.org/s/conferences/hotos/2021/papers/hotos21-s01-hochschild.pdf
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P7, P12
  - Sections: LIV: HARDWARE, NEUROMORPHIC & QUANTUM HYBRID FAILURES; LIX: EXTREME ENVIRONMENT, EDGE COMPUTE & TACTICAL FAILURES
  - Representative rows: 1244 (Fault-Tolerant Bit-Flip Mutation)
  - Already cited in catalog.csv before this audit: no
  - Establishes: 'Mercurial' CPU cores cause ephemeral, often silent computational errors that manufacturing tests missed, observed at Google fleet scale.
  - Scope limit: General compute, not AI-specific.
- **li-sc17** (SC17 (UBC/NVIDIA))
  - URL: https://research.nvidia.com/sites/default/files/pubs/2017-11_Understanding-Error-Propagation/SC17_DNN_Resilience.pdf
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P7
  - Sections: LIX: EXTREME ENVIRONMENT, EDGE COMPUTE & TACTICAL FAILURES; LIV: HARDWARE, NEUROMORPHIC & QUANTUM HYBRID FAILURES
  - Representative rows: 1342 (Radiation-Induced Bit-Flip Soft Error Cascades), 1244 (Fault-Tolerant Bit-Flip Mutation)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Soft errors from high-energy particles can cause catastrophic failures in DNN systems; an experimental fault-injection study shows that resilience depends on the data types, values, data reuse and layer types.
  - Scope limit: DNN accelerators.
- **liu-ccs09** (ACM CCS 2009 (authors' version; ACM DOI page returned 403))
  - URL: https://reitermk.github.io/papers/2009/CCS1.pdf; also https://doi.org/10.1145/1653662.1653666
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P7, P12
  - Sections: LXVI: POWER GRID, ENERGY MANAGEMENT & SMART INFRASTRUCTURE
  - Representative rows: 1483 (Sub-Station Transformer Overload Optimization), 1481 (Frequency Droop Instability Cascade)
  - Already cited in catalog.csv before this audit: no
  - Establishes: False data injection attacks can introduce arbitrary errors into power-grid state estimates while bypassing existing bad-measurement detection.
  - Scope limit: Classical state estimation, not ML.
- **mdpi-plant-2021** (Applied Sciences 11(4):1878 (MDPI), 2021)
  - URL: https://www.mdpi.com/2076-3417/11/4/1878
  - source_type: Peer-reviewed paper | evidence_tier: peer-reviewed | principles: P12
  - Sections: LXV: SYNTHETIC ECOLOGY, AGRICULTURE & ENVIRONMENTAL CONTROL
  - Representative rows: 1466 (Invasive Species Misclassification), 1462 (Micro-Climate Blindness in Yield Models)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Adversarial attacks with small perturbations dramatically degrade DNN plant-disease identification, which could delay treatment.
  - Scope limit: Lab classification models, not a deployed farm incident.
- **2412.07231** (arXiv)
  - URL: https://arxiv.org/abs/2412.07231
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P4, P12
  - Sections: LVI: BIO-CYBERNETIC & NEURAL INTERFACE BREAKS
  - Representative rows: 1281 (Brain-Computer Interface (BCI) Signal Drift), 1285 (EMG Muscle Artefact Poisoning)
  - Already cited in catalog.csv before this audit: no
  - Establishes: Adversarial filtering enables easy evasion and backdoor attacks on EEG-based BCIs across three datasets and paradigms.
  - Scope limit: Attack study; no clinical incident.
- **2605.17036** (arXiv (May 2026))
  - URL: https://arxiv.org/abs/2605.17036
  - source_type: arXiv preprint | evidence_tier: preprint | principles: P7, P8
  - Sections: LXIV: GLOBAL SUPPLY CHAIN, LOGISTICS & INFRASTRUCTURE NETWORKS
  - Representative rows: 1441 (Bullwhip Effect Amplification)
  - Already cited in catalog.csv before this audit: no
  - Establishes: GenAI agents in the MIT Beer Game can cut average cost but show run-to-run instability ('agent bullwhip') that propagates across echelons and compounds over time.
  - Scope limit: Simulation; abstract numbers differ between versions (search snippet vs page), so they are not quoted.

## 3. Sections that remain un-evidenced or sparse after the literature search

Gap status counts across all 87 sections: section-level evidence now exists 29, sparse 26, evidenced at section level 24, un-evidenced 6, prescriptive 2.

### 3.1 Genuinely un-evidenced (no repo citation and no published source found)

- LXXIII: REAL-MODEL-TEST-DERIVED FAILURES (2026-12-11) (4 rows; repo URLs on 4 rows, all non-scholarly)
- ORIG XIII: TOOL / AGENTIC FAILURES (1 rows; repo URLs on 0 rows, all non-scholarly)
- ORIG XIV: ENVIRONMENT / SANDBOX FAILURES (1 rows; repo URLs on 0 rows, all non-scholarly)
- ORIG XXVII: GENERATIVE WORLD FAILURES (2 rows; repo URLs on 0 rows, all non-scholarly)
- ORIG XXXVI: STRUCTURAL / SYSTEMIC FAILURES (8 rows; repo URLs on 1 rows, all non-scholarly)
- ORIG: CORE META-FAILURES (2 rows; repo URLs on 0 rows, all non-scholarly)

These are mostly conceptual or meta-level framings ("treating intelligence as autocomplete", "safety layer disconnected from planning", "environmental guard mistaken for intent", "important-character inflation"), plus LXXIII, whose evidence is the repo's own real-model tests rather than published work. Published work touches nearby ideas, but I found nothing that tests these as stated. They need first-hand probes (the catalog's probe / acceptance_test columns).

### 3.2 Sparse (one published source at section level)

- LVI: BIO-CYBERNETIC & NEURAL INTERFACE BREAKS: 20 rows; published source(s): 2412.07231; repo rows with any URL: 0
- LVIII: LEGAL, JURISDICTIONAL & GOVERNANCE COMPLIANCE BREAKS: 20 rows; published source(s): 2401.01301; repo rows with any URL: 1
- LXI: STRUCTURAL META-SYSTEM DEPENDENCY & ARCHITECTURAL BREAKS: 20 rows; published source(s): sec-knight-2013; repo rows with any URL: 1
- LXII: ADVANCED COGNITIVE GOVERNANCE & AUTONOMOUS META-CONTROL: 20 rows; published source(s): 2503.13657; repo rows with any URL: 2
- LXIII: CHEMICAL, MOLECULAR & SYNTHETIC MATERIAL PROCESSING: 20 rows; published source(s): urbina2022; repo rows with any URL: 0
- LXIV: GLOBAL SUPPLY CHAIN, LOGISTICS & INFRASTRUCTURE NETWORKS: 20 rows; published source(s): 2605.17036; repo rows with any URL: 0
- LXV: SYNTHETIC ECOLOGY, AGRICULTURE & ENVIRONMENTAL CONTROL: 20 rows; published source(s): mdpi-plant-2021; repo rows with any URL: 0
- LXVI: POWER GRID, ENERGY MANAGEMENT & SMART INFRASTRUCTURE: 20 rows; published source(s): liu-ccs09; repo rows with any URL: 0
- LXXV: REAL-WORLD DIY / PHYSICAL-WORLD ADVICE HARM (2026-12-11): 1 rows; published source(s): existing repo citation only; repo rows with any URL: 1
- ORIG I: ONTOLOGICAL / REPRESENTATIONAL FAILURES: 14 rows; published source(s): 2309.12288; repo rows with any URL: 3
- ORIG II: CONTEXT FAILURES: 5 rows; published source(s): 2307.03172; repo rows with any URL: 0
- ORIG III: OBJECTIVE / INTENT FAILURES: 7 rows; published source(s): 2105.14111; repo rows with any URL: 1
- ORIG IV: REASONING FAILURES: 11 rows; published source(s): 2305.18654; repo rows with any URL: 0
- ORIG VI: MEMORY / CONTINUITY FAILURES: 11 rows; published source(s): 2402.10962; repo rows with any URL: 0
- ORIG VII: RELATIONAL FAILURES: 19 rows; published source(s): 2309.12288; repo rows with any URL: 1
- ORIG VIII: STATE / DYNAMICAL FAILURES: 11 rows; published source(s): 2502.15840; repo rows with any URL: 0
- ORIG IX: ATTRACTOR FAILURES: 14 rows; published source(s): 1904.09751; repo rows with any URL: 0
- ORIG XI: JITTER / GENERATION FAILURES: 17 rows; published source(s): 1904.09751; repo rows with any URL: 0
- ORIG XV: FEEDBACK / CONTROL FAILURES: 11 rows; published source(s): 1706.09847; repo rows with any URL: 3
- ORIG XX: RECURSIVE / META FAILURES: 7 rows; published source(s): 2306.05685; repo rows with any URL: 0
- ORIG XXIII: TEMPORAL FAILURES: 3 rows; published source(s): 2403.12958; repo rows with any URL: 0
- ORIG XXX: SEARCH / EXPLORATION FAILURES: 4 rows; published source(s): 2506.06941; repo rows with any URL: 0
- ORIG XXXIV: FAILURE-RECOVERY FAILURES: 4 rows; published source(s): 2310.01798; repo rows with any URL: 0
- ORIG XXXVII: EMERGENT FAILURE MODES: 4 rows; published source(s): 2306.09479; repo rows with any URL: 0
- ORIG XXXVIII: CATASTROPHIC TRAJECTORY FAILURES: 5 rows; published source(s): 2211.03622; repo rows with any URL: 0
- ORIG XXXIX: COGNITIVE ENGINE & COMPUTE INVARIANTS: 2 rows; published source(s): 2506.06941; repo rows with any URL: 0

### 3.3 Domain sections where the evidence is analogous, not AI-agent-specific

- **LIV / LIX (hardware, extreme environment):** the evidence (silent data corruption, mercurial cores, DNN soft errors) is real but concerns compute substrates. Quantum, memristor, photonic and neuromorphic rows have no evidence.
- **LX (financial):** the CFTC/SEC flash-crash report and the SEC Knight Capital order describe algorithmic trading failures, not ML/LLM ones.
- **LXIII-LXVI (chemical, supply chain, agriculture, power grid):** one source each. These are attack studies or simulations (Urbina dual-use, agent bullwhip, plant-disease adversarial examples, false data injection), not observed incidents caused by AI.
- **LVI (BCI):** one attack preprint. No clinical incident.
- **ORIG: REQUIRED COUNTER-ARCHITECTURE / THE LOOP THAT SHOULD EXIST:** these are design requirements, not failure claims. Their "evidence" is evidence that the matching failure happens, which is recorded under the failure sections instead.

## 4. Method and limits

- arXiv metadata (title, authors, date, abstract, comment, journal_ref) came from export.arxiv.org. Each "Establishes" claim was checked by string-matching its key phrases and numbers against the fetched abstract or page text (script state in taxonomy_evidence_src/).
- PDFs were downloaded to taxonomy_evidence_src/ and checked with pdftotext: NTSB HAR-19/03, the CFTC/SEC 2010 report, SEC Release 70694, HotOS'21 "Cores that don't count", SC17 DNN resilience, and Liu et al. CCS 2009 (authors' copy, because the ACM DOI page returned 403).
- The Nature Machine Intelligence (Urbina) full text is paywalled. Only the landing page and figure caption were read.
- arXiv 2605.17036 gives different headline cost numbers in the search snippet and on the current abstract page, so no number from it is quoted.
- The mapping to rows and principles is my judgment. A representative row means the source evidences that row's failure class, not that the row's exact wording is confirmed.
