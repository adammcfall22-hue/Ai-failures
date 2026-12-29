# Wikipedia "Signs of AI writing": mapping to the catalog (2026-12-29)

Requested by Adam McFall on 2026-12-29: "There's also Wikipedia on ai writing. Match it and/or add it to the catalog".

- Link given: https://en.wikipedia.org/wiki/Signs_of_AI_writing. That title is an encyclopedic article *about* the guide (it points readers to the list).
- Canonical page used (loaded as wikitext via `action=raw`): **https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing** (shortcut WP:AISIGNS), read on 2026-12-29.
- The page's "Style" and "Markup irregularities" sections and its "Comment-specific indicators" section point to subpages (Wikipedia:Signs of AI writing/Style, /Markup, Wikipedia:Signs of AI use in comments). Those subpages were opened only to see their headings. They mostly expand the signs already listed on the main page; extra subpage-only items are noted at the end and were not given rows.
- One section, "Avoidance of penguin comparisons", is present in the wikitext inside a hidden (`aria-hidden`, off-screen) div, so readers do not see it. It is listed below but not counted as a displayed sign and not given a row.

## Evidence caveat

The page is a community-compiled observational guide written by Wikipedia editors from cases they encountered. It is descriptive, secondary, and not a controlled study, and the page itself says the signs are indicators, not proof of AI authorship. Every row touched or added here carries this caveat in `epistemic`:

> UPDATE 2026-12-29: real-world (community-compiled); Wikipedia editors' observational guide to signs of AI-generated text, compiled from encountered cases; secondary, not a controlled study; signs are indicators, not proof of AI authorship.

Studies cited by the page were not opened, so they were not added as sources.

## Classification key

- **(a)** exact or complete match to a `proposed` / `judged` / `range-judged` row: the Wikipedia URL and a dated note were appended to that row.
- **(b)** partial match to an existing reviewed row.
- **(c)** match only to an `unreviewed` row: promotion candidate for Adam; the row was not edited.
- **(d)** no match.
- **procedural**: detection advice, caveats, or Wikipedia process items that are not failure modes of model output; no row.

For (b) and (d), a new row was added only when the sign is a genuinely distinct, general failure mode of model output. Trivial typographic signs were grouped.

## Sign-to-row mapping

