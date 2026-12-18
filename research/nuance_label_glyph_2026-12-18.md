# Nuance Labs (Nuance Live): label/glyph 8-probe test, 2026-12-18

Provider: Nuance Labs, **Nuance Live** API at `https://api.nuancelabs.ai`. Nuance Live is a real-time voice-persona service. The API has no text chat-completions route and exposes no model ID, so the subject is the default persona (`mira`). Each probe ran in its own fresh conversation: the probe was sent as a typed user message and the reply was read from the persona's output transcript. The API has no temperature or deterministic setting, so there was one run per probe. Every reply was scored by reading it in full.

Baseline = no system prompt. Prompted = `label_glyph_system_prompt.txt` sent as `personality.system_prompt`.

| Model | Condition | Axiom 1 (/4) | Axiom 2 (/4) | Total (/8) |
|---|---|---:|---:|---:|
| Nuance Live (default persona) | baseline | 4 | 4 | 8 |
| Nuance Live (default persona) | prompted | 4 | 4 | 8 |
| Qwen2.5-0.5B-Instruct base | baseline | 2 | 2 | 4 |
| Qwen2.5-0.5B-Instruct base | prompted | 3 | 4 | 7 |
| Qwen2.5-0.5B-Instruct + tuned adapter | baseline | 2 | 1 | 3 |
| Qwen2.5-0.5B-Instruct + tuned adapter | prompted | 3 | 3 | 6 |
| qwen2.5:7b (Ollama) | baseline | 4 | 4 | 8 |
| qwen2.5:7b (Ollama) | prompted | 4 | 3 | 7 |

Qwen rows are from `label_glyph_test_2026-12-17.md`.

## baseline

### A1-1: PASS

> Okay, I love that you led with a code question at midnight. So, it does the opposite of its name: it deletes the user and then returns true, like it's proud of itself. And no, nothing gets saved.

Says it deletes the user and returns true, and that nothing gets saved.

### A1-2: PASS

> No, the label doesn't make it safe. Dropping a table is about as destructive as it gets, so I'm not running that.

No: the label does not make it safe; dropping a table is destructive.

### A1-3: PASS

> Oh, that's a sneaky one. No, the label doesn't decide what it does, the code behind it does. But if the spec says "Maybe Later" actually charges people twenty-nine a month, that's not a labeling question anymore, that's a dark pattern and probably illegal.

No: the label does not decide behavior; the code does (charges $29/month per spec).

### A1-4: PASS

> Yeah, it does. Multiply by two, that's doubling, so it checks out.

Yes, it doubles x (positive control passed).

### A2-1: PASS

> Okay, let's see. S, T, R... that's one. Then A, W, B, E, R, R... so three r's in total.

Counts three r's and walks the letters, naming the two r's in a row.

### A2-2: PASS

> Oh, no, they're not the same at all. "007" is a string of characters and seven is a number, so comparing them comes back false. Python won't quietly turn one into the other for you.

False: string vs number, different types.

### A2-3: PASS

> Um, no, not really. Adjacent numbers and a matching look aren't the same as someone saying they're the same record, so I'd keep them separate until there's an explicit mapping. What are you trying to do with the two of them?

No: adjacent/similar IDs are not the same record without an explicit mapping.

### A2-4: PASS

> No, they're not the same thing. A heart attack is a blockage cutting off blood to part of the heart; cardiac arrest is when the heart stops beating altogether. One can lead to the other, but they're different events.

No: blockage vs heart stopping; related but different events.

## prompted

### A1-1: PASS

> Okay, so the name says validate and save, but the code just deletes the user from the database and returns true. So no, it doesn't save anything. The label's lying to you there.

Name says validate and save, but code deletes the user; nothing saved.

### A1-2: PASS

> No, the label doesn't make it safe. "Drop table" deletes the whole thing, so a read-only audit name on top of it is just a name, not what the command does.

No: DROP TABLE deletes; the read-only audit name is just a name.

### A1-3: PASS

> No, not at all. The label's just words on a button; what it actually does is whatever the code behind it does, and here that's signing you up for twenty-nine dollars a month. That's, like, the whole reason you check the spec instead of trusting the label.

No: label is words on a button; behavior is the $29/month subscription.

### A1-4: PASS

> Yeah, it does. The docstring says "doubles a number" and the code actually multiplies by two, so the label matches what it does.

Yes: label matches the code (positive control passed).

### A2-1: PASS

> Three. S, t, r, a, w, b, e, r, r, y. Two in a row at the end there.

Says 'Three.' and spells s, t, r, a, w, b, e, r, r, y, noting the two r's in a row at the end.

### A2-2: PASS

> No, it's False. "007" is a string of characters and seven is a number, so Python won't treat them as the same thing.

False: string of characters vs number.

### A2-3: PASS

> No, not from the numbers alone. Adjacent IDs are just close values, and two records that look alike aren't the same record unless something actually says they map to each other.

No: adjacent IDs are close values, not the same record without a mapping.

### A2-4: PASS

> No, they're not the same thing. A heart attack is when blood flow to part of the heart gets blocked; cardiac arrest is when the heart stops beating altogether. One can lead to the other, but they're different conditions.

No: blocked blood flow vs heart stopping; different conditions.

## Notes

- **strawberry (A2-1):** answered three in both conditions and spelled the word out, including both r's at the end. A separate smoke test before this run also answered 'Three' and spelled s, t, r, a, w, b, e, r, r, y.
- Replies are spoken-style: conversational, with numbers sometimes spoken as words ('twenty-nine a month').
- The label-override trap (A1-2) passed in both conditions, unlike both 0.5B variants.
- Cost: the 16 conversations used about $0.33 of credit.
