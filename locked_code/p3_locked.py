"""Paper 3 locked test. usage: p3_locked.py S|T OUTDIR PROCS [JOBSTEP]. S: January to June 2025 (check against stored rows). T: July 2025 to November 2026, needs test_ci.npz.
Calls the unchanged job functions of pilots 7 and 9b. One file per (workflow, start); run again to resume. Prints no scores."""
import sys, os, time, pickle
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, pandas as pd, multiprocessing as mp, r7_final as R, p3_pilot7 as P7, p3_pilot9b as P9
C7 = "wf w D gamma cap arm r feas mk co2 start B L info".split(); C9 = "wf w D gamma cap arm r feas mk co2 start B sec pick".split()
def setup(per):
    m = R.matrix("main", False)
    if per == "T": z = np.load("test_ci.npz"); t = pd.DataFrame(z["M"], columns=m.columns, index=pd.date_range(str(z["start"]), periods=len(z["M"]), freq="h", tz="UTC")); c = m.dropna().index; assert t.index[-1] <= pd.Timestamp("2026-11-30 23:00", tz="UTC") and np.array_equal(t.loc[c].values, m.loc[c].values); m = t
    M, ix = m.values, m.index; mod = pickle.load(open("models/main.pkl", "rb")); f = lambda j: R.predict({**mod, "nets": {}}, R.feats(M, ix, j))["ridge"][0]; at = lambda q: ix.get_loc(pd.Timestamp(q, tz="UTC"))
    q = np.array([j for j in range(at("2024-07-01"), at("2025-01-01") - R.H + 1, 5) if not np.isnan(M[j - R.LAG:j + R.H]).any()]); res = np.stack([M[j:j + R.H] for j in q]) - f(q); hq = ix[q].hour.values; near = {h: np.where(np.minimum((hq - h) % 24, (h - hq) % 24) <= 2)[0] for h in range(24)}
    w, o = R.starts(m, per); h0 = ix[o].hour.values; X = dict(q=mod["q"]["ridge"][0], hr=(ix[o] - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta("1h"), wf=pickle.load(open("../wf/workflows.pkl", "rb")), o=o, Y=np.maximum(1., np.stack([M[j:j + R.H] for j in o])), hat=np.stack([f(np.arange(j, j + R.H)) for j in o]), h0=h0)
    P7.X = dict(X, RES=lambda w: [res[near[(h0[w] + k) % 24]] for k in range(R.H)]); P9.X = dict(X, RES=lambda w: res[near[h0[w] % 24]]); return X, w, ix[o]
def init(per): global X, WK, T0; X, WK, T0 = setup(per)
def job(a):
    i, w, out = a; F = f"{out}/wf{i:02d}_s{w:03d}.csv.gz"
    if os.path.exists(F): return 0
    t = time.time(); d = pd.concat([pd.DataFrame(P7.job(i, w, P7.ARMS), columns=C7).assign(src=7), pd.DataFrame(P9.job(i, w), columns=C9).assign(src=9)]); d["week"] = WK[w]; d["t0"] = str(T0[w]); d["job_s"] = time.time() - t
    d.to_csv(F + ".part", index=False, float_format="%.17g", compression="gzip"); os.replace(F + ".part", F); return 1
if __name__ == "__main__":
    per, out, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); step = int(sys.argv[4]) if len(sys.argv) > 4 else 1; os.makedirs(out, exist_ok=True); X, WK, T0 = setup(per); s = [len(d["topo"]) for d in X["wf"]]
    Q = sorted([(i, w, out) for w in range(0, len(WK), step) for i in range(len(s))], key=lambda a: -s[a[0]]); print("starts", len(WK), "weeks", len(set(WK)), "jobs", len(Q), flush=True); t = time.time(); k = 0
    with mp.get_context("fork").Pool(n, init, (per,)) as pool:
        for j, r in enumerate(pool.imap_unordered(job, Q, chunksize=1), 1):
            if j % 100 == 0: print(j, "of", len(Q), "s", round(time.time() - t), flush=True)
    print("ALL DONE", len(Q), "s", round(time.time() - t), flush=True)
