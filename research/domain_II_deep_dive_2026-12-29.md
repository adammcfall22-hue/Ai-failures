# Domain II deep dive: Attention & Transformer Architecture (2026-12-29)

Date: 2026-12-29 (America/Los_Angeles). Requested by Adam ("Deep dive on domain II").
Starting point: `/workspace/gh-push` at `aa8f224` (= origin/main). Backup: `/workspace/failure-catalog/backups/pre_domain_II_deep_dive_20261229_043556/`.

## Scope and counts

- `domain_index.csv` assigned **13** rows to Domain II before this pass: 0081-0091, plus 1545 and 1547 (section LXIX, assigned by content). **11** of those 13 cited an external non-repo URL. The two without an external URL are the unreviewed rows 0084 and 0088.
- After this pass Domain II has **17** rows, **15** with an external non-repo URL.
- New rows use free ids 0092-0095 inside the Domain II range 0081-0150, placed after 0091 so ids stay ascending.
- No status was changed. No `unreviewed` row was promoted or given a `source`. `result` was not touched.

## Method

- Reviewed every Domain II row and searched 2024-2026 papers, benchmarks and issue reports for each row and for each candidate missing failure mode.
- Every cited URL was fetched (HTTP 200) and its title checked against the citation.
- Searched all of `catalog.csv` and `aliases.csv` before adding a row. Where an existing row already covered the candidate, the evidence was appended to that row instead.
- Near-duplicates were kept distinct, with distinction notes and symmetric `related` links. Nothing was merged.

## Per-row evidence for the existing Domain II rows

| id | title | status | what was added |
|---|---|---|---|
| 0081 | Attention Sink Over-Allocation | proposed | Appended arXiv 2510.06477 and 2609.09085 on attention sinks. |
| 0082 | Softmax Temperature Flatlining | proposed | Appended arXiv 2506.16640 on softmax dispersion at long length. |
| 0083 | Multi-Head Query-Key Misalignment | proposed | No source found for query-key subspace mismatch. Noted that the existing LLM.int8() source is at most a partial fit. |
| 0084 | Sparse Attention Mask Leakage | unreviewed | Partial fits only: arXiv 2610.31522 (future-token leakage through routing despite a correct causal mask) and xformers issue 1124 (wrong output with a SparseCS mask). Source left empty. |
| 0085 | Rotary Position Embedding (RoPE) Frequency Decay | proposed | Appended arXiv 2406.13282 on RoPE extrapolation. |
| 0086 | KV-Cache Memory Fragment Overwrite | proposed | Distinction note against new row 0093. |
| 0087 | Head-Collapse Homogenization | proposed | Appended arXiv 2404.08634 (LLM attention collapse) and 2508.17126 (token homogenization). |
| 0088 | Cross-Attention Context Disconnect | unreviewed | Partial fit only: HalOmi, arXiv 2305.11746, documents translation omissions but does not attribute them to cross-attention. Source left empty. |
| 0089 | Residual Stream Over-Saturation | proposed | Appended arXiv 2510.06477. |
| 0090 | Causal Mask Sequence Inversion | proposed | Appended arXiv 2610.31522 as related future-token leakage, with a distinction note. |
| 0091 | Massive Activation Bias Dependence | proposed | Appended arXiv 2510.06477 and 2609.09085. |
| 1545 | Positional-Encoding and Latent-Compression Incompatibility | proposed | No additional outside evidence found. |
| 1547 | Latent Attention and Sparse-Attention Composability Break | proposed (open question) | No outside result found that settles the open question. |

## New rows (4 `proposed` / `failure` rows, Domain II, ids 0092-0095)

| id | title | key sources |
|---|---|---|
| 0092 | Information Over-Squashing in Decoder-Only Transformers | arXiv 2406.04267, Transformers need glasses! Information over-squashing in language tasks |
| 0093 | KV-Cache Compression Degradation on Reasoning | arXiv 2407.01527, KV Cache Compression, But What Must We Give in Return?; arXiv 2502.01941, Semantic Integrity Matters |
| 0094 | Linear-Attention Associative Recall Gap | arXiv 2312.04927, Zoology; arXiv 2611.32969, Eliciting the Recall Capacity of Linear Attention |
| 0095 | Parity and Sensitive-Function Learning Failure | arXiv 2402.09963, Why are Sensitive Functions Hard for Transformers?; arXiv 2311.00208, What Formal Languages Can Transformers Express? A Survey |

## Candidate areas already covered (updated instead of added)

- Lost-in-the-middle / positional bias: already 0153 in Domain III. Appended arXiv 2406.16008, 2508.07479, 2603.10123 and 2510.10276.
- Sliding-window attention recall gaps: 0158 Window Sliding Frame Corruption (Domain III) already lists "sliding window attention" as an alias. Appended arXiv 2512.10411. 0158 previously cited only a local repo probe, so it now has an external URL.
- Tokenization-driven counting artifacts: already 0156. Appended arXiv 2410.19730, 2508.02591 and 2605.09239.
- Reversal curse: already 0391 in Domain VI. Appended arXiv 2410.18808 and 2403.13799.
- Attention sinks, RoPE decay, softmax dispersion, massive activations and head collapse: already Domain II rows, updated above.
- Rank collapse across depth: already 0008 in Domain I. New row 0092 is linked to it and kept distinct.

## Not added

- Induction-head and copying failures: the papers found (arXiv 2407.07011, 2504.03022, 2507.07810) describe induction heads as a mechanism, or study ablation, rather than a documented spontaneous failure mode distinct from existing rows.
- Position-encoding exploits: MetaBackdoor (arXiv 2605.15172) and SlotGCG (arXiv 2606.05609) are deliberate attacks. Under DOMAIN_BOUNDARIES.md they fit Domain XIX (or X for jailbreaks) better than Domain II. Not added; flagged for Adam.
- 0095 was placed in Domain II because the cited mechanism is an architectural learnability limit. The symptom is a reasoning failure, which Domain VI covers. Flagged for Adam.

## Recommended promotions (for Adam's decision; none applied)

- None. 0084 and 0088 remain `unreviewed`. The evidence found for each is only a partial fit.

## Verification

- `catalog.csv`: 23 columns, UTF-8 without BOM, CRLF; ids ascending and unique.
- Cell-by-cell diff against the backup: existing cells were only appended to, or `related` extended by appending ids. No populated cell overwritten. No status or `result` changed. Four new rows.
- Related links symmetric.
- Every `unreviewed` row still has an empty `source`.
- No self-referential source added.

## UPDATE 2026-12-29: later additions checked

The rows added later on 2026-12-29 (`3044`-`3061`) were checked against `domain_index.csv`. None is assigned to Domain II, so this deep dive needs no new rows. Domain II still has **17 rows, 15 with external URLs** (2 `unreviewed`). The verification line above ("Every `unreviewed` row still has an empty `source`") describes the state at the time of this deep dive; later that day, 10 `unreviewed` rows in other domains (`3052`-`3061`) were added with paper sources.
