# Paper 3, pilot 6: is the whole framework worth it with caps set in advance?

Written 2026-12-24, before any score of this pilot. Same 24 development weeks, both kinds of cap, score limited to 1.

**Why.** Pilots 4 and 5 compared rules inside our framework, and they tie. This pilot compares the framework with what Paper 2 used, and measures how much could still be gained.

| Arm | Meaning |
|---|---|
| `p2_*` | Paper 2's scheduler, decided once: plain forecast, cap cuts 0.9, 0.8, 0.5, 0.2, split-conformal margin |
| `open_scen`, `open_chance` | Our candidates and error paths, decided once |
| `loop_scen`, `loop_chance` | The same, updated hourly (rows from pilot 4) |
| `full` | Chance constraint at 10%, hourly updates, extra schedules from random error paths |
| `perfect` | Hourly planner given the true carbon values: an upper reference, not a method |

The 10% level is the best one of pilot 4's new weeks with advance caps. It is fixed here and not chosen again.

**Pass rules**, advance caps, weeks as the unit, 95% bootstrap interval:
- F1: `full` minus the best `p2_*` arm (chosen on the same weeks) is -0.03 or lower with the interval below 0 on the new weeks, and the interval is below 0 on the repeat weeks.
- F2: error paths help: `open_chance` minus the best `p2_*` arm has its interval below 0.
- F3: hourly updates help: `loop_chance` minus `open_chance` has its interval below 0.

**Reading.** If F1 passes, the claim is about the combination, tested part by part, with no claim that the rule itself is new. If F1 fails, Paper 3 as a method paper stops, and the finding about caps computed after the fact becomes the main candidate. The share of the gap closed is reported as (best `p2` - `full`) / (best `p2` - `perfect`).

## Outcome, 2026-12-24: F1, F2 and F3 all passed for advance caps
350,784 rows in the comparison, no duplicates, same number of rows per arm. Report: `pilot6_results/report6.txt`. The code reproduced a sample of the pilot 4 and Paper 2 rows exactly. Score: lower is better.

| Advance caps | New weeks | Repeat weeks |
|---|---|---|
| Paper 2, best setting on these weeks | 0.5510 (`p2_cut0.8`) | 0.4786 (`p2_margin`) |
| Best simple rule, updated hourly (`loop_cut0.9`) | 0.4637 | 0.4003 |
| **`full`** | **0.4306** | **0.3645** |
| Perfect information (reference) | 0.3844 | 0.2624 |
| F1 `full` - best Paper 2 | -0.1204 [-0.1602, -0.0876], 12/0 weeks | -0.1140 [-0.1428, -0.0820], 11/1 weeks |
| F2 `open_chance` - best Paper 2 | -0.0331 [-0.0528, -0.0162] | -0.0233 [-0.0408, -0.0057] |
| F3 `loop_chance` - `open_chance` | -0.0759 [-0.1118, -0.0469] | -0.0845 [-0.1151, -0.0551] |
| `full` - `loop_chance` (extra schedules) | -0.0113 [-0.0170, -0.0061] | -0.0063 [-0.0114, -0.0018] |
| Post hoc: `full` - `loop_cut0.9` | -0.0331 [-0.0480, -0.0188], 11/1 weeks | -0.0358 [-0.0558, -0.0172], 11/1 weeks |
| Workflows better than the best Paper 2 arm / than `loop_cut0.9` | 29 of 29 / 29 of 29 | 29 of 29 / 29 of 29 |
| Share of the gap to perfect information closed | 72% | 53% |

**Limits**
- Most of the gain comes from updating every hour, a known idea. Error paths and extra schedules add about 0.035 on top of the best simple hourly rule. That comparison (`p3_ladder6.py`) was not in the plan.
- Development weeks, used several times. The 10% risk level was picked on the new weeks. This is not confirmation.
- "Paper 2" here means its scheduler with the Ridge forecast and the settings listed, not every forecaster in Paper 2.
- The published rivals tested are adaptations inside our framework, not the authors' code.
- `perfect` is the same planner given true values. It is not a proven optimum.

**Correction.** After pilot 4 we wrote that large gains shrink with advance caps. That holds for the choice of rule within the framework. It does not hold for the framework against Paper 2: 0.12 and 0.11 with advance caps, 0.16 and 0.18 with hindsight caps.
