"""usage: p3_report6.py DIR6 DIR4 DIR5 (rows of pilots 6, 4 and 5). Rules are in PILOT6_PLAN.md. Score limited to 1; missed cap = 1."""
import sys, glob, numpy as np, pandas as pd
rng = np.random.default_rng(7); K = ["wf", "w", "D", "gamma", "cap"]; U = K + ["arm", "r", "feas", "mk", "co2", "week"]
rd = lambda f: (pd.read_csv(f) if f.endswith("csv.gz") else pd.read_pickle(f))[U + ([] if "eval" not in f or "lam" not in (pd.read_csv(f, nrows=1) if f.endswith("csv.gz") else pd.read_pickle(f)) else ["lam"])]
def ci(x): x = np.asarray(x); q = np.quantile(x[rng.integers(0, len(x), (10000, len(x)))].mean(1), [.025, .975]); return x.mean(), q[1], "%+.4f [%+.4f, %+.4f] weeks %d/%d better/worse" % (x.mean(), *q, (x < 0).sum(), (x > 0).sum())
res = {}
for off, lab in ((1, "NEW WEEKS"), (0, "REPEAT WEEKS")):
    F = [glob.glob(f"{sys.argv[1]}/**/eval_{off}_*.gz", recursive=True), glob.glob(f"{sys.argv[2]}/**/main_12_{off}_*of40.csv.gz", recursive=True), glob.glob(f"{sys.argv[3]}/**/eval_{off}_*.csv.gz", recursive=True)]
    a = pd.concat(map(rd, F[0])); b = pd.concat(map(rd, F[1])); b["arm"] = b.arm.map({"new_scen": "loop_scen", "chance0.1": "loop_chance", "cut0.9": "loop_cut0.9"}); c = pd.concat(map(rd, F[2])); c = c[(c.arm == "rand") & np.isclose(c.lam, 1)].assign(arm="full_scen").drop(columns="lam")
    d = pd.concat([a, b.dropna(subset=["arm"]), c]); n = d.groupby("arm").size(); print(f"\n######## {lab}: files {[len(f) for f in F]}, rows {len(d)}, duplicates {d.duplicated(K + ['arm']).sum()}, rows per arm {n.unique()}"); assert n.nunique() == 1 and not d.duplicated(K + ["arm"]).any()
    d["fix"] = np.where(d.feas, np.minimum(d.r, 1.), 1.); d["can"] = d.groupby(K).feas.transform("any")
    for cap in ("advance", "hindsight"):
        e = d[d.cap == cap]; print(f"\n== {cap} caps; met by some arm {100 * e.can.mean():.1f}%\n", e.groupby("arm").agg(score=("fix", "mean"), met=("feas", "mean"), finish_h=("mk", "mean"), co2=("co2", "mean")).join(e[e.can].groupby("arm").fix.mean().rename("score_if_possible")).round(4).sort_values("score").to_string())
        W = e.groupby(["arm", "week"]).fix.mean().unstack(0); p = W[[x for x in W if x.startswith("p2_")]].mean().idxmin()
        for r, x, y in (("F1", "full", p), ("F2", "open_chance", p), ("F3", "loop_chance", "open_chance"), ("--", "full", "loop_chance"), ("--", "open_scen", p), ("--", "full", "perfect")): m, hi, s = ci(W[x] - W[y]); res[off, cap, r] = (m, hi) if r != "--" else 0; print(f"{r} {x} - {y}: {s}")
        q = e.pivot_table(index="wf", columns="arm", values="fix"); g = W[p] - W.perfect; print("share of the gap to perfect information closed: %.0f%%" % (100 * (W[p] - W.full).mean() / g.mean()), "| workflows better/worse than", p, (q.full < q[p]).sum(), (q.full > q[p]).sum(), "| by delay", e.pivot_table(index="D", columns="arm", values="fix")[["full", p, "perfect"]].round(3).to_dict("index"))
for cap in ("advance", "hindsight"): v = {r: (res[1, cap, r], res[0, cap, r]) for r in ("F1", "F2", "F3")}; print(cap, "F1", bool(v["F1"][0][0] <= -.03 and v["F1"][0][1] < 0 and v["F1"][1][1] < 0), "F2", bool(v["F2"][0][1] < 0), "F3", bool(v["F3"][0][1] < 0), "" if cap == "advance" else "(information only)")
