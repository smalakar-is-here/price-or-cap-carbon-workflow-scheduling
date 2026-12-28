"""2024 tuning, round 2. Compares at equal emissions: every per-workflow rule gets the pooled target set to the share it really emitted. usage (from the Paper 3 folder): p3_tune11b.py"""
import sys, glob, numpy as np, pandas as pd; sys.path.insert(0, "pilot11_code"); import p3_pooled as P
SET = [(W, M, s) for W in (8, 16, 32, 999) for M in (4, 8, 16, 32) for s in (0., .01)]; R = {k: [] for k in SET}; C = []
for z in ("de", "us"):
    d = pd.concat(map(pd.read_csv, glob.glob(f"kaggle_run11b/{z}/out/a*/rows/replay_48_*of40.csv.gz"))); t = P.table(d); now = t["now"].sum(); f = pd.DataFrame(dict(T=t["T"].mean((0, 1)), e=t["E"].sum((0, 1)) / now)).sort_values("e"); line = lambda e: float(np.interp(e, f.e, f["T"]))
    for a, v in (("cap_H", .5), ("cap_H", .55), ("cap_H", .6), ("cap_H", .7), ("cap_H", .8), ("cap_P", 10), ("cap_P", 12), ("cap_P0", 10), ("cap_P0", 12)):
        c = d[(d.arm == a) & np.isclose(d.v, v)]; e = c.co2.sum() / now; C.append((z, a, v, round(e, 3), round(c.mk.mean(), 2), round(line(e), 2)))
        for W, M, s in SET: T, E = P.outcome(t, P.run(t, e * (1 - s), W, M)); R[W, M, s].append((T.mean() / c.mk.mean(), E.sum() / (e * now), T.mean() / line(E.sum() / now)))
c = pd.DataFrame(C, columns="region rule level emitted_share finish_h hindsight_price_h".split()); o = [(W, M, s, np.array(r)) for (W, M, s), r in R.items()]; print("setting: W groups, payback M, reserve | worst and mean emitted/allowed | mean finish against the rule, against the hindsight price")
for W, M, s, r in sorted(o, key=lambda x: x[3][:, 0].mean()): print(f"{W:4d} {M:3d} {s:.2f} | {r[:, 1].max():.4f} {r[:, 1].mean():.4f} | {r[:, 0].mean():.3f} {r[:, 2].mean():.3f}")
g = [x for x in o if x[3][:, 1].max() <= 1.01]; b = min(g or o, key=lambda x: x[3][:, 0].mean() if g else x[3][:, 1].max()); print("\nchosen:", b[:3], "| settings that keep every target within 1%:", len(g)); c["pooled_vs_rule"], c["emitted_vs_allowed"] = b[3][:, 0].round(3), b[3][:, 1].round(4); print(c.to_string())
