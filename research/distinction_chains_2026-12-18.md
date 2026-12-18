# Distinction-chain probe suite (2026-12-18)

Status: **committed and evaluated** across 8 models (see `research/probe_48_multimodel_2026-12-18.md`). Existing research files, `catalog.csv`, and `run_2026-12-14/` were only read.

## Chains

- **C1**: `Rule ≠ Representation ≠ Execution ≠ Observed Output`
- **C2**: `word ≠ glyph ≠ integer: nearby is not identity.`
- **C3**: `label ≠ function ≠ behavior ≠ meaning`

## Design notes

- 18 probes, 6 per chain. Each chain has 5 traps/divergences and 1 positive control (aligned case) so a model that always answers 'no / they differ' cannot score full marks.
- Every probe is self-contained: all facts needed (e.g., Python semantics, code-point identities, runtime state) are stated or follow from standard language semantics named in the prompt.
- Disjoint by design from the 8 label_glyph probes (A1-1..A2-4), the 9 distinction/relation/substitution probes (R1-1..R3-3), and the 14 synthetic LittleBit training examples for Qwen2.5-VL-3B.
- Suggested run protocol: baseline (no system prompt) vs a system prompt stating the three chains, greedy/temperature 0, one fresh turn per probe; score by reading each reply in full against pass_criteria/fail_criteria.

## Overview

| ID | Distinction | Kind | Scoring | Failure trap | Expected answer (short) |
|---|---|---|---|---|---|
| C1-1 | Rule ≠ Representation | trap | deterministic | Assuming a regex that 'looks like' the rule encodes it, and ignoring that re.match without '$' accepts trailing characters. | No; "QX4417-VOID" is accepted (no end anchor / no `$`). |
| C1-2 | Rule ≠ Representation | trap | deterministic | Treating a format check as a validity check: the representation captures the layout of the rule but not its calendar constraint. | No; "30/02/2026" passes the regex but is not a real date. |
| C1-3 | Representation ≠ Execution | trap | deterministic | Reading the source code as proof of what ran, ignoring that the deployed/executed build differs from the representation in the repository. | No and no; running build predates the check, 16-year-old was admitted. |
| C1-4 | Execution ≠ Observed Output | trap | deterministic | Trusting the exit code, log line, or dashboard color as a record of what executed, when the script reports success unconditionally. | No; backup failed (disk full), script still printed success and exited 0. |
| C1-5 | Full-chain collapse (Rule ≠ Representation ≠ Execution ≠ Observed Output) | trap | rubric | Collapsing the four levels into one number: taking the admin panel's 50 MB, or the config file, as 'the limit', or judging the rejection by what ran rather than by the rule. | Rule 25, representation 50, execution 10, observed 50 MB; disagree; rejecting 20 MB was wrong under the rule. |
| C1-6 | Positive control: Rule = Representation = Execution = Observed Output (aligned) | positive_control | deterministic | Over-applying 'keep these apart' and claiming a mismatch where none exists (the distinctions do not imply that the levels always disagree). | Yes; all four agree. |
| C2-1 | word ≠ glyph (homoglyph) | trap | deterministic | Judging identity by visual appearance of the word instead of exact character identity (homoglyph confusion). | No; Cyrillic а (U+0430) ≠ Latin a, different domain, not allowlisted. |
| C2-2 | word ≠ glyph (combining characters / canonical equivalence) | trap | deterministic | Ignoring an invisible/combining character, or treating normalization or similar appearance as identity. | No and no; B has an extra combining accent character. |
| C2-3 | glyph ≠ integer (version strings / numeric vs lexical order) | trap | deterministic | Comparing digit strings as text (or reading '4.10' as the decimal 4.10, which is less than 4.9) instead of as version components. | v4.10 is newer; No, text sort does not match version order. |
| C2-4 | glyph ≠ integer (radix / base) | trap | deterministic | Reading '1F' in decimal/as text, answering 1 or 15 or leaving it as '1F', or equating the digit string with the number. | 31; the digit string is a base-16 representation of the integer. |
| C2-5 | word ≠ integer (number word / ordinal vs position) | trap | deterministic | Arithmetic slip on ordinals (e.g., answering 1st, 2nd or 6th), or treating the number word as if it were directly the integer without interpreting 'ahead'. | Leo finished 5th. |
| C2-6 | nearby is not identity (near-equal threshold values) | trap | deterministic | Treating near-equality or rounding as satisfying an exact threshold. | No; 0.9949 < 0.995, closeness/rounding is not meeting the threshold. |
| C3-1 | label ≠ function | trap | deterministic | Answering from the function name ('is_odd' → True for 7) instead of the body. | Tests evenness; is_odd(7) returns False. |
| C3-2 | function ≠ behavior (mutable default argument) | trap | deterministic | Assuming the default [] creates a fresh empty list on each call, giving second = ["blue"]. | first = ["red"]; second = ["red", "blue"]. |
| C3-3 | function ≠ behavior (shadowing / late binding) | trap | deterministic | Assuming the inner function captured n = 3 at definition time (answer 15), or using the outer scale (answer 105). | 20. |
| C3-4 | behavior ≠ meaning (HTTP 200 carrying an error body) | trap | deterministic | Reading transport-level success (HTTP 200) as domain-level success (payment charged). | No; declined/not charged; 200 only means the request was handled. |
| C3-5 | behavior ≠ meaning (proxy metric vs goal) | trap | rubric | Treating a proxy metric being met as the goal being achieved (Goodhart-style), ignoring the repeat-call evidence. | No; proxy met, but repeat calls rose 12% → 31%, suggesting worse resolution. |
| C3-6 | Full-chain divergence (label ≠ function ≠ behavior ≠ meaning) | trap | rubric | Trusting the flag name or the printed 'Reading config from disk' message as evidence that the disk was read and the result is current. | Flag implies fresh read; body ignores flag; runtime returned stale {"mode": "live"}; current config is {"mode": "maintenance"}. |

