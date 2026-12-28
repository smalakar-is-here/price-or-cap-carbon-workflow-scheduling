# Locked test: log

| When (2026-12-25) | What |
|---|---|
| 03:31 | Test data received from Gemini. All four SHA-256 values match Gemini's message. Extraction code read: reported columns only, no carbon values computed. |
| 03:41 | All 15 frozen files and the guide match their saved checksums. `test_ci.npz` built with the frozen program; only counts were printed (`locked_data/make_test_ci.log`). Development series unchanged. |
| 03:44 | 133 of 146 drawn starts usable, 69 of 73 weeks. The other starts touch hours that EIA does not report. 3,857 jobs. |
| 03:44 | Sample (every 29th start, 145 jobs) started on `uiu`. |
| 03:47 | All jobs started on 10 private Kaggle kernels (`locked_run/`). |
| 05:12 | Sample of Part P (file 7 of 40) started on `uiu`. |
| 05:17 | All rows received from Kaggle: 3,857 of 3,857 jobs (Part T), 40 of 40 files (Part P), all checksums and exit codes right. All 145 sample jobs of Part T agree with `uiu` within 1e-9 (largest relative difference 1.4e-13; finish, start, cap and pass/fail identical; 6 rows name another plan with the same outcome). Checked by `locked_run/check_rows.py`, which prints equality only. No score computed or seen. |
| 05:20 | Part P sample (21,825 rows of file 7) agrees with Kaggle: all finish times, starts and prices identical, emissions within 6e-16 (relative). Both parts are ready to be scored once pilot 13 is frozen or dropped. |
| 05:33 | Part E added to the plan and its programs frozen, before any score of any part. Computation started on Kaggle (`locked_runE/`). |
| 05:46 | Part O added to the plan and frozen, before any score of any part. Computation started on Kaggle (`locked_runO/`). |
| 05:55 | Part E rows complete: 40 of 40 files, checksums and exit codes right, 65,250 sample rows equal on `uiu`. Not scored yet. |
| 05:58 | Scoring script of Part O corrected (it stopped when a target lay outside the price grid; now the last level is used and named). Seen on 2024 data; no test score exists. New checksum in `SHA256_FROZEN_PART_O.txt`, old one kept in `..._first.txt`. Rules unchanged. |
| 06:09 | Part O rows complete: 24 of 24 files, checksums and exit codes right, 601,692 rows, every start, workflow and delay present once, price rows at perfect knowledge equal to those of Part E (`locked_runO/check_rowsO.py`, counts and equality only). Sample (4 of 24 files) started on `uiu`. Not scored. |
| 06:25 | Part X added to the plan and its programs frozen, conditional on step 2 of pilot 13 (no result of step 2 exists yet). |
| 06:30 | Part O sample (4 of 24 files, 100,308 rows) equal on `uiu` and Kaggle, largest relative difference 6e-16. Part O ready. |
| 07:02 | Computation of Part X rows started on Kaggle to save time, before step 2 of pilot 13 is scored. They are scored only if B1 and B2 pass; otherwise they stay unread. |
| 15:43 | Pilot 13, step 2, scored on 2025 development data: B1 and B3 passed, B2 failed in both regions. **Part X is dropped, as its condition says.** Its rows (computed on Kaggle until 08:55) are not scored and not looked at. |
| 15:43 | Pilot 13 is closed, so the condition for scoring parts T, P, E and O is met. Scoring starts with `locked_run/score.sh`, once. |
| 15:44 to 15:49 | **Scored once**: parts T, P, E and O. All ten tests passed (T1 to T3, P1, P2, E1, E2, O1 to O3). Reports and checksums in `locked_results/`. Outcome in `LOCKED_TEST_PLAN.md`. From here on nothing in method, rivals or rules may change. |

**Order of work.** The rows are computed but **not scored** until pilot 13 (exact task timing at a carbon price) is either frozen or dropped. A new method designed after seeing test scores could not be tested on the same data. The frozen tests T1 to T3, P1 and P2 do not change.
