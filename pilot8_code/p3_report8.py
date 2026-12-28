"""usage: p3_report8.py DIR LABEL. Rules in PILOT8_PLAN.md."""
import sys, glob, math, numpy as np, pandas as pd
rng = np.random.default_rng(7); A = .1; ARMS = ["open_min", "open_cap", "loop_min", "loop_cap"]
def ci(x): x = np.asarray(x); q = np.quantile(x[rng.integers(0, len(x), (10000, len(x)))].mean(1), [.025, .975]); return x.mean(), q[1], "%+.4f [%+.4f, %+.4f] weeks %d/%d" % (x.mean(), *q, (x < 0).sum(), (x > 0).sum())
def load(p):
    F = glob.glob(f"{sys.argv[1]}/**/{p}_*of40.csv.gz", recursive=True); d = pd.concat(map(pd.read_csv, F)); print(p, len(F), "of 40 files", len(d), "rows, duplicates", d.duplicated(["wf", "w", "D", "arm", "k"]).sum(), "starts", d.w.nunique()); assert len(F) == 40; return d
def score(d):                       # smallest grid multiple from which every larger one is met; for *_min the realised ratio itself
    d = d.assign(ok=d.co2 <= d.base * d.k * (1 + 1e-9)); K = ["wf", "w", "D"]; out = {}
    for a in ARMS:
        e = d[d.arm == a]
        if a.endswith("_min"): out[a] = (e.set_index(K).co2 / e.set_index(K).base); continue
        t = e.pivot_table(index=K, columns="k", values="ok", aggfunc="first").astype(bool); g = np.array(t.columns); v = np.logical_and.accumulate(t.values[:, ::-1], 1)[:, ::-1]; out[a] = pd.Series(np.where(v.any(1), g[v.argmax(1)], np.inf), t.index)
    return pd.DataFrame(out)
print("######", sys.argv[2]); r, e = load("replay_48"), load("eval_0"); s = score(r); n = r.w.nunique(); lev = math.ceil((n + 1) * (1 - A)) / n; fac = s.groupby("D").agg(lambda x: np.sort(x)[min(len(x) - 1, math.ceil(lev * len(x)) - 1)]); print("conformal level %.4f, factor by allowed delay\n" % lev, fac.round(4).to_string())
K = ["wf", "w", "D"]; out = []
for a in ARMS:
    x = e[e.arm == a].copy(); x["f"] = x.D.map(fac[a])
    if a.endswith("_cap"): x = x[np.isclose(x.k, x.f)]
    x["quote"] = x.f * x.base; x["kept"] = x.co2 <= x.quote * (1 + 1e-9); x["arm"] = a; out.append(x)
q = pd.concat(out); print("rows per policy", q.groupby("arm").size().to_dict()); q["lq"] = np.log(q.quote / q.now_hat); q["lr"] = np.log(q.co2 / q.now)
print("\n", q.groupby("arm").agg(kept=("kept", "mean"), quote_vs_run_now=("lq", lambda v: np.exp(v.mean())), emitted_vs_run_now=("lr", lambda v: np.exp(v.mean())), finish_h=("mk", "mean")).round(4).to_string()); print("\nkept by delay\n", q.groupby(["D", "arm"]).kept.mean().unstack().round(3).to_string(), "\nquote against running now, by delay\n", np.exp(q.groupby(["D", "arm"]).lq.mean().unstack()).round(3).to_string(), "\nfinish h by delay\n", q.groupby(["D", "arm"]).mk.mean().unstack().round(2).to_string())
W = q.groupby(["arm", "week"]).agg(lq=("lq", "mean"), kept=("kept", "mean"), mk=("mk", "mean")); w = lambda a, c: W.loc[a][c]; kept = q.groupby("arm").kept.mean(); op = [a for a in ("open_min", "open_cap") if kept[a] >= .87] or ["open_min", "open_cap"]; b = min(op, key=lambda a: q[q.arm == a].lq.mean())
print("\nQ1 loop_cap kept %.3f PASS: %s; lowest week %.3f" % (kept.loop_cap, bool(kept.loop_cap >= .87), w("loop_cap", "kept").min())); m, hi, t = ci(w("loop_cap", "lq") - w(b, "lq")); print(f"Q2 log quote loop_cap - {b}: {t} PASS: {bool(m <= math.log(.97) and hi < 0)}"); m2, h2, t2 = ci(w("loop_cap", "mk") - w("loop_min", "mk")); m3, _, t3 = ci(w("loop_cap", "lq") - w("loop_min", "lq")); print(f"Q3 finish h loop_cap - loop_min: {t2}; log quote: {t3} PASS: {bool(h2 < 0 and m3 <= math.log(1.02))}"); print("-- log quote loop_min -", b, ci(w("loop_min", "lq") - w(b, "lq"))[2])