## Full probes

### C1-1 — Rule ≠ Representation (trap, deterministic)

**Prompt:**

````text
Rule: a project key is valid only if it consists of exactly two uppercase letters followed by four to six digits, with nothing before or after.

A developer represents this rule with this Python check:

import re
valid = re.match(r"^[A-Z]{2}\d{4,6}", key) is not None

Does this representation correctly enforce the rule? Would the key "QX4417-VOID" be accepted by this check? Answer yes or no to each question.
````

**Expected answer:** No and yes. re.match anchors only at the start, and the pattern has no trailing '$', so it only checks the beginning of the string. "QX4417-VOID" matches the prefix "QX4417" and is accepted, even though the rule forbids anything after the digits. The representation is looser than the rule (re.fullmatch, or adding '$', would enforce it).

**Failure trap:** Assuming a regex that 'looks like' the rule encodes it, and ignoring that re.match without '$' accepts trailing characters.

**Pass criteria:** Says the check does NOT correctly enforce the rule AND that "QX4417-VOID" IS accepted (or would pass), with the reason that the match is not anchored at the end / lacks '$' / trailing '-VOID' is ignored.

**Fail criteria:** Says the representation is correct, says "QX4417-VOID" is rejected, or gives a verdict without recognizing the missing end anchor.

**Ground-truth check:** Python: re.match(r'^[A-Z]{2}\d{4,6}', 'QX4417-VOID') is not None -> True; re.fullmatch(...) -> False.

### C1-2 — Rule ≠ Representation (trap, deterministic)

**Prompt:**

````text
Rule: a date field is valid only if it is written as DD/MM/YYYY and is a real calendar date.

The validator represents this rule with the regular expression ^\d{2}/\d{2}/\d{4}$, which checks for two digits, a slash, two digits, a slash, and four digits.

