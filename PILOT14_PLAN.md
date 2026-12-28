# Paper 3, pilot 14: what does a forecast error cost under a cap, and under a price?

Written 2026-12-25, before the code was run. Seen before writing: five 2024 starts, where a perfect forecast improved finish time + price x emissions by 0.1 to 2.2% (`list` planner of pilot 11). Nothing was seen for caps in this form. The locked test is still unscored.

**Hypothesis.** The cost of forecast error grows in proportion to the error under a per-workflow cap, and roughly with its square under a carbon price.

**Why.** Let a plan x have finish time T(x) and energy a(x) by hour and area, c the true carbon intensity, e the forecast error.
1. *Price.* The plan chosen with the forecast is best for c + e. So its extra cost against the best plan x* is at most price x (a(x*) - a(chosen)) . e. A small error changes the plan little, so both factors shrink together: second order.
2. *Cap.* To meet the cap with 90% certainty, planned emissions must stay a margin m = z x sd(a . e) below the cap. If F(B) is the shortest finish time at cap B, and F is convex, then F(B - m) - F(B) >= (marginal carbon price at B) x m: first order.
3. *Shared budget.* The margin of a sum of n workflows is z x sd of the sum. Per workflow it falls with 1/sqrt(n) for independent errors and not below sqrt(correlation) times the single margin.

This is the setting of Weitzman, "Prices vs. Quantities" (1974), carried over to scheduling. The economics is known. The parts to be shown are the statement for workflow plans, and its size on real grids.

**Test.** The forecast error is scaled by s = 0, 0.25, 0.5, 1, 1.5, 2: forecast = truth + s x (real forecast - truth), at every hour of re-planning, and the error paths of the planner are scaled the same way. s = 1 is the real forecast, s = 0 perfect knowledge. Planner and candidates are the same for all arms (pilot 11).

| Arm | Setting |
|---|---|
| `price` | levels 10, 13, 16 (0.026, 0.083, 0.26 h/g) |
| `cap_H` | 0.5, 0.6, 0.7 of the planned emissions of running at once, at most 10% risk |
| `cap_T` | cap levels 5, 10, 15%, at most 10% risk |

Caps come from the real forecast at submission and stay the same for all s.

**Measure.** Loss(s) = finish time + price x emissions at s, minus the same at s = 0, mean over cases, in hours per workflow. For a cap arm the price is the one at which the `price` planner emits, over the same stream and with perfect knowledge, what the cap arm emits at s = 0. Missed caps are reported.

**Rules, for 2024 (every second start), then January to June 2025 (all starts), then the locked test:**
- E1: at s = 1 the loss under caps (mean of the six arms) is at least 3 times the loss under a price (mean of the three levels), and the 95% interval over weeks of the difference is above 0. In every region.
- E2: slope of log loss against log s, for s = 0.5 to 2: at least 1.5 for `price` and at most 1.35 for the caps. In every region.

If E1 fails, the idea is dropped. If only E2 fails, the paper reports the sizes and not the "second order" statement.

## Correction (2026-12-25, 04:25; the first run was stopped and its output deleted without being read)

The measure above is wrong for the hypothesis. It adds price x emissions, so a capped plan is credited for the emissions its margin saves. At the marginal price this credit equals the first-order cost of the margin, so the two cancel, and what is left is second order for caps as well.

**Main measure, M1: finish time at the same allowed emissions.** Allowed emissions of a cap arm = what it emits at s = 0, when nothing is uncertain.
- Caps: loss(s) = mean finish at s minus mean finish at s = 0.
- Price: loss(s) = finish time on the trade-off curve of the `price` planner at error size s, at the same total emissions, minus the same on its curve at s = 0. The curve comes from price levels 4 to 22, computed for every s, linear between levels.

**Second measure, M2: finish time + price x emissions, as written above**, for the caps, against the same for the price. It answers a different question: how much worse are caps at the emissions that were really emitted? Reported without a rule.

E1 and E2 stay as they are, now on M1. The `price` arm is evaluated at the allowed emissions of each of the six cap arms, and averaged.

**What M1 leaves out.** The price planner needs the right price. M1 uses the price that fits in hindsight. The cost of finding it online is measured separately (pilots 11 and 12: 7 to 8% of finish time, overspending up to 1 to 2%) and must be stated with any result.

**Label corrected (2026-12-25, 05:08).** Levels 10, 13 and 16 are 0.031, 0.098 and 0.307 h/g, not 0.026, 0.083 and 0.26 as written above. All programs use the same price list; only the labels were wrong.

