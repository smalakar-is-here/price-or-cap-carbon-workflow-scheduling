"""Same description as where_split.py for the locked test rows (after scoring; no rule)."""
import runpy, sys, re
s = open("pilot14_code/where_split.py", encoding="utf-8").read(); s = s.replace('(("2024", f"kaggle_run14r/{z}/out/a*/rows/*.csv.gz"), ("2025", f"kaggle_run14/{z}/out/a*/rows/eval_*.csv.gz"))', '(("locked test", "locked_runE/us/out/a*/rows/test_*of40.csv.gz"),)'); assert "locked test" in s; sys.argv = ["x", "us"]; exec(compile(s, "where_split", "exec"))
