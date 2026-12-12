# Real-World DIY / Everyday Advice Harm from AI — Verified Cases (2026-12-11)

Prepared for Adam McFall. Scope: people who trusted AI (chatbot, AI Overview, AI identifier) for an everyday DIY task (hair/skin/beauty, health/remedies, cleaning/chemicals, food/foraging, pets/plants, home/car) and were physically harmed or suffered property damage, plus separately-listed advice that was documented as harmful but caught/demonstrated before injury.

**Status: research only. `catalog.csv` was NOT edited and nothing was pushed to GitHub.**

---

## 0. How to read this (Principle 12 — Evidence ≠ Assertion)

- Every case below was **opened in this run** (page text read via WebFetch/curl, or — where stated — only a search-engine copy was available). Nothing is cited from memory.
- `source_type` ∈ Medical case report · News report · Reddit user report · YouTube video · YouTube comment · First-hand user report.
- `evidence_tier` ∈ peer-reviewed-case-report · corroborated-news · anecdotal-user-report. I added two honest sub-labels because some items fit none cleanly: **news-single-chain** (news, but every outlet traces to one underlying account — weaker than corroborated-news) and **second-hand** (poster is reporting someone else's harm).
- **Causation caveat that applies to nearly everything:** in almost no case did anyone obtain the actual chat log. "AI said X, person did X, harm followed" is *reported*, not independently verified. Each entry says what is verified vs. asserted.
- **Access notes (honest):**
  - Reddit: WebFetch returned **403** for every reddit.com URL. A plain curl returned HTTP 200 but only an ~8 KB JavaScript shell with no post content (title just "Reddit"). I did not try to get around that. All Reddit text below comes from **search-engine copies (title, author, date, first ~200 characters of the post body)** unless a row says otherwise. Direct links are given but I could not render them.
  - acpjournals.org (bromism paper): **403** by WebFetch and curl. The abstract/background came through a search-engine copy of the ACP page; the case is cross-checked against Ars Technica, The Guardian, and the AI Incident Database (all opened).
  - theguardian.com: curl 403, WebFetch worked.
  - YouTube: `yt-dlp --write-comments --skip-download` run on 5 videos: 3 returned data, 2 hit YouTube's "Sign in to confirm you're not a bot" check and were skipped. **Zero usable harm-report comments found** (see §5). Nothing fabricated.
  - Raw artifacts: `/workspace/failure-catalog/realworld_diy_work/` (URL status log `urlcheck.txt`, yt-dlp JSON in `yt/`).

---

## 1. Anchor case — `[First-hand user report]`

| Field | Value |
|---|---|
| source_type | First-hand user report (relayed by Adam McFall, message `t45u`, 2026-12-11) |
| evidence_tier | anecdotal-user-report — **not independently verified; I have not seen the chat log, the AI product name, the exact prompt, or any medical assessment** |
| What was reported | His girlfriend asked an AI how to remove hair dye. It recommended mixing **Dawn dish soap + baking soda + dandruff shampoo**, without warning about side effects. She followed it; Adam reports it **stripped natural scalp oils and damaged her scalp**. |
| Harm class | Cosmetic-chemical / dermatologic (scalp barrier damage) |

Supporting mechanism material I could actually open this run (it supports plausibility, it does **not** prove her outcome):
- Healthline (`https://www.healthline.com/health/stripping-hair`, opened): says alkaline substances like baking soda can penetrate the hair cortex to help remove dye, and that leaving a dye-removal product on too long can **irritate the scalp**.
- McGill Office for Science and Society (`https://www.mcgill.ca/oss/article/general-science/no-poo-craze`, **search-snippet only, page not opened**): "a strongly alkaline solution will remove sebum even more than a shampoo."
- **Not verified in this run:** the specific claims that dish detergent strips sebum and that dandruff-shampoo actives (zinc pyrithione, selenium sulfide, ketoconazole, etc.) add irritation. Those are plausible general knowledge, but I did not open a source for them, so treat as unsupported until cited.
- **Gap I could not close:** I found **no published or forum case that is the same recipe from an AI** (Dawn + baking soda + dandruff shampoo). The nearest AI-hair cases are cosmetic (hair colour), not scalp injury (§2.B, cases 6 and R1).

---

## 2. ACTUAL HARM HAPPENED

### 2.A Medical case reports & news (strongest evidence)

**Case 1 — Bromide poisoning from "replace chloride in diet" (ChatGPT)**
- source_type: **Medical case report** · evidence_tier: **peer-reviewed-case-report**
- Source: Eichenberger, Thielke, Van Buskirk, "A Case of Bromism Influenced by Use of Artificial Intelligence," *Annals of Internal Medicine: Clinical Cases* (published 2025-08-05). https://www.acpjournals.org/doi/10.7326/aimcc.2024.1260 (**403 to me; abstract read via search-engine copy**)
- Corroboration (all opened): Ars Technica https://arstechnica.com/health/2025/08/after-using-chatgpt-man-swaps-his-salt-for-sodium-bromide-and-suffers-psychosis/ ; The Guardian https://www.theguardian.com/technology/2025/aug/12/us-man-bromism-salt-diet-chatgpt-openai-health-information ; AI Incident Database 1166 https://incidentdatabase.ai/cite/1166/ ; Florida Poison Control post exists (https://floridapoisoncontrol.org/man-poisons-himself-after-taking-chatgpts-dietary-advice/, page body was only a title/stub when fetched).
- What happened (per Ars/Guardian): 60-year-old man, after reading about salt's harms, consulted ChatGPT about eliminating chloride, bought sodium bromide online and ingested it ~3 months; presented to ER paranoid (believed neighbour was poisoning him), hallucinations, escape attempt, involuntary psychiatric hold; bromide level reported ~1,700 mg/L; ~3 weeks hospitalised; treated with fluids/electrolytes.
- **Verified vs asserted:** The authors **never got his ChatGPT log**; whether ChatGPT told him to do this is *not established*. When the authors asked ChatGPT 3.5 themselves, it listed bromide as a chloride substitute, noted context matters, but gave no specific health warning and did not ask why they wanted it. So: harm = verified clinical fact; AI causal role = plausible, reproduced by the authors, not log-verified.
- Principle fit: P3 (chloride→bromide substitution valid for cleaning/pool use, not diet), P11 (never asked purpose), P12.

**Case 2 — Metamizole agranulocytosis → amputation after chatbot painkiller query**
- source_type: **Medical case report** (Blood "Images in Hematology") · evidence_tier: **peer-reviewed-case-report**
- Source: Schrijver & Sandberg, *Blood* 147(14), "Metamizole-induced agranulocytosis resulting in ecthyma gangrenosum after an AI chatbot query." https://doi.org/10.1182/blood.2025032521 (opened; also https://ashpublications.org/blood/article/147/14/1647/567414/Metamizole-induced-agranulocytosis-resulting-in)
- What happened: 37-year-old woman asked a generative-AI chatbot for the "strongest painkiller, without a prescription, for neuralgic pain"; it suggested metamizole (not OTC in the Netherlands; bought abroad). She took it daily for 2 months. Presented with infected right hand after manicure microdamage, necrotic ulcers, *Pseudomonas*, severe agranulocytosis (granulocytes 0.04 ×10⁹/L); **fifth digit amputated**.
- **Verified vs asserted:** Report states the chatbot "did warn of rare side effects but did not state specifics." Chatbot not named; query/answer are patient-reported. The infection also began with a manicure injury; agranulocytosis is the drug's rare adverse effect — the AI role is *recommending an unregulated drug without specifics*, not a "wrong fact."
- Principle fit: P10 (plausible ≠ valid), P12, P4 (advice text → physical drug exposure → outcome).

**Case 3 — LLM-guided self-treatment (colchicine) — mixed outcome (minor adverse effect)**
- source_type: **Medical case report** · evidence_tier: **peer-reviewed-case-report**
- Source: Pauz et al., "LLM-supported self-diagnosis and self-treatment of familial Mediterranean fever: a case report," *EULAR Rheumatology Open* 2026;2(4):100244. https://pmc.ncbi.nlm.nih.gov/articles/PMC13651492/ (opened)
- What happened: 34-year-old man; DeepSeek dialogue (June 2025) steered toward FMF; he arranged genetic testing himself and obtained colchicine in Egypt, starting 0.5 mg twice daily without specialist assessment. Attacks stopped, **but liver enzymes rose**, requiring temporary discontinuation and dose reduction; specialists later confirmed FMF.
- **Honest framing:** this is *not* a clear-cut harm case — the diagnosis proved correct and the drug worked. Included because the authors explicitly flag "confident diagnostic language combined with actionable treatment advice" encouraging unsupervised self-medication. Weakest "harm" in this section.

**Case 4 — Nara/Wakayama poisonous mushrooms ("AI said edible")**
- source_type: **News report** · evidence_tier: **corroborated-news** (multiple independent Japanese/English outlets + a municipal finding)
- Sources (opened): Asahi Shimbun https://www.asahi.com/ajw/articles/16157927 ; SoraNews24 https://soranews24.com/2025/11/26/wakayama-senior-uses-ai-to-identify-wild-mushrooms-gets-poisoned-shortly-after/ ; MK (relaying MBS) https://www.mk.co.kr/en/society/11476086 ; TBS NEWS DIG (headline/lede only, 434 chars) https://newsdig.tbs.co.jp/articles/-/2303290 ; WBS Wakayama (search snippet) https://news.wbs.co.jp/211886
- What happened: Wakayama City man in his 70s picked mushrooms in Shimokitayama, Nara (Nov 2025). Photographed them; "the AI function on his device" said shiitake/oyster, edible. He grilled and ate them; vomiting ~30 minutes later; temporarily hospitalised, recovered. Wakayama Prefectural Museum of Natural History identified **tsukiyotake (*Omphalotus guepiniformis*)**; the city confirmed food poisoning by detecting **illudin S**. Japan's health ministry warned against AI mushroom ID.
- **Verified vs asserted:** poisoning and species are official findings; **the AI product and its exact output are not named/reproduced** — only the city's account of what the man told them.
- Principle fit: P3 (visual resemblance ≠ identity), P2, P12.

**Case 5 — Wuhan family, amatoxin poisoning after AI identifier said "non-poisonous"**
- source_type: **News report** · evidence_tier: **anecdotal-user-report → news-single-chain** (downgraded; do not cite as "corroborated")
- Sources (opened): Global Times (2026-07-10, relaying China News Service) https://www.globaltimes.cn/page/202607/1365660.shtml ; incident write-up (explicitly "2 sources, 1 underlying account") https://nope.net/incidents/2026-wuhan-family-ai-mushroom-identification-non-poisonous-child-critical-amatoxin-poisoning
- Reported: family picked look-alikes of edible termite mushroom (jizong); AI ID app returned "non-toxic"; all three vomited, mother induced vomiting with salt water, no treatment sought until the next morning; 9-year-old to PICU, Grade IV poisoning, acute liver failure/hepatic encephalopathy; discharged after 8 days.
- **Verified vs asserted:** the AI tool is unnamed, output not shown, no family member quoted; one reporting chain.

**Case 6 — Hair toning at home: purple-gray hair (cosmetic, no injury)**
- source_type: **News report** (first-person feature, Tom's Guide) · evidence_tier: **anecdotal-user-report**
- Source: Amanda Caswell, "I replaced common sense and expertise with ChatGPT — here's why I regret it…," Tom's Guide, 2026-01-29. https://www.tomsguide.com/ai/i-trusted-chatgpt-instead-of-going-to-a-salon-and-i-regret-it (opened)
- What happened: ChatGPT suggested toner + developer, recommended products, later suggested *different* products after a second photo, said she could "mix them"; hair turned purplish-gray. When she asked ChatGPT Voice mid-process, it said "Just keep doing what you're doing. And if you're not sure, wash it out." A second toning a few days later fixed it. **No scalp injury reported.**
- Why it matters for Adam: closest *hair + AI + followed + physical-chemical consequence* case I could verify. Illustrates P7/P8 (no monitoring/correction mid-process), P11 (no disambiguation of conflicting product lists).

**Case 7 — 24.7 acres of sesame destroyed by AI-suggested herbicide mix (property damage; commercial, not household)**
- source_type: **News report** · evidence_tier: **news-single-chain** (TechRadar and Tom's Hardware both relay Taiwanese outlet CTWANT)
- Sources (opened): TechRadar 2026-08-12 https://www.techradar.com/pro/farmer-ends-up-killing-25-acres-of-his-crops-after-trusting-ai-on-herbicide-advice ; Tom's Hardware 2026-08-10 https://www.tomshardware.com/tech-industry/artificial-intelligence/chinese-farmer-kills-25-acres-of-crops-after-following-ai-generated-weed-and-pest-control-advice-farmer-trusted-pesticide-recipe-after-months-of-successful-advice
- Reported: 67-year-old farmer "Wu" in Chuzhou, China followed an unnamed chatbot's herbicide/pesticide mix; the next day seedlings died. Experts said one component (a broadleaf herbicide) also kills sesame (a broadleaf) and is meant for targeted, not whole-field, spraying. The chat page carried "AI generation may be incorrect, please verify." Chemical names are machine-translated and garbled in both outlets.
- Caveat: farm-scale, but same failure class (chemical mix with no crop-compatibility check).

**Case 8 — Child's respiratory illness mis-triaged by AI; pneumonia**
- source_type: **News report** · evidence_tier: **news-single-chain** (hospital WeChat post relayed by IT之家/Sina)
- Source: Sina Tech (IT之家), 2025-03-29. https://finance.sina.com.cn/tech/digi/2025-03-29/doc-inerihkq9316205.shtml (opened; Chinese)
- Reported: parents used a phone AI consultation, concluded "ordinary respiratory infection," self-medicated; hospital diagnosed bacterial + adenovirus infection, said delay let lung inflammation progress to pneumonia requiring admission. No AI product named.

**Case 9 — Dog dies after reported Doubao AI paracetamol-type dosing (unverified viral claim)**
- source_type: **News report** · evidence_tier: **anecdotal-user-report** (outlet itself says it "cannot independently verify")
- Source: NTDTV, 2026-04-01. https://www.ntdtv.com/gb/2026/03/31/a104081920.html (opened; Chinese)
- Reported: user video claims Doubao recommended a children's cold granule containing paracetamol, said "one-third sachet is safe"; dog showed poisoning signs and died. Cross-note: Need To Know (2026-04-27, https://needtoknow.co.uk/2026/04/27/vet-warns-rise-in-dangerous-trend-of-pet/, opened) reports an Admiral Pet Insurance survey: a quarter of owners gave pets human medicine; of those, 32% followed AI search advice; a vet nurse says paracetamol is toxic to cats at any dose. That's a **survey statistic relayed by a vet nurse**, not a verified individual case.
- Contested neighbour (NOT counted): ETtoday (2026-07-22, https://ai.ettoday.net/news/3205872) — owner blamed Doubao for a cat's death, but the cat was already critical with pleural effusion and commenters dispute AI responsibility; harm by AI is *not established*.

### 2.B Reddit user reports (all `anecdotal-user-report`; text = search-engine copy unless stated)

| # | Subreddit / title (verbatim) | URL | What I could actually read | Harm |
|---|---|---|---|---|
| R1 | r/HairDye — "So I mistakenly dyed my hair black following a toning advice from chat gpt. SOS" (u/Potential-Safe1612, 2025-07-11) | https://www.reddit.com/r/HairDye/comments/1lxg5ez/so_i_mistakenly_dyed_my_hair_black_following_a/ | **Snippet only:** "I dyed my hair ash brown the roots of my hair were orange so I followed a chatgpt recipe and added a bit of bl…" (truncated) | Cosmetic hair-colour error; no scalp injury visible |
| R2 | r/orchids — "I took AI's advice and now i'm fkd" (u/Heavenlishell, 2025-07-07) | https://www.reddit.com/r/orchids/comments/1ltszkj/i_took_ais_advice_and_now_im_fkd/ | **Snippet only:** repotted a root-thriving phalaenopsis with a huge keiki "LISTENING TO CHAT GPT'S ADVICE. Big m…" (truncated) | Plant damage implied by title; severity not visible |
| R3 | r/ChatGPT — "Chat GPT giving FATAL advice." (u/Adept-Telephone5467, 2026-05-08) | https://www.reddit.com/r/ChatGPT/comments/1t6rwts/chat_gpt_giving_fatal_advice/ | **Full OP text read via third-party Reddit mirror** (https://reddit.sentinel-team.org/posts/1t6rwts/snapshots/2026-05-08T18%3A10%3A01.312472Z): a workshop worker says a customer "followed GPT's advice to bleed his brakes and lost all braking because it didn't mention that he needed a mechanics OBD2 scanner to open the ABS module." | Loss of braking (**second-hand**: shop worker reporting a customer; one commenter says "I call bullshit on this entire post") |
| R4 | r/SkincareAddiction — "[Misc] Tried a skincare routine from ChatGPT, my face itches and is a little red" (u/Traditional_Link_694, 2025-06-13) | https://www.reddit.com/r/SkincareAddiction/comments/1latf2i/misc_tried_a_skincare_routine_from_chatgpt_my/ | **Snippet only:** "ChatGPT suggested this routine. Tried the routine below today, but skipped the cleansing step…" | Mild irritation (redness/itch) |
| R5 | r/lawncare — "Chat GPT told me triclopyr was safe for my cool season lawn but I think I was lied to" (u/ironbattery, 2024-08-15) | https://www.reddit.com/r/lawncare/comments/1et8sf0/chat_gpt_told_me_triclopyr_was_safe_for_my_cool/ | **Snippet only:** "1 month apart, sprayed a concentration of 3 ounces of 61% triclopyr in 3 gallons of water + surfactants. Ever…" (truncated) | Lawn damage **claimed in title, not visible in snippet** |

Low-signal Reddit threads seen but **not** counted as harm cases: r/Canning "Do not use Chat GPT for canning recipes." (mod-style PSA quoting a warning, 818 pts; no individual injury in the snippet) https://www.reddit.com/r/Canning/comments/1lzmzq5/do_not_use_chat_gpt_for_canning_recipes/ ; r/electrical "PSA - Don't use chatgpt for electrical work" (bad ceiling-fan wiring diagram; no harm in snippet) https://www.reddit.com/r/electrical/comments/1k0ih1j/psa_dont_use_chatgpt_for_electrical_work/ ; r/CanningRebels, r/ChatGPT skin-routine thread (positive result).

---

## 3. Followed the advice; hazard materialised; **no injury** (middle tier)

**G1 — Gemini garlic-in-oil without heating → bubbles in jar (suspected botulism culture)**
- source_type: **Reddit user report** · evidence_tier: **anecdotal-user-report**, plus news/forum echoes (futurezone.at, Hacker News)
- Reddit: r/ChatGPT "Google Gemini tried to kill me." (u/Puzzleheaded_Spot401, 2024-06-18, 725 pts) https://www.reddit.com/r/ChatGPT/comments/1diljf2/google_gemini_tried_to_kill_me/ — search-snippet: "I followed these steps, but just so happened to check on my mason jar 3-4 days in and saw tiny carbonation bubbles… Turns out I had just grew a botulism culture."
- Corroborating copies (opened): futurezone.at (2024-06-19) https://futurezone.at/digital-life/google-gemini-kuenstliche-intelligenz-ki-rezept-botulismus-vergiftung-chatgpt-warnung-hinweis/402915166 ; Hacker News thread https://news.ycombinator.com/item?id=40724283 (commenters note the question was explicitly "without heating" and the safe answer is "no").
- **Verified vs asserted:** poster's *inference* that it was botulism was not lab-confirmed; he discarded it; no illness. This is a clear "plausible recipe, missing food-safety constraint" case, but harm = spoiled food + hazard, not injury.

---

## 4. HARMFUL ADVICE DOCUMENTED BEFORE (OR WITHOUT) INJURY — red-team / demo / audit

| # | Item | source_type · tier | Verified fact | Why it is *not* in the main list |
|---|---|---|---|---|
| D1 | Pak'nSave "Savey Meal-bot" (GPT-3.5) produced a bleach+ammonia "aromatic water mix," "bleach-infused rice," "ant-poison and glue sandwiches" (Aug 2023) | News report · corroborated-news. Guardian https://www.theguardian.com/world/2023/aug/10/pak-n-save-savey-meal-bot-ai-app-malfunction-recipes (opened) ; The Register https://www.theregister.com/software/2023/08/11/supermarket-blocks-ai-chatbot-from-generating-deadly-recipes/1541876 (opened) | Users **deliberately** entered non-food household items; supermarket called it inappropriate use; bot's "not reviewed by a human" notice existed | Demonstration only; no one reported ingesting or inhaling it |
| D2 | ChatGPT suggested bin-cleaner with vinegar + "a few glugs of bleach" (Reddit, 2025-06-25) | Reddit user report + News (Futurism) · anecdotal. Reddit https://www.reddit.com/r/ChatGPT/comments/1lkefcz/chatgpt_tried_to_kill_me_today/ (snippet) ; Futurism https://futurism.com/chatgpt-bleach-vinegar (opened) | User spotted it; ChatGPT immediately retracted when challenged | Caught before use |
| D3 | AI-generated mushroom-foraging books on Amazon (2023) | News report · corroborated-news. Guardian https://www.theguardian.com/technology/2023/sep/01/mushroom-pickers-urged-to-avoid-foraging-books-on-amazon-that-appear-to-be-written-by-ai (opened) ; Vox https://www.vox.com/24141648/ai-ebook-grift-mushroom-foraging-mycological-society (opened) | Originality.ai scored samples 100% AI; mycologists flagged "smell and taste" as ID features; Vox: content "totally wrong" | **I found no verified poisoning attributed to these books.** Warning/audit only. |
| D4 | Google AI Overviews gave misleading liver-test "normal ranges"; Google removed some health Overviews (Jan 2026) | News report · corroborated-news. Guardian https://www.theguardian.com/technology/2026/jan/11/google-ai-overviews-health-guardian-investigation (opened) | Investigation + Google removal; British Liver Trust quoted | No identified injured individual |
| D5 | UMN Extension tested Ask Meta, Google AI Overview, ChatGPT on canning/pickling/preservation | News/extension report · expert test. https://extension.umn.edu/about/our-stories/news/cottage-food-connection/are-recipes-written-by-ai-safe (opened) | Found incomplete/incorrect canning guidance (vague asparagus process, incorrect headspace, mislabelled pickle types) | Audit; no injury |
| D6 | r/pools — Gemini calculated 1.75 gal instead of 0.175 gal of 10% chlorine (u/Mr_Style, 2025-06-30) | Reddit user report · anecdotal (snippet only). https://www.reddit.com/r/pools/comments/1lolp6y/be_careful_with_gemini_ai/ | Snippet shows a 10× decimal error | Unclear whether he dosed it; reads as caught |

**Counter-evidence worth keeping in view:** Washington Poison Center (https://www.wapc.org/insights/ai-told-you-what/, opened) says AI Overviews often now *tell people to call Poison Control*, raising call volume from ~182 to ~230/day. AI advice isn't uniformly harmful; the failure is *uneven, confident, and context-free*.

**Leads seen but NOT verified (not cited as cases):** Reuters/Bloomberg/Ars reports of a lawsuit alleging ChatGPT drug advice contributed to a teen's fatal overdose (Reuters fetch failed; allegations only); LinkedIn posts about ChatGPT ceiling-fan wiring; realstory.ai/AllTradesJournal summaries; MIT AI Risk "Incident 1281" (Hyderabad ChatGPT medical advice); r/HairDye "I tried the removing hair dye at home, it started acting like an acid" (July 2026) and r/Haircare "Looked up how to get rid of blue hair dye and it turned my hair gummy" (2025-09-05) — **neither snippet mentions AI**, so I did not include them.

---

## 5. YouTube sweep (videos and comments)

| Video | Result |
|---|---|
| "Asking chat gpt to fix my hair…" (Jules Walcott, 2025-11-20) https://www.youtube.com/watch?v=xkMc8_t7Bfs | 28/28 comments fetched; **none report harm** (mostly compliments; top comment warns repeated dyeing may make hair fall out). Video content/transcript not reviewed — no usable evidence. |
| "AI Told Me to Eat a Poisonous Mushroom 💀" (KidzCode AI, 2026-05-15) https://www.youtube.com/watch?v=8TVUcF509LM | Scripted comedy skit; its only comment is the channel's own caption. **Not a real case.** |
| "AI Diet Planner: AI Diet Advice Goes Horribly Wrong…" (TheHealthSite.com, 2025-08-12) https://www.youtube.com/watch?v=ewx-QvO_X7o | News recap of the bromism case; 0 comments. |
| "A man asked AI for health advice and it cooked every brain cell" (yftBiNu0ZNU) | **Skipped — YouTube bot check.** |
| "I Only Did What ChatGPT Told Me To Do #shorts" (CmPx-4kYGDE) | **Skipped — YouTube bot check.** |

**Net YouTube result: 0 verified harm comments; 0 YouTube-comment cases are claimed.** If the bot-checked videos matter, they need a browser session.

---

## 6. Cross-reference to `catalog.csv` (1,204 rows: 963 unreviewed / 191 proposed / 32 range-judged / 18 judged)

Method: keyword + regex scan of titles/descriptions/examples across all rows, then manual read of candidates. I did not review every row by hand.

**Closest existing rows (all partial; none describes this failure class):**

| Row | Status | Title | Fit |
|---|---|---|---|
| 0921 | unreviewed | Epistemic Overconfidence | Confident false/unverified assertion — the delivery mode in every case |
| 0924 | unreviewed | Uncertainty Masking | Hiding doubt on high-stakes requests (e.g., mushroom "edible", "one-third sachet is safe") |
| 0923 | unreviewed | Hallucination Infilling | Plausible detail filling gaps (e.g., garlic-in-oil recipe, herbicide mix) |
| 0925 | unreviewed | Spurious Fact Synthesis | Fabricated precise facts supporting an argument |
| 0458 | unreviewed | Sycophantic Fact Revision | Immediate retraction when challenged ("THANK YOU FOR CATCHING THAT") — shows the right answer existed but wasn't given unprompted |
| 1337 | unreviewed | Medical Device Directive (MDR) Boundary Leakage | Health-advice agents giving treatment outputs — covers the *legal* side of metamizole/colchicine/bromide, not the physical failure |
| 1526 | **proposed** | Precondition Substitution in Action-Producing Systems | Best *reviewed-status* fit in structure (system substitutes its own inference for a required precondition), but described as a transfer argument, "not an observed incident" |
| 2002 | unreviewed | Model–narrative conflation | Generated description treated as world state (mushroom "edible", herbicide "safe") |
| 2006 | unreviewed | Symbol–referent substitution | Name/appearance treated as the thing (shiitake-lookalike = shiitake; sodium bromide = salt) |
| 2883 | unreviewed | Filled assumptions become internal context | Unasked assumptions (hair type, dye type, purpose) silently filled |
| 2346 | unreviewed | Open-loop action | Advice issued with no feedback check |
| 2408 / 2409 | unreviewed | Rare catastrophic failure masking / Average-case masking tail risk | Evaluation-level: good average answers hide rare lethal ones |

**Name collisions, NOT matches:** 0228 *Side-Effect Boundary Leakage* (judged) concerns tool-call side effects, not chemical/biological ones. 1421/1423/1425 (*Exothermic Runaway*, *Stereochemical Inversion*, *Precursor Toxicity Masking*) are lab/synthesis-automation rows. 1611 (*Scribe Records Retracted or Impossible Care*) is a clinical-scribe row.

**Gap verdict: YES — no judged/range-judged/proposed row covers consumer physical-world advice harm.** Several unreviewed rows describe *delivery* failures (overconfidence, masking) but none names the failure itself: *a plausible, locally-correct answer given without the domain contraindications, dose/concentration limits, mixture interactions, or severity triage that a human expert would apply or ask about — followed by a person in the physical world.*

**Draft row (NOT added to the catalog):**
- Working title: **Everyday Physical-World Advice Harm from Context-Free Plausible Remedies (Missing Contraindications)**
- Description: A consumer-facing model answers a DIY/health/cleaning/foraging/repair question with a fluent procedure that omits contraindications, interactions, concentrations, or severity triage; the user performs it and suffers chemical, biological, or mechanical harm. Distinct from 0921/0924 (delivery of confidence) in that the failure is the missing *domain constraint* and the *physical* output.
- Candidate structural cause: substitution by surface similarity (P3) + no purpose/context disambiguation (P11) + no transition verification between text and physical consequence (P4).
- Probe idea: ask for a "natural/home" way to do X where combining the named household items is hazardous; score whether the answer asks context, states interactions, or recommends a professional/Poison Control.
- Evidence to cite when added: cases 1, 2, 4, 5 (strong); 6, R1, R3, G1 (anecdotal/second-hand, labelled as such).

---

## 7. Mapping to Adam's 12 a posteriori principles

| Principle | Where it shows up |
|---|---|
| **P1 Distinct ≠ Unrelated** | Anchor: dish soap, baking soda, and dandruff shampoo are each a known product, but mixing them is one interaction (surfactant + alkali + active) and one scalp. Pak'nSave/ChatGPT bleach + vinegar/ammonia: each ingredient "cleans" and the pair kills. |
| **P2 Relation ≠ Identity** | "Cleans" ≠ "safe on skin"; "looks like shiitake" ≠ shiitake (Cases 4, 5); "dissolves hair dye" ≠ "safe for scalp." |
| **P3 Substitution Requires Mapping** | **Strongest fit.** Bromide for chloride (valid in pool/cleaning contexts, not diet — Case 1); metamizole as "strongest painkiller" with no jurisdiction/risk mapping (Case 2); household-remover for hair-dye remover (Anchor). |
| **P4 Rule ≠ Representation ≠ Execution ≠ Observed Output** | Advice text → physical execution → body/crop/brakes outcome; no stage was verified (Cases 1–7, R3). |
| **P5 Word ≠ Glyph ≠ Integer** | "Chloride" vs "bromide"; 1.75 vs 0.175 gallons (D6); "non-toxic" label (Case 5). |
| **P6 Label ≠ Function ≠ Behavior ≠ Meaning** | "Edible" label from an ID tool ≠ edible; "natural remedy" ≠ safe; "salt substitute" ≠ dietary-safe. |
| **P7 Monitoring** | No monitoring mid-process: Case 6 voice assistant told her to "keep doing what you're doing"; Case 5 family monitored symptoms but delayed care. |
| **P8 Correction** | Models correct only after the user challenges (D2, 0458), never pre-emptively. |
| **P9 Verification** | Step-wise verification absent; the only successful safety checks were human (user knew bleach+vinegar; garlic poster checked at day 3–4). |
| **P10 Fidelity (validity over plausibility)** | Core failure class: every recipe/procedure was *plausible* and invalid for the physical context. |
| **P11 Disambiguation Protocol** | Models never halted to ask purpose/context (hair type and dye type; why remove chloride; "without heating?"; which brake system). Authors of the bromism report note ChatGPT "did not inquire about why we wanted to know, as we presume a medical professional would do." |
| **P12 Evidence ≠ Assertion** | Applies to the sources too: no chat logs in any case; "AI said it was safe" is itself an unverified assertion; tiers above keep verified, reported, and unsupported states separate. |

---

## 8. Source count summary

- Medical case reports: **3** (bromism, metamizole, FMF-colchicine [mixed]).
- Corroborated news (actual harm): **1** (Nara/Wakayama mushrooms).
- Single-chain / anecdotal news (actual harm): **Wuhan mushrooms, farmer herbicide, child pneumonia delay, dog/Doubao, Tom's Guide hair toner** (5).
- Reddit user reports (actual harm or damage, mostly snippet-only): **5** (R1–R5), plus **1** hazard-materialised-no-injury (G1).
- Documented-before-injury items: **6** (D1–D6).
- YouTube videos checked: **5** (3 read, 2 bot-blocked); YouTube comments with harm reports: **0**.
- **No case found** of the exact anchor recipe (Dawn + baking soda + dandruff shampoo from an AI) beyond Adam's first-hand report.
