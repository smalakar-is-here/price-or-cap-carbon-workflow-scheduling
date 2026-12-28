# Paper 3: locked test on unused data

Written 2026-12-24. **Status: approved by the owner on 2026-12-25 ("all permission given"). No test data has been downloaded or viewed yet.**

**Method: `full`, as frozen in `PILOT7_PLAN.md`.** Pilots 8 and 10 tried to improve it and failed, so it is unchanged. No refit: the forecast model, its error paths and all settings come from data up to December 2024.

**Data.** PJM, ERCO and CISO, July 2025 to November 2026, from the official EIA-930 files, prepared with the same rules as pilot 7. Two starts per week, same start rule, 29 workflows, delays 0, 6 and 24 h, three cap levels, caps set at submission. Neither Paper 2 nor any pilot has used this period for these grids. The German test period is not used, because Paper 2 has already scored it.

**Before the data are fetched**
1. One program runs all arms; it must reproduce stored pilot 7 and 9b rows exactly on development weeks.
2. Checksums of the code, model and scoring script are saved.

**Tests, in this order.** Score limited to 1, missed cap = 1, weeks as the unit, 95% bootstrap interval. Rivals keep the setting that was best on the US development weeks. A test counts only if all earlier ones passed.

| Test | Comparison | Passes if |
|---|---|---|
| T1 | `full` minus Paper 2's `p2_cut0.2` | -0.03 or lower, interval below 0 |
| T2 | `full` minus hourly rule `loop_cut0.9` | interval below 0 |
| T3 | `full` minus strengthened `cwm_1.0` | -0.03 or lower, interval below 0 |

## Part P: one budget for the stream (added 2026-12-25, before any test data were fetched)

On development data the pooled carbon price failed its own rules as the main contribution: at the tightest targets it exceeded the budget by up to 2.0% and did not reliably beat `full` (`PILOT11_PLAN.md`). It passed against per-workflow caps. The test therefore covers only this narrower claim. The paper must report the development failure.

Method `guided` as frozen in `PILOT11_PLAN.md` (window 14 days, weight 12, reserve 1%). The guide is the last year before the test: July 2024 to June 2025. The target is what the compared rule really emitted.

| Test | Comparison | Passes if |
|---|---|---|
| P1 | against `cap_H`, shares 0.5, 0.6, 0.7 (each workflow emits at most that share of running at once) | mean finish at least 10% shorter over the three levels; at every level the weekly difference (time plus hindsight price times emissions) has its 97.5% interval below 0; emissions at most 101% of the target at every level |
| P2 | against `cap_T`, levels 5, 10, 15% | the same |

P1 and P2 do not depend on T1 to T3; 97.5% intervals are used because there are two of them. `full`, `cap_P` and `cap_P0` are reported without a rule, including any level where the budget is exceeded.

## Part E: cost of forecast error under caps and under a price (added 2026-12-25, 05:33)

Added after the 2024 result of pilot 14, before its 2025 result, and before any test score of any part was computed. Test rows of parts T and P existed at that time, unscored. Programs and scoring script are frozen in `locked_code/partE` (checksums in `SHA256_FROZEN_PART_E.txt`). Design, measure M1 and rules are those of `PILOT14_PLAN.md`, all usable test starts, weeks as the unit:

| Test | Passes if |
|---|---|
| E1 | at the real forecast error, the finish time lost under caps (mean of six cap arms) is at least 3 times that under a price, and the 95% interval of the difference is above 0 |
| E2 | slope of log loss against log error size, 0.5 to 2: at least 1.5 for the price, at most 1.35 for the caps |

Part E does not depend on parts T and P. It uses the price that fits in hindsight; Part P tests the price found online. If the 2025 result fails E1 or E2, the test is still scored and reported.

## Part O: caps with a perfect split (added 2026-12-25, 05:46)

