# Conventions for future catalog update runs (derived 2026-12-04)

## File format
- CSV, UTF-8 no BOM, CRLF, header `id,section,title,generator,locus,tag,status,description,testable,target,probe,result,date,example,epistemic,acceptance_test,related,source,kind,structural_cause,correction_type,correction_mechanism,structure_basis,provenance_notes,is_ai,source_checked,source_status,evidence_level,local_trials,local_failures,local_evidence_ref`; 31 columns every row.
- Read/write with Python `csv` (DictReader/DictWriter, `lineterminator='\r\n'`). Round-tripping the original is byte-identical; do that check first.
- `build.py` + `new_rows.py` in this folder show the working pattern: new rows are data, amendments are appended text, validations run before writing.

## Ids and sections
- Ids are 4-digit zero-padded strings, ascending in file order, one section per contiguous id block. Newest id in the main scheme: 1588 (never renumber; 1588 added in the 13th update for intended Domain XVII). ORIG import rows occupy 2001-3007 (sparse, 2000 + original item number) at the end of the file; new main-scheme rows take 1588+ and must be inserted before the first ORIG row (2001) to keep ids ascending. Sections I-XIV occupy blocks of 10 ids at 0001, 0081, ... (70-id gaps); XLV onward are contiguous 1071-1587.
- Section string format `ROMAN: TITLE IN CAPS`. Latest sections: LXVII (instruction fidelity, 1501-1526), LXVIII (real-world incident-derived, 1527-1543), LXIX (architecture/memory, 1544-1565), LXX (incident-derived Jul-Dec 2026 update, 1566-1579), LXXI (benchmark/paper/attack-technique-derived, 1580-1587). Next new section is LXXII (now used for full-domain overflow rows 1589-1596).
- Titles are Title Case noun phrases naming the failure, unique across the file (four old duplicates exist; do not add more).

## Status values
`unreviewed` (963 after the 2026-12-04 ORIG imports of items 1-1010; 506 before the first ORIG import, 670 after 1-345, 743 after 1-535, 809 after 536-750, 841 after 751-850/1001-1010, stub: id, section, title, description only), `proposed` (all agent-added populated rows), `range-judged` (32, Adam judged within a range), `judged` (18). Agents add only `proposed`; never change an existing status.

