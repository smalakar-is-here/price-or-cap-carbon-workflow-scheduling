"""2024 tuning of the pooled target. usage (from the Paper 3 folder): p3_tune11.py"""
import sys, io, contextlib, numpy as np, pandas as pd; sys.path.insert(0, "pilot11_code"); import glob, p3_pooled as P
SH = (.45, .5, .55, .6, .7, .8); best = {}
for z in ("de", "us"):
    d = pd.concat(map(pd.read_csv, glob.glob(f"kaggle_run11b/{z}/out/a*/rows/replay_48_*of40.csv.gz"))); t = P.table(d); now = t["now"].sum(); print(f"\n##### {z}: groups {len(t['hr'])}, submissions {t['now'].size}; lowest reachable share {t['E'].sum((0, 1)).min() / now:.3f}")
    for a in ("cap_H", "cap_H0"): c = d[d.arm == a].groupby("v").agg(mk=("mk", "mean"), e=("co2", "sum")); print(a, {float(round(v, 2)): (round(c.mk[v], 2), round(c.e[v] / now, 3)) for v in c.index if any(np.isclose(v, SH))}, "(finish h, emitted share)")
    fx = {s: P.fixed(t, s) for s in SH}; print("fixed price with hindsight", {s: None if k is None else (round(t["T"][:, :, k].mean(), 2), round(t["E"][:, :, k].sum() / now, 3)) for s, k in fx.items()})
    for W in (1, 4, 8, 16):
        for M in (2, 4, 8):
            r = []
            for s in SH: T, E = P.outcome(t, P.run(t, s, W, M)); r.append((T.mean(), E.sum() / (s * now)))
            r = np.array(r); best.setdefault((W, M), []).append(r); print(f"W {W:2d} M {M}: finish {np.round(r[:, 0], 2)} emitted / allowed {np.round(r[:, 1], 3)}")
print("\nshares", SH); rk = sorted((max(x[:, 1].max() for x in v), np.mean([x[:, 0].mean() for x in v]), k) for k, v in best.items()); print("worst emitted / allowed, mean finish, (W, M)"); print(*[(round(a, 4), round(b, 3), k) for a, b, k in rk], sep="\n")
