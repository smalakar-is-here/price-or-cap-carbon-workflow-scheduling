# Paper 3, pilot 2: closed-loop planning, plan and stop rule

Written 2026-12-24, after pilot 1's main run (scenario planner minus best fixed setting: -0.043, 95% interval -0.063 to -0.022) and before any pilot 2 score was seen.

**Idea.** Carbon intensity is observed every hour. The scheduler can (a) wait before starting, up to the allowed delay, and (b) move tasks that have not started. The planner should price these options when it decides how careful to be.

**Arms.** All closed-loop arms get the same new forecast every hour, the same candidates and the same right to wait and move tasks.
- `loop_raw`, `loop_cut0.9/0.8/0.5`: point forecast with a fixed cap cut (strong baselines)
- `loop_scen`: scenario planner, re-run every hour
- `loop_option`: as `loop_scen`, but the choice "start now or wait" values what the next hours will reveal. Past error paths are put in 4 groups by their first three hours. A plan is chosen per group on half of the paths and valued on the other half.
- `open_scen`, `open_cut0.9`: decide once at submission (as in pilot 1, smaller candidate set)

**Data.** Development period only (January to June 2025), 12 of the 25 weeks, evenly spaced; three areas.

**Pass rules** (fixed-penalty regret, weekly means, bootstrap over weeks)
1. The better of `loop_scen` and `loop_option` minus the best closed-loop baseline is -0.03 or lower, with the interval below 0.
2. `loop_option` counts as a contribution only if it beats `loop_scen` with the interval below 0. Otherwise it is dropped.
3. Closing the loop counts as useful only if `loop_scen` beats `open_scen` with the interval below 0.

**Caution.** Two new arms are compared, so rule 1 is slightly optimistic. These weeks have now been used several times. Only a locked test on unused grids can support a claim.

---

# Correction, 2026-12-24 (after the first run was scored)

**The first run's rule 1 result (-0.26) is void.** When no candidate met the tightened cap, `p3_loop.py` chose the fastest schedule. Pilot 1 chose the one with the least forecast carbon. This hurt the fixed-cut baselines most: they met the cap less often as the cut got stronger, which is how the error was found. The first run's code and rows are kept in `pilot2_code/` and `pilot2_results/`.

Fix: least forecast carbon in that case, for every arm. Added baselines: `loop_cut0.2` and `open_cut0.2` (Paper 2's setting). The rules, weeks and new arms are unchanged. Rerun as pilot 2b, all arms. An extra check compares the open-loop baselines with pilot 1 on the same weeks.

## Outcome of the corrected run (2b), 2026-12-24
12 weeks, 62,640 rows, no duplicates. Score: missed cap = 1, lower is better.
- Rule 1 passed: `loop_scen` 0.3052 against the best closed-loop baseline `loop_cut0.9` 0.3656, difference -0.0605 [-0.1021, -0.0204], better in 9 of 12 weeks and for 29 of 29 workflows. Cap met in 87.1% against 83.2% of cases.
- Rule 2 failed: `loop_option` is worse in 12 of 12 weeks (+0.0382 [+0.0188, +0.0648]). Dropped.
- Rule 3 passed: hourly updating beats one fixed plan by 0.1355 [0.0877, 0.1846].
- Limit: the cut arms still had weaker candidate schedules (`GEMINI_AUDIT_RESPONSE.md`). Pilot 4 repeats these weeks with equal candidates and replaces the Rule 1 comparison.
