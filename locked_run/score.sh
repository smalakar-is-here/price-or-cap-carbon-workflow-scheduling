#!/bin/bash
# Scores the locked test ONCE. usage (from the Paper 3 folder): locked_run/score.sh SCRATCHDIR [with_x]
# Stops if a frozen file has changed or if a result already exists. Rows of Part T are unpacked into SCRATCHDIR.
set -euo pipefail; export PYTHONUTF8=1; T="$1/rowsT"; R=locked_results
[ -e $R ] && { echo "$R exists: the test has been scored already"; exit 1; }
python locked_run/check_frozen.py
mkdir -p "$T"; for n in 01 02 03 04 05 06 07 08 09 10; do tar xf locked_run/out/a$n/rows/T_a$n.tar -C "$T"; done; echo "Part T files: $(find "$T" -name 'wf*_s*.csv.gz' | wc -l)"
mkdir $R; date '+%F %T scoring started' | tee $R/WHEN.txt
python locked_code/p3_locked_report.py "$T" 3857 > $R/partT.txt 2>&1; echo "T done"
PX="${1}/full.csv.gz"; python - "$T" "$PX" <<'P'
import sys, glob, pandas as pd
K = ("full", "cwm_1.0", "cawo_0.5", "p2_cut0.2"); d = pd.concat([x[(x.cap == "advance") & x.arm.isin(K)] for x in map(pd.read_csv, sorted(glob.glob(sys.argv[1] + "/**/wf*_s*.csv.gz", recursive=True)))], ignore_index=True); d.to_csv(sys.argv[2], index=False, float_format="%.17g"); print("rows of the four rivals:", len(d))
P
python locked_code/p3_pooled_report.py "locked_run/out/a*/rows/test_0_*of40.csv.gz" "locked_code/guide/rows/*.csv.gz" "$PX" 3857 > $R/partP.txt 2>&1; echo "P done"
python locked_code/partE/p3_report14.py 133 "locked_runE/us/out/a*/rows/test_*of40.csv.gz" > $R/partE.txt 2>&1; echo "E done"
python locked_code/partO/p3_report14b.py 133 "locked_runE/us/out/a*/rows/test_*of40.csv.gz" "locked_runO/us/out/a*/rows/oracle_*.csv.gz" > $R/partO.txt 2>&1; echo "O done"
if [ "${2:-}" = with_x ]; then python locked_code/partX/p3_poolX.py "new=locked_runXp/us/out/a*/rows/price_test_0_*of160.csv.gz" "caps=locked_runXc/us/out/a*/rows/caps_test_0_*of108.csv.gz" "old=locked_run/out/a*/rows/test_0_*of40.csv.gz" "rivals=$PX" "guide=locked_code/guide/rows/*.csv.gz" "new24=kaggle_run13sr/us/out/a*/rows/price_replay_48_*.csv.gz" "old24=kaggle_run11b/us/out/a*/rows/replay_48_*of40.csv.gz" before=2025-07-01 starts=133 cawo=cawo_0.5 > $R/partX.txt 2>&1; echo "X done"; fi
date '+%F %T scoring finished' | tee -a $R/WHEN.txt; sha256sum $R/*.txt > $R/SHA256SUMS
