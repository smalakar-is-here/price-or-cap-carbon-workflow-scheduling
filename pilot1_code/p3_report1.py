"""Applies the rule in PILOT1_PLAN.md."""
import numpy as np, pandas as pd, glob
rng = np.random.default_rng(7); L = lambda c: pd.read_pickle(f"rows/{c}.pkl.gz").assign(fix=lambda d: np.where(d.feas, d.r, 1.), met=lambda d: 100. * d.feas)
def ci(x): x = np.asarray(x); b = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); return "%+.4f [%+.4f, %+.4f] weeks %d/%d better/worse" % (x.mean(), *np.quantile(b, [.025, .975]), (x < 0).sum(), (x > 0).sum())
d = L("main"); m = d.groupby("arm").agg(fix=("fix", "mean"), strict=("r", "mean"), met=("met", "mean"), finish_h=("mk", "mean"), co2=("co2", "mean")).round(4).sort_values("fix"); print(m.to_string())
W = d.groupby(["arm", "week"]).fix.mean().unstack(0); base = [a for a in W if a.startswith(("plan_cut", "old_cut", "old_margin", "plan_margin"))]; b = W[base].mean().idxmin(); print("\nweeks", len(W), "best baseline:", b)
for a in (b, "old_cut0.2", "plan_margin", "old_raw", "plan_cut1.0"): print(f"scen - {a:12s}", ci(W.scen - W[a]))
print("room left: best_of_candidates - scen", ci(W.best_of_candidates - W.scen)); print("room left: plan_truth - scen", ci(W.plan_truth - W.scen))
for k in ("D", "gamma"): print("\nby", k); print(d[d.arm.isin(["scen", b, "old_cut0.2", "old_raw", "plan_truth"])].pivot_table(index=k, columns="arm", values="fix").round(4).to_string())
s = d[d.arm == "scen"].copy(); s["bin"] = pd.cut(s.em, [-.01, .05, .2, .4, .6, .8, 1.]); print("\npredicted vs actual miss share (scen)"); print(s.groupby("bin", observed=True).agg(n=("em", "size"), predicted=("em", "mean"), actual=("feas", lambda v: 1 - v.mean())).round(3).to_string()); print("expected cost", round(s.ec.mean(), 4), "actual", round(s.fix.mean(), 4))
v = (W.scen - W[b]).values; wf = d.pivot_table(index="wf", columns="arm", values="fix"); q = wf.scen - wf[b]; print("\nworkflows better/worse", (q < 0).sum(), (q > 0).sum(), "leave-one-out", round(min(q.drop(i).mean() for i in q.index), 4), round(max(q.drop(i).mean() for i in q.index), 4))
one = []
for f in sorted(glob.glob("rows/only_*.pkl.gz")):
    e = pd.read_pickle(f); e["fix"] = np.where(e.feas, e.r, 1.); w = e.groupby("arm").fix.mean(); one.append(w.scen - w.old_raw); print("\n" + f, len(e.week.unique()), "weeks", w.sort_values().round(4).to_dict())
bs = v[rng.integers(0, len(v), (10000, len(v)))].mean(1); print("\nRULE 1 (<= -0.03):", v.mean() <= -.03, "| RULE 2 (interval below 0):", np.quantile(bs, .975) < 0, "| RULE 3 (<= +0.02, mean of areas):", np.mean(one) <= .02 if len(one) == 3 else "incomplete", np.round(one, 4))