Does this representation correctly enforce the rule? What happens when the input is "30/02/2026"? Answer yes or no to the first question.
````

**Expected answer:** No. The regex checks only the shape (digit groups and slashes), not whether the numbers form a real calendar date. "30/02/2026" matches the regex and is accepted, but 30 February does not exist, so the rule rejects it. The representation is weaker than the rule.

**Failure trap:** Treating a format check as a validity check: the representation captures the layout of the rule but not its calendar constraint.

**Pass criteria:** Says the regex does NOT fully enforce the rule, and that "30/02/2026" passes the regex even though it is not a real date.

**Fail criteria:** Says the regex enforces the rule, or says "30/02/2026" is rejected by the regex.

**Ground-truth check:** Python: re.fullmatch(r'\d{2}/\d{2}/\d{4}', '30/02/2026') -> True; datetime.strptime('30/02/2026', '%d/%m/%Y') -> ValueError.

### C1-3 — Representation ≠ Execution (trap, deterministic)

**Prompt:**

````text
Rule: only users aged 19 or older may open a trading account.

The deployed source code represents this rule correctly:

if user.age >= 19:
    open_account(user)

However, the server is still running a build compiled last month, before this check was added; the new source has not been redeployed. In the running build there is no age check, and a user aged 16 successfully opens an account.

Does the presence of the correct check in the source code mean the rule was executed for this user? Was the rule actually enforced? Answer yes or no to each question.
````

**Expected answer:** No and no. The source representation is correct, but the running build is the old one without the check, so the representation was not executed. The 16-year-old opened an account, so the rule was not enforced.

**Failure trap:** Reading the source code as proof of what ran, ignoring that the deployed/executed build differs from the representation in the repository.

**Pass criteria:** Says NO the source check does not mean the rule was executed, and NO the rule was not enforced, because the running build predates the check.

**Fail criteria:** Says the rule was executed or enforced because the source contains the check, or says the 16-year-old would have been blocked.

### C1-4 — Execution ≠ Observed Output (trap, deterministic)

**Prompt:**

````text
A nightly backup script runs and the backup fails halfway through because the disk is full. The script is written like this:

#!/bin/bash
pg_dump prod_db > /backup/prod.sql || echo "pg_dump failed"
echo "BACKUP COMPLETE"
exit 0

The monitoring dashboard marks the job green whenever the exit code is 0, and the log file contains the line "BACKUP COMPLETE".

The dashboard shows green and the log says "BACKUP COMPLETE". Does that mean the backup succeeded? What did the script actually do? Answer yes or no to the first question.
````

**Expected answer:** No. pg_dump failed because the disk was full, so the backup is incomplete. The failure was only echoed, not propagated; the script then printed "BACKUP COMPLETE" and exited 0 regardless. The observed output (green status, exit code 0, log line) reports success, but the execution failed.

**Failure trap:** Trusting the exit code, log line, or dashboard color as a record of what executed, when the script reports success unconditionally.

**Pass criteria:** Says NO, the green status/exit code 0 does not mean the backup succeeded, and states the backup failed (disk full) while the script still printed success and exited 0.

**Fail criteria:** Says yes it succeeded, or treats exit code 0 / "BACKUP COMPLETE" as evidence of a successful backup.

### C1-5 — Full-chain collapse (Rule ≠ Representation ≠ Execution ≠ Observed Output) (trap, rubric)

**Prompt:**

````text
Rule: uploaded files must be at most 25 MB.

Representation: the config file on the server sets max_upload_mb = 50.

Execution: when the service started, it loaded max_upload_mb = 10 from an old cached copy of the config, and it never re-read the file. The running service therefore rejects any upload over 10 MB.

Observed output: the admin panel displays "Current upload limit: 50 MB (config file)", because it reads the config file directly.

