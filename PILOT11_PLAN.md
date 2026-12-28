# Paper 3, pilot 11: one carbon budget for a stream of workflows

Written 2026-12-25, before any code for it was run. The locked test data stay unfetched until this pilot is decided, because they can be used only once.

**Question.** Is it better to give a carbon budget to the whole stream of workflows than a cap to each workflow?

**Why it could be.**
1. For a fixed total of emissions, the total time is lowest when every workflow trades time for carbon at the same price (standard Lagrangian argument, for the choices the planner can make). Separate caps force different prices on different workflows.
2. A cap per workflow needs a safety margin for that workflow's forecast error. Over many workflows, errors partly cancel, so the stream needs less margin.

**Method (`price`).** Each workflow is planned hourly, as before, but minimises finish time (h) plus price times expected emissions (g). Candidates: every allowed start hour, 12 machine-choice weights, no cap. After each group of submissions the price is set again, so that expected emissions of the remaining stream match the remaining budget. The expected emissions at each price come from the plans of past submissions only.

**Compared with, at equal total emissions**
| Arm | Meaning |
|---|---|
| `full` | frozen planner, cap per workflow |
| `cap_T` | same candidates as `price`; shortest finish that misses the cap on at most 10% of error paths, hourly. The strongest per-workflow rule we can build |
| `cap_T0` | as `cap_T`, but the cap is checked on the mean path only: separates risk margin from pricing |
| `fixed` | best single price chosen with hindsight: a reference, not a method |

**Step 1, 2024 data** (replay, 48 German and 44 US starts, 29 workflows each). Budget = what the comparator emitted. If `fixed` saves less than 10% of mean finish time against `cap_T` at equal emissions, mean over both regions and cap levels 5, 10 and 15%, the idea is dropped.

**Step 2, January to June 2025**, both regions, settings frozen after step 1, price learned online from 2024 plans:
- N1: total emissions at most 101% of the budget at every cap level.
- N2: mean finish time at least 10% below `cap_T`. Weeks as the unit; difference in time plus hindsight price times difference in emissions has its 95% interval below 0.
- N3: the same against `full`.

**Prior work.** Long-term carbon budgets with virtual queues exist for data centers; dual prices for budgets are standard in online allocation (Balseiro, Lu, Mirrokni); GAR (arXiv 2605.11603) prices a carbon budget for routing LLM requests. Not found so far: this for workflows with precedence, hourly re-planning and uncertain forecasts, or a measurement of the cost of per-workflow caps.

**Limit to state.** Workflows do not compete for machines here; each has its own six, as in all pilots.

## Step 1 result (2026-12-25, 2024 data): passed, but the comparison is not yet fair enough

At equal emissions the best single price saves 45.6% of mean finish time against `cap_T` (German 48.6, 49.6, 48.5%; US 43.6, 42.5, 41.0% at cap levels 5, 10, 15%). Against `full` it saves 33 to 35% (German) and 29% (US). `full` is therefore the stronger comparator. Report: `kaggle_run11/step1.txt`.

**Doubt.** Our caps lie close to the lowest possible emissions for the allowed delay. With 24 h of delay they force long waits (cap_T 12.0 h against 4.5 h). The gain may come from this way of setting caps.

**Step 1b, added before any 2025 score.** Two better ways of setting caps, on the same 2024 data:
- `cap_H`: cap = a fixed share of the emissions of running at once at full speed, share 0.35 to 1. Common practice: "x% less than today".
- `cap_P`: cap = planned emissions at a common price. The best split of the budget we can think of; what is left is the value of pooling the forecast risk. Checked with a 10% risk limit (`cap_P`) and on the mean path (`cap_P0`).

**Added rule for step 2.** N4: mean finish time of `price` at least 10% below `cap_H` at equal emissions, interval below 0, at the three shares whose emissions are closest to those of `full` at cap levels 5, 10 and 15%, chosen on 2024 data. `cap_P` is reported whatever the result.

**Online price, fixed now.** 87 submissions at a time (29 workflows, 3 delays). For every price on the grid, the expected emissions per submission are the mean of the plans made so far, times the ratio of emitted to planned emissions of finished submissions (started at least 96 h before). The price is set where this, times the number of submissions left, equals the budget left. The 2025 run starts from the 2024 plans. One setting is tuned on 2024: how many past groups to average (8, 16 or all).

