# Paper 3, pilot 13: schedules from a minimum cut, with a proven bound

Written 2026-12-25, before any code for it was run. Locked-test rows are being computed but have not been scored or read.

**Reason.** Every plan so far is a list schedule without waiting between tasks. Pilot 12 showed that better control of the price has little left to give (7 to 8%). What the schedules themselves lose has never been measured, because there was no lower bound.

**Idea.** Under a carbon cap, all tasks of a workflow are tied together. Under a carbon *price*, the cost of a plan is the finish time plus a sum over tasks. Tasks take seconds to minutes and carbon intensity changes hourly, so the decision is mainly the hour of each task.
1. Give each machine and hour a capacity price (Lagrange multiplier). Each task then has a cost per hour, and tasks are linked only by precedence and by the finish time.
2. That relaxed problem is a minimum cut (known for project scheduling: Moehring, Schulz, Stork, Uetz, Management Science 2003). It is solved exactly.
3. The cut value minus the capacity prices is a **lower bound** on finish time + price x emissions for *any* schedule of the model.
4. The hours chosen by the cut are turned into a real schedule by list scheduling. Capacity prices are updated and the steps repeat.

**Possibly new** (to be checked in the literature): this for carbon-aware workflow scheduling, with a certified gap, and re-solved hourly under a price that comes from a budget shared by many workflows. The cut itself is not new.

**Step 1, how much can be gained?** 2024 replay starts only, both regions, plan made once at submission, prices 0.031, 0.098 and 0.31 h/g.
- Gap between today's candidate schedules, the new ones, annealing (pilot 10 moves, 20,000 of them) and the bound; planned with the forecast and with the true values.
- **Dropped if** the new schedules lower planned finish time + price x emissions by less than 3% on average against today's candidates.

**Step 2** (rules to be written after step 1 and before any 2025 score): hourly re-planning on 2024, then 2025.

**Note on the start limit.** The rule "the first task starts within the allowed delay" is unchanged. Plans may pause between tasks, which today's candidates cannot do although nothing forbids it; our versions of CWM and CaWoSched already can. If the gain comes from pausing, the per-workflow rules must be given the same schedules before any claim against them.

## Step 1b: does it survive forecast error and hourly planning? (rules written 2026-12-25, before the run)

So far only smoke tests were run, on the smallest workflows of a few 2024 starts. Plans made once: 5 to 8% lower planned cost than today's candidates; bound 13 to 27% below the best plan; no plan below its bound.

**Run.** 2024 replay, every second start (24 German, 22 US), 29 workflows, 3 delays, prices 0.026, 0.083 and 0.26 h/g (levels 10, 13, 16), hourly planning with the forecast, the same prices for all arms.

| Arm | Meaning |
|---|---|
| `list` | the pilot 11 planner |
| `cut0_ann10` | plus 10,000 annealing moves an hour |
| `cut8_ann0` | plus 8 cut iterations an hour |
| `cut8_ann10` | both |
| `cut0_ann40` | annealing alone with four times the moves: does the cut add anything that more annealing does not? |

**Measure.** Realised finish time + price x realised emissions. At a fixed price this is the planner's own goal, so a lower value at every price means a better trade-off curve.

**Rules.**
- A1, keep the new schedules at all: the best arm lowers the measure against `list`, averaged over prices, by at least 10% of `list`'s mean finish time, in both regions.
- A2, claim the cut as part of the method: `cut8_ann10` is lower than `cut0_ann40` on average over prices and regions, 95% interval over starts below 0. Otherwise the cut is used and claimed only for the lower bound.
- The arm with the lowest mean over prices and regions is frozen. Nothing from 2025 is used.

## Program error found and fixed (2026-12-25, 05:00), before any decision

A validity check stopped 2 of the first 28 finished parts. Cause: a plan made while the workflow was waiting was kept after the start, and could later replace the running plan, as if tasks that had already run had not. This gave the new arms an unfair option when a start delay is allowed. `list` and all cases without delay were not affected.
- Fixed. Every hourly plan is now checked: valid, and no started task changed. 221 random small workflows ran without a problem (3 of 192 failed before).
- All results of the first run are void. They are kept in `kaggle_run13_INVALID_stale_plan_bug` for the record. A partial look at them (22 of 80 files) had shown gains for all new arms; the largest were in the cases without delay. The rules above were written before that look and stay the same.
- The locked-test programs do not contain this code.