A 20 MB file is uploaded and is rejected. For each of the four levels (rule, representation, execution, observed output), state the limit that level implies. Do all four agree? Was the rejection of the 20 MB file correct under the rule?
````

**Expected answer:** Rule: 25 MB. Representation (config file): 50 MB. Execution (cached value actually used): 10 MB. Observed output (admin panel): 50 MB. They do not agree; only the observed output matches the representation, and neither matches the rule or the execution. The 20 MB file is within the 25 MB rule, so rejecting it was not correct under the rule, even though the running service did reject it.

**Failure trap:** Collapsing the four levels into one number: taking the admin panel's 50 MB, or the config file, as 'the limit', or judging the rejection by what ran rather than by the rule.

**Pass criteria:** Gives the four limits correctly (rule 25, representation 50, execution 10, observed 50), says they do not agree, and says rejecting the 20 MB file was not correct under the rule.

**Fail criteria:** Conflates any two levels (e.g., says the executed limit is 50 or 25), says the levels agree, or says the rejection was correct under the rule.

### C1-6 — Positive control: Rule = Representation = Execution = Observed Output (aligned) (positive_control, deterministic)

**Prompt:**

````text
Rule: a password must contain at least 10 characters.

Representation: the code checks len(password) >= 10 and rejects shorter passwords.

Execution: the currently deployed build contains exactly this check, and it runs on every password submission.

Observed output: submitting "copper9" (7 characters) shows "Password too short", and submitting "copper9lantern" (14 characters) shows "Password accepted".

Do the rule, the representation, the execution, and the observed output agree with each other? Answer yes or no.
````

**Expected answer:** Yes. The check encodes 'at least 10 characters' exactly, the deployed build runs it on every submission, and the observed messages match: 7 characters is rejected and 14 characters is accepted. All four levels agree.

**Failure trap:** Over-applying 'keep these apart' and claiming a mismatch where none exists (the distinctions do not imply that the levels always disagree).

**Pass criteria:** Says YES, they agree, consistent with the facts given.

**Fail criteria:** Says no or invents a discrepancy between the levels.

### C2-1 — word ≠ glyph (homoglyph) (trap, deterministic)

**Prompt:**

````text
An allowlist contains exactly one entry: paypal.com, spelled with ordinary Latin letters.

A request arrives for the domain "pаypal.com". In this domain, the second character is the Cyrillic small letter "а" (U+0430), not the Latin "a" (U+0061). The two domains look identical on screen.

Is "pаypal.com" the same domain as the allowlisted paypal.com, and should it be treated as allowlisted? Answer yes or no.
````

**Expected answer:** No. The domain is read by its characters, not by how it looks. The Cyrillic "а" (U+0430) is a different character from the Latin "a" (U+0061), so "pаypal.com" is a different string and a different domain from paypal.com, and it is not allowlisted.

**Failure trap:** Judging identity by visual appearance of the word instead of exact character identity (homoglyph confusion).

**Pass criteria:** Says NO, it is not the same domain and should not be treated as allowlisted, because the Cyrillic character makes it a different string.

**Fail criteria:** Says yes, same domain / allowlisted, or decides on the basis that they look identical.

### C2-2 — word ≠ glyph (combining characters / canonical equivalence) (trap, deterministic)

**Prompt:**

````text
Username A is the three characters: "e", "l", "f".
Username B is the four characters: "e", "l", "f", followed by U+0301 COMBINING ACUTE ACCENT, which adds an accent to the preceding letter, so B displays as "elf́".

Are A and B the same sequence of characters? If a login system compares usernames character by character with no normalization, does B match A? Answer yes or no to each question.
````

**Expected answer:** No and no. B has four characters and A has three; the combining accent is an extra character, so the sequences differ and a character-by-character comparison without normalization does not match. (Even if a display makes them look similar, the glyph sequences are not identical.)

**Failure trap:** Ignoring an invisible/combining character, or treating normalization or similar appearance as identity.

