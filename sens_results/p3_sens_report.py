"""usage (from the Paper 3 folder): p3_sens_report.py. Exploratory; advance caps first. A missed cap costs pen; a met cap at most pen."""
import tarfile, zipfile, io, glob, numpy as np, pandas as pd
rng = np.random.default_rng(12); K = ["wf", "w", "D", "gamma", "cap", "arm"]; V = ["r", "mk", "co2", "B"]
def ci(x): x = np.asarray(x); q = np.quantile(x[rng.integers(0, len(x), (10000, len(x)))].mean(1), [.025, .975]); return "%+.4f [%+.4f, %+.4f] weeks %d/%d better/worse" % (x.mean(), *q, (x < 0).sum(), (x > 0).sum())
t = tarfile.open("sens_results/sens_all.tar.gz"); g = lambda p: pd.concat([pd.read_csv(io.BytesIO(t.extractfile(m).read())) for m in t.getmembers() if m.name.startswith(p) and m.name.endswith(".csv")]); d = g("sens_rows/"); n = d.groupby("arm").size(); print(len(d), "rows, jobs", len(d[["wf", "w"]].drop_duplicates()), "duplicates", d.duplicated(K).sum(), "rows per arm", n.unique(), "weeks", d.week.nunique())
z = zipfile.ZipFile("GEMINI_OUTPUT/05_sens_rows.zip"); q = pd.concat([pd.read_csv(io.BytesIO(z.read(f))) for f in z.namelist() if f.endswith(".csv")])
def cmp(name, e):
    m = d.merge(e, on=K, suffixes=("", "_y")); rel = {c: float(((m[c] - m[c + "_y"]).abs() / m[c].abs().clip(lower=1)).max()) for c in V}; print(f"{name}: jobs {len(e[['wf', 'w']].drop_duplicates())}, rows {len(e)}, matched {len(m)}, cap result differs {int((m.feas != m.feas_y).sum())}, largest relative difference {rel}")
cmp("Gemini", q); cmp("held-back jobs", g("t1/"))
ref = pd.concat([pd.read_csv(f) for f in glob.glob("kaggle_run/out/a*/rows/*.csv.gz")]); ref = ref[ref.arm == "new_scen"]; k = ["wf", "week", "w", "D", "gamma", "cap"]; b = d[d.arm == "scen_paths30"][k + ["B"]]; ref = ref.merge(b, on=k, suffixes=("", "_y")); ref = ref[(ref.B - ref.B_y).abs() <= 1e-9 * ref.B]; print("120-path reference (pilot 4, same cases and caps): rows", len(ref), "duplicates", ref.duplicated(k).sum()); assert len(ref) == len(b) and not ref.duplicated(k).any()
for cap in ("advance", "hindsight"):
    e = d[d.cap == cap].copy(); print(f"\n== {cap} caps")
    e["fix"] = np.where(e.feas, np.minimum(e.r, e.pen), e.pen); W = e.groupby(["arm", "week"]).fix.mean().unstack(0); S = e.groupby("arm").agg(score=("fix", "mean"), met=("feas", "mean"), finish_h=("mk", "mean"), co2=("co2", "mean")).round(4)
    for p in ("pen0.5", "pen2.0"): s = S[S.index.str.endswith(p)].sort_values("score"); print(f"missed cap costs {p[3:]}\n", s.to_string()); print("scen - chance0.1:", ci(W[f"scen_{p}"] - W[f"chance0.1_{p}"]), "| scen - cut0.9:", ci(W[f"scen_{p}"] - W[f"cut0.9_{p}"]))
    if True:
        x = ref[(ref.cap == cap)].copy(); x["fix"] = np.where(x.feas, np.minimum(x.r, 1.), 1.); W["scen_paths120"] = x.groupby("week").fix.mean(); print("main study, 120 paths: rows", len(x))
    for a in sorted([a for a in W if "paths" in a], key=lambda a: int(a[10:])): print(a, "score %.4f" % W[a].mean(), "" if a == "scen_paths120" or "scen_paths120" not in W else "| minus 120 paths: " + ci(W[a] - W.scen_paths120))
