"""Pilot 12. usage (from the Paper 3 folder): p3_control.py. Rules in PILOT12_PLAN.md."""
import sys, glob, numpy as np, pandas as pd; sys.path.insert(0, "pilot11_code"); import p3_pooled as P, p3_guided as Q
PRICE = np.concatenate([[0.], np.geomspace(1e-3, 30, 28)]); rd = lambda p: pd.concat(map(pd.read_csv, glob.glob(p))); near = lambda l: int(np.argmin(np.abs(np.log(PRICE[1:]) - np.log(l)))) + 1 if l > PRICE[1] / 1.5 else 0
def steer(t, share, l0, upd, wait=96):
    """upd(price, emitted minus allowed so far, last emitted / last allowed) -> next price. Unfinished groups count as planned."""
    G = len(t["hr"]); E0, E, now = t["E0"].sum(1), t["E"].sum(1), t["now"].sum(1); pick = []; l = l0
    for b in range(G):
        if b: e = [E[i, pick[i]] if t["hr"][i] + wait <= t["hr"][b] else E0[i, pick[i]] for i in range(b)]; l = upd(l, sum(e) - share * now[:b].sum(), e[-1] / (share * now[b - 1]))
        pick.append(near(l))
    return np.array(pick)
def last(g, share):
    k = P.fixed(g, share); return PRICE[k] if k is not None else PRICE[int(g["E"].sum((0, 1)).argmin())]
def queue(t, g, s, V, warm):                           # V in units of the mean allowance per group and price
    m = share_mean(t, s); l0 = last(g, s) if warm else 0.; return steer(t, s, l0, lambda l, debt, r: max(0., l0 + debt / (V * m)))
def share_mean(t, s): return s * t["now"][0].sum()
RULE = {"queue": [((V, w), lambda t, g, s, V=V, w=w: queue(t, g, s, V, w)) for V in (.3, 1, 3, 10, 30, 100, 300) for w in (True, False)],
        "dual": [((e,), lambda t, g, s, e=e: steer(t, s, last(g, s), lambda l, debt, r: float(np.clip(l * np.exp(e * (r - 1)), 1e-3, 30)))) for e in (.03, .1, .3, 1., 3.)],
        "last_year": [((q,), lambda t, g, s, q=q: np.full(len(t["hr"]), near(last(g, s * (1 - q))))) for q in (0., .01, .02, .03, .05)],
        "guided": [((14, 12., .01), lambda t, g, s: Q.run(t, g, s, 14, 12., .01))]}
def load(z, year):
    d = rd(f"kaggle_run11b/{z}/out/a*/rows/replay_48_*of40.csv.gz") if year == 2024 else rd(f"kaggle_run11c/{z}/out/a*/rows/eval_0_*of40.csv.gz"); assert not d.duplicated(["wf", "w", "D", "arm", "v"]).any(); t = P.table(d)
    t = Q.dates(t, pd.Timestamp("2024-06-20", tz="UTC") + pd.to_timedelta(t["hr"], unit="h")); assert t["t0"][0].year == t["t0"][-1].year == year; c = rd(f"pilot11_code/clim/{z}/clim_0_*of4.csv.gz"); g = P.table(c); g = Q.dates(g, pd.to_datetime(c.groupby("w").t0.first().loc[g["w"]].values, utc=True)); now = t["now"].sum()
    S = [(a, v, d[(d.arm == a) & np.isclose(d.v, v)].co2.sum() / now) for a, v in (("cap_H", .5), ("cap_H", .6), ("cap_H", .7), ("cap_T", .05), ("cap_T", .1), ("cap_T", .15), ("cap_P", 10), ("cap_P", 12))]; return d, t, g, S, d.groupby("w").week.first().loc[t["w"]].values
def score(t, S, f, g):
    o = [P.outcome(t, f(t, g, s)) for _, _, s in S]; return np.array([(T.mean(), E.sum() / (s * t["now"].sum())) for (T, E), (_, _, s) in zip(o, S)]), o
tune = {z: load(z, 2024) for z in ("de", "us")}; best = {}
for n, L in RULE.items():
    r = [(k, f, np.concatenate([score(tune[z][1], tune[z][3], f, tune[z][2])[0] for z in tune])) for k, f in L]; ok = [x for x in r if x[2][:, 1].max() <= 1.011]; b = min(ok or r, key=lambda x: x[2][:, 0].mean() if ok else x[2][:, 1].max()); best[n] = b[1]; print(f"2024 {n}: chosen {b[0]}, finish {b[2][:, 0].mean():.3f} h, worst emitted/target {b[2][:, 1].max():.4f}, settings within 101.1%: {len(ok)} of {len(r)}")
rng = np.random.default_rng(12)
for z in ("de", "us"):
    d, t, g, S, wk = load(z, 2025); R = {n: score(t, S, f, g) for n, f in best.items()}; ks = [P.fixed(t, s) for _, _, s in S]; lam = [PRICE[k if k is not None else int(t["E"].sum((0, 1)).argmin())] for k in ks]; print(f"\n##### {z} 2025, targets {[round(s, 3) for _, _, s in S]}")
    print("hindsight price: finish %.3f h" % np.mean([t["T"][:, :, near(l) if l else 0].mean() for l in lam]))
    for n, (a, o) in R.items():
        print(f"{n}: finish {a[:, 0].mean():.3f} h, emitted/target mean {a[:, 1].mean():.4f} worst {a[:, 1].max():.4f}, targets above 101%: {(a[:, 1] > 1.01).sum()} of {len(S)}", end="")
        if n != "guided": D = np.mean([((T0 - T) + l * (E0 - E)).mean(1) for (T0, E0), (T, E), l in zip(R["guided"][1], o, lam)], 0); W = pd.Series(D).groupby(wk).mean().values; q = np.quantile(W[rng.integers(0, len(W), (10000, len(W)))].mean(1), [.025, .975]); print(f" | guided minus {n}: {W.mean():+.3f} [{q[0]:+.3f}, {q[1]:+.3f}] weeks {(W < 0).sum()}/{(W > 0).sum()}, better: {q[1] < 0}")
        else: print()
    k = near(np.median(lam)); e = t["E"][:, :, k] - t["E0"][:, :, k]; m = t["E0"][:, :, k]; one = np.sqrt((e ** 2).sum()) / np.sqrt((m ** 2).sum()); grp = np.sqrt(((e.sum(1)) ** 2).sum()) / np.sqrt((m.sum(1) ** 2).sum()); print(f"error of planned emissions at price {PRICE[k]:.3g}: one workflow {100 * one:.1f}%, one group {100 * grp:.1f}%, whole stream {100 * e.sum() / m.sum():+.1f}%; mean correlation of group errors with the next group {np.corrcoef(e.sum(1)[:-1] / m.sum(1)[:-1], e.sum(1)[1:] / m.sum(1)[1:])[0, 1]:+.2f}")
