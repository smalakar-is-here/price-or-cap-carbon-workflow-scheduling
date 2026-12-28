# Paper 3, pilot 5: do the two new parts help?

Written 2026-12-24, before any score of this pilot and before pilot 4 was scored.

**Arms.** All update hourly with the same forecasts and error paths.

| Arm | What it adds |
|---|---|
| `base` | Nothing: the pilot 4 planner |
| `fail` | 2 rounds of new schedules built from the current plan's own cap failures (3 groups of paths, worst first; up to 3 start hours; 10 schedules each) |
| `rand` | The same number of new schedules, built from random groups of paths |

`base` and `fail` are also run with 0.85, 0.90, 0.95, 1.00 and 1.05 of the cap used while choosing.

**Calibration.** 24 past starts from July to December 2024 are replayed. For each arm, cap type, slack and allowed delay, the share of the cap with the lowest mean replay score over all workflows is chosen. Error paths within 6 days of a replayed hour are left out. The 2025 scores are not used in the choice.

**Weeks.** The 12 development weeks of pilot 4's rule, then the 12 weeks of pilot 2 as a repeat.

**Pass rules**, on mean fixed-penalty score, weeks as the unit, 95% bootstrap interval:
- A1: `fail` minus `base`, both at 1.00, is -0.01 or lower with the interval below 0.
- A2: `fail` minus `rand`, both at 1.00, has its interval below 0. Without A2, more schedules help but failure guidance is not claimed.
- C1: calibrated minus uncalibrated, for the better of `base` and `fail`, is -0.01 or lower with the interval below 0.

Each rule is judged separately for hindsight and advance caps. A part is kept if it passes for advance caps, the practical case. The repeat weeks must show the same sign.

These weeks have now been used several times. A pass here is a reason to include the part in the locked test on unused grids, not evidence for the paper.

## Changed 2026-12-24, after pilot 4 was scored and before any pilot 5 row was pulled or scored
- **Score limited to 1.** Pilot 4 showed that the score of a schedule that meets the cap can exceed 1, the price of missing it. When only one reference schedule fits the cap, the score divides by almost zero (largest value 2e10). The fixed-penalty score is now min(score, 1) for a met cap and 1 for a missed cap, for both kinds of cap and all arms.
- **New rule R.** Pilot 4 found the planner no better than a chance constraint. The better of `base` and `fail`, calibrated, must therefore also beat the best chance-constraint arm of pilot 4 on the same weeks by 0.01, with the interval below 0. Without R on advance caps, we do not claim a better planning rule.

## Outcome, 2026-12-24
120 of 120 shards, no duplicates. `base` equals pilot 4's planner exactly. Report: `kaggle_run5/report5.txt`. Differences in score, 95% intervals.

| Rule | Hindsight, new | Advance, new | Hindsight, repeat | Advance, repeat |
|---|---|---|---|---|
| A1 more schedules (`fail` - `base`) | -0.0156 [-0.0250, -0.0059] pass | -0.0115 [-0.0193, -0.0034] pass | -0.0149 [-0.0251, -0.0060] | -0.0034 [-0.0082, +0.0019] |
| A2 failure guidance (`fail` - `rand`) | +0.0023 [-0.0036, +0.0095] fail | -0.0012 [-0.0054, +0.0038] fail | +0.0040 [+0.0001, +0.0081] | +0.0038 [-0.0001, +0.0086] |
| C1 calibration | +0.0011 [-0.0056, +0.0079] fail | 0 (replay chose no change) fail | +0.0067 [-0.0037, +0.0180] | 0 |
| R against the best chance constraint | -0.0167 [-0.0384, +0.0064] fail | -0.0056 [-0.0177, +0.0069] fail | -0.0058 [-0.0195, +0.0073] | -0.0034 [-0.0185, +0.0128] |

- **Failure-guided generation is dropped.** Schedules built from random groups of error paths do as well or better.
- **Replay calibration is dropped.** It chose to change nothing for advance caps, and did not help for hindsight caps.
- **Kept:** adding schedules built from error paths, a small gain. Building schedules on sampled scenarios is known (Zheng and Sakellariou), so this is not claimed as new.
- By rule R, we do not claim a better planning rule.
