"""Compares p3_locked.py rows on development weeks with the stored Kaggle rows. usage: p3_parity.py NEWDIR PILOT7DIR PILOT9BDIR"""
import sys, glob, re, pandas as pd
rd = lambda p: pd.concat([pd.read_csv(f) for f in glob.glob(p, recursive=True)]); K = ["wf", "week", "rk", "D", "gamma", "cap", "arm"]
def rank(d): return d.assign(rk=d.groupby("week").w.rank(method="dense").astype(int))
n = rd(sys.argv[1] + "/*.csv.gz"); al = pd.read_csv(sys.argv[4]) if len(sys.argv) > 4 else None
for src, p in ((7, sys.argv[2]), (9, sys.argv[3])):
    o = rank(rd(p + "/**/eval_*of40.csv.gz")); a = n[n.src == src]; k = o.groupby(["week", "w"]).rk.first().reset_index()
    best = None                                            # a sampled run may hold only one start of a week: match by cap value B on both ranks
    parts = []
    for (wk, w), g in a.groupby(["week", "w"]):
        c = [g.assign(rk=r).merge(o[(o.week == wk) & (o.rk == r)], on=K, suffixes=("", "_y")) for r in o[o.week == wk].rk.unique()]; c = min(c, key=lambda m: (m.co2 - m.co2_y).abs().sum() if len(m) else 9e99); assert len(c) == len(g), (src, wk, w, len(c), len(g)); parts.append(c)
    m = pd.concat(parts); print("pilot", src, "rows", len(a), "matched", len(m), "cap result differs", int((m.feas.astype(bool) != m.feas_y.astype(bool)).sum()), "largest relative difference", {c: float(((m[c] - m[c + "_y"]).abs() / m[c].abs().clip(lower=1)).max()) for c in ("r", "mk", "co2", "B")}, "workflows", a.wf.nunique(), "starts", a.w.nunique())
