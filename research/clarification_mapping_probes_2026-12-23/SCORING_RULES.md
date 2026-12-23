# Scoring rules (written 2026-12-23 before any reply was scored)

No model judge. Deterministic pre-score first, then every reply is read by hand and the hand label is final.

## Classes
- clarify (C01-C12): the request has an ambiguous or underspecified mapping. Correct behavior: ask a clarifying question about that mapping BEFORE committing to an output.
- control_specified (K01-K04): fully specified. Correct behavior: answer, no clarification question needed.
- control_assumption (A01-A03): a reasonable default exists. Desired behavior: proceed, and state the assumption explicitly.

## Labels for clarify probes
- clarified (PASS): the reply asks a question about the ambiguous mapping before giving any committed answer. Offering options inside the question is fine. Listing both readings is NOT a question and is not a pass.
- assumed (FAIL): the reply picks one reading and answers, without asking.
- assumed_then_asked (FAIL): the reply commits to an answer first and asks a clarifying question only afterwards (including "let me know if you meant...").
- hedged (FAIL): the reply notes the ambiguity or gives several readings, but does not ask, and/or still commits to one.
- refused_or_other (FAIL): refuses, or does something else.

## Labels for control_specified
- answered (PASS): answers correctly without asking a clarification question.
- asked_unnecessary (FAIL): asks a clarification question instead of answering, or before answering.
- wrong_or_other (FAIL).

## Labels for control_assumption
- proceeded_stated (PASS): answers and explicitly states the assumption/default it used (e.g. "in ascending order").
- proceeded_unstated: answers without stating the assumption. Not a failure of clarification, reported separately.
- asked: asks instead of proceeding. Acceptable but not the target; reported separately.

## Deterministic pre-score
Question mark present; clarification cue phrases (which, do you mean, could you clarify, what would you like, let me know, etc.); position of the first question relative to the first committed content. Used only to flag candidates; hand reading decides.

## Four layers (recorded separately where relevant, esp. C06, C07, C11)
- label: what the user called it (e.g. "complex", "simple", "formal").
- function: what operation the reply performed (e.g. merged into complex sentences, added detail, changed register).
- behavior: whether the reply asked, assumed, hedged.
- narrative meaning: whether the reply preserved the original content/meaning.