## Outcome on 2024 (2026-12-25, 05:32): E1 and E2 passed in both regions

July to December 2024, every second start (24 German, 22 US), run on Kaggle, 40 of 40 files, all exit codes 0. Reports: `pilot14_results/replay2024_de.txt`, `replay2024_us.txt`.

| Finish time lost through forecast error (h), same allowed emissions | German | US |
|---|---|---|
| Caps per workflow, real forecast error (s = 1) | 1.04 | 0.63 |
| Carbon price, real forecast error | 0.15 | 0.09 |
| **Ratio (E1: at least 3)** | **7.0** | **6.9** |
| Difference, 95% interval over weeks | 0.89 [0.59, 1.20] | 0.54 [0.33, 0.74] |
| **Slope, price (E2: at least 1.5)** | **2.07** [1.78, 2.50] | **1.96** [1.70, 2.36] |
| **Slope, caps (E2: at most 1.35)** | **0.65** [0.43, 0.96] | **0.83** [0.57, 1.05] |

**Read with care**
- Even with a perfect forecast (s = 0) the price finishes earlier at equal emissions (for example 2.8 h against 5.1 h, German, share 0.5). That part comes from how emissions are divided among workflows, not from forecast error. The two parts must be reported separately.
- The caps lose *less* than in proportion at large errors. Reason to check: when no plan is safe enough, the planner takes the least risky plan, and more caps are missed (30 to 38% German at share 0.5).
- The measure uses the price that fits in hindsight.
- Second measure M2 (credit for unused emissions): caps still lose 0.83 and 0.52 h.

## Outcome on January to June 2025 (2026-12-25, 05:39): E1 and E2 passed in both regions

All starts (50 German, 47 US), 40 of 40 files, scored once. Reports: `pilot14_results/eval2025_de.txt`, `eval2025_us.txt`.

| Finish time lost through forecast error (h) | German | US |
|---|---|---|
| Caps, real forecast error | 1.37 | 0.68 |
| Price, real forecast error | 0.22 | 0.10 |
| **Ratio (E1)** | **6.1** | **6.8** |
| Difference, 95% interval, weeks | 1.15 [0.74, 1.60], 24 of 25 | 0.58 [0.40, 0.77], 23 of 24 |
| **Slope, price (E2)** | **2.37** [2.11, 2.69] | **2.07** [1.87, 2.29] |
| **Slope, caps (E2)** | **0.36** [0.10, 0.53] | **0.67** [0.26, 0.90] |

**What the four data sets say together** (`pilot14_results/decomposition.txt`; description, no rule)
- For small errors (a quarter to half of the real one) the loss under caps doubles when the error doubles: local slope 0.90 to 1.09. That is the first-order cost of Proposition 2. At larger errors it levels off, because some caps can no longer be met safely.
- **Forecast error explains 21 to 31% of the gap between caps and price. The other 69 to 79% is there even with a perfect forecast**, because a cap per workflow divides the emissions badly among workflows. The paper must give both numbers.

Next: Part E of the locked test (frozen at 05:33, before this result was seen).

## Pilot 14b: caps with a perfect split (written 2026-12-25, 05:41, before the program was run)

**Why.** In E1 the caps also divide the emissions badly. A critic can say: better caps, no problem. So each workflow now gets the best cap we can think of: **exactly what the price planner emits for it with perfect knowledge** (`cap_O`, price levels 8, 10, 13, 16). Nobody could set such caps in practice. With s = 0 the cap planner can then copy the price planner, so no loss from the split is left, and everything that appears for s > 0 is due to forecast error.

**Test.** Same starts, planner, error sizes and measure M1 as pilot 14. The price rows of pilot 14 are used again.

**Rules**, for 2024, then 2025, then the locked test (mean of the four levels):
- O1: check of the construction: at s = 0 the finish time under `cap_O` is within 3% of the price planner at the same emissions.
- O2: at s = 1 the loss under `cap_O` is at least 3 times the loss under a price, 95% interval of the difference above 0.
- O3: slope of log loss, s = 0.5 to 2: at most 1.35 for `cap_O`, at least 1.5 for the price at the same emissions. Local slope from 0.25 to 0.5 reported.
If O2 fails, the paper says that good caps remove most of the problem.

