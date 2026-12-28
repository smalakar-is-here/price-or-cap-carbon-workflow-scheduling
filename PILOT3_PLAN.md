# Paper 3, pilot 3: fixing overconfidence

Written 2026-12-24 after pilot 1. There the scenario planner expected a cost of 0.228 and got 0.411. Plans it rated at 0-5% risk of missing the cap missed 14% of the time.

**Question.** Does the choice of past forecast errors fix this? Six versions, decided once at submission, same candidates:
- error source: July to December 2024 (as before); all errors up to the start; the last 90 days up to the start. A past path is used only when all its 72 hours lie before the start.
- error size: as observed, or widened by 1.3.

**Decision.** The version with the lowest mean fixed-penalty regret goes forward, but only if its 95% interval against the original `scen` is below 0. Otherwise the original stays. All 25 development weeks. Six versions compared, so the winner's score is slightly optimistic.

## Outcome (2026-12-24)
Best version: last 90 days, widened by 1.3: 0.4000 against 0.4109 for the original; difference -0.011 [-0.028, +0.004]. **The interval includes 0, so the original stays.** Overconfidence remains (predicted misses 10%, actual 23%).

Likely cause, not yet tested: the cap is B = L + gamma (U - L), with L and U computed from the realised trace. It is therefore tight against what actually happens, while many scenarios are cleaner than reality and make it look loose. This comes from the benchmark (also used in Paper 2), not only from the planner. Pilot 4 adds caps set in advance from the forecast.
