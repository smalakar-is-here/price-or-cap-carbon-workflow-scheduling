"""Parity check of locked_code/partX/p3_poolX.py on US development rows: old schedules in the place of the new ones, all inputs written in the format of the locked rows. Output must equal pilot13_results/dry_us.txt. usage: dryX.py OUTDIR"""
import sys, glob, os, numpy as np, pandas as pd
O = sys.argv[1]; ID = ["wf", "w", "D"]; KS = np.arange(8, 21); rd = lambda p: pd.concat([pd.read_csv(f).assign(f=os.path.basename(f)) for f in sorted(glob.glob(p))], ignore_index=True)
old = rd("kaggle_run11c/us/out/a*/rows/eval_0_*of40.csv.gz"); old["rk"] = old.groupby("week").w.rank(method="dense").astype(int); w2 = old.groupby(["week", "rk"]).w.first(); w = lambda x, n: x.to_csv(f"{O}/{n}.csv.gz", index=False, float_format="%.17g")
w(old[((old.arm == "price") & old.v.isin(KS)) | ((old.arm == "cap_H") & np.isclose(old.v, 1))], "new"); w(old[(old.arm == "cap_H") & old.v.round(3).isin([.5, .6, .7])].assign(arm="cap_H+"), "caps"); w(old, "old"); c = rd("kaggle_run11b/us/out/a*/rows/replay_48_*of40.csv.gz"); c = c[(c.arm == "price") & c.v.isin(KS)]; w(c, "r24")
off = lambda x: x.assign(off=x.f.str.extract(r"eval_(\d)_")[0].astype(int))
def place(x): x = x.copy(); rk = x.groupby(["off", "week"]).w.rank(method="dense").astype(int); x["w"] = [w2.loc[k] for k in zip(x.week, rk)]; return x
h = off(rd("kaggle_run9b/us/out/a*/rows/eval_*of*.csv.gz")); q = off(rd("kaggle_run7/out/a*/rows/eval_*of40.csv.gz")); w(pd.concat([place(h[(h.cap == "advance") & h.arm.isin(["cwm_1.0", "cawo_0.5"])]), place(q[(q.cap == "advance") & q.arm.isin(["full", "p2_cut0.2"])])]), "rivals")