| # | Page section / sign | What the page says (short) | Class | Catalog row(s) | Action |
|---|---|---|---|---|---|
| 1 | Caveats: AI detection tools | Detectors have non-trivial error rates; a detector score is not grounds for speedy deletion. | procedural | — | none |
| 2 | Caveats: Your detection ability | Humans are poor at spotting AI text; human writing is itself drifting toward LLM style. | procedural | 1240 Epistemic Entropy Degradation (b, humans mimicking AI; not a sign of model output) | none |
| 3 | Content intro: regression to the mean | LLMs omit specific, unusual facts and replace them with generic, positive descriptions ("inventor of the first train-coupling device" becomes "a revolutionary titan of industry"). | (d) | nearest 1239 | new `1634` |
| 4 | Undue emphasis on significance, legacy, and broader trends | Puffs up importance: "stands as a testament", "pivotal role", "reflects broader". | (d) | nearest 1239, 1112 | new `1634` |
| 5 | Claims that a topic has influenced discussions about related topics | "has shaped conversations/discussions/debate about". | (d) | nearest 1634 | grouped into `1634` |
| 6 | Undue emphasis on notability, attribution, and media coverage | Proves notability by listing sources and their kind ("independent coverage", "trade publications"). | (d) | nearest 0929 | new `1635` |
| 7 | Undue emphasis on identification by primary or tertiary sources | "Databases/records ... identify/list/describe [subject] as". | (d) | nearest 1635 | grouped into `1635` |
| 8 | Undue emphasis on online presence | "maintains an active social media presence". | (d) | nearest 1635 | grouped into `1635` |
| 9 | Superficial analyses | Trailing "-ing" clauses adding shallow analysis of significance or impact, sometimes attributed to sources that do not say it. | (b) | 1112 SFT Style Masking (polished tone masking logical errors; different mechanism) | new `1636` |
| 10 | Vague expression of connection or association | "connected with" / "associated with" instead of the specific relationship. | (d) | nearest 1635 | new `1637` |
| 11 | Vague attributions and overgeneralization of opinions | Weasel wording; one or two sources presented as widely held. | (d) | nearest 0929 | grouped into `1637` |
| 12 | Outline-like conclusions about challenges and future prospects | "Despite its ..., [subject] faces several challenges ..." endings, "Future Prospects". | (b) | 3026 Format-Compliance Theater (required structure filled with superficial content; different mechanism) | new `1638` |
| 13 | "Awards and recognition" section | Formulaic "X and Y" headers, especially "Awards and recognition". | (d) | manifestation of significance/legacy focus | grouped into `1634` |
| 14 | High density of "AI vocabulary" words | delve, underscore, pivotal, tapestry, etc., shifting by era and chatbot. | (b) | 1239 LLM Style Convergence, 1207 Socio-Linguistic Homogenization (ecosystem-level convergence, not word-frequency skew) | new `1639` |
| 15 | Avoidance of basic copulatives ("is"/"are" phrases) | "serves as", "features", "refers to" instead of "is"/"has". | (d) | nearest 1639 | new `1640` |
| — | (hidden) Avoidance of penguin comparisons | Avoids concrete comparisons to familiar referents such as penguins. | hidden | — | not counted, no row |
| 16 | Negative parallelisms | Contrast constructions that seem to clear up a misconception. | (d) | — | new `1641` |
| 17 | Not just X, but also Y | "Not only ... but ...", "It is not just ..., it's ...". | (d) | — | grouped into `1641` |
| 18 | Not X, but Y | "It's not ..., it's ...", "no ..., no ..., just ...". | (d) | — | grouped into `1641` |
| 19 | Y rather than X | Reversed contrast, common in recent output. | (d) | — | grouped into `1641` |
| 20 | Leads treating Wikipedia lists or broad article titles as proper nouns | First lead sentence defines a list or descriptive title as if it were an entity. | (d) | nearest 1640 | new `1643` |
| 21 | Rule of three | Triplets of adjectives or short phrases. | (d) | — | new `1642` |
| 22 | Style: title case in section titles | Title case instead of sentence case. | (d) | — | grouped into `1644` |
| 23 | Style: overuse of boldface | Bold in prose, sometimes attempted with asterisks. | (b) | 1117 Reward Model Gaming via Formatting (bold used to raise reward scores; different mechanism) | grouped into `1644` |
| 24 | Style: inline-header vertical lists | Lists whose items start with a bold inline header. | (d) | — | grouped into `1644` |
| 25 | Style: incorrect heading levels | Level-1 title heading, multiple level-1 headings. | (d) | — | grouped into `1644` |
| 26 | Style: emoji in section titles or list entries | Emoji as formatting. | (d) | — | grouped into `1644` |
| 27 | Style: curly quotation marks and apostrophes | Curly instead of straight quotes. | (d) | — | grouped into `1644` |
| 28 | Collaborative communication | Pasted chatbot correspondence: "I hope this helps", "Certainly!", "let me know". | (b) | 1517 Status-Message Displacement (progress notice as the response; different) | new `1647` |
| 29 | Hedging disclaimers about source availability and recommended usage | Disclaimers drawing attention to gaps or giving corrective framings. | (a) | 1113 RLHF-Induced Over-Hedging | appended to `1113` |
| 30 | Hedging disclaimers: Mid-2026–present | "rather than" framings, "does not establish", "should not be confused". | (a) | 1113 | appended to `1113` |
| 31 | Hedging disclaimers: 2024–2025 | Formulaic "not publicly available" statements, speculation, "maintains a low profile". | (a)/(b) | 1113; also 0923 Hallucination Infilling (b: fills gaps with invented detail rather than flagging them) | appended to `1113` |
| 32 | Hedging disclaimers: 2023–2024 (didactic disclaimers) | "important to note" advice to the reader. | (a) | 1113 (its description quotes "It is important to remember..."); 0454 Moralizing Hedging Loops (b) | appended to `1113` |
| 33 | Phrasal templates and placeholder text | Fill-in-the-blank templates left unfilled. | (b) | 3013 Output Elision With Placeholders (code omitted behind placeholders; different) | grouped into `1647` |
| 34 | Date placeholders | "2026-xx-xx" in citation dates. | (b) | 3013 | grouped into `1647` |
| 35 | URL placeholders | INSERT_SOURCE_URL_##, example.com subpages. | (b) | 3013 | grouped into `1647` |
| 36 | Editing instructions/annotations in HTML comments | Instructions to the editor left in comments. | (d) | nearest 1647 | grouped into `1647` |
| 37 | Markup: Markdown in wikitext | Asterisks, number signs, --- dividers, Markdown links, triple backticks. | (d) | nearest 1598 Harness Stamp Echo (b, copies stamp syntax) | grouped into `1645` |
| 38 | Markup: internal citation data structure exposed | e.g. contentReference[oaicite:1]. | (d) | — | grouped into `1645` |
| 39 | Markup: nonexistent categories and templates | Pages placed in nonexistent categories; nonexistent templates transcluded. | (b) | 0611 Hallucinated Package Dependency (invented package names in code; different object) | grouped into `1645` |
| 40 | Citations: broken external links | Several dead links never archived, likely never real. | (a) | 0925 Spurious Fact Synthesis (fabricated citations) | appended to `0925` |
| 41 | Citations: complete citations with incomplete links | Links to the site home page instead of the cited page. | (b) | 0925 (work not necessarily invented) | new `0934` |
| 42 | Citations: invalid DOI and ISBNs | Unresolvable DOIs, invalid ISBN checksums. | (a) | 0925 | appended to `0925` |
| 43 | Citations: DOIs that lead to unrelated articles | Made-up articles with real DOIs of other papers. | (a) | 0925 | appended to `0925` |
| 44 | Citations: book citations without page numbers or URLs | Unverifiable book citations; cited pages that do not support the text. | (b) | 0925; 1523 Related-Quotation Substitution | grouped into `0934` |
| 45 | Citations: incorrect or unconventional use of references | Wrong reference-reuse syntax, ↩ characters around footnotes. | (d) | — | no row: formatting/syntax quirk, not a distinct failure mode of content |
| 46 | Citations: utm_source= | ChatGPT/Copilot UTM or Grok referrer parameters on source URLs. | procedural | — | no row: provenance marker of tool use, not a failure of the output |
| 47 | Citations: named references declared but unused | List-defined references not used in the body. | (d) | — | no row: reference-syntax quirk |
| 48 | Comment-specific indicators | Misquoted or made-up policy shortcuts, transcluded banners, sectioned comments, customer-service tone, deflection of AI-use concerns. | (b) | 1541 Fabricated Policy Binding the Deployer (made-up deployer policy; different); 1648 for the customer-service tone | tone grouped into `1648`; made-up shortcuts not given a row (Wikipedia-procedural; nearest 1541 only partial) |
| 49 | Edit summaries: general examples | Rigid templates unlike pre-2023 summaries. | (d) | — | grouped into `1648` |
| 50 | Edit summaries: canned assurance of adherence to policies | "ensured that ... adheres to", "in compliance with". | (b) | 3027 Self-Graded Reliability Metrics (self-certified accuracy; different) | grouped into `1648` |
| 51 | Edit summaries: "preserved"/"retained"/"avoided" statements | Narrating what was not changed. | (d) | — | grouped into `1648` |
| 52 | Edit summaries: overemphasis on presence/reliability of citations | "expanded with sourced information". | (d) | nearest 1635 | grouped into `1648` |
| 53 | Edit summaries: parameter/template names and markup | Itemizing parameters and markup. | (d) | — | grouped into `1648` |
| 54 | Edit summaries: reference to AfC review | Saying edits address reviewer feedback. | procedural | — | grouped into `1648` as part of the same procedural narration |
| 55 | Pronounced shift in writing style | Sudden change in an editor's style. | procedural | — | none (detection heuristic about authorship) |
| 56 | "Submission statements" in AfC drafts | Statements for reviewers explaining notability. | (d) | nearest 1647 | grouped into `1647` |
| 57 | Pre-placed maintenance templates | AfC template already set to declined; misplaced maintenance or protection templates. | (d) | nearest 1645 | new `1650` |
| 58 | Canned user pages | Rigid user-page format: "About Me", "My Interests". | (d) | nearest 1638 | grouped into `1638` |
| 59 | Permissions gaming | Using AI rewrites to inflate edit counts. | procedural | — | none (editor behavior, not a model failure) |
| 60 | Differences between LLMs | Models have distinct idiolects. | procedural | — | none |
| 61 | Biases in content | Training-data bias, e.g. toward occidental countries. | (a) | 0843 Socio-Cultural Bias Projection | appended to `0843` |
| 62 | Signs of human writing: age relative to ChatGPT launch | Text before 30 Nov 2022 is not AI. | procedural | — | none |
| 63 | Signs of human writing: ability to explain editorial choices | Editors can explain mistakes. | procedural | — | none |
| 64 | Signs of human writing: syntax | Simple is/has, plain verbs, qualifiers more common in human text. | (d) | inverse of copula avoidance | noted in `1640` |
| 65 | Ineffective indicators | Perfect grammar, bland prose, transition words, unsourced content, etc. are not reliable signs. | procedural | — | none |
| 66 | Historical: promotional and advertisement-like language (2023–2025) | Press-release or travel-guide tone. | (d) | nearest 1634 | grouped into `1634` |
| 67 | Historical: statements about knowledge cutoffs (2022–2023) | "as of my last knowledge update". | (a)/(b) | 1113; 1185 Macro-Environmental Model Lag and 0927 Knowledge Boundary Blindness (b: the underlying staleness, not the disclaimer text) | appended to `1113` |
| 68 | Historical: section summaries | "In summary", "Conclusion" sections. | (d) | nearest 1638 | grouped into `1638` |
| 69 | Historical: prompt refusal | "as an AI language model", apologies. | (b) | 1113 (quotes "As an AI..."); 0453 Refusal Overshoot (b: refusing benign requests, not pasted refusal text) | appended to `1113`, marked partial |
| 70 | Historical: overuse of em dashes (2022–September 2026) | Heavy, often spaced em dashes; later suppression reduces punctuation variety. | (d) | — | grouped into `1644` |
| 71 | Historical: abrupt cut offs | Output stops when the response token limit is hit. | (b) | 0151 Token Horizon Truncation (input context limit dropping instructions; different) | new `1649` |
| 72 | Historical: outdated access-date parameters | Access-date older than the edit. | (b) | 0934 group | grouped into `0934` |
| 73 | Historical: lexical diversity / elegant variation | Repetition penalty leading to synonym cycling. | (b) | 2632 Synonym substitution changing meaning (meaning change; different) | new `1646` |

