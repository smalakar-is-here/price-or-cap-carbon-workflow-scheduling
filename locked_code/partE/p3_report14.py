"""Rules in PILOT14_PLAN.md (with the correction). usage: p3_report14.py EXPECTED_STARTS GLOB"""
import sys, glob, numpy as np, pandas as pd
PRICE = np.concatenate([[0.], np.geomspace(1e-3, 30, 28)]); rng = np.random.default_rng(14); d = pd.concat(map(pd.read_csv, glob.glob(sys.argv[2], recursive=True))); K = ["w", "wf", "D"]; n = d.groupby(K).ngroups; assert n == int(sys.argv[1]) * 87, n; assert not d.duplicated(K + ["s", "arm", "v"]).any() and d.groupby(["s", "arm", "v"]).size().nunique() == 1
wk = d.groupby("w").week.first(); SC = sorted(d.s.unique()); g = d.groupby(["arm", "v", "s", "w"])[["mk", "co2"]].mean(); P = {s: (g.loc["price"].xs(s, level="s").mk.unstack(0), g.loc["price"].xs(s, level="s").co2.unstack(0)) for s in SC}   # start x price level
def at(s, e):                                             # weights of two neighbouring price levels that give total emissions e at error size s
    E = P[s][1].mean().values; T = P[s][0].mean().values; k = next((j for j in range(len(E) - 1) if E[j] >= e >= E[j + 1]), None); w = np.zeros(len(E))
    if k is None: w[0 if e > E.max() else -1] = 1.; return w, PRICE[int(P[s][0].columns[0 if e > E.max() else -1])], True
    a = (e - E[k + 1]) / max(E[k] - E[k + 1], 1e-12); w[k], w[k + 1] = a, 1 - a; return w, (T[k + 1] - T[k]) / max(E[k] - E[k + 1], 1e-12), False
M1, M2, info = {}, {}, []
for arm in ("cap_H", "cap_T"):
    for v in sorted(d[d.arm == arm].v.unique()):
        c = g.loc[(arm, v)]; e0 = c.xs(0., level="s").co2.mean(); w0, l0, out0 = at(0., e0); t0, x0 = (P[0.][q] @ w0 for q in (0, 1)); q = d[(d.arm == arm) & (d.v == v)]
        for s in SC:
            w, l, out = at(s, e0); t, x = (P[s][q_] @ w for q_ in (0, 1)); M1["price", arm, v, s] = (t - t0) + l0 * (x - x0); a, b = c.xs(s, level="s"), c.xs(0., level="s"); M1["caps", arm, v, s] = a.mk - b.mk; M2["caps", arm, v, s] = (a.mk - b.mk) + l0 * (a.co2 - b.co2); y = q[q.s == s]
            info.append((arm, v, s, a.mk.mean(), t.mean(), a.co2.mean() / e0, (y.co2 > y.B + 1e-9).mean(), M1["caps", arm, v, s].mean(), M2["caps", arm, v, s].mean(), M1["price", arm, v, s].mean(), l0, out or out0))
print(pd.DataFrame(info, columns="arm level s finish_caps finish_price emitted_of_allowed missed loss_caps_M1 loss_caps_M2 loss_price price outside_grid".split()).round(4).to_string(index=False))
W = pd.DataFrame(M1); V = pd.DataFrame(M2); w = {(a, h): pd.DataFrame({s: W[[c for c in W.columns if c[0] == a and c[3] == s and c[1] in h]].mean(axis=1) for s in SC}).groupby(wk.loc[W.index].values).mean() for a in ("caps", "price") for h in (("cap_H", "cap_T"), ("cap_H",), ("cap_T",))}; w["caps M2", ("cap_H", "cap_T")] = pd.DataFrame({s: V[[c for c in V.columns if c[3] == s]].mean(axis=1) for s in SC}).groupby(wk.loc[V.index].values).mean()
print("\nmean loss, h\n", pd.DataFrame({f"{a} {'+'.join(h)}": x.mean() for (a, h), x in w.items()}).round(4).to_string()); A, B = w["caps", ("cap_H", "cap_T")], w["price", ("cap_H", "cap_T")]; N = len(A); ix = rng.integers(0, N, (10000, N)); dif = (A[1.] - B[1.]).values; b = np.quantile(dif[ix].mean(1), [.025, .975]); r = A[1.].mean() / B[1.].mean()
E1 = bool(r >= 3 and b[0] > 0); print(f"\nE1: loss under caps / under a price at s = 1: {r:.2f}; difference {dif.mean():+.3f} h [{b[0]:+.3f}, {b[1]:+.3f}], weeks {(dif > 0).sum()}/{(dif < 0).sum()} PASS: {E1}"); S = [.5, 1., 1.5, 2.]; sl = lambda y: np.polyfit(np.log(S), np.log(np.maximum(y, 1e-6)), 1)[0]
for k, x in w.items(): e = [sl(y) for y in x[S].values[ix[:2000]].mean(1)]; print(f"slope {k[0]} {'+'.join(k[1])}: {sl(x[S].mean().values):.2f} [{np.quantile(e, .025):.2f}, {np.quantile(e, .975):.2f}]")
print("E2 PASS:", bool(sl(B[S].mean().values) >= 1.5 and sl(A[S].mean().values) <= 1.35))
