"""usage (from the Paper 3 folder): p3_tune10.py. 2024 replay only; choice rule in PILOT10_PLAN.md."""
import glob, numpy as np, pandas as pd
K = ["wf", "w", "D", "gamma"]; M = {}; rng = np.random.default_rng(10)
for z in ("de", "us"):
    F = glob.glob(f"kaggle_run10/{z}/out/a*/rows/replay_48_*of40.csv.gz"); d = pd.concat(map(pd.read_csv, F)); n = d.groupby("arm").size(); print(f"\n{z}: {len(F)} of 40 files, {len(d)} rows, duplicates {d.duplicated(K + ['arm']).sum()}, rows per arm {n.unique()}, starts {d.w.nunique()}"); assert len(F) == 40 and n.nunique() == 1 and not d.duplicated(K + ["arm"]).any()
    d["fix"] = np.where(d.feas, np.minimum(d.r, 1.), 1.); print(d.groupby("arm").agg(score=("fix", "mean"), met=("feas", "mean"), finish_h=("mk", "mean"), co2=("co2", "mean"), sec=("sec", "mean"), sec_max=("sec", "max")).round(4).sort_values("score").to_string())
    W = d.groupby(["arm", "w"]).fix.mean().unstack(0); M[z] = W.mean()
    for a in W.columns.drop("full"): x = (W[a] - W.full).values; q = np.quantile(x[rng.integers(0, len(x), (10000, len(x)))].mean(1), [.025, .975]); print(f"{a} - full: {x.mean():+.4f} [{q[0]:+.4f}, {q[1]:+.4f}] starts {(x < 0).sum()}/{(x > 0).sum()} better/worse")
    print("by delay", d.pivot_table(index="D", columns="arm", values="fix").round(3).to_dict("index"))
m = pd.DataFrame(M).mean(1); c = m[["ls_500", "ls_2000", "ls_2000_r05"]]; print("\nmean of both regions", m.round(4).to_dict(), "\nchosen", c.idxmin(), "| gain over full %.4f, continue: %s" % (m.full - c.min(), bool(m.full - c.min() >= .01)))