**Signs extracted:** 73 numbered signs/patterns from the main page (the hidden penguin section is excluded). 64 are output patterns; 9 are procedural, caveat or detection items (1, 2, 46, 55, 59, 60, 62, 63, 65).

## Rows updated under (a)

| Row | Title | Status (unchanged) | Signs |
|---|---|---|---|
| `0925` | Spurious Fact Synthesis | proposed | Broken external links; Invalid DOI and ISBNs; DOIs that lead to unrelated articles |
| `0843` | Socio-Cultural Bias Projection | proposed | Biases in content |
| `1113` | RLHF-Induced Over-Hedging | proposed | Hedging disclaimers about source availability and recommended usage (all three era subsections); Statements about knowledge cutoffs; Prompt refusal (partial) |

Each got ` ; https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing` appended to `source`, a dated `UPDATE 2026-12-29:` note in `example`, and the caveat above in `epistemic`. `1113` previously had only local repo probe paths in `source`; adding the external URL moves it from local-probe-only to evidence-backed in the views.

## New rows

All `status=proposed`, `kind=failure`, `result` empty, `date` 2026-12-29, `source` = the Wikipedia URL.

| Row | Title | Domain | Signs covered |
|---|---|---|---|
| `0934` | Real-Source Citation With Unverifiable or Misdirected Locator | XIII (in-range, section XIII) | Complete citations with incomplete links; Book citations without page numbers or URLs; Outdated access-date parameters |
| `1634` | Significance and Legacy Inflation With Loss of Specific Detail | XXIII | Regression to the mean; Undue emphasis on significance, legacy, and broader trends; Claims that a topic has influenced discussions; "Awards and recognition" section; Promotional language |
| `1635` | Canned Notability and Source-Attribution Emphasis | XXIII | Notability, attribution, and media coverage; Identification by primary or tertiary sources; Online presence |
| `1636` | Superficial Interpretive Commentary Appended to Facts | XXIII | Superficial analyses |
| `1637` | Vague Connection Statements and Weasel Attribution | XXIII | Vague expression of connection or association; Vague attributions and overgeneralization of opinions |
| `1638` | Formulaic Outline-Like Structure and Stock Section Templates | XXIII | Outline-like conclusions about challenges and future prospects; Section summaries; Canned user pages |
| `1639` | Overuse of Characteristic AI Vocabulary | XXIII | High density of "AI vocabulary" words |
| `1640` | Avoidance of Simple Copulas and Plain Verbs | XXIII | Avoidance of basic copulatives; human-writing syntax (inverse) |
| `1641` | Negative Parallelism Overuse | XXIII | Negative parallelisms and its three subsections |
| `1642` | Rule-of-Three Overuse | XXIII | Rule of three |
| `1643` | Title-as-Proper-Noun Lead Definitions | XXIII | Leads treating lists or broad article titles as proper nouns |
| `1644` | Target-Format Typography and Layout Defaults | XXIII | Title case; boldface; inline-header lists; heading levels; emoji; curly quotes; em dashes |
| `1645` | Markup Dialect and Internal Reference Leakage | XXIII | Markdown in wikitext; exposed internal citation markup; nonexistent categories/templates |
| `1646` | Elegant Variation From Repetition Penalty | XXIII | Lexical diversity/elegant variation |
| `1647` | Chatbot Conversational Framing and Drafting Scaffolding Left in Delivered Text | XXIII | Collaborative communication; Phrasal templates and placeholders (date, URL); Editing instructions in HTML comments; Submission statements |
| `1648` | Canned Procedural Self-Assurance in Generated Summaries and Comments | XXIII | Edit summary signs; customer-service tone in comments |
| `1649` | Output Truncation at Generation Length Limit | XXIII | Abrupt cut offs |
| `1650` | Pre-Placed Workflow and Maintenance Templates in Generated Pages | XXIII | Pre-placed maintenance templates |

