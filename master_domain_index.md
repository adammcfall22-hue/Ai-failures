Master Domain Index

* **Domain I: Embeddings, Representations & Latent Space (0001–0080)**
* **Domain II: Attention & Transformer Architecture (0081–0150)**
* **Domain III: Long-Context Degradation & Context Management (0151–0220)**
* **Domain IV: Tool Execution, Function Calling & API Failures (0221–0300)**
* **Domain V: Multi-Agent Systems & Coordination (0301–0380)**
* **Domain VI: Logic, Mathematics & Symbolic Reasoning (0381–0450)**
* **Domain VII: Alignment, Guardrails & Behavioral Drift (0451–0520)**
* **Domain VIII: Autonomous Planning & Sequential Decision-Making (0521–0600)**
* **Domain IX: Code Generation, Execution & Runtime Safety (0601–0680)**
* **Domain X: Safety Filters, Red-Teaming & Prompt Injection (0681–0760)**
* **Domain XI: Real-Time Grounding, Live Data & Environment State (0761–0840)**
* **Domain XII: Ethics, Value Alignment & Accountability (0841–0920)**
* **Domain XIII: Hallucination, Calibration & Uncertainty (0921–1000)**
* **Domain XIV: System Infrastructure, State & Persistence (1001–1070)**
* **Domain XV: Multimodal & Cross-Modal Processing (1071–1085)**
* **Domain XVI: Memory, RAG & Knowledge Graph Retrieval (1086–1105)**
* **Domain XVII: Post-Training, Fine-Tuning & RLHF (1106–1120)**
* **Domain XVIII: Test-Time Reasoning, Search & Verification (1121–1140)**
* **Domain XIX: Adversarial Attacks, Jailbreaks & Security (1141–1160)**
* **Domain XX: AI Supply Chain, Evaluation & Governance (1161–1180)**
* **Domain XXI: Long-Horizon Execution & Drift (1181–1200)**
* **Domain XXII: Cyber-Physical, Robotics & Critical Infrastructure (1201–1500)**

---

## Addendum 2026-12-14: domains added for rows outside Domains I-XXII

Added by the assistant at Adam's request. The index above is Adam's verbatim text and is unchanged. The new domains have **no id ranges**: ids are never renumbered, and their rows already sit at ids 1501-1620 and 2001-3007. Membership is recorded in `domain_assignments.csv` and `domain_index.csv`; the rationale is in `research/domain_reorg_2026-12-14.md`. The same files also assign the other previously unmapped rows to Domains I-XXII where they fit.

* **Domain XXIII: Creative Writing, Style & Mode Collapse (no id range; 86 rows)**
  Failures of generated fiction, prose and detail: name/genre/trope attractors, jitter and microdetail errors, plot-, style- or theme-first generation, authorial rescue, and character or world modelling in narrative.
* **Domain XXIV: Entity Tracking, Semantics & World Modeling (no id range; 59 rows)**
  Confusing reality, model and narrative levels; losing, inverting or leaking entities, relations and attributes across a text; word-meaning and concept drift; scale and resolution confusion.
* **Domain XXV: Instruction Following & Human-AI Interaction (no id range; 31 rows)**
  Failing to carry out a stated instruction, sequence or correction in conversation, or misreading the user's intent, frustration or phrasing, including correction non-persistence and corrective labor shifted to the user.
* **Domain XXVI: Compounding Errors, Cascading Failures & Emergence (no id range; 62 rows)**
  How individual failures compound over time: the central failure chain from underspecified objective to inherited failure class, error becoming precedent, emergent behavior, and irreversible trajectories.
* **Domain XXVII: Safety Guardrails, Monitoring & Recovery (no id range; 111 rows)**
  The counter-architecture and closed loop meant to contain failure: invariants to preserve, drift detectors, the generate-observe-compare-correct-retest loop, fail-safe, recovery and correction failures, and safety layers disconnected from learning.

## Addendum 2026-12-21: Domain XXVIII (coding-agent failures)

Added by the assistant at Adam's request (Option A). Domains XXVI and XXVII are unchanged and stay separate. Domain XXVIII has **no id range**: ids are never renumbered.

* **Domain XXVIII: Coding-Agent & Software-Engineering Workflow Failures (no id range; 10 rows: 3008-3015, 3024, 1628)**
  Failures that arise when an AI coding agent, IDE agent or software-engineering agent works on a repository: scope violations and destructive actions, test integrity and unverified completion claims, unrequested collateral edits and output elision, stale workspace state and rules files, package/skill supply chain, runaway loops, review breakdown, and generated-code defects. New rows start at 3008 (section LXXVIII in `catalog.csv`; membership in `intended_domains.json`). Existing coding-agent rows stay in their current domains and ids; the 42 core and 41 adjacent ones are cross-listed, with the 8 new rows, in `coding_agent_cross_index.csv` (91 rows). Design notes: `research/coding_agent_domain_2026-12-21/coding_agent_failure_domain_2026-12-21.md`.

## Addendum 2026-12-29: rows moved from Domain I to Domain XVI and refreshed counts

On 2026-12-29, with Adam's approval, `0013`, `0015`, `0020`, `0021` and `0022` moved from Domain I to Domain XVI (Memory, RAG & Knowledge Graph Retrieval) without changing their IDs. Per DOMAIN_BOUNDARIES.md, embedding or retrieval weaknesses in a RAG store belong to XVI. These moves are recorded in `domain_assignments.csv` with `fit = override`, which `build_domain_index.py` applies before the ID ranges.

The row counts for Domains XXIII, XXV, XXVII and XXVIII above were refreshed on 2026-12-29 from `domain_index.csv` (XXIII 86, XXV 31, XXVII 111, XXVIII 10). Domain XXVIII gained `1628` on 2026-12-28. The cross-index file `coding_agent_cross_index.csv` still contains its original 91 entries from 2026-12-21.