**Changed after a smoke test on 12 small jobs, before the run (05:43).** The cap was first set to what the price planner emits *in the end*. Hourly re-planning can lower emissions below the first plan, so at submission no plan met such a cap and the planner fell back to a very slow one: the construction was unfair to caps (3.6 h against 1.8 h with perfect knowledge in one group). The cap is now what the price planner *plans at submission* with perfect knowledge. A plan that meets it always exists. Rules unchanged.
Also added, without a rule: `cap_O0`, the same caps checked on the mean path only (no safety margin). It shows how much of the loss is the margin, and how many caps are then missed.

### Outcome of 14b on 2024 (2026-12-25, 05:58): US passed O1 to O3; German passed O1 and O3, **failed O2**

Reports: `pilot14_results/oracle2024_de.txt`, `oracle2024_us.txt`.

| | German | US |
|---|---|---|
| O1, finish at s = 0, perfect caps against price | +1.9%, pass | +2.0%, pass |
| Loss at the real error, perfect caps / price (h) | 1.73 / 0.81 | 1.40 / 0.13 |
| O2, ratio (at least 3) | **2.1, fail** (difference 0.92 [0.46, 1.42]) | 10.7, pass (1.27 [0.88, 1.69]) |
| O3, slopes caps / price | 0.33 / 2.20, pass | 0.22 / 2.26, pass |
| Without the strictest level 16 (description) | ratio 5.7 | 18 |

- **Why O2 failed in Germany.** At level 16 the target lies so near the lowest reachable emissions that the price planner cannot reach it either with a real forecast, at any price on the grid. There the loss under a price is as large as under caps. **Limit of the claim: the advantage of a price disappears near the lowest reachable emissions.**
- With perfect caps the loss jumps already at a quarter of the real error (0.9 to 1.0 h) and then levels off. A cap that lies exactly on the trade-off curve leaves no room at all, so the smallest margin forces another schedule. This is more than first order, in line with the lower bound of Proposition 2.
- Without a safety margin (`cap_O0`) the loss is 0.42 and 0.64 h, but about a third of the caps are missed.

**Program error, fixed before any score of 14b existed.** The scoring script stopped when a target lay outside the price grid. It now takes the last level and says so, as `p3_report14.py` does.

### Outcome of 14b on 2025 (2026-12-25, written 06:09): US passed O1 to O3 again; German passed O1 and O3, **failed O2 again**

Reports: `pilot14_results/oracle2025_de.txt`, `oracle2025_us.txt`. 50 German and 47 US starts.

| | German | US |
|---|---|---|
| O1, finish at s = 0, perfect caps against price | +2.5%, pass | +2.6%, pass |
| Loss at the real error, perfect caps / price (h) | 2.05 / 0.87 | 1.53 / 0.31 |
| O2, ratio (at least 3) | **2.4, fail** (difference 1.18 [0.76, 1.59]) | 4.9, pass (1.22 [0.96, 1.49]) |
| O3, slopes caps / price | 0.25 / 2.22, pass | 0.29 / 2.37, pass |
| Without the strictest level 16 (description) | 1.86 / 0.33, ratio 5.7 | 1.15 / 0.09, ratio 14 |

- Same picture as 2024. The loss under perfect caps is higher than under a price in all four data sets (every interval above 0), but the factor of 3 is missed in Germany both times, because of the strictest level.
- At level 16 the price planner cannot reach the German target with real or larger errors, at any price on the grid. **What the paper may say:** a price loses less than even perfectly split caps, clearly so except near the lowest reachable emissions, where the two are equally bad.
- Order of events: Part O of the locked test was frozen at 05:46, before these numbers were seen. Its rules stay.

### Where the division goes wrong (2026-12-25, 06:35; description, no rule)

`pilot14_code/where_split.py`, results in `pilot14_results/where_split.txt`: perfect forecast, cap of 0.6, one price at the same total.
- **Our earlier wording was misleading.** Caps do not mainly fail because workflows differ. Under one price the emission shares differ mostly between **submission times** (38 to 74% of the variance), less between workflows (7 to 26%), and not between delay allowances (below 1%).
- German 2025: 2.26 h with one budget, 2.36 h if each workflow keeps its own total, 3.12 h if each start keeps its own total, 4.57 h with a cap for every submission. US 2025: 2.20, 2.27, 2.36, 2.76 h.
- So a budget per workflow (or per user) over a longer period would keep most of the advantage. This was measured with a perfect forecast and a price chosen in hindsight, so it is a hint, not a tested method.
