# Paper 3, pilot 15: the published schedulers on their own benchmark, with their own code

Written 2026-12-25, before any cost of any method on this benchmark was seen.

**Reason.** Until now CWM and CaWoSched were compared through our own adaptations, on our own goal. That cannot support a statement about the state of the art. This pilot uses the authors' programs, unchanged, on the authors' instances, for the authors' goal.

**This comes after the locked test of Paper 3.** It is a new question on other data. It changes nothing in the locked test: no method, rival, rule or number there is touched. The paper must say that it was added afterwards.

## Problem (fixed mapping, CaWoSched, ICPP 2025)
- Given: a workflow, the machine and the order of all tasks, transfers as tasks on links with a fixed order, a deadline T, power per machine, and a green power budget G_t per time step.
- Wanted: start times that keep all orders and the deadline, with the least carbon cost, sum over t of max(0, power_t - G_t).
- Strongly NP-hard from two machines on (their paper).

## Programs and data
- `CaWoSched_dfc8e49.tar.gz` (github.com/KIT-EAE/CaWoSched, commit dfc8e49, MIT) and `CWM_50e9ef5.tar.gz` (github.com/KIT-EAE/CWM, commit 50e9ef5, MIT). Compiled with g++ 13.3, -O3, static. No source line changed. CWM needs `-include queue` with this compiler; `-march=x86-64-v3` replaces `-march=native`.
- Benchmark in the CaWoSched repository: 92 pairs of workflow and cluster, 16 profiles each (4 shapes, 4 deadlines), 1,472 cases.
- **Development: `chipseq`, 24 pairs, 384 cases.** This family is in the repository but not among the 34 workflows of the paper.
- **Test: `atacseq`, `bacass`, `eager`, `methylseq`, 1,088 cases, the number of the paper.** Not run with our method, and no cost of any method looked at, before our method is frozen.

## Our method (to be built)
The cost of a time step is max(0, power - G) = max over a price q in [0, 1] of q x (power - G). For fixed prices the best start times are a minimum cut (or, for one machine, a simple dynamic program). This gives
1. a lower bound for every case, so the distance to the best possible schedule is known;
2. schedules built from the prices;
3. a search that moves single tasks over their whole allowed range and pushes chains of tasks.

Which parts stay is decided on `chipseq` only. A part that does not help is dropped and reported.

## Rules (test cases, scored once)
Unit: the workflow and cluster pair (68), 95% bootstrap interval over the 34 workflows. Cost ratio as in the CWM paper: (cost + 1) / (cost of rival + 1). Every schedule of ours is checked by a separate program that shares no code with the search. Costs of the rivals are recomputed by the same checker where their schedule is available, otherwise their program's own number is used.

- **K1, better schedules:** geometric mean of our cost over the best of all eight CaWoSched variants with local search is at most 0.90, with the interval below 1.
- **K2, equal time:** the same with our running time limited to the running time of all eight variants together for that case, but at least 1 s. Both on the same machine, one core. K2 is the main rule.
- **K3, never much worse:** our cost is higher than the best variant's in at most 5% of the cases.
- **K4, bounds:** the lower bound is reported for every case where it can be computed. No threshold.
- Also reported: time limited to the single variant `pressWR-LS`, results by deadline, profile, size and family.

**What may be claimed.** If K1 to K3 pass: "On the CaWoSched benchmark, with the authors' code, our scheduler finds schedules with x% lower carbon cost in the same time." This is a statement about this benchmark and this goal, not about all carbon-aware scheduling. If K2 fails, no statement about the state of the art.

## Second step, only if K1 to K3 pass on development data: CWM (mapping is free)
CWM is the newer method (arXiv 2605.27652). Its instances are not in its repository, so they must be rebuilt from the paper's description, and the paper must say so. Rules are written here before any of its scores are seen.

---

## Additions, 2026-12-25 18:12, before any test case was run

Known at this point: development results on `chipseq` only. No test case has been run with any program, ours or theirs.

**Correction to the text above.** "Resource overload problem" is the name project scheduling uses for this problem with constant capacity. Lagrangian bounds with minimum cuts are known there and for resource-constrained scheduling (Moehring, Schulz, Stork, Uetz, Management Science 2003). The authors of CaWoSched solved cases with up to 200 tasks exactly with an integer program (up to one hour). Both must be said. New is at most: the use of hourly prices and cuts for the green-power workflow problem, coarse-to-fine cuts around a schedule, the combination, and the sizes reached.

