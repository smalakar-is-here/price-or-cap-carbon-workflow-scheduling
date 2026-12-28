"""Applies the rules in PILOT2_PLAN.md. usage: p3_report2.py PREFIX"""
import numpy as np, pandas as pd, glob, sys
rng = np.random.default_rng(7); F = sorted(glob.glob(f"rows/{sys.argv[1]}_*of*.pkl.gz")); d = pd.concat([pd.read_pickle(f) for f in F]); d["fix"] = np.where(d.feas, d.r, 1.); d["met"] = 100. * d.feas
print(len(F), "shards", len(d), "rows; duplicates", d.duplicated(["wf", "w", "D", "gamma", "arm"]).sum(), "arms complete", d.groupby("arm").size().nunique() == 1)
def ci(x): x = np.asarray(x); b = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); q = np.quantile(b, [.025, .975]); return x.mean(), q[1] < 0, "%+.4f [%+.4f, %+.4f] weeks %d/%d better/worse" % (x.mean(), *q, (x < 0).sum(), (x > 0).sum())
print(d.groupby("arm").agg(fix=("fix", "mean"), strict=("r", "mean"), met=("met", "mean"), finish_h=("mk", "mean"), co2=("co2", "mean"), start=("start", "mean")).round(4).sort_values("fix").to_string())
W = d.groupby(["arm", "week"]).fix.mean().unstack(0); base = W[[a for a in W if a.startswith(("loop_cut", "loop_raw"))]].mean().idxmin(); new = W[["loop_scen", "loop_option"]].mean().idxmin(); print("\nweeks", len(W), "best closed-loop baseline", base, "| best new arm", new)
C = {n: ci(W[a] - W[b]) for n, a, b in (("1 new - best closed-loop baseline", new, base), ("2 loop_option - loop_scen", "loop_option", "loop_scen"), ("3 loop_scen - open_scen", "loop_scen", "open_scen"), ("  loop_scen - best baseline", "loop_scen", base), ("  best baseline loop - open_cut0.9", base, "open_cut0.9"))}
for n, c in C.items(): print(f"{n:36s}", c[2])
v = list(C.values()); print("\nRULE 1:", v[0][0] <= -.03 and v[0][1], "| RULE 2 (keep option value):", v[1][1], "| RULE 3 (closing the loop helps):", v[2][1])
print("\nby allowed delay"); print(d.pivot_table(index="D", columns="arm", values="fix").round(3).to_string()); q = d.pivot_table(index="wf", columns="arm", values="fix"); print("\nworkflows better/worse than best baseline", (q[new] < q[base]).sum(), (q[new] > q[base]).sum())