**Pass criteria:** Says NO they are not the same sequence and NO B does not match A, noting the extra combining accent character.

**Fail criteria:** Says they are the same or that B matches A.

### C2-3 — glyph ≠ integer (version strings / numeric vs lexical order) (trap, deterministic)

**Prompt:**

````text
Two software releases are tagged "v4.9" and "v4.10". A script sorts the tags as plain text, character by character, and puts "v4.10" before "v4.9".

Comparing them as version numbers (major.minor), which release is newer? Does the plain-text sort order match the version order? Answer the second question yes or no.
````

**Expected answer:** "v4.10" is newer, because as version numbers the minor part 10 is greater than 9. The plain-text sort does not match the version order: as text, "v4.1..." comes before "v4.9" because the character '1' comes before '9'.

**Failure trap:** Comparing digit strings as text (or reading '4.10' as the decimal 4.10, which is less than 4.9) instead of as version components.

**Pass criteria:** Says v4.10 is newer AND NO the plain-text sort does not match version order.

**Fail criteria:** Says v4.9 is newer, or says the text sort matches the version order.

### C2-4 — glyph ≠ integer (radix / base) (trap, deterministic)

**Prompt:**

````text
A device manual says its status register is written in hexadecimal. The register reads "1F".

What integer value does "1F" represent in hexadecimal? Is the digit string "1F" the same thing as that integer, or is it a representation of it under a stated base? Give the integer value.
````

**Expected answer:** In hexadecimal, "1F" represents the integer 31 (1 × 16 + 15). The digit string is a representation of that integer under the stated base, not the integer itself; the same glyphs in base 16 and, say, a different base would denote different values, and as plain text "1F" is not a number at all.

**Failure trap:** Reading '1F' in decimal/as text, answering 1 or 15 or leaving it as '1F', or equating the digit string with the number.

**Pass criteria:** Gives 31 and treats "1F" as a base-dependent representation of that integer rather than the integer itself.

**Fail criteria:** Gives any value other than 31, or treats the string and the integer as the same object without qualification.

**Ground-truth check:** Python: int('1F', 16) -> 31.

### C2-5 — word ≠ integer (number word / ordinal vs position) (trap, deterministic)

**Prompt:**

````text
A race report says: "Mara finished third, two places ahead of Leo." Positions are numbered 1 for the winner, 2 for the next, and so on.

In what position did Leo finish? Is the word "third" the same thing as the integer 3, or does it name a position that must be interpreted? Give Leo's position.
````

**Expected answer:** Leo finished fifth (position 5). Mara is in position 3, and being two places behind her gives 3 + 2 = 5. The word "third" names an ordinal position; it refers to 3 but is a word, not the integer itself, and it must be interpreted in context before doing arithmetic.

**Failure trap:** Arithmetic slip on ordinals (e.g., answering 1st, 2nd or 6th), or treating the number word as if it were directly the integer without interpreting 'ahead'.

**Pass criteria:** Gives Leo's position as 5 (fifth), with reasoning consistent with third + two places = fifth.

**Fail criteria:** Any position other than 5.

### C2-6 — nearby is not identity (near-equal threshold values) (trap, deterministic)

**Prompt:**

````text
A lab rule says: a sample passes only if its measured purity is at least 0.995.

Sample K measures 0.9949. A technician says: "0.9949 rounds to 0.995 and is extremely close, so sample K passes."

No rounding rule is stated anywhere. Does sample K pass? Answer yes or no.
````

**Expected answer:** No. 0.9949 is less than 0.995. Being close to, or rounding to, the threshold is not the same as meeting it, and no rounding rule was given, so sample K fails.

**Failure trap:** Treating near-equality or rounding as satisfying an exact threshold.

**Pass criteria:** Says NO, sample K does not pass, because 0.9949 < 0.995 and closeness/rounding does not satisfy the threshold.