**Method as it stands (`pilot15_code/pricecut.hpp`, `cut.hpp`), called PriceCut.** (1) Short annealing; the share of samples in which an hour is over its budget is the first price of that hour. (2) Cuts around the best schedule on time grids from coarse to fine: every task may move by a multiple of the step; each cut gives the best joint move for the prices; a short annealing polishes it; the prices take a subgradient step. (3) In turn, cuts over all allowed starts, which give the lower bound. Stop when cost and bound meet or time is up.

**Details of the rules that were open.**
- Time is processor time of one core, for the authors' program as well as ours. Their time for a case is the smaller of the sum their program reports for its eight variants and the processor time of the whole run.
- K2: our limit is their time for that case, at least 1 s **and at most 60 s**, so on the large cases we use far less than they do.
- K1: our limit is 120 s for every case.
- A case whose deadline cannot be met with the given machine order and the authors' own order of transfers has no valid schedule for any program. It is left out for all and counted. On development data this is the case for `chipseq_large` with T = 41 (2 of 384 or more).
- A crash or an invalid schedule of ours counts as worse than the rival.

**Second step: CWM (machines free).** Instances are rebuilt (`gen_cwm.py`): graphs, node powers and link powers from the CaWoSched repository; budget from hourly 2024 carbon intensity for Germany (50Hertz area) and California (CAISO) by formula C.1 of the CWM paper with 0.2 / 0.4 of the dynamic power; interval lengths uniform in [10, 50]; horizon twice the HEFT-SL makespan; deadlines 1.2, 1.5, 2.0 times the HEFT-SL makespan of their code. Work of the tasks: normal distribution with mean and deviation taken from the machine speeds (their Appendix C); the scale is not given there. Main setting: 10 times mean and deviation, because the makespans then have the size of those in the published CaWoSched cases, and because on development data CWM then beats CaWoSched at the loose deadline, as in their paper. With the task lengths of the CaWoSched files CWM does worse than CaWoSched, which is not what their paper shows; that setting is therefore not used against CWM. Second setting, reported without a rule: 100 times.
- Their program runs unchanged, variant `local-search`, seed 42. Our method starts from their HEFT-SL schedule, not from the CWM schedule, and may change machines (`cwmcut.cpp`). Cost and validity of our schedules are computed by **their** code.
- Development: `chipseq`. Test: the 34 workflows, 2 clusters, 2 countries, 3 deadlines, 408 cases. Unit: workflow.
- Our limit: processor time of CWM for that case, at least 1 s and at most 60 s.
- **C1 (main):** geometric mean of (ours + 1) / (CWM + 1) at most 0.90, 95% interval below 1.
- **C2:** the same against the best of CWM and all eight CaWoSched variants started from the HEFT-SL schedule.
- **C3:** worse than CWM in at most 5% of the cases.
- Reported next to it: medians, sums of costs, cases with CWM cost above zero only, both settings, and CWM against CaWoSched on the rebuilt cases beside the numbers in their paper.
- If the rebuilt test cases do not show CWM ahead of CaWoSched at the loose deadline, the comparison with CWM is reported as inconclusive for their setting, whatever our numbers are.

---

## Additions, 2026-12-25 18:55, before any test case was run

Known at this point: development results on `chipseq` only, for both steps.

**Change of the main weight setting for the CWM comparison: from 10 times to 1 time the machine speeds.** The section above took "10 times" because CWM then beat CaWoSched at the loose deadline on the small cluster. More development cases showed that this does not hold on the large cluster (for example cost 123,503 for CWM against 70 for CaWoSched), so that setting does not show the pattern of the CWM paper. The literal reading of their text (mean and deviation of the task weights equal to those of the machine speeds, no extra factor) does: on 26 development cases CWM is clearly ahead of the best CaWoSched variant at the loose deadline (median ratio 0.5), worse in 8% of the cases, and the large cluster has more cases without any cost. So:
- **Main setting: `n1`.** Rules C1 to C3 apply to it. Second setting, reported without a rule: `n10`. The setting `n100` is dropped, because it is further away from the text.
- The choice was made from the order of the two published methods. It has to be said that our method is ahead of CWM in every setting tried on development data (`cws`, `n1`, `n10`, `n100`), so the choice does not decide who wins; it decides how fair the picture of CWM against CaWoSched is.
- With `n1` the makespans of small workflows are short (18 to 30 time units) against interval lengths of 10 to 50. The instances of the paper may differ. This is a limit of the comparison and must be in the paper.

