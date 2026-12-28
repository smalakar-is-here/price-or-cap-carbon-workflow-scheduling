"""Pilot 14b, rules O1 to O3 in PILOT14_PLAN.md. usage: p3_report14b.py EXPECTED_STARTS GLOB_PRICE_ROWS(pilot 14) GLOB_ORACLE_ROWS"""
import sys, glob, numpy as np, pandas as pd
PRICE = np.concatenate([[0.], np.geomspace(1e-3, 30, 28)]); rng = np.random.default_rng(14); K = ["w", "wf", "D"]; n = int(sys.argv[1]) * 87; rd = lambda g: pd.concat(map(pd.read_csv, glob.glob(g, recursive=True)), ignore_index=True); p = rd(sys.argv[2]); p = p[p.arm == "price"]; o = rd(sys.argv[3])
for d in (p, o): assert d.groupby(K).ngroups == n and not d.duplicated(K + ["s", "arm", "v"]).any() and d.groupby(["s", "arm", "v"]).size().eq(n).all()
m = o[o.arm == "price0"].merge(p[p.s == 0], on=K + ["v"], suffixes=("", "_p")); assert len(m) == 4 * n and np.allclose(m.mk, m.mk_p) and np.allclose(m.co2, m.co2_p), "price rows of the two runs differ"
wk = o.groupby("w").week.first(); SC = sorted(o.s.unique()); mean = lambda d: d.groupby(["arm", "v", "s", "w"])[["mk", "co2"]].mean(); g = mean(o); q = mean(p); P = {s: (q.loc["price"].xs(s, level="s").mk.unstack(0), q.loc["price"].xs(s, level="s").co2.unstack(0)) for s in SC}
def at(s, e):
    E = P[s][1].mean().values; T = P[s][0].mean().values; k = next((j for j in range(len(E) - 1) if E[j] >= e >= E[j + 1]), None); w = np.zeros(len(E));
    if k is None: w[0 if e > E.max() else -1] = 1.; OUT.append((s, round(e, 1), round(E[-1], 1))); return w, np.nan      # outside the price grid: last level, as in p3_report14.py
    a = (e - E[k + 1]) / max(E[k] - E[k + 1], 1e-12); w[k], w[k + 1] = a, 1 - a; return w, (T[k + 1] - T[k]) / max(E[k] - E[k + 1], 1e-12)
OUT = []; C, Z, Q, info = {}, {}, {}, []
for v in sorted(o.v.unique()):
    c = g.loc[("cap_O", v)]; z = g.loc[("cap_O0", v)]; b = c.xs(0., level="s"); e0 = b.co2.mean(); w0, l0 = at(0., e0); t0, x0 = (P[0.][i] @ w0 for i in (0, 1))
    for s in SC:
        w, l = at(s, e0); t, x = (P[s][i] @ w for i in (0, 1)); Q[v, s] = (t - t0) + l0 * (x - x0); a = c.xs(s, level="s"); C[v, s] = a.mk - b.mk; y = z.xs(s, level="s"); Z[v, s] = y.mk - b.mk; r = o[(o.v == v) & (o.s == s)]; miss = lambda n: (r[r.arm == n].co2 > r[r.arm == n].B * (1 + 1e-6)).mean()
        info.append((v, s, a.mk.mean(), y.mk.mean(), t.mean(), a.co2.mean() / e0, y.co2.mean() / e0, miss("cap_O"), miss("cap_O0"), C[v, s].mean(), Z[v, s].mean(), Q[v, s].mean()))
I = pd.DataFrame(info, columns="level s finish_cap finish_cap_no_margin finish_price emitted emitted_no_margin missed missed_no_margin loss_cap loss_no_margin loss_price".split()); print(I.round(4).to_string(index=False))
print("outside the price grid (error size, wanted, lowest reached):", OUT)
for vs in (sorted(o.v.unique()), [8, 10, 13]): print("levels", vs, "loss at s = 1: caps %.3f, price %.3f h" % tuple(np.mean([x[v, 1.].mean() for v in vs]) for x in (C, Q)), "| slopes %.2f, %.2f" % tuple(np.polyfit(np.log([.5, 1, 1.5, 2]), np.log([max(np.mean([x[v, s].mean() for v in vs]), 1e-6) for s in (.5, 1., 1.5, 2.)]), 1)[0] for x in (C, Q)))
W = {k: pd.DataFrame({s: pd.DataFrame({v: x[v, s] for v in sorted(o.v.unique())}).mean(axis=1) for s in SC}).groupby(wk).mean() for k, x in (("cap_O", C), ("cap_O0", Z), ("price", Q))}; print("\nmean loss, h\n", pd.DataFrame({k: x.mean() for k, x in W.items()}).round(4).to_string())
N = len(W["price"]); ix = rng.integers(0, N, (10000, N)); i0 = I[I.s == 0]; r0 = i0.finish_cap.mean() / i0.finish_price.mean() - 1; O1 = bool(abs(r0) <= .03); d = (W["cap_O"][1.] - W["price"][1.]).values; b = np.quantile(d[ix].mean(1), [.025, .975]); r = W["cap_O"][1.].mean() / W["price"][1.].mean(); O2 = bool(r >= 3 and b[0] > 0)
print(f"\nO1: finish under perfect caps against price at s = 0: {100 * r0:+.2f}% PASS: {O1}\nO2: loss ratio at s = 1: {r:.2f}; difference {d.mean():+.3f} h [{b[0]:+.3f}, {b[1]:+.3f}] weeks {(d > 0).sum()}/{(d < 0).sum()} PASS: {O2}"); S = [.5, 1., 1.5, 2.]; sl = lambda y: np.polyfit(np.log(S), np.log(np.maximum(y, 1e-6)), 1)[0]; res = {}
for k, x in W.items(): e = [sl(y) for y in x[S].values[ix[:2000]].mean(1)]; res[k] = sl(x[S].mean().values); print(f"slope {k}: {res[k]:.2f} [{np.quantile(e, .025):.2f}, {np.quantile(e, .975):.2f}], from 0.25 to 0.5: {np.log2(max(x[.5].mean(), 1e-6) / max(x[.25].mean(), 1e-6)):.2f}")
print("O3 PASS:", bool(res["cap_O"] <= 1.35 and res["price"] >= 1.5))
