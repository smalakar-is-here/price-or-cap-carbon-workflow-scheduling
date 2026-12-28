"""Structure of the Part O rows and their agreement with the Part E rows. Prints counts and equality only, no scores."""
import glob, numpy as np, pandas as pd
rd = lambda g: pd.concat([pd.read_csv(f) for f in sorted(glob.glob(g))], ignore_index=True)
K = ["w", "wf", "D"]; n = 133 * 87; o = rd("locked_runO/us/out/a*/rows/oracle_*of24.csv.gz"); e = rd("locked_runE/us/out/a*/rows/test_*of40.csv.gz")
print("rows", len(o), "groups", o.groupby(K).ngroups, "expected", n, "duplicates", int(o.duplicated(K + ["s", "arm", "v"]).sum()), "cells complete", bool(o.groupby(["s", "arm", "v"]).size().eq(n).all()), "missing values outside B", int(o.drop(columns="B").isna().sum().sum()))
p = e[(e.arm == "price") & (e.s == 0)]; m = o[o.arm == "price0"].merge(p, on=K + ["v"], suffixes=("", "_p")); print("price rows at perfect knowledge, both parts:", len(m), "expected", 4 * n, "equal", bool(np.allclose(m.mk, m.mk_p) and np.allclose(m.co2, m.co2_p)), "same weeks", bool((m.week == m.week_p).all()))