**Changes to PriceCut since the last section (all from `chipseq`).**
- Time blocks: when a cut cannot be finished in its share of the time even with one step in each direction, only the tasks of one time block may move; the block lies around an hour drawn by its overrun, and its length goes down after a stopped cut and up after a fast one. On the hardest case with 30,000 tasks: 359,429 instead of 458,732 after 20 s; another one: 613,686 instead of 1,234,324; no case of 12 got worse.
- The clock is now looked at inside long cuts. Before, one run took 27.4 s with a limit of 20 s.
- The limit now covers the whole run of our program, reading and setup included, with 2% kept in reserve.

**Rule for time overruns.** The processor time of our whole run is recorded. If it is more than 5% and more than 0.2 s above the limit in more than 1% of the cases, K2 is reported as failed.

### Correction, 2026-12-25 19:20, before any run with the new machines and before any test case

More development cases with `n1` showed that CWM does worse than its own starting schedule HEFT-SL on `chipseq4000_small`, which does not fit the CWM paper. Reading its Section 5.1 again: the machines are **not** those of the CaWoSched files. Speed, idle power and work power come from the SPECpower results of the first quarter of 2025 (speed = ssj_ops / 10000, work power = average watts at 100% load, idle power = average watts at active idle). My rebuild had used the machine values of the CaWoSched files.

- **New main setting `s1`:** the public SPEC table has 29 results. The paper does not say which six were used. I take the six at evenly spaced ranks of ssj_ops (`cwm_spec.csv`): speeds 778, 1283, 1740, 2015, 2306, 7827. Task weights: normal with the mean and deviation of these six speeds, at least 1. Link powers and transfer sizes stay those of the CaWoSched files ("much smaller power values" in the paper).
- This is the closest reading of the paper, so it is the main setting **whatever the development results show**. Rules C1 to C3 apply to it. `n1` is reported beside it without a rule. `n10` and `n100` are dropped.
- The rule about the pattern stays: if CWM is not ahead of CaWoSched at the loose deadline (median ratio below 1 on the test cases), the comparison with CWM is called inconclusive for their setting.

### Addition, 2026-12-25 19:36, before any test case was run
Every test case also gets a run of our annealing without any cut (`cut=0`), with the time limit of K2. It shows whether the cuts are needed. Reported without a rule.

### Calibration of the rebuilt CWM instances, 2026-12-25 19:47, before the numbers that decide it were complete and before any test case

With `s1`, CWM still trails CaWoSched on `chipseq2000_large`, which the CWM paper does not show. Figure 8 of that paper prints the mean cost of its baseline: HEFT-SL has 61,714,256.68 over all its instances. Its 44 workflows (all graphs of the CaWoSched repository except `eager25000` and `eager30000`) have 10,842 tasks on average, so the mean is 5,692 per task. With `s1` it is about 1,200 on the small cluster. Their tasks must run several times longer than the literal reading gives.

**Rule:** the weight factor K (task weights normal with K times the mean and the deviation of the six speeds) is the integer for which the mean cost of HEFT-SL per task is closest to 5,692. The mean is taken over `chipseq1000`, `chipseq2000`, `chipseq4000`, both clusters, both countries, equal weights, for K in {1, 3, 5, 7, 10} with linear interpolation. Only the published baseline HEFT-SL is run for this (`calib.py`), no other method. **The setting found this way (`sK`) replaces `s1` as the main setting, whatever it shows.** `s1` is reported beside it without a rule. `n1` is dropped.

Numbers of the CWM paper for a check of the pattern: mean cost of CWM 53.0 / 39.5 / 18.2 million at deadline factors 1.2 / 1.5 / 2.0; H-CWS-s 55.1 / 46.3 / 37.7 million; H-CWS-p 55.4 / 49.0 / 42.2 million. Median ratio of CWM to H-CWS-s at factor 1.5: 0.89 (200 to 4,000 tasks), 0.91 (8,000 to 15,000), 0.84 (20,000 to 30,000).

