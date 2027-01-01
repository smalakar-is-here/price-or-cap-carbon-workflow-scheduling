<div align="center">

<picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/smalakar-is-here/smalakar-is-here/main/assets/repo-price-or-cap-carbon-workflow-scheduling-dark.svg"><img alt="Price or Cap?: What forecast errors cost in carbon-limited workflow scheduling" src="https://raw.githubusercontent.com/smalakar-is-here/smalakar-is-here/main/assets/repo-price-or-cap-carbon-workflow-scheduling-light.svg" width="100%"></picture>

[Research profile](https://github.com/smalakar-is-here) &emsp; [Website](https://smalakar-is-here.github.io/)

</div>

# Code, plans and results for "Price or Cap? What Forecast Errors Cost in Carbon-Limited Workflow Scheduling"

Swagotam Malakar, Goutom Malakar, Toma Dey, Toukir Ahamed, Md. Mushfiqul Haque Omi.
Manuscript prepared for IEEE Transactions on Parallel and Distributed Systems, December 2026. It has not been peer reviewed yet.

An operator who has promised a limit on carbon emissions can give every workflow its own cap, or keep one budget for all workflows by pricing carbon. The article asks how much finish time forecast errors cost under each form. It also carries prices over to the scheduling of a single workflow under a varying supply of green power (PriceCut).

This repository holds the plan of every experiment with its rules and outcomes, the programs, the result rows, and the scripts that build the tables and figures.

| At a glance | |
|:--|:--|
| **Question** | How much finish time do forecast errors cost under a carbon cap and under a carbon price? |
| **Evidence** | Rules written before scoring, and a final test on United States data scored once, on 25 December 2026 |
| **Companion** | [Decision-focused scheduling](https://github.com/smalakar-is-here/carbon-aware-decision-focused-scheduling) |

## Quick start (a few minutes, no GPU)

Python 3.11 or later. Run all commands in the top folder:

```
pip install -r requirements.txt
python paper3_draft/make_tables.py
python paper3_draft/fig_loss.py test
python paper3_draft/fig_split.py
python paper3_draft/fig_pool.py
python pilot15_code/make_bench.py pilot15_code/score/t15.json pilot15_code/score/c15.json paper3_draft pilot15_code/score/t15.csv pilot15_code/score/c15.csv
python pilot15_code/fig_bench.py bench_test pilot15_code/score/t15.csv
```

The commands read stored reports and rows, and write to `paper3_draft/`. No schedule is computed again. Tables and numbers come out identical; image files can differ in fonts and file dates.

| In the article | Command | Reads |
|---|---|---|
| Tables 2 to 8 and the numbers in the text (`numbers.tex`) | `make_tables.py` | `pilot13_results/`, `pilot14_results/`, `locked_results/` |
| Fig. 1, finish time lost through forecast errors | `fig_loss.py test` | rows in `kaggle_run14/de`, `kaggle_run14o/de`, `locked_runE/`, `locked_runO/` |
| Fig. 2, where the gap between caps and a shared budget comes from | `fig_split.py` | rows in `kaggle_run14/`, `pilot14_results/where_split.txt` |
| Fig. 3, finish time against emissions | `fig_pool.py` | `pilot13_results/step2_*.txt` |
| Fig. 4, benchmark | `fig_bench.py` | `pilot15_code/score/t15.csv` |
| Table 9 and the benchmark numbers in the text (`num15.tex`) | `make_bench.py` | `pilot15_code/score/` |

Table 1 (`tab_rules.tex`) lists the rules and their outcomes and was written by hand from the plans.

## Rules and tests

The rules for success were written into a plan before the corresponding rows were scored. The outcome was added below them, also when a rule failed. The plans were dated and hashed by us and not publicly registered. Method and settings were developed on data up to June 2025. The final test used United States data from July 2025 to November 2026 and was scored once, on 25 December 2026.

| File | Content |
|---|---|
| `LOCKED_TEST_PLAN.md`, `LOCKED_TEST_LOG.md` | Final test: rules, outcomes, and what happened when |
| `PILOT1_PLAN.md` to `PILOT15_PLAN.md` | One plan per pilot, with rules, outcomes, errors and corrections |
| `THEORY_NOTE.md` | Working notes on the propositions; the article has the final versions |

| Pilot | Question |
|---|---|
| 1 to 6 | How should a planner for caps deal with forecast errors? (German data) |
| 7 | Does the planner `full` also work on United States data? |
| 8 | Can the scheduler quote a carbon limit that it keeps in 90% of cases? |
| 9 | Is `full` better than adapted versions of CWM and CaWoSched? |
| 10 | Does annealing with a check on all error paths improve `full`? |
| 11, 12 | Does one shared budget with a carbon price beat a cap per workflow, and how should the price be steered? |
| 13 | Do minimum cuts and annealing find better schedules at a carbon price? |
| 14 | How much finish time does a forecast error cost under caps and under a price? |
| 15 | Is PriceCut better than the published programs of CaWoSched and CWM? |

The workflows, and the scheduler called `prior`, come from our companion study: https://github.com/smalakar-is-here/carbon-aware-decision-focused-scheduling.

## Folders

| Folder | Content |
|---|---|
| `pilotN_code/`, `pilotN_results/` | Programs and reports of each pilot. Some reports are in the run folders below |
| `kaggle_run*/` | Rows of pilots 4 to 14. `kaggle_run` is pilot 4; in the others the number is the pilot, and letters mark parts of it. Rows are in `out/aNN/rows`, from pilot 8 on in one folder per region (`de/`, `us/`) |
| `locked_code/` | Programs of the final test, with one list of checksums per part (`SHA256_FROZEN_*.txt`) |
| `locked_run/`, `locked_runE/`, `locked_runO/` | Rows of the final test: caps (part T) and shared budget (part P), forecast errors (part E), perfectly split caps (part O) |
| `locked_results/` | Reports of the final test |
| `sens_results/` | Sensitivity to the score of a missed cap |
| `pilot15_code/` | PriceCut, the benchmark, its rows (`kag/*/out`, collected in `score/`) and scores |
| `paper3_draft/` | Scripts for tables and figures, and their output |

## PriceCut

`pilot15_code/pricecut.hpp` is the solver (C++20, no libraries). `pricecut.cpp` runs it on a CaWoSched case and `cwmcut.cpp` on a CWM case. Both need the sources of the rival program, which are included unchanged as `CaWoSched_dfc8e49.tar.gz` and `CWM_50e9ef5.tar.gz`. `check15.py` checks a schedule without sharing code with the search. `cuttest.cpp` compares the cut solver with complete enumeration on 24,715 small instances:

```
g++ -std=c++20 -O2 -o cuttest pilot15_code/cuttest.cpp && ./cuttest
```

Expected output: `tests 24715 wrong 0`.

The instances of the CWM paper are not public. We rebuilt them (`gen_cwm.py`), and CWM gains much less on ours than its paper reports. The comparison with CWM therefore holds for our instances only.

## Computing the rows again

This takes many processor hours, and we have not tested it from this repository. The programs are included as they were run, on Kaggle CPU machines and an 8-core server, and expect the folders of those machines. They also need `numba`, `scipy` and `ortools`. The converted file of the 29 workflows is inside `locked_run/bundle.bin`, an xz-compressed tar file (`lite/wf/workflows.pkl`). Random seeds are fixed, but two results can differ slightly on another machine: PriceCut stops after a time limit, and in the annealing search a rounding difference in the last digit can change the path of the search.

## Not included

- Rows of part X of the final test. The part was dropped by its own rule, and its rows were never scored.
- A first run of pilot 13 with a program error. Its results are void; `PILOT13_PLAN.md` describes the error.
- Our notes on related work and on the design (`NOVELTY_DESIGN.md`, `LITERATURE_CHECK_*.md`), to which some plans refer, and set-up and account files of the servers.

In text files, server addresses, account names and home folders were replaced by `HIDDEN`. For this reason, checksum lists inside subfolders can differ from the files here. Use the list in the top folder: `sha256sum -c SHA256SUMS.txt`.

Files ending in `.pkl` or `.pkl.gz`, also those inside `bundle.bin`, can run code when loaded with Python pickle. Check the checksums first. The quick start does not open any of them.

## Licences and citation

Code: MIT (`LICENSE`). Our result files and documentation: CC BY 4.0 (`LICENSE-DATA.md`). Third-party programs and data keep their own licences (`THIRD_PARTY.md`). To cite this repository, see `CITATION.cff`.

## Use of AI

Claude (Anthropic) proposed and wrote substantial parts of the methods, plans and code, ran the experiments, and helped prepare this documentation. Google Gemini was used to audit parts of the code and the plans. The article's acknowledgments give the full statement.

## Contact

Swagotam Malakar, swagotam.cs@gmail.com