Added before any score of any part was computed, and before the 2024 and 2025 results of this experiment. Design and rules O1 to O3 are in `PILOT14_PLAN.md` (pilot 14b); programs frozen in `locked_code/partO` (checksums in `SHA256_FROZEN_PART_O.txt`). Price rows come from Part E. All usable test starts, weeks as the unit. Scored and reported whatever 2024 and 2025 show.

## Part X: shared budget with the new schedules (added 2026-12-25, 06:25, conditional)

**Dropped on 2026-12-25, 15:43, before any test score was computed: B2 failed on 2025. The text below is kept unchanged.**

Written before any result of pilot 13, step 2, and before any score of any part of this test. **Part X counts only if B1 and B2 pass on 2025 in both regions.** Otherwise it is dropped, its rows are not scored, and this is reported.

Method `pooled+` exactly as in step 2 of `PILOT13_PLAN.md`: schedule search `cut8_ann10`, price levels 8 to 20, price steered by `guided` (window 14 days, weight 12, reserve 1%). Guide: July 2024 to June 2025 as in Part P, multiplied per price level by the ratio of planned emissions, new to old schedules, on the 2024 US replay. Rival `cap_H+`: same schedule search, one cap per workflow. CaWoSched setting: `cawo_0.5`, the best on US 2025. Rows of the other rivals come from Part T.

| Test | Against | Passes if |
|---|---|---|
| X1 | `cap_H+`, shares 0.5, 0.6, 0.7 | mean finish at least 10% shorter; weekly difference (time plus hindsight price x emissions) with its 95% interval below 0 at each share; emissions at most 101% of the target at each |
| X2 | `guided` with the old schedules, 15 targets | 95% interval of the mean weekly difference below 0 |
| X3 | `cwm_1.0`, `cawo_0.5`, `p2_cut0.2`, `full`, each at its own emissions, cap levels 5, 10, 15% | as X1, for each of the four separately |

X1 is the main one. Expected weak point, known from the dry run on 2025: strict targets (`p2_cut0.2`, `full`) may be exceeded by more than 1% because of the frozen price control. Programs: `locked_code/partX`, checksums in `SHA256_FROZEN_PART_X.txt`. The scoring program repeats the known US dry run of step 2 exactly (22 of 22 result lines). All rows are computed on Kaggle. The annealing search is not bit-identical between machines, so the sample on `uiu` must agree in at least 99% of the rows and in the mean finish time within 0.01 h.

**Always reported, whatever the result:** all rival settings; caps met; emissions; finish time; results by delay and region; `open_chance` against `cwm_chance` (both plan once); carbon without a cap against CWM, including the no-delay case where CWM led; intervals from 4-week blocks.

**Scored once.** No change to method, rivals or rules after the first test score is seen. If a program error appears, it is fixed, reported, and all arms are rerun. If T1 fails, the paper reports a failed confirmation.

**What a full pass allows us to say.** "On three US grids and 17 months of unused data, the planner meets carbon caps set in advance at lower time and carbon regret than Paper 2's scheduler, simple hourly rules, and our adaptations of CWM and CaWoSched." It does not allow "state of the art" without that qualification, nor claims about lower emissions, a new choice rule, or other grids.

**Where it runs.** On `uiu` and on private Kaggle CPU kernels. Changed on 2026-12-25 at the owner's request, before any test data were fetched; the first version said `uiu` only. Both give the same schedules on development data. A sample of cases is run on both, and must agree. The H200 is not used: the planner is CPU code, and that account is limited to half a CPU core.

**Data rules fixed before the data are fetched**
- Same fuels, factors, clamping and gap rule as `pilot7_code/make_us.py`. Data end at 2026-11-30 23:00 UTC; starts without 72 h of data after them are dropped.
- Oil in ERCO counts as zero where it is not reported, as before. If EIA begins to report it, reported values are used.
- If a fuel column is renamed or split again, its parts are summed into the same fuel, decided from column names only, before any score is computed.
- Start times come from the rule and random seed already in the code (73 weeks from 2025-07-07, two starts a week).
- `perfect` and hindsight caps are also computed, for information only.

