# Paper 3, pilot 10: risk-checked schedule improvement

Written 2026-12-24, before any code for it was run.

**Reason.** Every plan so far is a list schedule: no waiting between tasks, few machine choices. In pilot 1 the best of these scored 0.29, while planning with the true carbon values gave 0.15.

**Method (`ls`).** At every hour, after the frozen method has built its pool, three schedules (the chosen one, the safest one, a random one) are improved by simulated annealing.
- Moves: change the machine of one task or a run of tasks; delay a run of tasks to a later hour, or remove a delay; change the order; shift all delays by an hour.
- Every move is checked on all past error paths. A schedule is first turned into energy per hour and area, so this check does not depend on the number of tasks.
- Goal: the planner's own choice rule. Lowest point-forecast score with the cap missed on at most 10% of paths; if no schedule achieves that, the lowest 90% level of emissions.
- Improved schedules join the pool; the frozen rule chooses. Tasks that have started never move. The start limit still holds for the first task.

**Tuning data.** Replay of 48 starts from July to December 2024 (own and overlapping error paths left out), advance caps, German and US. Nothing from 2025 is used for tuning.

| Arm | Question |
|---|---|
| `full` | frozen method of pilots 6 and 7 |
| `full_more` | 8 rounds of random generation instead of 2: is it only more schedules? |
| `ls_500`, `ls_2000` | moves per start |
| `ls_2000_r05` | 5% allowed misses instead of 10%: does search overfit the paths? |
| `ls_point` | 2000 moves, but the cap is checked only on the point forecast during the search: do the error paths matter inside the search? |

The setting with the lowest mean score over both regions is frozen. If none beats `full` by 0.01 on 2024 data, the idea is dropped without using 2025.

**Rules on January to June 2025**, both regions, weeks as the unit, 95% bootstrap interval, advance caps:
- L1: frozen `ls` minus `full` is -0.02 or lower with the interval below 0.
- L2: `ls` minus `full_more` has its interval below 0.
- L3: `ls` minus `ls_point` has its interval below 0. Without L3, no claim that checking error paths inside the search matters.

These 2025 weeks have been used in earlier pilots, so a pass is development evidence. The locked test on unused data stays the final word.

## Outcome (2026-12-24): FAILED on 2024 tuning data, dropped; 2025 data not used

| Mean score, replay of July to December 2024 | German | US | Mean |
|---|---|---|---|
| `full` | 0.3801 | 0.2501 | 0.3144 |
| `full_more` | 0.3784 | 0.2477 | 0.3123 |
| `ls_2000`, best search setting | 0.3921 | 0.2458 | 0.3181 |
| `ls_point` | 0.3849 | 0.2433 | 0.3133 |

- The best search setting is 0.004 *worse* than `full` on average; the plan asked for 0.01 better.
- Checking every move on the error paths is no better than checking it on the point forecast (`ls_point`), so the central claim fails as well.
- Observation, not a claim: the search emits less (German 3.5%, US 1.7%) and meets slightly more caps (77.5% against 75.9%, 92.1% against 90.9%), but finishes later (0.20 h and 0.04 h).
- `full_more` gains 0.002 for three times the planning time. The frozen method keeps 2 rounds.

**Incomplete data.** One of 80 files is missing (German part 19 of 40, 2.5% of the German cases): a plan ran past the 72 h of data and the safety check stopped the run. The new planner lacked a limit on this. The arm and case were not logged. Not rerun, because it cannot change the decision: with a perfect score against the worst score on every missing case, the mean gain would be 0.009. Scores above are therefore from `kaggle_run10/tune10_partial.txt`.