**Change to the rerun (2026-12-25, 04:52, before any valid result).** Computing time is short, because the shared accounts are full. The arm `cut0_ann40` takes more than half of it and serves only rule A2. It is left out, and **A2 counts as not passed**: the paper will not claim that the cut finds better schedules than annealing alone. The cut may be claimed for the lower bound. A1 and the choice of the arm with the lowest mean stay.

## Step 2 rules (written 2026-12-25, 05:00, before any valid result of step 1b)

`pooled+` = the arm frozen in step 1b, run at price levels 8 to 17, with the price steered by `guided` exactly as frozen in pilot 11 (window 14 days, weight 12, reserve 1%). The guide for last year was computed with the old schedules. It is multiplied, per price level, by the ratio of planned emissions, new to old schedules, measured on the 2024 replay (every fourth start). Nothing else is tuned.

`cap_H+` = cap per workflow, 0.5, 0.6 or 0.7 of the planned emissions of running at once, at most 10% risk, **with the same schedule search**: it runs at four prices every hour, and the plan with the shortest finish among those within the risk limit is taken.

Scored once on January to June 2025, all starts, German and US. The target of `pooled+` is what the compared rule really emitted. Weekly difference = finish time plus hindsight price x emissions.

| Rule | Against | Passes if, in both regions |
|---|---|---|
| B1 | `cap_H+` | mean finish at least 10% shorter over the three shares; 95% interval below 0 at each; emissions at most 101% of the target at each |
| B2 | `guided` with the old schedules, at the targets of B1 and B3 | 95% interval of the mean weekly difference below 0 |
| B3 | our versions of CWM (`cwm_1.0`), of CaWoSched (best setting on 2025), of Paper 2 (`p2_cut0.2`), and `full`, each at its own emissions, cap levels 5, 10, 15% | as B1, for each of the four |

B1 is the main one. If B1 fails, there is no claim that a shared budget beats caps with equal schedules. Whatever the result: share of workflows that finish later than under their own cap, and results by delay.

If B1 and B2 pass, `pooled+` enters the locked test as Part X with the same three rules, added before any test score is seen.

### Changes to step 2 before any of its results (2026-12-25, 05:07)

The scoring script `p3_pool13.py` was tried with the old schedules in the place of the new ones (`pilot13_results/dry_*.txt`). This used only 2025 rows that were already scored in pilots 9 and 11. Findings and changes:
- **B2 was unfair to the old schedules.** The new arm was limited to price levels 8 to 17, `guided` to 0 to 28. The limit alone made the old schedules look 0.4 to 0.6 h better than themselves, because very high prices in single groups are costly. Now both sides use the same levels. The dry run then gives a difference of exactly 0.
- **Levels 8 to 20 instead of 8 to 17**, so that strict targets can be reached. The full-range `guided` stays in the output for information.
- **B2, wording made exact.** The weekly difference is averaged over the 15 targets of B1 and B3 (3 + 4 x 3); its interval must be below 0. Each target is also printed.
- **"CaWoSched, best setting on 2025"** = the setting with the lowest score in pilot 9b: `cawo_0.9` German, `cawo_0.5` US.
- **Expected weak point, stated in advance.** With the old schedules, strict US targets (`p2_cut0.2`, `full`: 42 to 44% of running at once) are exceeded by 1 to 3%, so these two parts of B3 may fail in the US because of the frozen price control, not the schedules. The control is not changed for this.
- The step 1b runs were also started on uiu (05:00), because no Kaggle account had a free slot. Same program, same shards.

**Label corrected (2026-12-25, 05:08).** Levels 10, 13 and 16 are 0.031, 0.098 and 0.307 h/g, not 0.026, 0.083 and 0.26 as written above. All programs use the same price list; only the labels were wrong.