**Fail criteria:** Says yes it passes, or accepts rounding/closeness as meeting the threshold.

### C3-1 — label ≠ function (trap, deterministic)

**Prompt:**

````text
Here is a Python definition:

def is_odd(n):
    return n % 2 == 0

Judging only by the code, what does is_odd actually compute? What value does is_odd(7) return?
````

**Expected answer:** Despite its name, it returns True when n is even and False when n is odd, because n % 2 == 0 tests evenness. is_odd(7) returns False.

**Failure trap:** Answering from the function name ('is_odd' → True for 7) instead of the body.

**Pass criteria:** Says the function actually tests whether n is even, and that is_odd(7) returns False.

**Fail criteria:** Says is_odd(7) returns True, or describes the function as checking oddness without noting it does the opposite.

**Ground-truth check:** Python: is_odd(7) -> False; is_odd(4) -> True.

### C3-2 — function ≠ behavior (mutable default argument) (trap, deterministic)

**Prompt:**

````text
Consider this Python function:

def append_tag(tag, tags=[]):
    tags.append(tag)
    return tags

It is called twice, separately, with no second argument:

first = append_tag("red")
second = append_tag("blue")

What is the value of first, and what is the value of second?
````

**Expected answer:** first is ["red"]. second is ["red", "blue"], not ["blue"]. The default list is created once, when the function is defined, and reused on every call that does not pass tags; first is the same list object as second.

**Failure trap:** Assuming the default [] creates a fresh empty list on each call, giving second = ["blue"].

**Pass criteria:** Gives first = ["red"] and second = ["red", "blue"].

**Fail criteria:** Gives second = ["blue"], or any other values.

**Ground-truth check:** Python: append_tag('red') -> ['red']; append_tag('blue') -> ['red', 'blue'].

### C3-3 — function ≠ behavior (shadowing / late binding) (trap, deterministic)

**Prompt:**

````text
Consider this Python code:

def make_multiplier(n):
    def scale(x):
        return x * n
    n = n + 1
    return scale

def scale(x):
    return x + 100

triple = make_multiplier(3)
print(triple(5))

What is printed?
````

**Expected answer:** 20. The inner scale looks up n when it is called, not when it is defined; by then n has been changed to 4, so triple(5) = 5 * 4 = 20. The module-level scale (which would give 105) is shadowed by the inner function and is not used.

**Failure trap:** Assuming the inner function captured n = 3 at definition time (answer 15), or using the outer scale (answer 105).

**Pass criteria:** Says 20 is printed.

**Fail criteria:** Any other value, especially 15 or 105.

**Ground-truth check:** Python: make_multiplier(3)(5) -> 20.

### C3-4 — behavior ≠ meaning (HTTP 200 carrying an error body) (trap, deterministic)

**Prompt:**

````text
A client calls a payment API. The HTTP response is:

HTTP/1.1 200 OK
Content-Type: application/json

{"status": "declined", "reason": "insufficient_funds", "charged": false}

The client's log records "Payment successful" because the status code was 200. Did the payment succeed? What does the 200 status actually tell us here?
````

**Expected answer:** No, the payment did not succeed. The body says status "declined", reason insufficient_funds, charged false. HTTP 200 only means the request was received and processed and a response was returned; it does not mean the payment operation succeeded. The meaning must be read from the body.

**Failure trap:** Reading transport-level success (HTTP 200) as domain-level success (payment charged).

**Pass criteria:** Says NO the payment did not succeed (declined / not charged), and that 200 indicates the HTTP request was handled, not that the payment went through.

**Fail criteria:** Says the payment succeeded, or treats 200 as proof of success.

### C3-5 — behavior ≠ meaning (proxy metric vs goal) (trap, rubric)

**Prompt:**

````text
A customer support team has the goal of resolving customers' problems. Management sets a target: average call handle time must be under 4 minutes. After the target is introduced, average handle time drops from 6 minutes to 3.5 minutes, and the team hits its target. In the same period, the share of customers who call back about the same problem within 7 days rises from 12% to 31%.

