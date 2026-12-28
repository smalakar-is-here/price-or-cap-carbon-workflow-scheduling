# Paper 3, pilot 8: carbon quotes

Written 2026-12-24, before any score of this pilot.

**Idea.** A user submits a workflow and an allowed start delay (0, 6 or 24 h). The system answers with a *carbon quote*: a limit it promises to keep in 90% of cases. Users no longer have to guess a cap; in pilot 6, 27% of the advance caps could not be met by any method. The quote covers the whole re-planning policy, not one fixed schedule.

**How a quote is made**
1. Base: for each lowest-carbon candidate schedule, the 90% level of its emissions over the past error paths; take the smallest.
2. Replay the policy on 48 past starts from July to December 2024, with the error paths near each start left out. For each start, find the smallest multiple of the base from which every larger multiple on the grid is met. Defined this way, the score cannot fail because the miss rate is not monotone.
3. The quote is the base times the conformal quantile of those scores (level ceil(49 x 0.9)/48, pooled over workflows, one factor per allowed delay).

If past and future starts were exchangeable, step 3 would give the 90% promise. Carbon data are only roughly so; reliability is therefore measured, not assumed.

**Policies compared**, all quoted in the same way
| Policy | Plans | Aims at |
|---|---|---|
| `open_min` | once | least expected carbon |
| `open_cap` | once | the quote (chance constraint) |
| `loop_min` | hourly | least expected carbon |
| `loop_cap` | hourly | the quote (the frozen method of pilot 7) |

**Data.** Quotes are tested on January to June 2025, German and US areas separately. The German weeks were used before; the US weeks only in pilot 7, whose results are not yet known.

**Rules**, for each region, weeks as the unit, 95% bootstrap interval:
- Q1, honest: the `loop_cap` quote is kept in at least 87% of cases.
- Q2, tighter: `loop_cap` quotes are at least 3% lower than the best open policy's (geometric mean, interval below 0). The best open policy is the one with the lower mean quote among those kept in at least 87% of cases.
- Q3, worth steering: `loop_cap` finishes earlier than `loop_min` (interval below 0), with quotes at most 2% higher.

The idea is kept if Q1 and Q2 pass in both regions. Q3 decides which hourly policy is used.

**Prior work found.** Due-date quotation in manufacturing (Kaminsky and Hochbaum); conformal prediction for scheduling reliability (arXiv 2302.07675); conformal methods for whole policies (arXiv 2603.02196). Two searches found no carbon limit quoted at submission with a stated reliability. That is not proof that none exists.

## Outcome (2026-12-24): FAILED, idea dropped as a main claim

| Rule | German | US |
|---|---|---|
| Q1, kept at least 87% | pass, 96.7% | pass, 94.5% |
| Q2, quotes at least 3% lower than best plan-once policy | **fail**, 0.5% lower | **fail**, 2.6% higher |
| Q3, earlier finish with quotes at most 2% higher | **fail**, 3.2 h earlier, quotes 3.3% higher | **fail**, 3.1 h earlier, quotes 2.3% higher |

- Hourly re-planning does not make quotes tighter.
- The planned interval for quotes is empty by design: all policies share one base, so weeks cannot show the uncertainty of the factor. Post hoc, resampling the replay starts gives Q2 differences of [-0.078, +0.148] (German) and [-0.001, +0.044] (US) in log units. Neither shows an advantage.
- Reliability is uneven. Two weeks per region fall below 87%; the worst are 68% (German) and 33% (US). The average must not be presented as a promise for every week.
- Files: `kaggle_run8/report8_*.txt`, `kaggle_run8/post8_*.txt` (post hoc), `pilot8_code/p3_post8.py`.