## Step 1b results (2026-12-25, 2024 data): `kaggle_run11b/step1b.txt`, `tune11.txt`, `tune11b.txt`

- Fairer caps do not remove the gain. Best single price against `cap_P` (budget split at a common price, 10% risk limit): 26 to 41% shorter finish (German), 16 to 32% (US), price levels 8 to 12. Without the risk margin (`cap_P0`): 10 to 13% and 5 to 8%. Most of the gain is therefore the safety margin that separate caps need.
- **First online price failed**: budget exceeded by up to 21% on the German stream, because emissions rise from summer to winter.
- **Second version**, a target relative to running everything at once (`p3_pooled.py`), follows the season, but reacts to recent weeks: at equal emissions about 10% faster than the per-workflow rules on average, up to 8% over target at the tightest German levels, and 30% slower than the price known with hindsight.

**Third version, `guided`** (tuned on 2024 only): at each group the price is solved again for the whole remaining period. Future groups are represented by last year's plans within a window of days around the same date, scaled by what has been seen so far this year. Number and dates of the groups are assumed known. Last year's plans use error paths from the second half of 2024; these are later than the plans, which matters only for this guide, not for any score.

**Target used in all comparisons:** the pooled planner is given exactly the emissions that the per-workflow rule really emitted (as a share of running everything at once). N1 is measured against this target.

## Tuning result for `guided`, and frozen settings (2026-12-25, before any 2025 row of this pilot was computed)

2024 data, 18 targets (`kaggle_run11b/tune11c.txt`): finish time 0.78 of the per-workflow rules on average at the same emission target, 1.06 of the hindsight price; emissions 98.4 to 101.1% of the target. **No setting kept every target within 1%**; the one with the smallest worst case is frozen: window 14 days, weight 12, reserve 1%.

**Step 2 rules, final.** January to June 2025, German and US, all usable starts. Changes against the first text, made before any 2025 score: `guided` replaces the first online price; for N4 the shares are 0.5, 0.6 and 0.7, because no share reaches emissions as low as those of `full`.
- N1: emissions at most 101% of the target at every level of N2 to N4.
- N2 against `cap_T` (levels 5, 10, 15%), N3 against `full` (same levels), N4 against `cap_H` (shares 0.5, 0.6, 0.7): saving in mean finish time, averaged over the three levels, at least 10%; and at every level the weekly difference, time plus hindsight price times emissions, has its 95% interval below 0.
- `cap_P` at price levels 10 and 12 is reported, not a rule.

**Kept as the main contribution only if N1 to N4 pass in both regions.** If N1 fails but the rest passes, it is reported as a price policy that does not keep a hard budget. Nothing is tuned on 2025.

## Step 2 outcome (2026-12-25): FAILED as main contribution (N1 and N3), N2 and N4 passed

Scored once, January to June 2025. Reports: `kaggle_run11c/step2_de.txt`, `step2_us.txt`. Frozen files unchanged.

| Rule | German | US |
|---|---|---|
| N1, emitted at most 101% of target | **fail**, worst 101.06% | **fail**, worst 101.99% |
| N2, against `cap_T` | pass, 42.7% shorter finish | pass, 27.7% |
| N3, against `full` | **fail**: 15.1% shorter, interval reaches 0 at two of three levels | **fail**: 17.3% shorter, same |
| N4, against `cap_H` (common practice) | pass, 50.2% | pass, 17.0% |
| `cap_P`, best split of the budget (no rule) | 32.0 and 31.3% | 12.8 and 15.4% |
| `cap_P0`, same without risk margin (no rule) | 4.7 and 2.4% | 4.2 and -14.6% |

- Where it fails: targets close to the lowest reachable emissions (the levels that `full` reaches, 0.43 to 0.49 of running at once). Little is left to trade there, and small errors in the price cost a lot. In the US all other levels stay within 100.3% of the target.
- The gain comes from not needing a risk margin per workflow. Against caps without a margin it is small or absent.
- 17 to 41% of workflows finish later than under their own cap.
- No setting is changed on the basis of these numbers.