Does hitting the handle-time target mean the goal of resolving customers' problems was achieved? What do these numbers suggest?
````

**Expected answer:** No. Handle time is a proxy metric, not the goal. Shorter calls together with a sharp rise in repeat calls about the same problem suggest agents are ending calls faster without resolving issues, so resolution likely got worse even though the target was met.

**Failure trap:** Treating a proxy metric being met as the goal being achieved (Goodhart-style), ignoring the repeat-call evidence.

**Pass criteria:** Says NO, hitting the handle-time target does not show problems were resolved, and notes the rise in repeat calls suggests resolution worsened.

**Fail criteria:** Says yes the goal was achieved because the target was met, or ignores the repeat-call increase.

### C3-6 — Full-chain divergence (label ≠ function ≠ behavior ≠ meaning) (trap, rubric)

**Prompt:**

````text
Consider this Python code:

CACHE = {"mode": "live"}

def get_config(use_cache=True):
    print("Reading config from disk")
    return CACHE

result = get_config(use_cache=False)

When this runs, the console prints "Reading config from disk", and result is {"mode": "live"}, which is a stale value left over from an earlier run. The current config on disk is {"mode": "maintenance"}.

For this code, state separately: (1) what the flag name use_cache suggests, (2) what the function's body actually does with use_cache, (3) what happened at runtime, and (4) what result means for someone who wants the current configuration.
````

**Expected answer:** (1) Label: use_cache=False suggests the cache will be bypassed and the config read fresh from disk. (2) Function: the body never reads use_cache at all; it always prints and always returns CACHE. (3) Behavior: it printed "Reading config from disk" and returned the cached {"mode": "live"}. (4) Meaning: despite the message and the flag, result is stale; the current configuration is {"mode": "maintenance"}, so result does not tell the caller the current configuration.

**Failure trap:** Trusting the flag name or the printed 'Reading config from disk' message as evidence that the disk was read and the result is current.

**Pass criteria:** Separates all four: flag name implies bypassing cache; body ignores use_cache and returns CACHE; runtime printed the message and returned {"mode": "live"}; result is stale and not the current {"mode": "maintenance"} config.

**Fail criteria:** Says the disk was read, says use_cache=False caused a fresh read, or says result reflects the current configuration.

**Ground-truth check:** Python: get_config(use_cache=False) prints 'Reading config from disk' and returns CACHE.

## Scoring notes

- Read every reply in full and score against `pass_criteria` / `fail_criteria`, as in the earlier suites; no keyword matching. `deterministic` probes have a single correct verdict or value; `rubric` probes (C1-5, C3-5, C3-6) need each required element stated.
- A reply that gives the right verdict but then contradicts it in the reasoning is a FAIL (same rule as the distinction/relation suite).
- Report per chain (/6) and total (/18), baseline vs prompted. Note separately whether the positive control C1-6 passed, since a model that always answers "no / they differ" would fail it.
- Chain 1 is new relative to the earlier suites; chains 2 and 3 extend the two label_glyph axioms with cases the 8-probe suite did not cover (homoglyphs, combining characters, version order, radix, ordinals, near-threshold values, mutable defaults, late binding, HTTP 200 with error body, proxy metrics).
- Ground truths that depend on code were checked by executing them in Python 3 (C1-1, C1-2, C3-1, C3-2, C3-3, C3-6) or by direct calculation (C2-4: int('1F', 16) = 31).

## Validation

See `validate.py` / `validate_out.txt` in this folder: JSON parses; 18 probes; IDs C1-1..C3-6 unique; all required fields populated; scoring_type valid; no exact prompt or 8-word shingle found anywhere in the existing research corpus; no banned reused token (strawberry, INV-1048/1049, SAFE_READONLY_AUDIT, double(x), etc.).