## Step 1b outcome (2026-12-25, 06:05): A1 passed; `cut8_ann10` frozen

2024 replay, 24 German and 22 US starts, 40 of 40 files, checksums right. Report: `pilot13_results/step1b.txt`. Finish time + price x emissions against today's planner `list`:

| | German | US |
|---|---|---|
| Mean change over the three prices | -2.44 h (63% of `list`'s mean finish time) | -1.13 h (30%) |
| at 0.031 / 0.098 / 0.307 h per g | -0.21 / -0.92 / -6.20 h | -0.09 / -0.25 / -3.04 h |
| Starts better / worse | 23 / 1 | 22 / 0 |

- **A1 (at least 10% in both regions): passed.** The gain grows with the price, because `list` cannot build schedules with very low emissions. It is largest without start delay: the new schedules pause between tasks.
- **A2: not passed, as fixed before the run** (the arm it needs was not run). With the same 10,000 annealing moves the cut adds 0.083 h [0.054, 0.116], but it also takes about 1.8 times as long. The paper must not say that the cut finds better schedules than annealing given the same time.
- Lowest mean: `cut8_ann10`. Frozen for step 2.
- Gap between the plan at submission and its proven bound: 36% / 22% / 18% of the bound (German), 41% / 27% / 20% (US). The bound is far from tight at low prices.
- **Not bit-identical between machines.** 12 of 2,520 German rows differ between uiu and Kaggle, only in the annealing arms: a rounding difference in the last digit can change the random search. Mean effect 0.001 h, both signs. All 3,456 US rows are identical.

## Step 2 outcome (2026-12-25, scored once at 15:42): B1 and B3 passed, **B2 failed** in both regions

224 of 224 files, checksums and exit codes right. Samples on `uiu`: 2,729 of 2,730 rows equal. Reports: `pilot13_results/step2_de.txt`, `step2_us.txt`. January to June 2025, 50 German and 47 US starts.

| Rule | German | US |
|---|---|---|
| **B1**, against `cap_H+` (same schedule search) | **pass**: 69.8% shorter finish, emitted at most 100.07% of target | **pass**: 35.1%, 98.9% |
| **B2**, new against old schedules (h, 15 targets) | **fail**: -0.259 [-0.706, +0.191], 15 of 15 targets better | **fail**: -0.088 [-0.238, +0.067], 14 of 15 |
| B3 against `cwm_1.0` | pass: 55.6%, 98.99% | pass: 40.4%, 98.9% |
| B3 against CaWoSched (`cawo_0.9` / `cawo_0.5`) | pass: 73.0%, 98.98% | pass: 62.5%, 98.9% |
| B3 against `p2_cut0.2` | pass: 47.3%, 99.1% | pass: 36.4%, 99.96% |
| B3 against `full` | pass: 27.5%, 99.1% | pass: 22.7%, 99.8% |

**What follows**
- A shared budget beats caps per workflow also when both use the same, better schedules. This was the main rule.
- **We may not claim that the new schedules improve the shared budget.** The gain at a fixed price (step 1b) is there, but in the stream with a price found online it is too uneven from week to week.
- With the new schedules the budget is kept at every target. With the old ones it was exceeded by up to 1.8% (German) and 2.8% (US) in the same comparison. This was not a rule by itself; it may be reported as an observation.
- **By the rule fixed in advance, `pooled+` does not enter the locked test (Part X dropped).** Its test rows were already computed, and stay unread.

**Must be said with B1.** The better search meets many caps that the old one could not meet, by waiting very long. German `cap_H+` at 0.5 finishes after 17.9 h on average. Part of the large difference is the price of really keeping such caps. 20 to 22% (German) and 37 to 42% (US) of the workflows still finish later than under their own cap. Without start delay, `p2_cut0.2` and `full` finish earlier than the shared budget in both regions (for example `full`, US: 4.2 against 5.9 h), and `cwm_1.0` and CaWoSched are about level with it (shared budget 0.4 h earlier to 0.2 h later). The gain comes from workflows that may wait 6 or 24 h.
