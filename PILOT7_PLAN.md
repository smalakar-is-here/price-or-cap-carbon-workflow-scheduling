# Paper 3, pilot 7: does the frozen method transfer to US grids?

Written 2026-12-24, before any schedule was scored on US data.

**Frozen method (`full`).** Nothing below may change after this pilot except to fix an error that is reported.
- Ridge forecast (72 h in, 72 h out), trained on January 2022 to June 2024, penalty chosen on July to December 2024.
- 120 past error paths from July to December 2024, within 2 hours of the same clock hour (UTC).
- Candidate schedules: weights 0.1, 0.5, 0.9; cap shares 1, 0.8, 0.3; every allowed start hour; one lowest-carbon schedule per start hour; plus 2 rounds of schedules from 3 random groups of error paths.
- Choice: best point-forecast score among plans that miss the cap on at most 10% of error paths; if there is none, the plan with the lowest share of misses.
- Repeated every hour. Tasks already started never move.

**Data.** PJM, ERCO and CISO, from EIA-930 files prepared by Gemini, ending 2025-06-30. We rebuilt carbon intensity from the raw fuels:
- Emissions from coal 1047.8, gas 435.45 and oil 1115.84 g/kWh (EIA FAQ 74), divided by generation from coal, gas, oil, nuclear, hydro, solar and wind.
- Batteries, geothermal, "other" and "unknown" are left out, because their meaning changes over the years.
- Negative generation counts as zero. An hour with any of these fuels missing is missing, except oil in ERCO, which is never reported. Gaps of up to 6 hours are interpolated.
- EIA refuses automated downloads from our server, so the source files' checksums are Gemini's and are not confirmed by us.

**Test weeks.** January to June 2025, two starts a week (24 usable weeks, 47 starts after missing data), as for the German grids. Same 29 workflows and 6 machines, two per area.

**Rules**, caps set in advance, score limited to 1, weeks as the unit, 95% bootstrap interval:
- G1: `full` minus the best Paper 2 arm (best setting on these same weeks) is -0.03 or lower with the interval below 0.
- G2: `full` minus the best simple hourly rule (`loop_cut0.9`, `0.8`, `0.5`, `loop_raw`; best on these weeks) has its interval below 0.

If both pass, the method is locked and scored once on July 2025 to November 2026. If G1 passes and G2 fails, the paper may only claim that hourly updating helps. If G1 fails, there is no locked test for the method.

## Outcome, 2026-12-24: G1 and G2 both passed
80 of 80 files, 368,010 rows, no duplicates, 24 weeks. Report: `kaggle_run7/report7.txt`. Lower is better.

| Advance caps, US grids | Score | Cap met | Mean finish (h) |
|---|---|---|---|
| Best Paper 2 arm (`p2_cut0.2`) | 0.3208 | 89.8% | 9.44 |
| Best simple hourly rule (`loop_cut0.9`) | 0.2732 | 90.1% | 8.05 |
| **`full`** | **0.2491** | 90.3% | 7.30 |
| Perfect information (reference) | 0.1970 | 93.4% | 6.88 |

- G1: -0.0714 [-0.0838, -0.0585], better in 24 of 24 weeks and for 29 of 29 workflows.
- G2: -0.0237 [-0.0335, -0.0150], better in 23 of 24 weeks and for 29 of 29 workflows.
- 59% of the gap between Paper 2 and perfect information is closed.

**Limits**
- One winter and spring. The final test covers July 2025 to November 2026.
- The gain here is mostly an earlier finish: the caps are met about equally often, and `full` emits slightly more (106.6 against 104.1 g on average) because it uses the cap instead of staying far below it. This must be stated.
- Against plain expected-cost choice (`loop_scen`, 0.2505) the difference is small and was not a rule.
- With no start delay, `full` (0.306) scores below `perfect` (0.318). So `perfect` is not an upper bound; it chooses by its own score, not ours.
- No published workflow scheduler (CWM, CaWoSched) has been compared yet. The method is not locked until that is done.
