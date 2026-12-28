# Paper 3, pilot 1: plan and stop rule

Written 2026-12-24 after a two-week code test (4 start times) and before the full pilot. In that test the new arm scored 0.558, the best baseline 0.599.

**Question.** Can a planner choose its own level of caution for each workflow and beat a fixed cap cut?

**New arm (`scen`).** Build candidate schedules on the Ridge forecast (5 weights, 5 cap cuts, every allowed start hour, plus least-carbon schedules). Score each candidate on about 180 past forecast-error paths (July to December 2024, start hour within 2 hours). Pick the lowest expected cost: regret if the cap is met, 1 if missed. It has no parameter tuned on the pilot weeks. The number of cuts and the 2-hour window were set once, by judgement.

**Baselines, on the same candidates and the same selection code:** fixed cap cuts (1, 0.9, 0.8, 0.7, 0.6, 0.4, 0.2) and the conformal margin. Also the Paper 2 arms, which must reproduce the stored R7 dry-run rows.

**Data.** Development period only: 25 weeks, January to June 2025, 50 starts, 29 workflows. No file after 2025-06-30 is on the pilot path. These weeks were already used in Paper 2 to choose the cap cut, so this is not a confirmation.

**Pass** only if all three hold (fixed-penalty regret, weekly means):
1. `scen` minus the best baseline, where the baseline is chosen on these same weeks, is -0.03 or lower.
2. The 95% bootstrap interval over weeks lies below 0.
3. With all machines in one area, `scen` is no worse than the plain forecast by more than 0.02, averaged over the three areas. (Fixed margins fail this.)

If 1 or 2 fails, this idea stops. If only 3 fails, the claim is limited to several areas.

**Limits already known.** Scenario-based planning, chance constraints and conformal margins all exist. Cost 1 for a miss is the evaluation measure itself, so part of any gain may come from optimising the measure directly; other penalties must be tested.
