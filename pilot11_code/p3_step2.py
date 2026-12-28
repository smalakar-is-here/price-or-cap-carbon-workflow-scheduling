"""Pilot 11 step 2. Rules in PILOT11_PLAN.md. usage (from the Paper 3 folder): p3_step2.py de|us"""
import sys, glob, re, numpy as np, pandas as pd; sys.path.insert(0, "pilot11_code"); import p3_pooled as P, p3_guided as Q
z = sys.argv[1]; rng = np.random.default_rng(11); PRICE = np.concatenate([[0.], np.geomspace(1e-3, 30, 28)]); rd = lambda p: pd.concat([pd.read_csv(f).assign(f=f) for f in glob.glob(p)])
F = glob.glob(f"kaggle_run11c/{z}/out/a*/rows/eval_0_*of40.csv.gz"); d = rd(f"kaggle_run11c/{z}/out/a*/rows/eval_0_*of40.csv.gz"); K = ["wf", "w", "D", "arm", "v"]; assert len(F) == 40 and not d.duplicated(K).any() and d.groupby(["arm", "v"]).size().nunique() == 1; assert d.t0.min() >= "2025-01-01" and d.t0.max() < "2025-07-01"
c = rd(f"pilot11_code/clim/{z}/clim_0_*of4.csv.gz"); g = P.table(c); g = Q.dates(g, pd.to_datetime(c.groupby("w").t0.first().loc[g["w"]].values, utc=True)); assert g["t0"][-1] < pd.Timestamp("2024-07-01", tz="UTC")
d["rk"] = d.groupby("week").w.rank(method="dense").astype(int); print(f"##### {z}: 40 of 40 files, {len(d)} rows, starts {d.w.nunique()}, weeks {d.week.nunique()}")
if z == "de": h = pd.read_csv("pilot9_code/de_ref.csv.gz")
else: h = rd("kaggle_run7/out/a*/rows/eval_*of40.csv.gz")
h = h[(h.arm == "full") & (h.cap == "advance")].copy(); o = h.off if "off" in h else h.f.str.extract(r"eval_(\d)_")[0]; h["rk"] = h.assign(o=o).groupby(["o", "week"]).w.rank(method="dense").astype(int); w2 = d.groupby(["week", "rk"]).w.first(); h["w"] = [w2.loc[(a, b)] for a, b in zip(h.week, h.rk)]
def tab(x): t = P.table(x); return Q.dates(t, pd.to_datetime(x.groupby("w").t0.first().loc[t["w"]].values, utc=True)), x.groupby("w").week.first()
def cmp(name, x, sub):                                  # x: rows of the per-workflow rule; sub: the same submissions, all prices
    t, wk = tab(sub); now = t["now"].sum(); x = x.sort_values(["wf", "D"]); e = x.co2.sum() / now; assert len(x) == t["now"].size; T, E = P.outcome(t, Q.run(t, g, e, 14, 12., .01)); X = {q: np.stack([x[x.w == i][q].values for i in t["w"]]) for q in ("mk", "co2")}
    k = P.fixed(t, e); k = t["E"].sum((0, 1)).argmin() if k is None else k; dif = (T - X["mk"] + PRICE[k] * (E - X["co2"])).mean(1); W = pd.Series(dif).groupby(wk.loc[t["w"]].values).mean().values; b = np.quantile(W[rng.integers(0, len(W), (10000, len(W)))].mean(1), [.025, .975])
    s = 1 - T.mean() / X["mk"].mean(); r = E.sum() / (e * now); print(f"{name}: target {e:.3f} of running at once | finish {T.mean():.2f} h against {X['mk'].mean():.2f} h, saves {100 * s:.1f}% (hindsight price {t['T'][:, :, k].mean():.2f} h) | emitted / target {r:.4f} | weekly difference {W.mean():+.3f} [{b[0]:+.3f}, {b[1]:+.3f}] weeks {(W < 0).sum()}/{(W > 0).sum()} | later finish in {100 * (T > X['mk'] + 1e-9).mean():.0f}% of cases, median {np.median(T):.2f} against {np.median(X['mk']):.2f} h"); return s, r, b[1] < 0
allr = []; ok = {}
for n, a, L in (("N2", "cap_T", (.05, .1, .15)), ("N3", "full", (.05, .1, .15)), ("N4", "cap_H", (.5, .6, .7)), ("--", "cap_P", (10, 12)), ("--", "cap_P0", (10, 12))):
    r = []
    for v in L:
        if a == "full": x = h[np.isclose(h.gamma, v)]; sub = d[d.w.isin(x.w.unique())]
        else: x = d[(d.arm == a) & np.isclose(d.v, v)]; sub = d
        r.append(cmp(f"{a} {v}", x, sub))
    if n != "--": ok[n] = bool(np.mean([q[0] for q in r]) >= .10 and all(q[2] for q in r)); allr += r; print(f"{n} mean saving {100 * np.mean([q[0] for q in r]):.1f}% PASS: {ok[n]}")
print("N1 worst emitted / target %.4f PASS: %s" % (max(q[1] for q in allr), bool(max(q[1] for q in allr) <= 1.01)), "|", ok)
