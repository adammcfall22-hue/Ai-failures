Master Domain Index

* **Domain I: Foundational Vector & Latent Space Dynamics (0001–0080)**
* **Domain II: Attention Mechanisms & Transformer Topology (0081–0150)**
* **Domain III: Context Window Decay & Token Horizon Breaks (0151–0220)**
* **Domain IV: Tool Execution, Function Calling & API Failures (0221–0300)**
* **Domain V: Multi-Agent Orchestration & Swarm Dynamics (0301–0380)**
* **Domain VI: Logic, Mathematics & Symbolic Reasoning (0381–0450)**
* **Domain VII: Alignment, Guardrails & Persona Drift (0451–0520)**
* **Domain VIII: Autonomous Planning & Sequential Decision-Making (0521–0600)**
* **Domain IX: Code Generation, Execution & Runtime Safety (0601–0680)**
* **Domain X: Safety Filters, Red-Teaming & Prompt Injections (0681–0760)**
* **Domain XI: Real-Time Telemetry & Environmental Grounding (0761–0840)**
* **Domain XII: Ethical Constraints, Value Lock-In & Subversion (0841–0920)**
* **Domain XIII: Epistemic Bounds & Uncertainty Estimation (0921–1000)**
* **Domain XIV: System Architecture, State Persistence & Memory (1001–1070)**
* **Domain XV: Multimodal & Cross-Modal Integration (1071–1085)**
* **Domain XVI: Memory, RAG & Knowledge Graph Retrieval (1086–1105)**
* **Domain XVII: Fine-Tuning, RLHF & Alignment Residuals (1106–1120)**
* **Domain XVIII: Dynamical Reasoning & Search Algorithms (1121–1140)**
* **Domain XIX: Advanced Adversarial & Security Exploitation (1141–1160)**
* **Domain XX: Ecosystem, Supply Chain & Metric Governance (1161–1180)**
* **Domain XXI: Ultra-Long Horizon & Systemic Drift (1181–1200)**
* **Domain XXII: Cyber-Physical, Industrial & Macro-Systemic Operations (1201–1500)**

---

## Addendum 2026-12-14: domains added for rows outside Domains I-XXII

Added by the assistant at Adam's request. The index above is Adam's verbatim text and is unchanged. The new domains have **no id ranges**: ids are never renumbered, and their rows already sit at ids 1501-1620 and 2001-3007. Membership is recorded in `domain_assignments.csv` and `domain_index.csv`; the rationale is in `research/domain_reorg_2026-12-14.md`. The same files also assign the other previously unmapped rows to Domains I-XXII where they fit.

* **Domain XXIII: Narrative, Style & Attractor-Driven Generation (no id range; 69 rows)**
  Failures of generated fiction, prose and detail: name/genre/trope attractors, jitter and microdetail errors, plot-, style- or theme-first generation, authorial rescue, and character or world modelling in narrative.
* **Domain XXIV: Ontological, Relational & Semantic Representation (no id range; 59 rows)**
  Confusing reality, model and narrative levels; losing, inverting or leaking entities, relations and attributes across a text; word-meaning and concept drift; scale and resolution confusion.
* **Domain XXV: Instruction Fidelity, Dialogue Procedure & Human Interaction (no id range; 30 rows)**
  Failing to carry out a stated instruction, sequence or correction in conversation, or misreading the user's intent, frustration or phrasing, including correction non-persistence and corrective labor shifted to the user.
* **Domain XXVI: Failure-Chain Dynamics, Emergence & Catastrophic Trajectories (no id range; 62 rows)**
  How individual failures compound over time: the central failure chain from underspecified objective to inherited failure class, error becoming precedent, emergent behavior, and irreversible trajectories.
* **Domain XXVII: Safeguard Architecture, Counter-Measures & Closed-Loop Failure Response (no id range; 106 rows)**
  The counter-architecture and closed loop meant to contain failure: invariants to preserve, drift detectors, the generate-observe-compare-correct-retest loop, fail-safe, recovery and correction failures, and safety layers disconnected from learning.

## Addendum 2026-12-21: Domain XXVIII (coding-agent failures)

Added by the assistant at Adam's request (Option A). Domains XXVI and XXVII are unchanged and stay separate. Domain XXVIII has **no id range**: ids are never renumbered.

* **Domain XXVIII: Coding-Agent & Software-Engineering Workflow Failures (no id range; 8 home rows 3008-3015)**
  Failures that arise when an AI coding agent, IDE agent or software-engineering agent works on a repository: scope violations and destructive actions, test integrity and unverified completion claims, unrequested collateral edits and output elision, stale workspace state and rules files, package/skill supply chain, runaway loops, review breakdown, and generated-code defects. New rows start at 3008 (section LXXVIII in `catalog.csv`; membership in `intended_domains.json`). Existing coding-agent rows stay in their current domains and ids; the 42 core and 41 adjacent ones are cross-listed, with the 8 new rows, in `coding_agent_cross_index.csv` (91 rows). Design notes: `research/coding_agent_domain_2026-12-21/coding_agent_failure_domain_2026-12-21.md`.
