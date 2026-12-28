"""Pilot 11 step 1 (2024 replay). usage (from the Paper 3 folder): p3_step1.py. Mean finish of the best single price against each per-workflow rule at the same total emissions."""
import glob, numpy as np, pandas as pd
def load(z, what="replay_48"):
    F = glob.glob(f"kaggle_run11/{z}/out/a*/rows/{what}_*of40.csv.gz"); d = pd.concat(map(pd.read_csv, F)); K = ["wf", "w", "D", "arm", "v"]; print(f"\n##### {z}: {len(F)} of 40 files, {len(d)} rows, duplicates {d.duplicated(K).sum()}, starts {d.w.nunique()}, jobs {d.groupby(['wf', 'w']).ngroups}"); assert len(F) == 40 and not d.duplicated(K).any() and d.groupby(["arm", "v"]).size().nunique() == 1; return d
def full(z):
    d = pd.concat(map(pd.read_csv, glob.glob(f"kaggle_run10/{z}/out/a*/rows/replay_48_*of40.csv.gz"))); return d[d.arm == "full"]
def at(front, E):                                      # mean time of the price line at mean emissions E (mixing two neighbouring prices); beyond its ends: nan
    f = front.sort_values("co2"); return float(np.interp(E, f.co2, f.mk, left=np.nan, right=f.mk.min()))
if __name__ == "__main__":
    gain = []
    for z in ("de", "us"):
        d = load(z); p = d[d.arm == "price"]; f = p.groupby("v")[["mk", "co2"]].mean(); print("price line (mean finish h, mean g)\n", f.round(3).T.to_string(max_cols=40))
        for a in ("cap_T", "cap_T0"):
            for v, g in d[d.arm == a].groupby("v"):
                T, E = g.mk.mean(), g.co2.mean(); s = 1 - at(f, E) / T; print(f"{a} {v}: finish {T:.3f} h, {E:.2f} g, cap met {100 * (g.co2 <= g.B * (1 + 1e-9)).mean():.1f}% | best single price at the same emissions {at(f, E):.3f} h, saves {100 * s:.1f}%"); gain += [s] if a == "cap_T" and v < .2 else []
        h = full(z); K = ["wf", "w", "D"]
        for v, g in h.groupby("gamma"): q = p.merge(g[K], on=K); ff = q.groupby("v")[["mk", "co2"]].mean(); T, E = g.mk.mean(), g.co2.mean(); print(f"full {v}: rows {len(g)}, finish {T:.3f} h, {E:.2f} g | single price {at(ff, E):.3f} h, saves {100 * (1 - at(ff, E) / T):.1f}%")
        for D, g in d.groupby("D"): ff = g[g.arm == "price"].groupby("v")[["mk", "co2"]].mean(); c = g[(g.arm == "cap_T") & (g.v == .1)]; print(f"delay {D} h, cap_T 0.1: {c.mk.mean():.3f} h, price {at(ff, c.co2.mean()):.3f} h")
        n = p.groupby("wf").co2.mean(); print("share of emissions from the five largest workflows: %.0f%%" % (100 * n.nlargest(5).sum() / n.sum()))
    print("\nmean saving against cap_T at 5, 10, 15%%, both regions: %.1f%% | continue: %s" % (100 * np.mean(gain), bool(np.mean(gain) >= .10)))
