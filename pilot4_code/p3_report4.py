"""Applies the rule in PILOT4_PLAN.md. usage: p3_report4.py ROWS_DIR"""
import numpy as np, pandas as pd, glob, sys
rng = np.random.default_rng(7); F = glob.glob(sys.argv[1] + "/**/main_12_*_*of40.csv.gz", recursive=True)
def ci(x): x = np.asarray(x); q = np.quantile(x[rng.integers(0, len(x), (10000, len(x)))].mean(1), [.025, .975]); return x.mean(), q[1], "%+.4f [%+.4f, %+.4f] weeks %d/%d better/worse" % (x.mean(), *q, (x < 0).sum(), (x > 0).sum())
for off, lab in ((1, "NEW WEEKS (the rule is judged here)"), (0, "PILOT 2 WEEKS (fair rerun of the cut arms)")):
    f = [x for x in F if f"main_12_{off}_" in x]
    if not f: continue
    d = pd.concat(map(pd.read_csv, f)); k = ["wf", "w", "D", "gamma", "cap", "arm"]; d["fix"] = np.where(d.feas, d.r, 1.); print(f"\n######## {lab}: {len(f)} of 40 shards, {len(d)} rows, duplicates {d.duplicated(k).sum()}, equal arm sizes {d.groupby('arm').size().nunique() == 1}, latest finish h {d.mk.max():.1f}")
    for cap in ("hindsight", "advance"):
        e = d[d.cap == cap]; poss = e.groupby(k[:4]).feas.any(); print(f"\n== {cap} cap; met by at least one arm in {100 * poss.mean():.1f}% of cases"); g = e.groupby("arm").agg(fix=("fix", "mean"), met=("feas", "mean"), finish_h=("mk", "mean"), co2=("co2", "mean"), start=("start", "mean")).round(4).sort_values("fix"); print(g.to_string())
        W = e.groupby(["arm", "week"]).fix.mean().unstack(0); riv = [a for a in W if a != "new_scen"]; b = W[riv].mean().idxmin(); m, hi, s = ci(W.new_scen - W[b]); print(f"new_scen - best rival ({b}): {s}   PASS: {bool(m <= -.03 and hi < 0)}")
        for fam in ("cut", "cvar", "chance", "moment", "threshold", "margin", "raw"): a = W[[x for x in riv if x.startswith(fam)]].mean().idxmin(); print(f"   against best {fam:9s} {a:10s} {ci(W.new_scen - W[a])[2]}")
        q = e.pivot_table(index="wf", columns="arm", values="fix"); print("   workflows better/worse than best rival", (q.new_scen < q[b]).sum(), (q.new_scen > q[b]).sum(), "| by delay", (e.pivot_table(index="D", columns="arm", values="fix")[["new_scen", b]].round(3)).to_dict("index"))