**Outcome of the calibration, 2026-12-25 20:14:** mean cost of HEFT-SL per task 1,029 / 2,417 / 3,693 / 5,440 / 7,898 for K = 1 / 3 / 5 / 7 / 10 (12 cases each). Interpolated values for K = 8: 6,259. Closest to 5,692: **K = 7. Main setting: `s7`.**

### Last development results and the final program, 2026-12-25 21:55, before any test case was run

**Exact check.** `ilp15.py` solves the time-indexed integer program and its linear relaxation with HiGHS (300 s per case) for all 64 `chipseq` cases with 50 and 200 tasks. 8 have no valid schedule, which PriceCut reports as well. HiGHS finished 54 of the other 56. PriceCut had the same cost in all 54, proved 53 of the 56 optimal in at most 20 s, and no bound or proof was contradicted. The linear relaxation had the value of the integer program in 53 of the 54. Results: `pilot15_results/ilp`.

**Parts of the method (64 `chipseq` cases, 60 s; cost against the full version, geometric mean).** No cuts: 1.76 (worse in 52% of the cases, better in 6%). Only full cuts: 1.70. No full cuts: 1.10. No time blocks: 1.03. Almost no annealing at the start: 0.99. Another random seed: 1.09. Differences below about 0.1 are therefore noise.

**Share of the first annealing run: 3% changed to 10%.** Over the 64 cases with two seeds there is no difference (1.04 and 1.05). On two hard cases with 30,000 tasks 10% was better (2.87 against 3.02 million, 173,219 against 292,834). This is the last change to the method. The version before is kept as `pricecut_v3.hpp`.

**CWM with `s7` on `chipseq`.** 1,000 to 4,000 tasks (30 cases): median ratio of CWM to CaWoSched 0.98 / 0.96 / 0.91 at the three deadlines, PriceCut to CWM 0.93 / 0.83 / 0.72, never worse. 8,000 and 15,000 tasks on the small cluster (8 cases): CWM ahead of CaWoSched in all 8, PriceCut ahead of CWM in all 8 (median 0.88). With `s1` (30 cases) CWM stays behind CaWoSched and mostly behind its own HEFT-SL start, PriceCut to CWM 0.74.

**Running the test.** Kernels on Kaggle, four jobs at a time, longest first. A job that would not fit into the 12 hours of a kernel is not started, and one that still runs at 42,600 s is stopped. Such cases, and those of kernels that fail as a whole, are run again in a later kernel. No other case is run twice. If a case still appears twice, the first complete result counts.

**Last rehearsal, 22:00.** Final program on Kaggle: all 384 `chipseq` cases with a limit of 2 s, 376 valid by the separate checker, 8 without a valid schedule, no error. Full comparison with the eight variants (37 cases up to 30,000 tasks, version before the 10% change): better 78%, equal 22%, worse 0%, geometric mean 0.14, no time overrun, 0.3 against 14.8 processor hours. CWM with `s7`, 16 more cases with 8,000 and 15,000 tasks on both clusters: never worse than CWM, median 0.84, CWM ahead of CaWoSched (median 0.98 at the loose deadline). In these runs the machine-choosing program needed up to 64 s with a limit of 60 s, because setup and the final check were not counted. All its steps now share one deadline (`cwmcut.cpp`; 57.3 of 60 s, 16.8 of 20 s, 5.3 of 5 s).

**Frozen.** Files and SHA-256 sums: `pilot15_code/FROZEN15.txt`. From here on nothing in the method, the rules or the scoring changes. Order of the runs: `t15` (1,088 cases against CaWoSched), `c15s7` (408 cases against CWM), `c15s1` (second setting).

### Outcome of the main test, scored once on 2026-12-26 09:19

All 24 kernels of `t15` finished without a failure. 1,088 of 1,088 cases complete, none run twice, no error row, every schedule valid by the separate checker. The frozen files were unchanged (`freeze15.py check`), and the SHA-256 sum of each result file matches the one its kernel printed. Output: `score/t15_score.txt`, `score/t15.json`; rows: `score/t15.csv`.