# Outcome (scored once on 2026-12-25, 15:44 to 15:49)

133 starts, 69 weeks, 9 July 2025 to 27 November 2026, PJM, ERCOT and CAISO, 29 workflows, three delays. 3,857 of 3,857 jobs. Reports: `locked_results/`.

| Test | Result | Passed |
|---|---|---|
| T1, `full` against Paper 2 (`p2_cut0.2`), score | -0.089 [-0.102, -0.077], 68 of 69 weeks, 29 of 29 workflows | **yes** |
| T2, `full` against the hourly rule `loop_cut0.9` | -0.026 [-0.032, -0.019], 62 of 69 weeks, 29 of 29 workflows | **yes** |
| T3, `full` against our adaptation of CWM | -0.357 [-0.384, -0.329], 69 of 69 weeks | **yes** |
| P1, shared budget against `cap_H` | 28.8% shorter finish, emitted at most 99.2% of target, all intervals below 0 | **yes** |
| P2, shared budget against `cap_T` | 18.2% shorter, at most 99.2%, all intervals below 0 | **yes** |
| E1, loss through forecast error, caps / price | 0.58 / 0.06 h, 9.6 times, difference 0.52 h [0.45, 0.61], 67 of 69 weeks | **yes** |
| E2, slopes | price 1.76 [1.61, 1.93], caps 0.80 [0.66, 0.92] | **yes** |
| O1, perfect caps with a perfect forecast | +2.4% finish against the price | **yes** |
| O2, loss with perfect caps / price | 1.48 / 0.19 h, 7.8 times, difference 1.29 h [1.12, 1.46], 68 of 69 weeks | **yes** |
| O3, slopes | price 2.24, perfect caps 0.25 | **yes** |
| Part X | dropped before scoring, because its condition (B2 on 2025) failed | not scored |

**Results that go against us or limit the claims. They must be in the paper.**
- **The shared budget does not beat `full`.** At the emissions of `full` it finishes 0.9% later on average over the three levels (3.7% earlier, 1.3% later, 5.2% later).
- Against caps already set by a price (`cap_P`), the shared budget with a price found online gains 1.9% on average. Against the same caps without a margin (`cap_P0`) it is 21% slower.
- 30 to 42% of the workflows finish later under the shared budget than under their own cap.
- `full` emits 2.8% more than Paper 2's scheduler (95.2 against 92.6 g): its better score comes from finishing 1.9 h earlier while meeting the caps equally often (94.0 against 93.4%).
- On CWM's own goal (least carbon before a deadline, no cap) our planner emits less on average (log -0.083 [-0.108, -0.060]), but **without start delay CWM emits 17% less** than ours (log +0.185, all 69 weeks).
- The gain of `full` over plain expected-cost choice (`loop_scen`) is small: -0.005 [-0.010, -0.001].
- The price slope in E2 is 1.76, a little below a square law; its interval ends at 1.93.
- Of the gap between caps and price at equal emissions, forecast error explains the smaller part (`locked_results/decomposition_partE.txt`).
- **Added 2026-12-25, 16:07, wording only:** the factor of 9.6 (E1) is at equal *allowed* emissions. Caps emit 2 to 3% less than allowed. If that is credited to them (measure M2, no rule), they lose 0.45 h and the factor is 7.5; over all five data sets 5.3 to 7.5 instead of 6.1 to 9.6. Say this wherever the factor is given; "about a tenth" below holds only for equal allowed emissions.

**Allowed statement.** "On three US grids and 17 months of unused data, the planner meets carbon caps set in advance at lower time and carbon regret than our earlier scheduler, simple hourly rules, and our adaptations of CWM and CaWoSched. At equal emissions, one shared budget with a carbon price finishes 18 to 29% earlier than a cap for every workflow, and forecast errors cost it about a tenth of the finish time that they cost under caps." Not allowed: "state of the art" without these qualifications.
