"""Pilot 11 step 1b (2024 replay): fairer caps, and the online price. usage (from the Paper 3 folder): p3_step1b.py"""
import sys, glob, numpy as np, pandas as pd; sys.path.insert(0, "pilot11_code")
import p3_step1 as S1, p3_online as ON
def load(z):
    F = glob.glob(f"kaggle_run11b/{z}/out/a*/rows/replay_48_*of40.csv.gz"); d = pd.concat(map(pd.read_csv, F)); K = ["wf", "w", "D", "arm", "v"]; o = pd.concat(map(pd.read_csv, glob.glob(f"kaggle_run11/{z}/out/a*/rows/replay_48_*of40.csv.gz"))); m = o.merge(d, on=K, suffixes=("", "_y")); print(f"\n##### {z}: {len(F)} of 40 files, {len(d)} rows, duplicates {d.duplicated(K).sum()}; repeat of step 1: {len(m)} of {len(o)} rows, largest difference {float((m.co2 - m.co2_y).abs().max())} g, {float((m.mk - m.mk_y).abs().max())} h"); assert len(F) == 40 and len(m) == len(o) and not d.duplicated(K).any(); return d
for z in ("de", "us"):
    d = load(z); p = d[d.arm == "price"]; f = p.groupby("v")[["mk", "co2"]].mean(); now = d[(d.arm == "cap_H") & np.isclose(d.v, 1.)].set_index(["wf", "w", "D"]).B
    for a in ("cap_H", "cap_H0", "cap_P", "cap_P0"):
        for v, g in d[d.arm == a].groupby("v"): T, E = g.mk.mean(), g.co2.mean(); q = S1.at(f, E); print(f"{a} {v:.2f}: finish {T:.3f} h, {E:.2f} g, cap met {100 * (g.co2 <= g.B * (1 + 1e-9)).mean():.1f}% | best single price {q:.3f} h, saves {100 * (1 - q / T):.1f}%")
    h = S1.full(z); K = ["wf", "w", "D"]; J = h[K].drop_duplicates(); print("on the cases of `full`:")
    c = d.merge(J, on=K); fh = c[c.arm == "cap_H"].groupby("v")[["mk", "co2"]].mean()
    for v, g in h.groupby("gamma"): E = g.co2.mean(); print(f"  full {v:.2f}: {E:.2f} g, finish {g.mk.mean():.3f} h | cap_H at the same emissions {S1.at(fh, E):.3f} h | nearest share {fh.index[(fh.co2 - E).abs().argmin()]:.2f}")
    # who pays: slowdown against running at once, at the price nearest to full 0.10
    E = h[np.isclose(h.gamma, .1)].co2.mean(); k = (f.co2 - E).abs().idxmin(); hp = c[(c.arm == "price") & (c.v == k)].merge(h[np.isclose(h.gamma, .1)][K + ["mk", "co2"]], on=K, suffixes=("", "_f")); print(f"price {k:.0f} against full 0.10: later finish in {100 * (hp.mk > hp.mk_f + 1e-9).mean():.0f}% of cases, median finish {hp.mk.median():.2f} against {hp.mk_f.median():.2f} h, 95% point {hp.mk.quantile(.95):.1f} against {hp.mk_f.quantile(.95):.1f} h")
    tab = ON.table(d); print("online price: groups", len(tab[3]))
    for w in (8, 16, None):                               # first 12 groups are the earlier stream, the rest is planned online
        A = tuple(x[:12] for x in tab[:4]) + (None,); Bt = tuple(x[12:] for x in tab[:4]) + (None,); r = []
        for k in range(9, 21, 2):
            B = Bt[1][:, :, k].sum(); pk = ON.online(Bt, B, A, w); T, E = ON.result(Bt, pk); r.append((E.sum() / B, T.mean() / Bt[0][:, :, k].mean()))
        r = np.array(r); print(f"  average of {w or 'all'} past groups: emitted / budget {np.round(r[:, 0], 3)}, finish against the fixed price with hindsight {np.round(r[:, 1], 3)}")