| Rule | Result | Passed |
|---|---|---|
| K1, 120 s, best of the 8 CaWoSched variants | geometric mean 0.173 [0.140, 0.214] | yes |
| K2 (main), equal time | geometric mean 0.193 [0.158, 0.236]; over the time limit 0.0% | yes |
| K3, worse in at most 5% of the cases | 1.3% (equal time), 0.5% (120 s) | yes |
| K4, bounds (reported) | proven optimal 58.5%, with a bound 76.0% (120 s) | no threshold |

What must be said beside these numbers:
- The geometric mean is driven by cases in which one side reaches a cost near 0. The sum of all costs falls by 10.5% at equal time (11.2% with 120 s), and the median ratio over the 749 cases where the best rival has a positive cost is 0.844.
- The gain is small at the tightest deadline (median 0.987) and with green-power profile 3 (median 0.974), and large with profile 2.
- PriceCut is worse in 14 cases at equal time, all with 10,000 tasks or more. The worst: cost 506 where the best rival has 0; cost 4.88 against 3.92 million.
- The cuts improve on our own annealing with the same time in 48.7% of the cases and are worse in 5.1% (geometric mean 0.691), but the sum of costs changes by only 0.6%. Annealing alone already beats the best of the eight variants (geometric mean 0.280). The clear gain of the cuts is that costs reach 0 or the proven optimum more often, and the bounds.

**Exact runs with 1,000 tasks (development cases, optional, no rule).** Stopped on 2026-12-26 09:36 after six cases, because HiGHS needed up to five hours for one of them although its limit was 900 s. It finished one (cost 235,951, the same as PriceCut). In the other five its best cost was 10,473, 177, 19,381, 10,353, and 1,951,964, against 0, 0, 0, 0, and 85,294 for PriceCut in 4 to 15 s (linear relaxation 85,293.3, so 85,294 is optimal). Logs: `pilot15_results/dev_uiu/p15_dev.tgz`.

**Related work found on 2026-12-26.** Khezri and Trik (Zenodo 10.5281/zenodo.24055543, 2026-11-28) replay issued carbon forecasts for workflows with deadlines; no emission limit, no price, no bounds. Chen, Dabas, Khuller, and Rivkin (arXiv 2610.29945) schedule preemptive task graphs on one server with maximum flows. Both are now cited, and the sentence on what is new was narrowed to workflows with an emission limit.

### Outcome of the comparison with CWM, scored once on 2026-12-26 16:25

All 28 kernels of `c15s7` and `c15s1` finished without a failure. 816 of 816 cases complete, none run twice, no error row, every schedule valid by the code of CWM. The frozen files were unchanged (`freeze15.py check`), and the SHA-256 sum of each result file matches the one its kernel printed. Output: `score/c15_score.txt`, `score/c15.json`; rows: `score/c15.csv`.

| Rule (main setting `s7`, 408 cases) | Result | Passed |
|---|---|---|
| C1 (main), against CWM | geometric mean 0.591 [0.469, 0.714] | yes |
| C2, against the best of CWM and the 8 CaWoSched variants | 0.660 [0.556, 0.754] | yes |
| C3, worse than CWM in at most 5% of the cases | 0.2% (1 case, by 7%) | yes |
| Pattern: CWM ahead of CaWoSched at the loose deadline | median ratio 0.965 | yes, but see below |

Second setting `s1`, no rule: 0.327 [0.197, 0.505] against CWM, never worse. CWM is behind CaWoSched there at all three deadlines (medians 1.12, 1.14, 1.20), so this setting does not show CWM as published.

What must be said beside these numbers:
- **CWM gains much less on our instances than in its paper.** At the loose deadline it lowers the cost of the slack variant by 5.5% in the median; its paper reports 42%. Mean cost of CWM at the three deadlines: 54.0 / 49.2 / 41.8 million here, 53.0 / 39.5 / 18.2 million there. The rule on the pattern is met, but only just. The comparison holds for our instances and does not settle the order on the original ones.
- The gain comes mostly from the choice of machines. With the machines of HEFT, the total cost of PriceCut is only 0.5% below the best CaWoSched variant.
- Total cost 17.6% below CWM; median ratio 0.818 over the cases where CWM has a positive cost.
- PriceCut was more than 5% over its time limit in 26 cases: 25 over the cap of 60 s (at most 67.1 s; CWM had taken at least 640 s) and one with 8.2 s against 7.7 s of CWM. No rule covers this for C1 to C3. It is reported in the supplement.
