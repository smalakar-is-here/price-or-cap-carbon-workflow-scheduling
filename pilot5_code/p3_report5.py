"""usage: p3_report5.py DIR   (reads eval_* and replay_* tables, .csv.gz or .pkl.gz). Rules are in PILOT5_PLAN.md."""
import sys, glob, re, numpy as np, pandas as pd
rng = np.random.default_rng(7); rd = lambda f: pd.read_csv(f) if f.endswith("csv.gz") else pd.read_pickle(f)
def load(p):
    F = sorted(f for f in glob.glob(sys.argv[1] + "/**/" + p + "_*of*.gz", recursive=True)); d = pd.concat(map(rd, F)) if F else None
    if d is not None:
        n = int(re.search(r"of(\d+)", F[0])[1]); d["fix"] = np.where(d.feas, np.minimum(d.r, 1.), 1.); dup = d.duplicated(["wf", "w", "D", "gamma", "cap", "arm", "lam"]).sum(); print(f"{p}: {len(F)} of {n} shards, {len(d)} rows, duplicates {dup}, equal arm sizes {d.groupby(['arm', 'lam']).size().nunique() == 1}"); assert len(F) == n and dup == 0, "incomplete"
    return d
def ci(x): x = np.asarray(x); q = np.quantile(x[rng.integers(0, len(x), (10000, len(x)))].mean(1), [.025, .975]); return x.mean(), q[1], "%+.4f [%+.4f, %+.4f] weeks %d/%d better/worse" % (x.mean(), *q, (x < 0).sum(), (x > 0).sum())
rep = load("replay_24"); key = ["arm", "cap", "gamma", "D"]; g = rep.groupby(key + ["lam"]).fix.mean().unstack(); lam = g.idxmin(axis=1); print("\nshare of cap chosen by replay\n", lam.unstack("D").to_string()); print("\nreplay score by share\n", rep.groupby(["arm", "cap", "lam"]).fix.mean().unstack().round(4).to_string())
for off, lab in ((1, "NEW WEEKS (rules judged here)"), (0, "REPEAT WEEKS")):
    d = load(f"eval_{off}")
    if d is None: continue
    print("\n########", lab, "latest finish h", round(d.mk.max(), 1)); pick = d[d.arm != "rand"].merge(lam.rename("pick").reset_index(), on=key); cal = pick[np.isclose(pick.lam, pick.pick)].assign(arm=lambda x: x.arm + "+cal"); one = d[np.isclose(d.lam, 1.)]; a = pd.concat([one, cal])
    for cap in ("hindsight", "advance"):
        e = a[a.cap == cap]; print(f"\n== {cap}\n", e.groupby("arm").agg(fix=("fix", "mean"), met=("feas", "mean"), planned=("info", "mean"), finish_h=("mk", "mean")).round(4).sort_values("fix").to_string()); print("score by share (2025, for information only)\n", d[d.cap == cap].groupby(["arm", "lam"]).fix.mean().unstack().round(4).to_string())
        W = e.groupby(["arm", "week"]).fix.mean().unstack(0); b = "fail" if W.fail.mean() < W.base.mean() else "base"
        for n, x, y, th in (("A1", "fail", "base", -.01), ("A2", "fail", "rand", 0.), ("C1", b + "+cal", b, -.01)): m, hi, s = ci(W[x] - W[y]); print(f"{n} {x} - {y}: {s}   PASS: {bool(m <= th and hi < 0)}")
        q = pd.concat([pd.read_csv(f, usecols=["wf", "w", "D", "gamma", "cap", "arm", "r", "feas", "week"]) for f in glob.glob(f"kaggle_run/out/**/main_12_{off}_*of40.csv.gz", recursive=True)]); q = q[q.cap == cap]; q["fix"] = np.where(q.feas, np.minimum(q.r, 1.), 1.); V = q.groupby(["arm", "week"]).fix.mean().unstack(0); print("same planner in pilots 4 and 5, largest weekly difference", float((V.new_scen - W.base).abs().max())); ch = V[[c for c in V if c.startswith("chance")]].mean().idxmin(); full = b + "+cal"
        m, hi, s = ci(W[full] - V[ch]); print(f"R {full} - {ch}: {s}   PASS: {bool(m <= -.01 and hi < 0)} | uncalibrated {b} - {ch}: {ci(W[b] - V[ch])[2]}")
        print("all parts vs base:", ci(W["fail+cal"] - W.base)[2])
