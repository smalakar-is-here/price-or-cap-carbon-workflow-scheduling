# Paper 3, pilot 4: published-style rivals and caps set in advance

Written 2026-12-24, before any score of this pilot and before the corrected pilot 2b was scored.

**Arms.** All update every hour, with the same forecasts, candidate schedules and right to wait or move tasks. Only the rule for choosing a plan differs.

| Arm | Idea taken from | Settings tried |
|---|---|---|
| `new_scen` | Ours: lowest expected cost over past forecast errors | none |
| `cvar` | Risk limit on emissions, as in the rolling microgrid scheduler (Electronics 15(24):5963) | 0.5, 0.8, 0.9 |
| `chance` | Chance constraint on the cap | 0.05, 0.1, 0.2, 0.4 |
| `moment` | Distributionally robust chance constraint using mean and spread only | 0.1, 0.3, 0.5 |
| `threshold` | Start when the current hour is among the cleanest quarter (threshold rules such as PCAPS) | none |
| `margin` | Split-conformal margin (Paper 2) | 0.05 |
| `raw`, `cut` | Plain update; fixed cap cut | 1, 0.9, 0.8, 0.5 |

These are adaptations to our problem, not the authors' code, and must be described that way.

**Caps.** `hindsight`: from the realised trace, as in Paper 2. `advance`: the same formula on the forecast made at submission, as a real user could set it. An advance cap can be impossible to meet; then every arm scores 1.

**Weeks.** 12 development weeks not used in pilot 2 (three areas).

**Pass**, for each kind of cap: `new_scen` minus the best rival, with the rival's setting chosen on these same weeks, is -0.03 or lower and the 95% interval lies below 0. If it fails on advance caps, the method is not claimed to be useful in practice. If a rival wins, that is reported and the rival becomes the starting point.

## Added before launch (2026-12-24, no pilot 4 score seen)
- After Gemini's audit, every arm now gets the same candidate schedules (see `GEMINI_AUDIT_RESPONSE.md`).
- Runs on the 10 Kaggle accounts (public data up to 2025-06-30 only). The light input bundle gives the same start times and forecasts as the original code (difference 0.0).
- The 12 weeks of pilot 2 are run as well, with the same code. They replace the cut arms of pilot 2b, which still had the unequal candidates. **The pass rule is judged on the 12 weeks not used in pilot 2**; the other weeks are reported next to it.
- One share is repeated on `uiu` to check that both machines give the same rows.

## Outcome, 2026-12-24: the pass rule FAILED for both kinds of cap
80 of 80 shards, 425,952 rows, no duplicates. Raw report: `kaggle_run/report4.txt`.

**Hindsight caps, new weeks.** `new_scen` 0.2857; best rival `chance0.1` 0.2885; difference -0.0028 [-0.0175, +0.0129], 6 weeks each way. This is a tie, not a win. On the pilot 2 weeks: +0.0004 [-0.0135, +0.0140].

**Advance caps.** The rule fails, and the score as planned is not usable: it divides by almost zero when only one reference schedule fits the cap. Means are in the millions.

**Post hoc, score limited to 1** (`kaggle_run/report4b_posthoc.txt`):

| `new_scen` minus | Hindsight, new | Hindsight, repeat | Advance, new | Advance, repeat |
|---|---|---|---|---|
| Best chance constraint | -0.0021 [-0.0158, +0.0126] | +0.0024 [-0.0090, +0.0145] | +0.0058 [-0.0000, +0.0125] | +0.0000 [-0.0125, +0.0134] |
| Best other rival | -0.0430 [-0.0746, -0.0134] | -0.0569 [-0.1006, -0.0165] | -0.0159 [-0.0337, +0.0025] | -0.0040 [-0.0226, +0.0116] |

**What this means**
- Lowest expected cost is not a better choice rule than a chance constraint with a 5 to 20% risk level. We must not claim that it is.
- The clear wins over cap cuts, margins and CVaR hold only for hindsight caps, which no user can know in advance. With caps set at submission the gains are small and uncertain.
- All rivals here use our candidate schedules, hourly updates and error paths. What the shared frame adds is a separate question from which rule picks the plan.
- With caps set at submission, no arm could meet the cap in 29% (new weeks) and 18% (repeat weeks) of cases.
- As planned, the chance constraint becomes the starting point unless pilot 5 changes the picture.