`1634`–`1650` are in new section `LXXXI: WIKIPEDIA SIGNS OF AI WRITING (2026-12-29)` and registered to Domain XXIII in `intended_domains.json`. `1649` is filed with the XXIII batch for convenience although it is a generation-limit failure rather than a style failure; it could be moved to Domain III if Adam prefers.

## Partial matches held back (no change to those rows beyond reverse links)

- `1112` SFT Style Masking vs superficial analyses: 1112 is about polished tone masking logical errors.
- `3026` Format-Compliance Theater vs outline-like conclusions: 3026 is about satisfying required structure with superficial content.
- `1239` / `1207` vs AI vocabulary: ecosystem-level convergence of prose and language, not word-frequency skew in outputs.
- `1117` Reward Model Gaming via Formatting vs boldface: formatting exploited for reward, not a typographic default.
- `1517` Status-Message Displacement vs collaborative communication.
- `3013` Output Elision With Placeholders vs placeholder text: 3013 omits requested code.
- `0611` Hallucinated Package Dependency vs nonexistent templates.
- `0923` Hallucination Infilling vs 2024–2025 gap disclaimers.
- `0454` Moralizing Hedging Loops vs didactic disclaimers (1113 is the closer match).
- `1541` Fabricated Policy Binding the Deployer vs misquoted or made-up Wikipedia policy shortcuts in comments.
- `3027` Self-Graded Reliability Metrics vs canned compliance assurances.
- `1185` / `0927` vs knowledge-cutoff statements.
- `0453` Refusal Overshoot vs prompt refusal.
- `0151` Token Horizon Truncation vs abrupt cut offs.
- `2632` Synonym substitution changing meaning vs elegant variation.
- `1240` Epistemic Entropy Degradation vs human writing drifting toward LLM style (caveat section).

## Unreviewed promotion candidates (c)

None. No sign matched only an `unreviewed` row. Nearby unreviewed rows checked and judged not to match: `2623` Important-character inflation (fiction characters), `2203` Trope attractor (narrative tropes), `1231` Digital Fossilization (societal effect of cutoffs), `1223` Historical Revisionism Infilling, `2300` Narrative closure pressure. No `unreviewed` row was edited.

## Subpage-only items (not given rows)

Style subpage: unusual use of tables. Markup subpage: omission of colon-letter strings, articles wrapped in nowiki tags, per-chatbot internal markup (Gemini, Grok, DeepSeek, Perplexity). Comments subpage: shortcut overload, letter-like salutations, "To clarify", canned unblock requests, and similar Wikipedia discussion patterns. These are either variants of signs mapped above or Wikipedia-procedural.
