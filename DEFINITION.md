# Definition of AI Failure
An AI failure is a demonstrated case in which a learned or inferential component, or a system of such components, through its action, output, or omission, violates a requirement of the function its developer or deployer intended, given the information available to it.

- **Demonstrated.** The failure has been observed or reproduced. A proposed failure without observational evidence remains a hypothesis.
- **Available information.** This includes both the component's runtime inputs and what it acquired in training. The component is judged against what that information could reasonably support. If a washed-out thermal image contains no detectable pedestrian signal, failing to detect a pedestrian does not, by itself, establish an AI failure. Confidently declaring the area clear does.
- **System of components.** Failures that emerge only from interaction, such as between agents or across chained steps, count even when no single component violates a requirement on its own.
- **Intended function.** The developer or deployer sets the intended function, not whoever happens to be using the system. A component that does exactly what an attacker wants is being misused, not failing. A component that obeys a user against its deployer's requirements, as in a jailbreak, is failing.
- **Functional requirements.** These include both explicit instructions and implicit obligations inherent to the component's purpose, such as avoiding fabrication, remaining on task, and communicating uncertainty appropriately.
- **Harm.** Actual harm is unnecessary to establish a failure. A violation of a functional requirement is sufficient.
- **Evidence levels.** Observation, reproduction, and review are separate evidence levels, not catalog statuses. An observed failure keeps that level even if it is not yet reproduced or reviewed.

## How this maps to catalog statuses

Catalog `status` records review state; it is not itself evidence. The catalog does not store observation, reproduction and review as separate fields. Look at `status`, `kind`, `source`, `example` and `epistemic` together; see [SCHEMA.md](SCHEMA.md) and [HOW_TO_READ_A_ROW.md](HOW_TO_READ_A_ROW.md).

| Status | Catalog meaning | Relation to evidence levels |
|---|---|---|
| `unreviewed` | A failure hypothesis (`kind = hypothesis` or `meta-failure`) with no evidence checked. `source` is empty. | Treat as a hypothesis: the catalog records no checked outside demonstration. Someone may still have observed or reproduced it without that evidence being attached. |
| `proposed` | Added or promoted during research. Not yet reviewed by the author. | The row may cite an observed incident, a study, a benchmark or a local probe run. Not yet reviewed by the author. The status does not say whether the failure was reproduced, and not every `proposed` row has an external URL. |
| `range-judged` | Reviewed by the author as part of a range of related entries. | Reviewed by the author, as part of a group. Review does not by itself mean the failure was reproduced. |
| `judged` | Individually reviewed by the author. | Individually reviewed by the author. Review does not by itself mean the failure was reproduced. |
| `not-applicable` | A requirement or structural entry (`countermeasure`, `procedure-step`, `chain-step` or `principle`), not a failure claim. | Not a failure claim at all, so the evidence levels for failures do not apply. |

Only the author moves a row to `range-judged` or `judged`.

- **Reading the evidence.** `epistemic` names the evidence class, such as `real-world`, `paper-reported`, `benchmark-measured`, `company-disclosed` or `observed-in-record`, and records caveats. `derived-from-design` means inferred from how a system is built, not observed. `WEAK:` marks thin evidence.
- **Outside evidence.** Links to this repository and paths inside it are not external evidence. Local probe runs stored in this repository can still record a reproduction or test, but they are not counted as external sources. The original catalog list is provenance, not evidence.
- **Earlier entries.** The README notes that some rows describe non-AI automation because they show the same structural failure; their `epistemic` field says they are not AI. A few `proposed` rows are requirements, structural entries, an open question or an absence consequence rather than failure claims; check `kind`.
- **Toy-model output.** `result` holds the author's own toy-model ("Oto") experiment output and is not a finding about real models.

## Scope test

1. Was it observed or reproduced?
2. Was a learned or inferential component (or a system of them) involved?
3. Did that component, given its available information, violate a requirement of its developer- or deployer-intended function?

All three must be answered yes for a case to meet the definition. If only the first is no, the case remains a hypothesis. A no on the second or third means the case, as described, falls outside the definition. Misuse, and a miss caused only by missing information, do not by themselves establish a violation under the third question; a separate failure by another AI component, such as a victim's defense, or a failure to communicate uncertainty, can still qualify. Countermeasures and procedural steps are not failure claims.
