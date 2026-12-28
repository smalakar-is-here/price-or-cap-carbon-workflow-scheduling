# Paper 3, pilot 9: published workflow schedulers

Written 2026-12-24, before any score of this pilot.

**Rivals.** CaWoSched (Schweisgut et al., ICPP 2025) and CWM (Schweisgut et al., arXiv 2605.27652, 2026), both with public code. Both minimise carbon before a deadline at one site with a known supply of green power. Their code cannot express several areas with different carbon intensity, or a carbon cap. We therefore re-implemented the methods for our setting from the papers and the CWM source. **These are adaptations, not the authors' code**, and must be described so.

| Step | CaWoSched, adapted | CWM, adapted |
|---|---|---|
| Machines | HEFT mapping and order, fixed | Per hour and area, the fastest machines whose power fits the green budget (0.8 of it); budget from inverted carbon intensity (their Appendix C), full at the cleanest hour in the window |
| Start times | Tasks by pressure or slack; start at the hour edge with least carbon | HEFT on the allowed machines; up to 3 later hours tried |
| Improvement | Shift each task by up to 1 h while carbon falls | Move work out of hours over budget, up to 500 steps; deadline repair with free HEFT |

**Choices in the rivals' favour**
- Carbon is counted with the true multi-area formula, and the lowest-carbon schedule met during the search is kept.
- Six deadlines per case: allowed delay plus 1, 1.2, 1.5, 2, 3 and 4 times the HEFT time. Start times may fall after the allowed delay, which our planner may not do.
- CWM also gets three budget sizes (0.4, 0.7, 1.0 of an area's power), and CaWoSched both task orders.
- To meet a cap, the schedule is chosen from all these by the same point score, with cap cuts 1, 0.9, 0.8 and 0.5. A `chance` version also gets our error paths. The best version per rival is picked on the test weeks.

**Data.** German and US areas, January to June 2025, caps set in advance (hindsight caps for information), score limited to 1.

**Rules**, per region, weeks as the unit, 95% bootstrap interval:
- S1: `full` minus the best CWM or CaWoSched version is -0.03 or lower with the interval below 0.
- S2, same footing (all plan once with error paths): `open_chance` minus the better rival `chance` version has its interval below 0.

S1 in both regions is needed before any "better than published workflow schedulers" statement. If S2 fails, their schedules are better than ours, and we test adding them to our pool.

Added before any score: a `union` version for information only. It applies the chance rule once, at submission, to our candidates plus both rivals' schedules. It shows whether their schedules would add anything to our pool.

## Outcome (2026-12-24): S1 and S2 passed in both regions, NOT yet used as a claim

| Advance caps, 24 weeks each | German | US |
|---|---|---|
| S1: `full` minus best rival (`cwm_1.0`) | -0.332 [-0.378, -0.284] | -0.365 [-0.411, -0.316] |
| S2: `open_chance` minus `cwm_chance` | -0.248 [-0.294, -0.201] | -0.334 [-0.380, -0.283] |
| Caps met: `full` / best rival | 73.5% / 34.6% | 90.3% / 46.7% |

The margin is too large to accept without checking the rivals. Three weaknesses of this comparison:
1. The adapted CWM hardly waits (under 1% late starts) and scores worse with 24 h than with 6 h of allowed delay. Our planner tries every allowed start hour.
2. CaWoSched keeps the fastest-machine mapping, so it cannot leave dirty areas. It met 0% of US caps.
3. Caps lie close to the least-carbon schedule of our own candidate family. By construction, our pool contains a schedule that fits the cap on the forecast; the rivals' pools need not.

Adding the rivals' schedules to our pool changes nothing (German -0.0000 [-0.0042, +0.0040], US +0.0005 [-0.0023, +0.0031]).

# Pilot 9b: strengthened rivals (written after pilot 9, before any 9b score)

**Changes, all in the rivals' favour**
- Both are also run from every allowed start hour, with deadlines of 1, 1.5 and 3 times the HEFT time after that hour. The pilot 9 schedules stay in their pools.
- CaWoSched also gets HEFT mappings restricted to each single area.
- `hybrid` (information): CaWoSched timing on the least-carbon mapping of our planner. It is not a published method.

**Test on the rivals' own goal**: no cap; least carbon with a finish deadline of allowed delay plus 1.2, 2 or 4 times the HEFT time. Each method takes its schedule with the least forecast carbon that meets the deadline; HEFT is added to every pool. Compared on realised carbon, all plan once. Our start times stay within the allowed delay, the rivals' need not.

**Rules**, per region, weeks as the unit, 95% bootstrap interval, best rival version picked on the test weeks:
- S3: `full` minus the best strengthened rival is -0.03 or lower with the interval below 0.
- S4: `open_chance` minus the better strengthened `chance` rival has its interval below 0.
- S5, own goal: mean log carbon, ours minus the better rival, has its interval below 0. If not, the paper must say that we are not better at this goal.

S3 and S4 in both regions replace S1 and S2 as the condition for any claim. If adding `hybrid` to our pool gains 0.01 or more with the interval below 0, it is developed further.

## Outcome of pilot 9b (2026-12-24): S3, S4 and S5 passed in both regions

| Advance caps, 24 weeks each | German | US |
|---|---|---|
| S3: `full` minus best rival (`cwm_1.0`) | -0.277 [-0.314, -0.240] | -0.346 [-0.388, -0.302] |
| S4: `open_chance` minus `cwm_chance` | -0.190 [-0.227, -0.151] | -0.318 [-0.358, -0.273] |
| S5: carbon without a cap, ours against CWM (log) | -0.037 [-0.065, -0.011] | -0.020 [-0.036, -0.003] |
| Caps met: `full` / best rival | 73.5% / 42.5% | 90.3% / 49.2% |

**Allowed statement (development data):** the planner beats our strengthened adaptations of CWM and CaWoSched at meeting carbon caps, in both regions.

**Must be said with it**
- With no allowed start delay, CWM emits less than our planner on its own goal: 0.63 against 0.76 of HEFT (German) and 0.56 against 0.67 (US) at the longest deadline. Our S5 gain comes from the cases with 6 h or 24 h of delay, and is small: 2% to 4%. On workflows it is 19 to 10 and 18 to 11.
- These are adaptations, not the authors' code. The rivals were not designed for caps, and the caps are built from our own candidate family.
- `full` re-plans hourly, the rivals plan once. S4 is the comparison on equal terms.

**Hybrid** (CaWoSched timing on our mapping): adding it to our pool makes the score *worse* (German +0.0090 [+0.0061, +0.0119], US +0.0065 [+0.0050, +0.0082]). Not developed further. More schedules are not automatically better; pilot 10 must watch for the same effect.

Files: `kaggle_run9b/report9b_de.txt`, `kaggle_run9b/report9b_us.txt`.
