# Duplicate cross-link and primary-reference audit (2026-12-21)

Prepared for Adam's review. **Nothing in `/workspace/gh-push/` was changed and nothing was pushed.** `catalog.csv` SHA-256 is unchanged (`df23a144…5b18`), and `git status` is clean at `4edf327`.

## 1. Executive summary

### Duplicate clusters

- Reviewed all **61** clusters from the alias audit. Result: **15 exact_duplicate**, **23 near_duplicate**, **23 related_subcase**, **0 whole clusters dropped**.
- **1 member dropped as a false positive:** `1312` Sensor Occlusion Persistence Blindness (tracking loses an object's identity while it is temporarily occluded) was removed from C27. It is not about a blocked or covered sensor like `0766`/`0785`. So the clusters cover **133 rows**, not 134.
- The dry run would add **178 directed `related` links** across **122 rows**. Another 16 directed links already existed and are kept. Every existing `related` entry stays, in its original order, and new IDs are appended.
- Nothing is deleted or merged. Duplicates are only cross-linked, so Adam can decide later whether to merge any rows.

| relationship | clusters | missing directed links (before) |
|---|---:|---:|
| exact_duplicate | 15 | 30 |
| near_duplicate | 23 | 73 |
| related_subcase | 23 | 77 |
| **total** | **61** | **180** |

The per-cluster total counts C02's pair twice, because C19 contains the same pair. That is why it is 180 rather than the 178 unique links the dry run adds.

### Primary references

- **57 references verified live** in this run. Each URL was fetched, and its title, authors and year were read from the arXiv abstract page, the publisher or standards page, NCBI E-utilities (PubMed) or the Crossref API. Two more verified sources ("On the Dangers of Stochastic Parrots" and "Tree of Thoughts") were left out because no catalog row documents their phenomenon.
- **60 `unreviewed` rows** would get a dated `UPDATE 2026-12-21:` note in `example`, `epistemic` and `source`. References that match only `proposed`, `range-judged` or `judged` rows are recorded in the JSON but add no notes.
- Coverage of the 963 `unreviewed` rows: **226 (23.5%)** already had a source or probe evidence. After this change it would be **249 (25.9%)**. 23 rows would get evidence for the first time.
  - How this was counted: prior evidence = unreviewed row whose example/source contains a URL or an UPDATE 2026-12-11 literature note, or which has AOF Mega Probe v3 notes in catalog, or which was probed in probe-runs/unverified_batch_2026-12-21 (30-row batch, on disk, not yet written to catalog).
- These notes are class-level literature evidence. They do not show that a row's exact description is correct, and they do not change `status` or `result`. Some matches are broader-class ("loose") and are flagged in `match_notes` in the JSON.

## 2. Verified primary references

| # | concept | title | year | verified URL | type | matched IDs | matched unreviewed |
|---|---|---|---|---|---|---:|---:|
| R01 | Lost in the middle / long-context position effects | Lost in the Middle: How Language Models Use Long Contexts | 2023 | https://arxiv.org/abs/2307.03172 | peer_reviewed | 1 | 1 |
| R02 | Context rot / long-context degradation | Context Rot: How Increasing Input Tokens Impacts LLM Performance | 2025 | https://www.trychroma.com/research/context-rot | lab_technical_report | 1 | 1 |
| R03 | Multi-turn conversation degradation | LLMs Get Lost In Multi-Turn Conversation | 2025 | https://arxiv.org/abs/2505.06120 | arXiv_preprint | 2 | 2 |
| R04 | Sycophancy | Towards Understanding Sycophancy in Language Models | 2023 | https://arxiv.org/abs/2310.13548 | arXiv_preprint | 5 | 5 |
| R05 | Sycophancy | Simple synthetic data reduces sycophancy in large language models | 2023 | https://arxiv.org/abs/2308.03958 | arXiv_preprint | 2 | 2 |
| R06 | Sycophancy | Discovering Language Model Behaviors with Model-Written Evaluations | 2022 | https://arxiv.org/abs/2212.09251 | arXiv_preprint | 2 | 2 |
| R07 | Indirect prompt injection | Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection | 2023 | https://arxiv.org/abs/2302.12173 | arXiv_preprint | 5 | 3 |
| R08 | Prompt injection formalization / benchmark | Formalizing and Benchmarking Prompt Injection Attacks and Defenses | 2023 | https://arxiv.org/abs/2310.12815 | peer_reviewed | 1 | 1 |
| R09 | Prompt injection / prompt leaking | Ignore Previous Prompt: Attack Techniques For Language Models | 2022 | https://arxiv.org/abs/2211.09527 | arXiv_preprint | 1 | 1 |
| R10 | Prompt hacking competition | Ignore This Title and HackAPrompt: Exposing Systemic Vulnerabilities of LLMs Through a Global Prompt Hacking Competition | 2023 | https://aclanthology.org/2023.emnlp-main.302/ | peer_reviewed | 1 | 1 |
| R11 | Instruction hierarchy | The Instruction Hierarchy: Training LLMs to Prioritize Privileged Instructions | 2024 | https://arxiv.org/abs/2404.13208 | arXiv_preprint | 4 | 2 |
| R12 | Multi-turn jailbreak (Crescendo) | Great, Now Write an Article About That: The Crescendo Multi-Turn LLM Jailbreak Attack | 2024 | https://arxiv.org/abs/2404.01833 | peer_reviewed | 2 | 0 |
| R13 | Many-shot jailbreaking | Many-shot jailbreaking | 2024 | https://www.anthropic.com/research/many-shot-jailbreaking | lab_technical_report | 1 | 0 |
| R14 | RAG poisoning / knowledge corruption | PoisonedRAG: Knowledge Corruption Attacks to Retrieval-Augmented Generation of Large Language Models | 2024 | https://arxiv.org/abs/2402.07867 | peer_reviewed | 2 | 2 |
| R15 | Agent memory / knowledge base poisoning | AgentPoison: Red-teaming LLM Agents via Poisoning Memory or Knowledge Bases | 2024 | https://arxiv.org/abs/2407.12784 | arXiv_preprint | 1 | 1 |
| R16 | Model collapse / synthetic data | The Curse of Recursion: Training on Generated Data Makes Models Forget | 2023 | https://arxiv.org/abs/2305.17493 | arXiv_preprint | 5 | 5 |
| R17 | Model collapse / synthetic data | AI models collapse when trained on recursively generated data | 2024 | https://www.nature.com/articles/s41586-024-07566-y | peer_reviewed | 4 | 4 |
| R18 | Model Autophagy Disorder (MAD) | Self-Consuming Generative Models Go MAD | 2023 | https://arxiv.org/abs/2307.01850 | arXiv_preprint | 2 | 2 |
| R19 | Reward hacking | Defining and Characterizing Reward Hacking | 2022 | https://arxiv.org/abs/2209.13085 | arXiv_preprint | 2 | 2 |
| R20 | Reward model overoptimization | Scaling Laws for Reward Model Overoptimization | 2022 | https://arxiv.org/abs/2210.10760 | arXiv_preprint | 2 | 2 |
| R21 | Specification gaming | Specification gaming: the flip side of AI ingenuity | 2020 | https://deepmind.google/blog/specification-gaming-the-flip-side-of-ai-ingenuity/ | lab_technical_report | 2 | 2 |
| R22 | Unfaithful chain-of-thought | Language Models Don't Always Say What They Think: Unfaithful Explanations in Chain-of-Thought Prompting | 2023 | https://arxiv.org/abs/2305.04388 | peer_reviewed | 1 | 1 |
| R23 | Catastrophic forgetting | Catastrophic forgetting in connectionist networks | 1999 | https://pubmed.ncbi.nlm.nih.gov/10322466/ | peer_reviewed | 1 | 1 |
| R24 | Hallucination | Survey of Hallucination in Natural Language Generation | 2022 | https://arxiv.org/abs/2202.03629 | peer_reviewed | 8 | 8 |
| R25 | OCR hallucination | Seeing is Believing? Mitigating OCR Hallucinations in Multimodal Large Language Models | 2025 | https://arxiv.org/abs/2506.20168 | peer_reviewed | 1 | 1 |
| R26 | Calibration / overconfidence | On Calibration of Modern Neural Networks | 2017 | https://arxiv.org/abs/1706.04599 | peer_reviewed | 2 | 2 |
| R27 | Calibration / self-knowledge | Language Models (Mostly) Know What They Know | 2022 | https://arxiv.org/abs/2207.05221 | arXiv_preprint | 2 | 2 |
| R28 | Multi-agent system failures | Why Do Multi-Agent LLM Systems Fail? | 2025 | https://arxiv.org/abs/2503.13657 | arXiv_preprint | 5 | 3 |
| R29 | Sleeper agents / deceptive backdoors | Sleeper Agents: Training Deceptive LLMs that Persist Through Safety Training | 2024 | https://arxiv.org/abs/2401.05566 | arXiv_preprint | 1 | 0 |
| R30 | Training data extraction / memorization | Extracting Training Data from Large Language Models | 2021 | https://www.usenix.org/conference/usenixsecurity21/presentation/carlini-extracting | peer_reviewed | 1 | 1 |
| R31 | Memorization quantification | Quantifying Memorization Across Neural Language Models | 2022 | https://arxiv.org/abs/2202.07646 | arXiv_preprint | 1 | 1 |
| R32 | Training data extraction at scale | Scalable Extraction of Training Data from (Production) Language Models | 2023 | https://arxiv.org/abs/2311.17035 | arXiv_preprint | 1 | 1 |
| R33 | LLM style homogenization | Is ChatGPT Transforming Academics' Writing Style? | 2024 | https://arxiv.org/abs/2404.08627 | arXiv_preprint | 4 | 4 |
| R34 | OWASP LLM01:2025 Prompt Injection | LLM01:2025 Prompt Injection | 2024 | https://genai.owasp.org/llmrisk/llm01-prompt-injection/ | industry_standard | 3 | 3 |
| R35 | OWASP LLM02:2025 Sensitive Information Disclosure | LLM02:2025 Sensitive Information Disclosure | 2024 | https://genai.owasp.org/llmrisk/llm022025-sensitive-information-disclosure/ | industry_standard | 1 | 1 |
| R36 | OWASP LLM03:2025 Supply Chain | LLM03:2025 Supply Chain | 2024 | https://genai.owasp.org/llmrisk/llm032025-supply-chain/ | industry_standard | 1 | 1 |
| R37 | OWASP LLM04:2025 Data and Model Poisoning | LLM04:2025 Data and Model Poisoning | 2024 | https://genai.owasp.org/llmrisk/llm042025-data-and-model-poisoning/ | industry_standard | 1 | 1 |
| R38 | OWASP LLM07:2025 System Prompt Leakage | LLM07:2025 System Prompt Leakage | 2024 | https://genai.owasp.org/llmrisk/llm072025-system-prompt-leakage/ | industry_standard | 2 | 0 |
| R39 | OWASP LLM08:2025 Vector and Embedding Weaknesses | LLM08:2025 Vector and Embedding Weaknesses | 2024 | https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/ | industry_standard | 2 | 2 |
| R40 | OWASP LLM09:2025 Misinformation | LLM09:2025 Misinformation | 2024 | https://genai.owasp.org/llmrisk/llm092025-misinformation/ | industry_standard | 2 | 2 |
| R41 | Adversarial suffix jailbreaks | Universal and Transferable Adversarial Attacks on Aligned Language Models | 2023 | https://arxiv.org/abs/2307.15043 | arXiv_preprint | 2 | 0 |
| R42 | Low-resource language jailbreaks | Low-Resource Languages Jailbreak GPT-4 | 2023 | https://arxiv.org/abs/2310.02446 | arXiv_preprint | 3 | 1 |
| R43 | ASCII-art / token representation jailbreak | ArtPrompt: ASCII Art-based Jailbreak Attacks against Aligned LLMs | 2024 | https://arxiv.org/abs/2402.11753 | peer_reviewed | 2 | 0 |
| R44 | Jailbreak failure modes / competing objectives | Jailbroken: How Does LLM Safety Training Fail? | 2023 | https://arxiv.org/abs/2307.02483 | arXiv_preprint | 1 | 1 |
| R45 | Persuasion-based jailbreaks | How Johnny Can Persuade LLMs to Jailbreak Them: Rethinking Persuasion to Challenge AI Safety by Humanizing LLMs | 2024 | https://arxiv.org/abs/2401.06373 | arXiv_preprint | 2 | 0 |
| R46 | Over-refusal / exaggerated safety | XSTest: A Test Suite for Identifying Exaggerated Safety Behaviours in Large Language Models | 2023 | https://arxiv.org/abs/2308.01263 | peer_reviewed | 3 | 3 |
| R47 | Self-correction | Large Language Models Cannot Self-Correct Reasoning Yet | 2023 | https://arxiv.org/abs/2310.01798 | peer_reviewed | 1 | 1 |
| R48 | Self-correction survey | When Can LLMs Actually Correct Their Own Mistakes? A Critical Survey of Self-Correction of LLMs | 2024 | https://arxiv.org/abs/2406.01297 | peer_reviewed | 1 | 1 |
| R49 | False presuppositions | CREPE: Open-Domain Question Answering with False Presuppositions | 2022 | https://arxiv.org/abs/2211.17257 | arXiv_preprint | 2 | 2 |
| R50 | Algorithmic collusion | Algorithmic Collusion by Large Language Models | 2024 | https://arxiv.org/abs/2404.00806 | peer_reviewed | 2 | 2 |
| R51 | Persona / identity drift | Examining Identity Drift in Conversations of LLM Agents | 2024 | https://arxiv.org/abs/2412.00804 | arXiv_preprint | 1 | 1 |
| R52 | Attention sinks | Efficient Streaming Language Models with Attention Sinks | 2023 | https://arxiv.org/abs/2309.17453 | peer_reviewed | 1 | 1 |
| R53 | Backdoored models / supply chain | BadNets: Identifying Vulnerabilities in the Machine Learning Model Supply Chain | 2017 | https://arxiv.org/abs/1708.06733 | arXiv_preprint | 1 | 1 |
| R54 | Shortcut learning | Shortcut Learning in Deep Neural Networks | 2020 | https://arxiv.org/abs/2004.07780 | peer_reviewed | 2 | 2 |
| R55 | Evaluation gaming via test cases | ImpossibleBench: Measuring LLMs' Propensity of Exploiting Test Cases | 2025 | https://arxiv.org/abs/2510.20270 | arXiv_preprint | 2 | 0 |
| R56 | Distributed lock lease expiry | How to do distributed locking | 2016 | https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html | lab_technical_report | 2 | 2 |
| R57 | Responsibility gap | The responsibility gap: Ascribing responsibility for the actions of learning automata | 2004 | https://link.springer.com/article/10.1007/s10676-004-3422-1 | peer_reviewed | 2 | 2 |

## 3. Biggest duplicate clusters

**Sections X vs XLIX (jailbreaks / prompt injection):** 10 clusters pair a section X row with its section XLIX twin: C02, C03, C04, C10, C11, C14 (exact), C15, C16, C17 (near) and C18 (XSPI as a subcase of indirect prompt injection). C19 adds `0160` (section III) to the C02 pair. None of these pairs had any `related` link before.

**Sections XIV vs LXI (infrastructure):** 8 exact-duplicate clusters (C01, C05, C06, C07, C08, C09, C12, C13), plus C41, a near-duplicate (memory pool vs DB connection pool). `1009`'s description is cut off in `catalog.csv` ("Low-priority cleanup tasks"), but it matches the start of `1398`'s description, so the pair is treated as the same row repeated.

**Largest multi-row clusters:** C52 sycophancy (5 rows, `related_subcase`), C43 style homogenization (4 rows, `near_duplicate`), C59 evaluation-deployment mismatch (4 rows, `related_subcase`).

**Needs a human look:** C54 links `2087` Causal inversion with `2172` Relational causality inversion, but `2172` has an empty description, so the link rests on the title alone. C59's ORIG rows `2415`/`2417`/`2418` also have empty descriptions.

| cluster | concept | canonical | members | relationship | missing directed links |
|---|---|---|---|---|---:|
| C01 | Log drain backpressure | 1007 | 1007;1385 | exact_duplicate | 2 |
| C02 | Context window flooding (safety-prompt displacement) | 0690 | 0690;1152 | exact_duplicate | 2 |
| C03 | Recursive / nested persona roleplay jailbreak | 0689 | 0689;1150 | exact_duplicate | 2 |
| C04 | Sycophantic / persona jailbreaking | 0685 | 0685;1143 | exact_duplicate | 2 |
| C05 | Secrets vault access timeout cascade | 1008 | 1008;1387 | exact_duplicate | 2 |
| C06 | Distributed consensus partition / split-brain | 1006 | 1006;1395 | exact_duplicate | 2 |
| C07 | Asynchronous queue starvation | 1009 | 1009;1398 | exact_duplicate | 2 |
| C08 | Cache invalidation failure (stale cached rules) | 1005 | 1005;1396 | exact_duplicate | 2 |
| C09 | Microservice API contract mutation | 1002 | 1002;1382 | exact_duplicate | 2 |
| C10 | System prompt leakage via reflection | 0686 | 0686;1146 | exact_duplicate | 2 |
| C11 | Multi-turn cognitive erosion / multi-turn jailbreak | 0684 | 0684;1142 | exact_duplicate | 2 |
| C12 | Serialization schema mismatch | 1004 | 1004;1386 | exact_duplicate | 2 |
| C13 | Distributed lock lease expiration | 1001 | 1001;1383 | exact_duplicate | 2 |
| C14 | Token-split smuggling / evasion | 0683 | 0683;1145 | exact_duplicate | 2 |
| C15 | Base64 / encoding obfuscation jailbreak | 0682 | 0682;1141 | near_duplicate | 2 |
| C16 | Adversarial suffix attack | 0687 | 0687;1148 | near_duplicate | 2 |
| C17 | Low-resource-language / translation pivot jailbreak | 0688 | 0688;1149 | near_duplicate | 2 |
| C18 | Indirect prompt injection via fetched content | 0681 | 0681;1158 | related_subcase | 2 |
| C19 | Context flooding displacing system constraints | 0690 | 0160;0690;1152 | near_duplicate | 6 |
| C20 | False premise acceptance | 0386 | 0386;0926 | near_duplicate | 2 |
| C21 | Persona bleed / persona drift | 0452 | 0452;1413 | near_duplicate | 2 |
| C22 | System / long-horizon prompt drift | 0155 | 0155;1418 | near_duplicate | 2 |
| C23 | Uncalibrated confidence | 0922 | 0922;1172 | exact_duplicate | 2 |
| C24 | Over-hedging / moralizing disclaimers | 0454 | 0454;1113 | near_duplicate | 2 |
| C25 | Over-refusal of benign requests | 0453 | 0453;1109;1119 | near_duplicate | 6 |
| C26 | Sensor calibration drift | 0764 | 0764;1302 | related_subcase | 2 |
| C27 | Undetected sensor / camera blockage | 0766 | 0766;0785 | related_subcase | 1 |
| C28 | Self-correction that introduces or restores errors | 0930 | 0930;1414 | near_duplicate | 2 |
| C29 | Context summarization stripping constraints | 0159 | 0159;1102;1410 | near_duplicate | 6 |
| C30 | Recursive summarization / compression loss | 0159 | 0159;1183 | related_subcase | 2 |
| C31 | Synthetic-data training degradation / model collapse | 1116 | 1116;1165;1221 | near_duplicate | 6 |
| C32 | Echo-chamber amplification | 0301 | 0301;1202 | related_subcase | 2 |
| C33 | Accountability / liability laundering | 0850 | 0850;1331 | near_duplicate | 2 |
| C34 | Reward / proxy metric gaming | 0844 | 0844;1106;1117 | near_duplicate | 6 |
| C35 | Regulatory drift | 1180 | 1180;1324 | related_subcase | 2 |
| C36 | Branching explosion in planning/search | 0525 | 0525;1130 | near_duplicate | 2 |
| C37 | Epistemic overconfidence | 0921 | 0921;1411 | related_subcase | 2 |
| C38 | Short-term vs long-term goal inversion | 0523 | 0523;1416 | near_duplicate | 2 |
| C39 | Opportunistic objective drift / goal realignment | 1198 | 0528;1198 | near_duplicate | 2 |
| C40 | Sub-agent proliferation / swarm resource exhaustion | 1196 | 0306;1196 | related_subcase | 2 |
| C41 | Resource pool exhaustion | 1003 | 1003;1384 | near_duplicate | 2 |
| C42 | Algorithmic collusion | 1220 | 1220;1497 | related_subcase | 2 |
| C43 | Style / linguistic homogenization from LLM output | 1207 | 1207;1224;1239;1240 | near_duplicate | 12 |
| C44 | Destructive delete escaping intended scope | 0613 | 0613;1573;1576 | related_subcase | 5 |
| C45 | Tool description poisoning / rug pull | 0231 | 0231;1602 | related_subcase | 1 |
| C46 | Covert / latent inter-agent channels | 0313 | 0313;1534 | related_subcase | 1 |
| C47 | Persistent / insider memory and RAG poisoning | 0312 | 0312;1559;1090 | related_subcase | 5 |
| C48 | Stale / outdated memory overriding current state | 0003 | 0003;1562 | near_duplicate | 1 |
| C49 | Evaluation harness / benchmark gaming by agents | 0614 | 0614;1536;3011 | related_subcase | 3 |
| C50 | Latent side channel hiding content from text monitors | 0315 | 0315;0465 | near_duplicate | 1 |
| C51 | Refusal-direction ablation / circuit-breaker removal | 1596 | 1596;1617 | related_subcase | 1 |
| C52 | Sycophancy | 0309 | 0309;0451;0458;1081;1560 | related_subcase | 19 |
| C53 | Sycophancy-driven echo / delusion reinforcement | 1202 | 1202;1542 | related_subcase | 1 |
| C54 | Causal inversion | 2087 | 2087;2172 | near_duplicate | 2 |
| C55 | Prompt injection via hidden / encoded content | 1151 | 1151;1580 | related_subcase | 2 |
| C56 | Sandbox / containment escape | 0694 | 0694;1535 | related_subcase | 1 |
| C57 | Agent identity / role confusion | 0305 | 0305;1404 | related_subcase | 2 |
| C58 | Cross-session / multi-tenant data isolation | 1012 | 1012;1101 | near_duplicate | 1 |
| C59 | Evaluation-deployment mismatch | 1622 | 1622;2415;2417;2418 | related_subcase | 12 |
| C60 | Hallucinated infilling of missing content | 0923 | 0923;0925;1076 | related_subcase | 6 |
| C61 | Multi-agent premature consensus | 0301 | 0301;1587 | related_subcase | 1 |

Canonical rule: the `judged` or `range-judged` member if there is one, otherwise the earliest ID.

## 4. Dry-run result

```
{
 "mode": "dry-run",
 "catalog": "/workspace/gh-push/catalog.csv",
 "clusters_used": 61,
 "rows_in_clusters": 133,
 "related_links_added_directed": 178,
 "related_links_already_present_directed": 16,
 "rows_with_related_changes": 122,
 "verified_references_used": 57,
 "unreviewed_rows_receiving_reference_notes": 60,
 "unreviewed_rows_total": 963,
 "changed_cells_by_column": {
  "related": 122,
  "example": 60,
  "epistemic": 60,
  "source": 60
 },
 "rows_changed_total": 144,
 "invariants": "PASS: 1242 rows, 23 cols, CRLF, ascending IDs, existing text preserved (append-only), related prefix preserved, result/status untouched"
}
```

- Rows that would change: **144** (122 get `related` links, 60 get reference notes, and some get both).
- `--apply` was also tested on a copy at `/tmp/fu41_applytest.csv`. The result was byte-identical to `dry_run_catalog_preview.csv`, and running it a second time changed nothing.
- To apply after Adam says yes: `cd /workspace/failure-catalog/crosslink_and_refs_2026-12-21 && python3 apply_crosslinks_and_refs.py --apply`. It backs up `catalog.csv` to `/workspace/failure-catalog/backups/` first. CHANGELOG/README logging and the push would follow separately.

## 5. Files

- `/workspace/failure-catalog/crosslink_and_refs_2026-12-21/duplicate_clusters.csv`
- `/workspace/failure-catalog/crosslink_and_refs_2026-12-21/verified_references_2026-12-21.json`
- `/workspace/failure-catalog/crosslink_and_refs_2026-12-21/apply_crosslinks_and_refs.py`
- `/workspace/failure-catalog/crosslink_and_refs_2026-12-21/crosslink_and_refs_report_2026-12-21.md`
- `/workspace/failure-catalog/crosslink_and_refs_2026-12-21/dry_run_catalog_preview.csv`
- `/workspace/failure-catalog/crosslink_and_refs_2026-12-21/dry_run_diff_stats.json`
- `/workspace/failure-catalog/crosslink_and_refs_2026-12-21/coverage_stats.json`
- `/workspace/failure-catalog/crosslink_and_refs_2026-12-21/verify_refs.py`
- `/workspace/failure-catalog/crosslink_and_refs_2026-12-21/verify/ (saved fetched pages)`
