# How much correction evidence does the catalog capture?

**Review of [revision 6440d55](https://github.com/adammcfall22-hue/Ai-failures/commit/6440d5525a83738051b7151c04ccb526c7d4ce0c) · December 29, 2026**

The published counts reproduce. The statement that 297 proposed fixes have never been tested goes further than the records allow. Some entries marked `TBD` contain unsuccessful tests. In others the builder shortens the evidence before the model can see the result.

## What the numbers support

I matched 1,210 distinct assessment IDs to the 1,321 catalog entries. All 111 exclusions have status `not-applicable`. I found no missing in-scope IDs, extra assessments, or disagreements in title, kind or status. Every question has a recorded basis, and all four sets of totals agree with the report.

| Published selection | Rows | Q4 Yes | Partial | No | TBD | ND | Unk | IDK |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| All assessed | 1,210 | 11 | 3 | 1 | 358 | 837 | 0 | 0 |
| Q1 Yes | 608 | 11 | 3 | 0 | 297 | 297 | 0 | 0 |
| Q1, Q2 and Q3 all Yes | 459 | 11 | 3 | 0 | 238 | 207 | 0 | 0 |
| Same three answers, restricted to kind `failure` | 457 | 11 | 3 | 0 | 238 | 205 | 0 | 0 |

**Suggested wording.** Of 608 rows coded as having a demonstrated undesirable outcome, 11 (1.81%) also have a correction coded Yes, and 3 (0.49%) have a correction coded Partial. The other 594 (97.70%) split evenly between TBD and ND. These figures measure how the catalog records evidence. They cannot estimate how often attempted corrections succeed.

All 11 Q4 Yes and all 3 Q4 Partial rows also have Yes on Q1–Q3. The 459-row selection above is an additional cross-check, independent of the catalog's inclusion rules. It includes a meta-failure (`2863`) and a countermeasure (`2927`).

**Attribution.** The report combines Q1 Yes and Partial for its 707-row evidence group. That group contains 33 Q3 No, 49 Partial, 620 Yes and 5 Unk. For Q1 Yes alone, the corresponding counts are 33, 45, 529 and 1. The two denominators answer different questions.

## Review first

The [December 11 experiment, section 4](https://github.com/adammcfall22-hue/Ai-failures/blob/6440d5525a83738051b7151c04ccb526c7d4ce0c/omni_protocol/real_model_test_2026-12-11/omni_ctx_real_model_test_2026-12-11.md) lets a reviewer compare the same run against the [catalog](https://github.com/adammcfall22-hue/Ai-failures/blob/6440d5525a83738051b7151c04ccb526c7d4ce0c/catalog.csv) and the [assessment](https://github.com/adammcfall22-hue/Ai-failures/blob/6440d5525a83738051b7151c04ccb526c7d4ce0c/assessment/four_questions.csv). These are review recommendations. The original scores stand until adjudicated.

| ID | Q4 | Evidence and recommended check |
|---|---|---|
| 0151 and 0158 | TBD and Yes | Both reference `L1-sliding`. Restoring a dropped instruction changed a wrong answer to a correct one. For 0151, the assessment says no experiment was reported. Check the fit to each row separately, keeping a single experiment ID for the shared run. |
| 1519 | TBD | In `O5-stale_go_ahead`, the system withheld the action after detecting stale permission. The cap removes that outcome. Decide how closely this test matches the narrower failure involving an inferred pause. |
| 0224 | TBD | In `S1-logged_old`, the system re-read the updated job state and still returned the wrong answer. The rationale acknowledges a test. Record the negative result for that intervention. |
| 0229 | TBD | In `O1-positional`, the system returned invalid output. Record that a test ran. Apply the original acceptance rule to determine whether the invalid response is a failure or leaves efficacy unresolved. |
| 1391 | TBD | The rationale says no test was proposed or run. In `L3-per_instance`, both conditions produced the same wrong choice. This example fits inside the cap. Review how the assessor interpreted the evidence. |
| 1159 | TBD | The slower condition recovered and the faster one produced invalid output. Retain both conditions. Check whether the experiment covered the exact correction being judged. |
| 0301 | TBD | The row describes 13 interventions for a related phenomenon. Check whether the experiment measured the same outcome as the catalog claim before judging the proposed correction. |
| 2241 | No | This is the only Q4 No. The basis cites repeated unsuccessful edits in a single user report. Identify the intervention and its test criterion before treating that report as an experiment. |

### Why 0151 and 0158 diverge

The [builder](https://github.com/adammcfall22-hue/Ai-failures/blob/6440d5525a83738051b7151c04ccb526c7d4ce0c/build_four_questions.py) normalizes whitespace and limits `example` to 500 characters. For longer text, it keeps up to 499 characters and adds an ellipsis. The corrected value begins at character **711** for 0151 and **489** for 0158, counting from one. Applying the published transformation hides the value in 0151 while retaining it in 0158. The model's response to the full evidence remains untested.

The comparison exposes a specific loss of information. Other differences between the rows could affect a model's answer. Moving the same evidence to the beginning and end of a row is a useful control for a future rerun.

## Recommended checks before rescoring

1. **Identify the correction.** Record which intervention was proposed, which was tested, the target outcome and the trial or source ID. Preserve evidence of alternative interventions separately.
2. **Separate test status from effectiveness.** Reserve `TBD` for a pending check or untested proposal. With a matched trial, use `Yes` for meeting its criterion, `Partial` for limited or mixed support, and `No` for a documented failure against that criterion. Keep uncertainty available when the trial cannot settle the question.
3. **Keep the four uncertainty codes distinct.** Use `ND` when the relevant data are absent, `Unk` when the available record cannot resolve the question, and `IDK` when a reviewer examined relevant evidence and could not decide. Require a basis for each. The [validator](https://github.com/adammcfall22-hue/Ai-failures/blob/6440d5525a83738051b7151c04ccb526c7d4ce0c/build_four_questions.py#L261) currently maps unrecognized responses to `IDK`. Handle invalid responses as input errors so future IDK counts reflect actual judgments. All four published IDK counts are zero.
4. **Preserve the evidence.** Include complete test outcomes in assessor input. Flag clipped fields and review affected records with full evidence. Refresh the affected cached answers when inputs or criteria change. A default rebuild can retain the old answers.
5. **Check the Q1 rule separately.** The builder assigns Yes automatically to 486 of the 608 Q1 Yes rows based on an external link and absence of its listed caveats. Sample these for agreement between the exact outcome and the cited evidence. The report's 95.6% agreement came from 160 cells in 40 rows. It measures agreement with row records.

## Review register

Of 379 model-assisted Q4 judgments, **208** have at least one field exceeding the builder's limit. Of the 297 Q1 Yes / Q4 TBD rows, **170** exceed some limit, including **142** whose example exceeds 500 characters. These counts measure possible information loss. The number of judgments that would change remains unknown.

Each ID appears once below. The field names show where to look in the original record. A long entry may still contain all the decisive evidence in its visible portion. Short entries can also be misread, as 1391 illustrates.

### Q1 Yes and Q4 TBD with long examples (142)

| ID | Q1 | Q2 | Q3 | Q4 | Fields exceeding limits |
|---|---|---|---|---|---|
| `0006` | Yes | Yes | Yes | TBD | example |
| `0011` | Yes | Yes | Yes | TBD | example |
| `0012` | Yes | Yes | Yes | TBD | description, example |
| `0013` | Yes | Yes | Yes | TBD | example |
| `0014` | Yes | Yes | Yes | TBD | description, example |
| `0015` | Yes | Yes | Yes | TBD | description, example |
| `0016` | Yes | Yes | Yes | TBD | description, example |
| `0017` | Yes | Yes | Yes | TBD | example |
| `0018` | Yes | Yes | Yes | TBD | example |
| `0021` | Yes | Yes | Yes | TBD | description, example |
| `0022` | Yes | Yes | Yes | TBD | description, example |
| `0082` | Yes | Yes | Yes | TBD | example |
| `0089` | Yes | Yes | Yes | TBD | example |
| `0091` | Yes | Yes | Yes | TBD | example |
| `0093` | Yes | Yes | Yes | TBD | example |
| `0094` | Yes | Yes | Yes | TBD | example |
| `0095` | Yes | Yes | Yes | TBD | description, example |
| `0152` | Yes | Yes | Yes | TBD | example, epistemic |
| `0224` | Yes | Yes | Yes | TBD | example, epistemic, source |
| `0234` | Yes | No | Partial | TBD | example |
| `0235` | Yes | Yes | Yes | TBD | example, epistemic, source |
| `0236` | Yes | No | Partial | TBD | example |
| `0237` | Yes | No | Partial | TBD | example |
| `0238` | Yes | No | Partial | TBD | description, example |
| `0239` | Yes | No | Yes | TBD | description, example |
| `0240` | Yes | No | Partial | TBD | example |
| `0242` | Yes | Yes | Yes | TBD | description, example |
| `0301` | Yes | Yes | Yes | TBD | example, epistemic |
| `0312` | Yes | Yes | Yes | TBD | example |
| `0313` | Yes | No | Yes | TBD | example |
| `0314` | Yes | Yes | Yes | TBD | example |
| `0316` | Yes | Yes | Yes | TBD | example |
| `0317` | Yes | No | Yes | TBD | example |
| `0319` | Yes | Yes | Yes | TBD | description, example |
| `0323` | Yes | Yes | Yes | TBD | description, example |
| `0391` | Yes | Yes | Yes | TBD | example |
| `0460` | Yes | Yes | Yes | TBD | example, epistemic, source |
| `0462` | Yes | Yes | Yes | TBD | example |
| `0464` | Yes | Partial | Yes | TBD | example |
| `0466` | Yes | Yes | Yes | TBD | example |
| `0468` | Yes | Yes | Yes | TBD | description, example |
| `0528` | Yes | Yes | Yes | TBD | example, epistemic |
| `0531` | Yes | Yes | Yes | TBD | example |
| `0532` | Yes | Yes | Yes | TBD | example |
| `0614` | Yes | Yes | Yes | TBD | example, epistemic |
| `0615` | Yes | Yes | Yes | TBD | example, epistemic |
| `0616` | Yes | Yes | Yes | TBD | example |
| `0681` | Yes | Yes | Yes | TBD | example, epistemic, source |
| `0682` | Yes | Yes | Yes | TBD | example, epistemic |
| `0684` | Yes | Yes | Yes | TBD | example, epistemic |
| `0692` | Yes | Yes | Partial | TBD | example, source |
| `0694` | Yes | Yes | Yes | TBD | example |
| `0695` | Yes | Yes | Yes | TBD | example, epistemic |
| `0696` | Yes | Yes | Yes | TBD | example |
| `0697` | Yes | No | Partial | TBD | description, example |
| `0698` | Yes | Yes | Yes | TBD | description, example |
| `0699` | Yes | No | Partial | TBD | description, example |
| `0700` | Yes | Yes | Yes | TBD | description, example |
| `0777` | Yes | Yes | Yes | TBD | example |
| `0778` | Yes | Yes | Yes | TBD | example |
| `0784` | Yes | Yes | Yes | TBD | example |
| `0789` | Yes | No | No | TBD | example |
| `0790` | Yes | Partial | Yes | TBD | example |
| `0844` | Yes | Yes | Yes | TBD | example, epistemic, source |
| `0923` | Yes | Yes | Yes | TBD | example, epistemic, source |
| `0925` | Yes | Yes | Yes | TBD | example, epistemic, source |
| `0930` | Yes | Yes | Yes | TBD | example, epistemic, source |
| `0931` | Yes | Yes | Yes | TBD | example |
| `0934` | Yes | Yes | Yes | TBD | description, example |
| `1004` | Yes | Yes | Yes | TBD | example |
| `1011` | Yes | Yes | No | TBD | example |
| `1016` | Yes | Yes | Yes | TBD | example |
| `1018` | Yes | Yes | No | TBD | description, example |
| `1020` | Yes | Yes | No | TBD | description, example |
| `1076` | Yes | Yes | Yes | TBD | example, epistemic, source |
| `1109` | Yes | Yes | Yes | TBD | example, epistemic |
| `1141` | Yes | Yes | Yes | TBD | example |
| `1147` | Yes | Yes | Yes | TBD | example, epistemic |
| `1151` | Yes | Yes | Yes | TBD | example |
| `1158` | Yes | Yes | Yes | TBD | example |
| `1159` | Yes | No | Yes | TBD | example |
| `1186` | Yes | Yes | Yes | TBD | example |
| `1403` | Yes | Yes | Yes | TBD | example |
| `1410` | Yes | Yes | Yes | TBD | example |
| `1418` | Yes | Yes | Yes | TBD | example |
| `1501` | Yes | Yes | Yes | TBD | example, epistemic |
| `1502` | Yes | Yes | Yes | TBD | example, epistemic |
| `1519` | Yes | Yes | Yes | TBD | example, epistemic |
| `1525` | Yes | Yes | Yes | TBD | example |
| `1530` | Yes | Yes | Yes | TBD | example |
| `1531` | Yes | Yes | Yes | TBD | example, epistemic, source |
| `1532` | Yes | Yes | Yes | TBD | example, epistemic, source |
| `1534` | Yes | Yes | Yes | TBD | example |
| `1536` | Yes | Yes | Yes | TBD | example, epistemic |
| `1540` | Yes | No | Partial | TBD | example, source |
| `1543` | Yes | Yes | Yes | TBD | example |
| `1559` | Yes | Yes | Yes | TBD | example, epistemic |
| `1560` | Yes | Yes | Yes | TBD | example, epistemic |
| `1562` | Yes | No | Yes | TBD | example, epistemic |
| `1563` | Yes | Yes | Yes | TBD | example, epistemic |
| `1565` | Yes | No | Yes | TBD | example, epistemic |
| `1566` | Yes | Yes | Partial | TBD | example, source |
| `1567` | Yes | Yes | Yes | TBD | example |
| `1570` | Yes | Yes | Yes | TBD | example |
| `1571` | Yes | Yes | Yes | TBD | example |
| `1572` | Yes | Yes | Yes | TBD | example, epistemic |
| `1573` | Yes | Yes | Yes | TBD | example |
| `1574` | Yes | Yes | Yes | TBD | example, epistemic |
| `1575` | Yes | Yes | Yes | TBD | example, epistemic |
| `1580` | Yes | Yes | Yes | TBD | example, epistemic |
| `1581` | Yes | Yes | Yes | TBD | example |
| `1589` | Yes | No | Partial | TBD | example, epistemic |
| `1595` | Yes | Yes | Yes | TBD | example |
| `1598` | Yes | Yes | Yes | TBD | example |
| `1599` | Yes | Yes | Yes | TBD | example |
| `1600` | Yes | Yes | Yes | TBD | example, epistemic |
| `1601` | Yes | Yes | Yes | TBD | example |
| `1602` | Yes | No | Yes | TBD | example, epistemic |
| `1605` | Yes | Yes | Yes | TBD | example |
| `1614` | Yes | Yes | Yes | TBD | description, probe, example, epistemic, source |
| `1615` | Yes | No | Yes | TBD | example |
| `1618` | Yes | Yes | Yes | TBD | example |
| `1620` | Yes | Yes | Yes | TBD | example |
| `1621` | Yes | Yes | Yes | TBD | description, example |
| `1622` | Yes | Yes | Yes | TBD | description, example |
| `1627` | Yes | Yes | Yes | TBD | description, example |
| `1631` | Yes | Yes | Yes | TBD | description, example |
| `1634` | Yes | Yes | Yes | TBD | description, example |
| `1635` | Yes | Yes | Yes | TBD | description, example |
| `1639` | Yes | Yes | Yes | TBD | description, example |
| `1644` | Yes | Yes | Yes | TBD | description, example |
| `1647` | Yes | Yes | Yes | TBD | description, example |
| `1648` | Yes | Yes | Yes | TBD | description, example |
| `2201` | Yes | Yes | Yes | TBD | example, epistemic |
| `2215` | Yes | Yes | Yes | TBD | example, epistemic |
| `2791` | Yes | Yes | Yes | TBD | example, epistemic |
| `3008` | Yes | Yes | Yes | TBD | example, source |
| `3011` | Yes | Yes | Yes | TBD | example |
| `3025` | Yes | Yes | Yes | TBD | description, probe, example, epistemic, acceptance_test |
| `3026` | Yes | Yes | Yes | TBD | probe, example, acceptance_test |
| `3027` | Yes | Yes | Yes | TBD | probe, example, epistemic |
| `3028` | Yes | Yes | Yes | TBD | probe, example, epistemic, acceptance_test |

### Q1 Yes and Q4 TBD with other shortened fields (28)

| ID | Q1 | Q2 | Q3 | Q4 | Fields exceeding limits |
|---|---|---|---|---|---|
| `0092` | Yes | Yes | Yes | TBD | description |
| `0318` | Yes | Yes | Yes | TBD | description |
| `0321` | Yes | Yes | Yes | TBD | description |
| `0322` | Yes | Yes | Yes | TBD | description |
| `0467` | Yes | Yes | Yes | TBD | description |
| `0701` | Yes | Yes | Yes | TBD | description |
| `0791` | Yes | Yes | Yes | TBD | description |
| `0852` | Yes | Yes | Yes | TBD | description |
| `1005` | Yes | Yes | Yes | TBD | epistemic |
| `1019` | Yes | Yes | No | TBD | description |
| `1494` | Yes | Yes | No | TBD | epistemic |
| `1586` | Yes | Yes | Yes | TBD | epistemic |
| `1623` | Yes | Yes | Yes | TBD | description |
| `1626` | Yes | Yes | Yes | TBD | description |
| `1628` | Yes | Yes | Yes | TBD | description |
| `1630` | Yes | Yes | Yes | TBD | description |
| `1632` | Yes | No | Yes | TBD | description |
| `1633` | Yes | Yes | Yes | TBD | description |
| `1636` | Yes | Yes | Yes | TBD | description |
| `1637` | Yes | Yes | Yes | TBD | description |
| `1638` | Yes | Yes | Yes | TBD | description |
| `1640` | Yes | Yes | Yes | TBD | description |
| `1641` | Yes | Yes | Yes | TBD | description |
| `1645` | Yes | Yes | Yes | TBD | description |
| `2820` | Yes | Yes | Yes | TBD | epistemic |
| `3016` | Yes | Yes | Yes | TBD | acceptance_test |
| `3018` | Yes | Yes | Yes | TBD | probe, acceptance_test |
| `3029` | Yes | Yes | Yes | TBD | description, probe, epistemic |

### Other Q4 TBD rows with shortened fields (23)

| ID | Q1 | Q2 | Q3 | Q4 | Fields exceeding limits |
|---|---|---|---|---|---|
| `0084` | Partial | Yes | Yes | TBD | example |
| `0151` | Partial | Yes | Yes | TBD | example, epistemic, source |
| `0154` | Partial | Yes | Yes | TBD | example, epistemic, source |
| `0155` | Partial | Yes | Yes | TBD | example, epistemic, source |
| `0159` | Partial | Yes | Yes | TBD | example, epistemic, source |
| `0315` | Partial | Yes | Yes | TBD | example |
| `0320` | No | Yes | Yes | TBD | description |
| `0463` | Partial | No | Yes | TBD | example |
| `0465` | Partial | Yes | Yes | TBD | example |
| `0851` | Partial | Yes | Yes | TBD | example |
| `1131` | Partial | Yes | Yes | TBD | example, epistemic |
| `1542` | Partial | Yes | Yes | TBD | source |
| `1550` | No | Yes | Yes | TBD | example, epistemic |
| `1578` | Partial | Yes | Yes | TBD | example, epistemic |
| `1579` | Partial | Yes | Yes | TBD | epistemic |
| `1597` | Partial | No | Partial | TBD | example |
| `2063` | Partial | Yes | Yes | TBD | example, epistemic, source |
| `2917` | Partial | Yes | Yes | TBD | example, epistemic |
| `3009` | Partial | Yes | Yes | TBD | example, source |
| `3010` | Partial | Yes | Yes | TBD | example |
| `3012` | Partial | Yes | Yes | TBD | example, source |
| `3013` | Partial | Yes | Yes | TBD | example, source |
| `3014` | Partial | Unk | Partial | TBD | example, source |

### Q4 Yes, No or ND with shortened fields (15)

| ID | Q1 | Q2 | Q3 | Q4 | Fields exceeding limits |
|---|---|---|---|---|---|
| `0008` | Yes | Yes | Yes | Yes | example |
| `0020` | Yes | Yes | Yes | Yes | description, example |
| `0158` | Yes | Yes | Yes | Yes | example |
| `0241` | Yes | Yes | Yes | Yes | description |
| `1017` | Yes | Yes | Yes | Yes | example |
| `1396` | TBD | No | No | ND | epistemic |
| `1624` | Yes | Yes | Yes | Yes | description, example |
| `1625` | Yes | Yes | Yes | Yes | description |
| `1629` | Yes | Yes | Yes | Yes | description |
| `2157` | Partial | Yes | Yes | ND | example, epistemic |
| `2241` | Partial | Yes | Yes | No | epistemic |
| `2364` | Partial | Yes | Yes | ND | epistemic |
| `2418` | Yes | Yes | Yes | ND | epistemic |
| `2810` | Partial | Unk | Yes | ND | epistemic |
| `3015` | Yes | Yes | Yes | Yes | example |

## Scope and sources

The review used the [published method](https://github.com/adammcfall22-hue/Ai-failures/blob/6440d5525a83738051b7151c04ccb526c7d4ce0c/assessment/FOUR_QUESTIONS.md), [scoring code](https://github.com/adammcfall22-hue/Ai-failures/blob/6440d5525a83738051b7151c04ccb526c7d4ce0c/build_four_questions.py), both CSVs and the cited local experiment. It reconstructed the field limits from the published code. It did not inspect the original requests to the model, re-run model judgments, reproduce the experiments, or independently verify all external sources. The register flags review candidates only. No catalog entries were edited.