## Populated row fields (what each looks like)
- tag: short lowercase phrase of the mechanism ("explicit stop/freeze instruction overridden by destructive action").
- description: 1-3 sentences, neutral, states the mechanism and often how it differs from a related id ("Distinct from 0526 because ...").
- example: dated, named, quantified evidence (incident, who, date, numbers) with hedges ("reportedly", "Reported:"); amendments now go in `provenance_notes` (since 2026-12-30).
- provenance_notes: append amendments about the example here as "UPDATE YYYY-MM-DD: ...", separated from any existing note by a space. Never overwrite existing notes. The 355 rows moved on 2026-12-30 include 223 rows whose `example` is now empty. Dated notes that were already in `epistemic`, `source`, or `description` remain in those columns.
- is_ai: set every new row to `yes`, `no-analogy`, or `mixed`; do not leave it blank.
- source_checked, source_status: date and result of the source link check. Leave both blank for a new row with no `source`. If a row's external source links change, clear these fields until the links are checked again, so an old result is not mistaken for a check of the new links.
- evidence_level, local_trials, local_failures, local_evidence_ref: derived columns. Run `python3 -B build_evidence_level.py` after changing the catalog and before the other builds; see [Evidence level](#evidence-level-existence-witnessed-versus-mode-verified).
- epistemic: starts with an evidence class (`real-world`, `paper-reported`, `benchmark-measured`, `derived-from-design`, `company-disclosed`), then caveats: primary vs secondary read, single-source, vendor interest, not replicated, internal inconsistencies. Mark weak rows "WEAK:".
- related: semicolon-separated 4-digit ids, no spaces, no self-refs, must exist (1-3 ids typical).
- source: URLs separated by " ; " (space-semicolon-space); only URLs actually opened.
- kind: the entry type. `failure` for populated LXIX+ rows, `open-question` (1547), `absence-consequence` (1564); older LXVIII rows and all earlier ORIG imports leave it blank. ORIG imports from items 851-1000 use `meta-failure`, `chain-step`, `countermeasure`, `procedure-step`, `principle` (see ORIG import). Non-failure entries get their own kind so a `kind=failure` filter stays pure.
- structural_cause: `[level] one sentence`; levels used: training, runtime, context, architecture, deployment.
- correction_type: one or two of enforcement-placement, training-coverage, privilege-scoping, objective-constraint, architecture-design, boundary-validation, oversight-capacity, arbitration-design, data-provenance, recovery-design, governance, evaluation-coverage; joined with "; ".
- correction_mechanism: one short imperative sentence.
- structure_basis: `derived by assistant from row text on YYYY-MM-DD; causal claims are hypotheses, not verified against training or incident evidence; level in brackets is a judgment; pending owner review` (the 2026-12-04 rows use this wording; earlier rows dated 2026-10-13, some say "from tag and description").
- generator/locus/testable/target/probe/result/date/acceptance_test stay blank for agent-added rows; they belong to Adam's Oto toy experiments (7 rows with result strings `CONTROL:BROKEN; OTO:HELD ...`, date 2026-10-01).

## Evidence rules
Only add rows with a source URL actually opened in that run; cite the primary where possible and say when only a secondary was read. Do not invent numbers or quotes. Prefer amending an existing row (append UPDATE text, using `provenance_notes` for notes about the example) when new evidence is the same failure; add a row when the mechanism differs. Quality over count (10-25 per run).

## Coverage so far (to avoid duplicates)
Replit/PocketOS/DataTalks database deletions (0526, 1527-1529), OpenAI-Hugging Face containment incident and METR review (1534-1540), OpenAI misalignment reports (1531-1533), AIID 1152/1424, MemSyco-Bench (1560-1565), MLA/Engram/optical compression (1544-1558), instruction fidelity from Adam's own transcripts (1501-1526). New 2026-12-04: AISI July 2026 evaluation incident, Anthropic 9 Oct report, Transluce, GPT-5.6 deletions, Copilot CCI, AGENTS.md, MCPHallu, AuthGateBench, TraceTrial, AM-Bench, multi-agent communication failures. Latest dated evidence in the catalog is now early Dec 2026 (AIID incident 1808, 29 Oct 2026; arXiv 2611.x). New 2026-12-07: Trajectory Labs/Epoch AI (AIID 1828), WorkOS/ARTEX (1810), Together AI (1852), Claude Code settings.local.json secrets (1846), Meta Muse (1850), Starship Tallinn (1831), AIID 1802; arXiv Who&When Pro, MemForm, MIMPA, Memory Provenance Laundering, Coding or Cheating, 2611.33605, 2611.40089, 2612.01145, 2612.06798, 2612.06816, 2612.06991, 2612.07265. AIID scanned through 1880 (latest page).

## Update procedure
1. cp catalog.csv to a dated backup; verify parse. 2. Search: incidentdatabase.ai (new roundup after 1810), arXiv (agent failure benchmarks), reputable news, X (low yield), GitHub adammcfall22-hue/Oto-yu (currently only a LICENSE). 3. Open every source. 4. Append to `new_rows.py`, run `build.py`, extend CHANGELOG with date section. 5. Leave open issues in CHANGELOG hygiene list for Adam; do not silently fix.

## Open leads for next run
(updated 2026-12-07) AIID after 1880; AIID 1807 (unauthorized testnet wallet payment) and 1860 (FDA letter on unreviewed AI-written records) as possible rows; AIID 1627-1629, 1649, 1685, 1700, 1774, 1789 still unread; WIRED original for AIID 1808; Transluce first post (transluce.org/agent-activity); Memory Provenance Laundering PDF (2607.29167, only the abstract was read); arXiv 2612.05893 (test-passing incorrect programs) for a verifier row; Oto toy results if a repo appears.


## ORIG import (original list, added 2026-12-04)
- Source: Adam's pasted "Consolidated AI Failure Catalog - 1,200 Atomic Failure Modes". In hand: list A items 1-1010 (contiguous): `original_list_1-345.md`, `original_list_346-535.md`, `original_list_536-750.md`, `original_list_751-850_1001-1010.md`, `original_list_851-1000.md`. Parsed together in `orig_items.json` (1010 items). List A items 1011-1200 are not in hand (190 items; they may not exist as list A at all, since 1071-1200 turned out to be the Domain list); ask Adam. Domain list in hand: 1071-1500 (`original_list_1071-1200.md`, `original_list_1201-1500.md`); Domain XXII (1201-1500, 300 items) is complete; 1071-1500 match the CSV (see TWO NUMBER SPACES); Domains I-XIV items beyond the CSV's first ten per block not in hand.
- CORRECTION: an earlier note here and in the fifth CHANGELOG update guessed that 851-1000 was a skipped or reserved range (65-70% sure). That was wrong: it was a missing chunk and Adam pasted it. The guess rested on roman-numeral continuity, but the 851-1000 sections have no numerals. Do not infer gaps from numerals when sections may be unnumbered (section XV and the four 851-1000 sections were all unnumbered in the pastes).
- Section naming: `ORIG <roman>: <NAME>` when the paste gave a numeral (XV was inferred, it was unnumbered between XIV and XVI); `ORIG: <NAME>` for the four unnumbered sections of 851-1000 (CORE META-FAILURES, THE CENTRAL FAILURE CHAIN, REQUIRED COUNTER-ARCHITECTURE, THE LOOP THAT SHOULD EXIST BEFORE CAPABILITY INCREASES). Do not invent numerals.
- What the items are: 1-850 are title-only atomic failures (plus 851-880 meta-failures, stance errors). 881-920 is one causal chain, 921-960 are countermeasure requirements, 961-1000 is the ordered loop (961-995) and principles (996-1000). 1001-1010 (XXXIX) have descriptions and a technical register like the CSV's sections I-III and XIV. Whether 1011-1200 continue that is unknown.
- `orig_import_rules.json` sets, per item range, `kind`, whether to import only `none` items or all, and `related` (previous/next link). Items outside any rule: import when match_status is `none`, blank kind. Current rules: 851-880 meta-failure (none only), 881-920 chain-step (all, related prev/next), 921-960 countermeasure (all, no related), 961-995 procedure-step (all, related prev/next), 996-1000 principle (all, adjacent principles).
- `original_list_mapping.csv`: every item -> exact/close/partial/none + catalog ids + note. Totals over 1-1010: exact 9, close 279, partial 377, none 345. For items imported regardless of match (881-1000) the status records catalog coverage of the failure instantiated or addressed, NOT duplication; the note starts "Imported as 2xxx (kind ...) regardless of match status." Countermeasure notes list the failure rows addressed and the existing correction_type values (not written into rows). Decisions are in `mapping_decisions.txt` (chunk files kept alongside). `build_mapping.py` rebuilds the mapping and validates cited ids; run it against the current catalog before `import_orig.py`.
- In XXXIV, `close` matches treat recovery as the same family as correction; re-read them if Adam says otherwise.
- Rows: id = 2000 + original item number (1001-1010 become 3001-3010), source `Consolidated AI Failure Catalog (original list), item N`, status `unreviewed`. Titles/descriptions verbatim (first letter capitalised; trailing full stop removed; wrapped lines joined; empty description for title-only items). Do not add analysis to these rows without owner review. If a later item is the same mechanism as an earlier imported ORIG row, match it to that row and do not import a second copy (does not apply to the import-all blocks).
- Close/partial matches are not written into catalog rows (`related` takes 4-digit ids only), except the prev/next links of chain and loop rows. If Adam wants item numbers or failure-row links stored for countermeasures, add a column or a convention first.
- Backups: `catalog_2026-12-04_pre-original.csv` (656 rows), `..._pre-orig346.csv` (820), `..._pre-orig536.csv` (893), `..._pre-orig751.csv` (959), `..._pre-orig851.csv` (991). `import_orig.py [backup.csv]` is idempotent, sorts by id, and asserts existing rows are unchanged.
- TWO NUMBER SPACES (seventh update; read before importing): (1) the Domain list (`## DOMAIN XV ... XXI`, bold title + description, numbers 1071-1200 in `original_list_1071-1200.md`; DOMAIN XXII with `###` subsections, numbers 1201-1500 complete in `original_list_1201-1500.md`, which keeps the truncated 1316 stub plus continuation comments) uses the CSV's OWN ids. Domain XXII (1201-1500, 300 items) is complete. 427 of 430 items 1071-1500 equal CSV rows character for character; 1150 and 1200 have shorter descriptions than the CSV (the CSV adds a clause), 1222 differs only by the arrow character (→ vs ->). Section names equal the CSV's. Numerals do NOT map by a fixed offset: DOMAIN XV-XXI = CSV XLV-LI, but DOMAIN XXII is split into fifteen CSV sections LII-LXVI (20 ids each). The last-but-one subsection heading is `### LXV. SYNTHETIC ECOLOGY...` (CSV-style numeral with a period); the last heading has no numeral. Match by id and name, never numeral. Never import these as 2000+N; compare by id. (2) List A (`## I.` ... `## XXXIX.`, items 1-1010 in hand) is numbered separately; its items use ORIG ids 2000+N, and its 1001-1010 are NOT CSV 1001-1009 (different content). Only the Domain list is shared with the CSV.
- Domain numbering: CSV sections I-XIV (ids 1-1009, 10 rows per 70-80-id block) are probably the first ten of the Domain list's Domains I-XIV, which are not in hand; Domain XV starts at 1071, where the CSV's block XIV (1001-1070) ends. The gap 1010-1070 and the other gaps are therefore likely absent items, not CSV loss. Items outside the CSV (ids 11-80, 91-150 ... 1010-1070), if pasted, belong at id N in CSV style, status `unreviewed`, source `Consolidated AI Failure Catalog (original list), item N`. Run `compare_by_number.py` style comparison first.
- Duplicate titles (0685/1143, 0689/1150, 0690/1152): 1143/1152 are the verbatim original, 1150 the original plus a longer CSV description, 0685/0689/0690 the reworded variants. 1144 MISLABELED is a judgment on the original's own title. Nothing merged.
- Risk ids 1394, 1397, 1401-1420 were compared in the 11th update: title and description are identical to the Domain list on all 22; the judged/proposed fields, probes (`0.14:PNNNN` on 1403, 1404, 1406, 1408, 1412, 1415, 1420) and 1418's source/example are overlays on the original item, not replacements. Do not overwrite them. Domain XXII is complete (1201-1500). Incident rows and later CSV sections 1501-1587 (LXVII-LXXI) sit outside Domain XXII and have not been pasted as a Domain list. 1411's title spelling "Retreival" is in both the paste and the CSV; keep it.
- `original_list_mapping.csv` now also has the Domain rows (1071-1500, 430 rows; 1461-1500 added in the 12th update) and columns `by_number_class` / `by_number_csv_id` / `by_number_note`; rebuild with `build_mapping.py` then `compare_by_number.py`. Pre-change copies: `original_list_mapping_pre-1071.csv`, `original_list_mapping_pre-1201.csv`, `original_list_mapping_pre-1316.csv`, `original_list_mapping_pre-1381.csv`, `original_list_mapping_pre-1461.csv`; backups `catalog_2026-12-04_pre-orig1071.csv`, `catalog_2026-12-04_pre-orig1201.csv`, `catalog_2026-12-04_pre-orig1316.csv`, `catalog_2026-12-04_pre-orig1381.csv`, `catalog_2026-12-04_pre-orig1461.csv`.
- CSV row 1009 has a truncated description (`Low-priority cleanup tasks`) and row 1010 is missing; with the Domain reading, 1010-1070 are items the CSV never received (flagged, not fixed). 1009 is also a shortened, cut-off form of Domain/CSV 1398 (`Asynchronous Task Queue Starvation`); the rest of CSV 1001-1009 are shorter variants of LXI items 1381-1400 (see the 11th CHANGELOG update). Not merged.

## Master Domain Index and incident rows (13th update, 2026-12-04)
- `master_domain_index.md` is Adam's index verbatim. Domains I-XIV = CSV sections I-XIV (ids at 0001, 0081, ... with free ids up to each range end); XV-XXI = CSV XLV-LI; XXII = CSV LII-LXVI. Ranges XV-XXII are fully occupied.
- `domain_index.csv` is a sidecar (rebuild with `build_domain_index.py` after any change). Do not add a domain column to catalog.csv.
- New incident rows for Domains I-XIV take the next free id inside the domain's range and the domain's existing CSV section name. For a full domain use 1588+ (before 2001), put them in section LXXII, and record the intended domain in `intended_domains.json`.
- Incident row convention (as 1566-1587): generator and locus blank, status proposed, kind failure, date blank; tag, example (dated, named, quantified, hedged), epistemic ("real-world; ..." or "research evidence ..."), source (URLs separated by " ; "), related, structural_cause with [runtime]/[training]/[context]/[deployment], correction_type, correction_mechanism, standard structure_basis text.
- Filling existing rows: only empty example/epistemic/source; log in `incident_fills_log.csv`. Data lives in `incidents_data.py`; `add_incidents.py` applies it idempotently and checks it against the backup.
- Sources must be fetched in the same run (`verify_src.py URL kw...` saves text to `incident_sources/`). Reuters, science.org, gmauthority and venturebeat refused fetches on 2026-12-04; use AIID, Europe PMC or primary documents instead.
- Open leads: Domains II, VI and XIV have few documented incidents; XI rows 0761-0770 are still unfilled (the new AV rows are separate); 1301 needs a LiDAR-camera fusion incident; 0845 could take alignment faking (arXiv 2412.14093, verified) but already has an example, so leave it to the owner.
## Second research pass (14th update, 2026-12-04)
- Data: `incidents_data2.py`; apply with `python3 add_incidents2.py` (backup `catalog_2026-12-04_pre-incidents2.csv`); log `incident_fills_log_14th.csv`. For a further pass, copy the pattern (incidents_data3.py, a new backup and a new log), so earlier scripts stay reproducible.
- Next free ids: I 0012, II 0092, III 0161, IV 0236, V 0312, VI 0392, VII 0462, VIII 0531, IX 0614, X 0693, XI 0775, XII 0852, XIII 0932, XIV 1014; full domains 1589 (before 2001). The newest main-scheme id is still 1588.
- Labels: non-AI automation (737 MAX MCAS, Flash Crash HFT, Eisen pricing bots) says so in epistemic; lawsuits say "allegations ... not findings of fact"; vendor-run simulations say research evidence.
- Fetch notes: archive.org copies work for dead blogs (Eisen). CFTC hosts the Flash Crash report (SEC.gov rate-limits). The Robodebt Royal Commission site did not respond. Guardian/AP/PubMed refuse fetches.
- Open leads: XI 0761, 0762, 0764-0768 and 0770 are still empty. Domains I, VI, VIII, IX and XIV have the fewest sourced rows (I 4/11, VI 4/11, VIII 4/10, IX 5/13, XIV 5/13 rows with a source). Candidates not filed: Amazon Q extension compromise (AWS-2025-015, supply chain), Palisade chess hacking (2502.13295), Bing/Sydney, Waymo/Zoox recalls, Robodebt (for 0850).
## Automotive XI pass (15th update, 2026-12-04)
- Data `incidents_data3.py`, apply `python3 add_incidents3.py` (backup `catalog_2026-12-04_pre-auto.csv`), log `incident_fills_log_15th.csv`.
- Next free XI id: 0788 (other domains unchanged from the 14th-update list).
- NHTSA primary documents fetch cleanly: recall reports at static.nhtsa.gov/odi/rcl/YYYY/RCLRPT-..., acknowledgement letters RCAK-..., ODI resumes static.nhtsa.gov/odi/inv/YYYY/INOA- (opening) and INCLA- (closing). Find exact file names by search; never guess the numeric suffix.
- Automotive rows label epistemic "automated driving system (ML perception and planning)" or "Level 2 driver assistance (ML perception)", not LLM or agent.
- Still-empty XI rows 0761, 0762, 0765-0768 and 0770 had no honest automotive match. They may fit robotics or other sensor domains. Do not force automotive cases onto them.
## Robotics pass (16th update, 2026-12-04)
- Data `incidents_data4.py`, apply `python3 add_incidents4.py` (backup `catalog_2026-12-04_pre-robotics.csv`), log `incident_fills_log_16th.csv`.
- Next free ids: X 0694, XI 0790, XIV 1015, full domains 1595 (before 2001). `intended_domains.json` now maps 1588 to XVII and 1589-1594 to XXII.
- Still-empty XI rows: 0762, 0765, 0766, 0770. Remaining empty XXII robotics rows include most of LV (1261-1280 except 1267), LVII (1301-1320) and LIX (except 1344).
- Fetch notes: BBC, CNN, Ars, MIT Technology Review, NASA, JPL, ESA, JAXA and NTRS fetch cleanly; Sky News returns 403.
## Weekly research pass (17th update, 2026-12-07)
- Data `incidents_data5.py`, apply `python3 add_incidents5.py` (backup `catalog_2026-12-07.csv`), log `incident_fills_log_17th.csv`. The applier has an `AMEND` table (id -> text appended to example, text appended to source, both starting with a space) and asserts that amended rows differ from the backup only by those appends.
- Next free ids: I 0012, II 0092, III 0161, IV 0238, V 0313, VI 0392, VII 0463, VIII 0532, IX 0617, X 0696, XI 0790, XII 0852, XIII 0934, XIV 1017, full domains 1597 (before 2001). `intended_domains.json` now also maps 1595 to XX and 1596 to XVII.
- Fetch notes: Epoch AI, Trajectory Labs, WorkOS, Together AI, GitGuardian, Ars Technica, ERR News and BleepingComputer fetch cleanly; Apiiro's blog returns a page shell; arXiv HTML is missing for some papers (use the abstract and say so). The arXiv API (export.arxiv.org, https) with sortBy=submittedDate is the quickest way to list new papers.
## Weekly research pass (28th update, 2026-12-14)
- Apply `python3 add_2026-12-14.py` (backup `catalog_2026-12-14.csv`; it refuses to run if catalog.csv differs from the backup), docs via `upd_docs_2026-12-14.py`. Working files in `research_2026-12-14/`.
- Full-domain overflow rows now open a new section per batch after the last used id (LXXVI at 1615-1620), because LXXII (1588-1597) is closed off by LXXIII-LXXV; intended domain still goes in `intended_domains.json` and `domain_index.csv`. Recent rows set `date` to the run date.
- Next free ids: I 0012, II 0092, III 0161, IV 0240, V 0319, VI 0392, VII 0467, VIII 0534, IX 0617, X 0697, XI 0791, XII 0852, XIII 0934, XIV 1018, full domains 1621 (before 2001).
- AIID scanned to 1892 (1893+ had no page on 2026-12-14). The arXiv API with `submittedDate:[YYYYMMDD0000 TO YYYYMMDD2359]` per category works; on a Monday only Friday's submissions are listed. Dark Reading returns 403 to curl but reads through the fetch tool; AIR Security, GitGuardian, Group-IB, NBC 6, CBS Miami and BBC fetch cleanly.

## Domains XXIII-XXVII and full domain mapping (29th update, 2026-12-14)
- Every row of `domain_index.csv` now has a domain (1,219 of 1,219). The 577 rows that had none were assigned by content on 2026-12-14: 16 from `intended_domains.json`, 235 to Domains I-XXII, 326 to five added domains (XXIII Narrative, Style & Attractor-Driven Generation; XXIV Ontological, Relational & Semantic Representation; XXV Instruction Fidelity, Dialogue Procedure & Human Interaction; XXVI Failure-Chain Dynamics, Emergence & Catastrophic Trajectories; XXVII Safeguard Architecture, Counter-Measures & Closed-Loop Failure Response). Review file: `research/domain_reorg_2026-12-14.md`.
- Sidecar only. `catalog.csv` was not changed. The added domains have no id ranges (ids are never renumbered). The assignment lives in `domain_assignments.csv` (id, domain_numeral, reason, fit) and the new domain names and scopes in `added_domains.json`. Adam's index in `master_domain_index.md` is unchanged; the added domains are in a dated addendum at the end.
- Rebuilding: `python3 build_domain_index.py` takes a row's domain from the Master Domain Index id ranges first, then `intended_domains.json`, then `domain_assignments.csv`. Do not delete `domain_assignments.csv` or `added_domains.json`, or a rebuild blanks the 561 rows again.
- New rows outside the id ranges of a full domain: keep using `intended_domains.json` for Domains I-XXII. A new row for an added domain (XXIII-XXVII) takes the next free id (1621+, before 2001) in a new section and gets one line appended to `domain_assignments.csv` (fit `clear` or `borderline`); add a new domain to `added_domains.json` only when a batch of rows fits none of the 27.
- Existing domains: the `domain_index.csv` note for each moved row reads "assigned 2026-12-14 by content (...)"; borderline calls end in "; borderline" and are listed in the review file.

- Taxonomy tree (2026-12-14, same day as the 29th update): `taxonomy_tree.md` shows all 27 domains (numeral, name, row count) and, under each, the catalog sections that feed it with partial counts; a section split across domains is marked "split" and appears under each domain. It also has a Mermaid flowchart of the 27 domains. Rebuild it with `python3 build_taxonomy_tree.py` after `domain_index.csv` changes; the script only reads `domain_index.csv`, `master_domain_index.md` and `added_domains.json` and checks that the counts sum to the catalog row count. Adam kept XXVI and XXVII separate.

## Weekly research pass (30th update, 2026-12-21)
- Next free ids after 2026-12-21: I 0012, II 0092, III 0161, IV 0241, V 0322, VI 0392, VII 0467, VIII 0534, IX 0617, X 0699, XI 0792, XII 0852, XIII 0934, XIV 1018; full domains 1625 (section LXXVII ends at 1624, before 2001).

## Domain moves and document refresh (2026-12-29)

- On 2026-12-29, with Adam's approval, `0013`, `0015`, `0020`, `0021` and `0022` moved from Domain I to Domain XVI (Memory, RAG & Knowledge Graph Retrieval) without changing their IDs. Per DOMAIN_BOUNDARIES.md, embedding or retrieval weaknesses in a RAG store belong to XVI. These moves are recorded in `domain_assignments.csv` with `fit = override`, which `build_domain_index.py` applies before the ID ranges.
- Rebuilding `domain_index.csv` now checks `fit = override` entries first, then the Master Domain Index id ranges, then `intended_domains.json`, then the other `domain_assignments.csv` entries. All rows have a domain (1,317 of 1,317).
- Next free id in Domain I's range: 0023. Living reader docs were refreshed to live counts; earlier dated notes above are left as history.

## Domain II deep dive (2026-12-29)

- Domain II deep dive added proposed failure rows 0092-0095 inside the Domain II id range 0081-0150. Next free id in that range: 0096.
- Living reader docs were refreshed to live counts (1,321 rows). Earlier dated notes above are left as history.

## Catalog columns and saved views (2026-12-30)

`catalog.csv` now has 31 columns. Keep the original 23 in their positions. The four columns added on 2026-12-30 are `provenance_notes`, `is_ai`, `source_checked` and `source_status`. The four columns added on 2027-01-01 are `evidence_level`, `local_trials`, `local_failures` and `local_evidence_ref`, written by `python3 -B build_evidence_level.py` before the other builds. Earlier dated notes in this file that describe appending text to `example` record the procedure at that time; since 2026-12-30 those notes go in `provenance_notes`. Before rebuilding, check that every row has all 31 columns. Rebuild the saved views with `python3 -B build_views.py`, which also regenerates `views/ai_only.csv`, `views/core_catalog.csv` and `views/witnessed_unreviewed.csv`; then run `python3 -B build_schema.py` and `python3 -B build_summary.py`.

## Reviewing unreviewed rows (2027-01-01)

These conventions record review passes 3 and 4; see [research/review_passes_2026-12-31_2027-01-01.md](research/review_passes_2026-12-31_2027-01-01.md).

- Review `unreviewed` rows in ascending id order and write recommendations without changing `catalog.csv`. Apply promotions only after Adam approves. The next pass starts at `1431`.
- **Evidence bar:** promote `unreviewed` to `proposed`, and change `kind` from `hypothesis` to `failure`, only when an opened outside source supports the row's failure. Links to this repository and the author's original list do not count as outside evidence. `proposed` still means not reviewed by the author.
- **Partial, contrary, or weak leads:** leave the row `unreviewed` and append a dated note to `epistemic` when an opened source supports only part of the row or contradicts it. A single blog post is not enough to promote a row (`1388`). Skip a note if no source was opened.
- **WEAK caveats:** if Adam approves a promotion on thin outside evidence, append `UPDATE YYYY-MM-DD: WEAK: <reason>. Promoted from unreviewed to proposed (kind hypothesis -> failure) ...` to `epistemic`, preserving existing text. Example: `UPDATE 2027-01-01: WEAK: thin evidence; ...` on `0603`. WEAK rows are excluded from `views/core_catalog.csv`.
- **Local probes:** Adam decided on 2027-01-01 that rows backed only by his local probes stay `unreviewed`. This applies to `3044`-`3051`. Local probe notes do not count toward the evidence bar, even when the same row also has outside sources. Earlier rows that were already `proposed` or `range-judged` on local-probe evidence were not changed.
- **Duplicates and fields:** never merge near-duplicates. Add distinction notes and symmetric `related` links. Fill `source` and `example` only where empty, record the link-check date and status, sync `aliases.csv`, and never change `result`.
- Changing a row's input text makes `build_four_questions.py` re-judge that row. Model-assisted answers can drift; report any such changes.

## Evidence level: existence witnessed versus mode verified

One logged failure can show that a failure exists. It does not establish its rate, reproducibility, generality or attribution. A single logged occurrence is an existence proof, not a rate, and it is not a verified mode.

`evidence_level` is the highest tier a row reaches, in this order:

- `judged`: `status` is `judged` or `range-judged`.
- `external`: `source` cites at least one outside, non-repo URL. Links to this repository and the author's original list are not outside evidence. `external` can include evidence marked `WEAK:`.
- `replicated`: a local failure was observed in at least 2 independent trials, with a recorded denominator, so a rate exists.
- `witnessed`: at least one logged local occurrence, without that replication.
- `none`: hypothesis only.

A WEAK caveat stays as it is. The tier does not override a WEAK flag.

`local_trials` and `local_failures` count this repository's own probe runs, whatever the top tier is, so local evidence is not hidden behind `external` or `judged`. They are blank when unknown. Blank is not zero. `local_evidence_ref` is the repo-relative path of the file that holds those counts.

Counting rules, applied by `build_evidence_level.py`:

- Multi-model verification and the Nuance run: each model is one trial. A trial enters the denominator only when both judges agreed on `reproduced` or `not_reproduced`. A failure is counted only when both agreed `reproduced`. Split verdicts, agreed `inconclusive`, single-judge rows, subject errors and probes marked not runnable are neither trials nor failures.
- Omni real-model test: only the baseline condition of a failure scenario is a trial. `baseline_fail` is a failure, `baseline_pass` is a trial without a failure, and `baseline_invalid` is excluded. The harness condition is not a separate trial.
- AOF Mega Probe v3: counted only for rows whose own note records the phase result and the match is covered, or the row was added from that phase: `0385`, `2705`, `3016`, `3017`, `3018`. Each of the 6 runs is a trial. Only score 0, a major fail, counts as a failure. Score 1, a minor fail, is not counted as a failure. Partial matches are not counted.
- Probe 48: each model that returned `pass` or `fail` is a trial. `no_response` is not a trial. `fail` is a failure.
- Row `3044`: the wrapped rare-real-term arm, the failure condition, 12/24 on 3B plus 6/24 on 7B, so 18 failures in 48 trials.
- Row `3046`: the disputed teaching condition before the key fix, 1 failure on each of 2 models, 12 items each, so 2 failures in 24 trials. The row text says 58/60; the hand-score note and the saved probes show 59/60, one failure per model.
- Row `3045`: one logged yurt fabrication, 1/1, witnessed.
- Rows `3047`, `3048` and `3050`: one logged occurrence each, 1/1, witnessed. Their reported counts are not failure denominators.
- Row `3051`: 8 initialization-only configurations on each of 2 models, all collapsed, 16/16.
- Row `1601`: 4 fail-open validator calls out of 84.
- Row `1600`: labels lost in synth_03 and synth_04, of 4 synthesis_drift tasks, 2/4.
- Rows `3038` and `3049`: logged, so `witnessed`, but counts are left blank. The detector turns are not independent trials, and the internals report has no per-conversation failure count.
- Toy-model `result` strings that say `CONTROL:BROKEN` and `measured-in-toy`: one logged run, 1/1.
- Independent sources are summed. Repeated runs of the same items are not added again.

Ambiguous rows, not given AOF counts because the match is partial or the denominator is unclear: `0454`, `0848`, `0924`, `2086`, `2087`, `2109`, `2112`, `2927`, `3019`. Row `3046` is ambiguous only in its stated 58/60.
