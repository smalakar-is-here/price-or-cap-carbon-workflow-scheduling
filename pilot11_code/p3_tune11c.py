"""2024 tuning, round 3: guided price. usage (from the Paper 3 folder): p3_tune11c.py"""
import sys, glob, numpy as np, pandas as pd; sys.path.insert(0, "pilot11_code"); import p3_pooled as P, p3_guided as Q
SET = [(h, k, s) for h in (14, 28, 45) for k in (3., 6., 12.) for s in (0., .01)]; R = {x: [] for x in SET}; C = []; old = []
for z in ("de", "us"):
    d = pd.concat(map(pd.read_csv, glob.glob(f"kaggle_run11b/{z}/out/a*/rows/replay_48_*of40.csv.gz"))); t = P.table(d); t = Q.dates(t, pd.Timestamp("2024-06-20", tz="UTC") + pd.to_timedelta(t["hr"], unit="h")); assert t["t0"][0] >= pd.Timestamp("2024-07-01", tz="UTC") and t["t0"][-1] < pd.Timestamp("2025-01-01", tz="UTC")
    c = pd.concat(map(pd.read_csv, glob.glob(f"pilot11_code/clim/{z}/clim_0_*of4.csv.gz"))); assert not c.duplicated(["wf", "w", "D", "arm", "v"]).any(); g = P.table(c); g = Q.dates(g, pd.to_datetime(c.groupby("w").t0.first().loc[g["w"]].values, utc=True)); print(z, "groups", len(t["hr"]), "last year", len(g["hr"]), g["t0"][0].date(), g["t0"][-1].date())
    now = t["now"].sum(); f = pd.DataFrame(dict(T=t["T"].mean((0, 1)), e=t["E"].sum((0, 1)) / now)).sort_values("e"); line = lambda e: float(np.interp(e, f.e, f["T"]))
    for a, v in (("cap_H", .5), ("cap_H", .55), ("cap_H", .6), ("cap_H", .7), ("cap_H", .8), ("cap_P", 10), ("cap_P", 12), ("cap_P0", 10), ("cap_P0", 12)):
        x = d[(d.arm == a) & np.isclose(d.v, v)]; e = x.co2.sum() / now; C.append((z, a, v, round(e, 3), round(x.mk.mean(), 2), round(line(e), 2)))
        for s in SET: T, E = P.outcome(t, Q.run(t, g, e, s[0], s[1], s[2])); R[s].append((T.mean() / x.mk.mean(), E.sum() / (e * now), T.mean() / line(E.sum() / now)))
c = pd.DataFrame(C, columns="region rule level emitted_share finish_h hindsight_price_h".split()); o = [(s, np.array(r)) for s, r in R.items()]; print("window days, weight, reserve | worst and mean emitted/allowed | mean finish against the rule, against the hindsight price")
for s, r in sorted(o, key=lambda x: x[1][:, 0].mean()): print(s, f"| {r[:, 1].max():.4f} {r[:, 1].mean():.4f} | {r[:, 0].mean():.3f} {r[:, 2].mean():.3f}")
g = [x for x in o if x[1][:, 1].max() <= 1.01]; b = min(g or o, key=lambda x: x[1][:, 0].mean() if g else x[1][:, 1].max()); print("\nchosen:", b[0], "| settings that keep every target within 1%:", len(g)); c["guided_vs_rule"], c["emitted_vs_allowed"] = b[1][:, 0].round(3), b[1][:, 1].round(4); print(c.to_string())
