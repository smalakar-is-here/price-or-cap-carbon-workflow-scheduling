# Paper 3, pilot 12: other ways to steer a shared carbon budget

Written 2026-12-25, before any score of this pilot. `guided` stays frozen; no test data are involved.

**Question.** Is `guided` better than standard online budget control on the same plans, prices and targets?

| Rival | Rule | Tuned on 2024 |
|---|---|---|
| `queue` | Lyapunov drift-plus-penalty, the usual method for long-term carbon budgets: a virtual queue grows by emissions minus allowance; price = queue / V | V, starting price |
| `dual` | dual descent with multiplicative step (Balseiro, Lu, Mirrokni): price times exp(step x (emitted / allowed - 1)) | step |
| `last_year` | one constant price: the lowest that met the target on last year's plans | reserve |

These are our implementations of standard rules, not the code of a particular paper. All get the same information as `guided`: emissions of a group count as planned until 96 h after its start. `dual` starts from the `last_year` price; `queue` starts from it or from zero.

**Tuning**, same rule as for `guided`: among settings whose worst emitted/target on 2024 is at most 101.1% (what `guided` reached), the shortest mean finish; if none, the smallest worst case.

**Score.** January to June 2025, eight targets per region (`cap_H` 0.5, 0.6, 0.7; `cap_T` 5, 10, 15%; `cap_P` 10, 12). Weekly difference of `guided` minus rival in time plus hindsight price times emissions, averaged over targets, 95% bootstrap interval over weeks.
- R1: `guided` is better than a rival if the interval is below 0 in both regions. Otherwise the paper says it is not shown to be better than that rival.
- Overspending is reported next to it for every rule.

**Also measured, no rule:** how far forecast errors cancel (spread of emitted minus planned emissions for one workflow, for one group, for the whole stream).

## Outcome (2026-12-25): `guided` is not shown to be better than standard online control (R1 fails)

Scored once, `pilot12_results/report12.txt`. On 2024 data no rule, `guided` included, kept all 16 targets within 101.1%, so each rival got the setting with the smallest worst case.

| Rule | German: finish, emitted/target mean (worst) | US: finish, emitted/target mean (worst) |
|---|---|---|
| hindsight price (reference) | 3.40 h | 3.34 h |
| `guided` | 3.66 h, 1.006 (1.011) | 3.57 h, 0.991 (1.003) |
| `queue` | 2.90 h, 1.025 (1.055) | 4.62 h, 0.908 (0.929) |
| `dual` | 2.52 h, 1.083 (1.121) | 4.65 h, 0.903 (0.925) |
| `last_year` | 2.60 h, 1.063 (1.113) | 5.71 h, 0.875 (0.925) |

| `guided` minus rival, h, time plus hindsight price times emissions | German | US |
|---|---|---|
| `queue` | **+0.397 [+0.098, +0.724], worse** | -0.060 [-0.331, +0.271] |
| `dual` | -0.058 [-0.421, +0.325] | -0.053 [-0.335, +0.292] |
| `last_year` | +0.034 [-0.317, +0.415] | -0.828 [-1.095, -0.505] |

- By R1 the paper must say: **not shown to be better than any of the three rivals in both regions, and worse than `queue` on the German stream** by the price-adjusted measure.
- What `guided` does do: it ends within 1.1% of the target everywhere. The rivals overspend by up to 5 to 12% (German) or leave 9 to 12% of the budget unused (US). This was reported next to R1, not tested by a rule.
- The control rule is therefore not a contribution of its own. `guided` is 7 to 8% above the hindsight price, so better control has little left to give.
- Forecast errors cancel over the stream, not within a group of submissions: 17.8% / 10.9% for one workflow, 14.8% / 8.6% for one group, -0.9% / +3.1% for the whole stream (German / US).
