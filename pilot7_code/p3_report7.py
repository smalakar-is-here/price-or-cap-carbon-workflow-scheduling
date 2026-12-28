"""usage: p3_report7.py DIR. Rules are in PILOT7_PLAN.md. Score limited to 1; missed cap = 1."""
import sys, glob, numpy as np, pandas as pd
rng = np.random.default_rng(7); K = ["wf", "w", "D", "gamma", "cap"]; F = glob.glob(sys.argv[1] + "/**/eval_*of40.csv.gz", recursive=True)
def ci(x): x = np.asarray(x); q = np.quantile(x[rng.integers(0, len(x), (10000, len(x)))].mean(1), [.025, .975]); return x.mean(), q[1], "%+.4f [%+.4f, %+.4f] weeks %d/%d better/worse" % (x.mean(), *q, (x < 0).sum(), (x > 0).sum())
d = pd.concat([pd.read_csv(f).assign(off=int(f.split("eval_")[1][0])) for f in F]); n = d.groupby("arm").size(); dup = d.duplicated(["off"] + K + ["arm"]).sum(); print(f"{len(F)} of 80 files, {len(d)} rows, duplicates {dup}, rows per arm {n.unique()}, weeks {d.week.nunique()}, latest finish h {d.mk.max():.1f}"); assert len(F) == 80 and dup == 0 and n.nunique() == 1
d["fix"] = np.where(d.feas, np.minimum(d.r, 1.), 1.); d["can"] = d.groupby(["off"] + K).feas.transform("any")
for cap in ("advance", "hindsight"):
    e = d[d.cap == cap]; print(f"\n== {cap} caps{'' if cap == 'advance' else ' (information only)'}; met by some arm {100 * e.can.mean():.1f}%\n", e.groupby("arm").agg(score=("fix", "mean"), met=("feas", "mean"), finish_h=("mk", "mean"), co2=("co2", "mean")).join(e[e.can].groupby("arm").fix.mean().rename("score_if_possible")).round(4).sort_values("score").to_string())
    W = e.groupby(["arm", "week"]).fix.mean().unstack(0); p, l = [W[[x for x in W if f(x)]].mean().idxmin() for f in (lambda x: x[:3] == "p2_", lambda x: x == "loop_raw" or x[:8] == "loop_cut")]; q = e.pivot_table(index="wf", columns="arm", values="fix")
    for r, y, th in (("G1", p, -.03), ("G2", l, 0.)): m, hi, s = ci(W.full - W[y]); print(f"{r} full - {y}: {s}   PASS: {bool(m <= th and hi < 0)} | workflows {(q.full < q[y]).sum()}/{(q.full > q[y]).sum()}")
    for x, y in (("open_chance", p), ("loop_chance", "open_chance"), ("full", "loop_chance"), (l, p), ("full", "perfect")): print(f"-- {x} - {y}: {ci(W[x] - W[y])[2]}")
    print("share of the gap to perfect information closed: %.0f%%" % (100 * (W[p] - W.full).mean() / (W[p] - W.perfect).mean()), "| by delay", e.pivot_table(index="D", columns="arm", values="fix")[["full", l, p, "perfect"]].round(3).to_dict("index"))
