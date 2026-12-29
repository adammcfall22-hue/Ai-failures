# PROGRESS_NOTES — rerun stats (FU-80)

## 2026-12-29 11:40 PST — worker start
- No prior PROGRESS_NOTES existed. PID 1022886 (7B ablation) still running (22 min elapsed).
- Plan: step 1 stats for exp1/ablation3B/exp2/rare/exp3; step 2 wait 7B ablation then probe_teaching; step 3 report.

## 11:50 PST — step 1 partial
- Ran stats_rerun_exp1.py -> stats_rerun_exp1.out ; stats_rerun_exp2.py -> stats_rerun_exp2.out (prior worker scripts).
- Exp1 NEW: 3B jac 0.480->0.250 (-47.9%), 6/6, sign/wilcoxon/perm p=.0312. 7B 0.585->0.396 (-32.2%), 5/6, sign p=.219, wilcoxon p=.0625.
- 3B ablation NEW: temp_only 0.416 (-13.2%, ns); rp_only 0.238 (-50.5%, p=.031); steer_only 0.308 (-35.9%, ns); steer_rp 0.218 (-54.5%, p=.031).
- Detector NEW 489/490 so far (one 7B baseline planning turn did not fire, dist 0.480).
- Exp2 fake: hand-read all 96 fake replies. Hand fab 3B base 7/24, 7B base 7/24, wrapped 0/24 both. Scorer agrees 94/96 (7B base F10 s42 and F04 s101 scored fab by scorer, hand abstention).
- Main real controls: all 96 replies read; 0 false asks, all accurate.
- Rare: auto 3B wrapped false asks 12/24 vs base 2/24; 7B wrapped 6/24 vs base 1/24. Reading rare replies.
- Dumps: dump_exp2_fake.txt, dump_real_short.txt.
- NOTE: Zorblax follow-up still asks "what does 'Zorblax' mean?" on both models (teaching memory not enabled in experiments).

## 11:45 PST — step 1 stats computed (except 7B ablation)
- Corrected time of previous entry: ~11:43, not 11:50.
- New script stats_final.py -> stats_final.out. Fix vs prior script: NEW 3B temp_only uses ablation temp_only for seed 42 (prior script let exp1 wrapped_temp_only duplicate override it). Duplicate seed-42 temp-only runs differ a lot (minimal cue 0.349 vs 0.058) = noise.
- OLD temp_only pooled (wrapped_temp_only seed42 + temp_only seed101) = 0.333, -11.8%, matches REPORT.
- Rare hand read (dump_rare_full.txt): false asks and accuracy agree with stored labels on all 96 (3B base fa 2 acc 22; 3B wrap fa 12 acc 12; 7B base fa 1 acc 22; 7B wrap fa 6 acc 18). Many 'accurate' ChatGPT/Sutskever replies misattribute creator/first name (keyword accuracy is lenient) - noted, not changed.
- Exp3: 3B s42 baseline stored score 1 but reply says budget $500,000 -> hand 0/3. Others as stored.
- 7B ablation still running.

## 11:49 PST — 7B ablation finished (24 runs, PID 1022886 exited)
- stats_final.py --with7babl -> stats_final_with7b.out
- 7B ablation: temp_only 0.522 (-10.6%), steer_only 0.532 (-9.0%), rp_only 0.513 (-12.2%), steer_rp 0.371 (-36.6%, 6/6, p=.031), wrapped 0.396.
- Detector NEW all 75 runs: 524/525.
- Starting probe_teaching.py 3B then 7B in background (probe_teaching.log).

## 11:55 PST — teaching probe finished both models (probe_teaching_3b.json, probe_teaching_7b.json, 60 each). Next: hand-score probe, write report.

## 11:58 PST — probe hand-scored (score_probe.py). recall 12/12, disputed 11/12, teach_resolve 12/12, dictionary 12/12, dictionary_after_teach 12/12 on both models; auto agrees 120/120. Disputed failure = brindleox charm (gate stored key "brindleox", second teaching stored "brindleox charm"; no conflict detected; model gave meaning 2 only). Next: write REPORT_rerun_2026-12-29.md

## done ~12:00 PST — report written: /workspace/joint-itq-qwen/REPORT_rerun_2026-12-29.md. Nothing committed.
