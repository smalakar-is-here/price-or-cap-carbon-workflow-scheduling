"""Paper 3 pilot 8: carbon quotes. usage: p3_pilot8.py replay 48 | eval 0   (env SHARD=k/n). Rules in PILOT8_PLAN.md."""
import sys, os, time, pickle
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, pandas as pd, r7_engine as G, r7_final as R, p3_loop as P, p3_loop6 as P6
GRID = (.8, .85, .9, .94, .97, 1., 1.03, 1.06, 1.1, 1.15, 1.2, 1.3, 1.5, 2.); LOW = 1e-6
def job(i, w):
    d = X["wf"][i]; vz = d["vz"]; tr = X["Y"][w]; H, Z = tr.shape; N = len(d["order"]); rows = []; RES = X["RES"](w); HT = X["hat"][w]; sd = int(X["hr"][w]); h = np.maximum(1., HT[0]); z0, z1 = np.zeros(N, np.int64), np.zeros(N)
    c = lambda D, B: P.cands(d["order"], 0, D, False, z0, z1, z1, d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"], h, G.SLOT, B, P.CUTS, P.CWS)
    f = c(0, 1e18); now_hat, now_mk = float(f[5][1] @ h.reshape(-1)), f[4][1]; now = float(f[5][1] @ tr.reshape(-1)); r = RES[0]; r = r[np.linspace(0, len(r) - 1, min(120, len(r))).astype(int)]; S = np.maximum(1., h[None] + r).reshape(len(r), -1).T
    for D in R.DL:
        base = float(np.quantile(c(D, LOW)[5] @ S, .9, axis=1).min()); L = G.bounds(d["topo"], d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"], tr, D, G.SLOT)[0]
        for pol, loop in (("open", False), ("loop", True)):
            for k in (0.,) + GRID: T, E, st, _, _ = P6.run(d, vz, tr, HT, RES, D, G.SLOT, base * k if k else LOW, G.W, gen="rand", rule="chance", loop=loop, seed=sd); rows.append((i, w, D, pol + ("_cap" if k else "_min"), k, E, T / 3600, st, base, L, now_hat, now, now_mk / 3600))
    return rows
if __name__ == "__main__":
    what, arg = sys.argv[1], int(sys.argv[2]); t0 = time.time(); m = R.matrix("main", False); M, ix = m.values, m.index
    mod = pickle.load(open("models/main.pkl", "rb")); f = lambda j: R.predict({**mod, "nets": {}}, R.feats(M, ix, j))["ridge"][0]; at = lambda q: ix.get_loc(pd.Timestamp(q, tz="UTC"))
    q = np.array([j for j in range(at("2024-07-01"), at("2025-01-01") - R.H + 1, 5) if not np.isnan(M[j - R.LAG:j + R.H]).any()]); res = np.stack([M[j:j + R.H] for j in q]) - f(q); hq = ix[q].hour.values
    near = {h: np.where(np.minimum((hq - h) % 24, (h - hq) % 24) <= 2)[0] for h in range(24)}
    if what == "eval": w, o = R.starts(m, "S"); o = o[[not np.isnan(M[j - R.LAG:j + R.H]).any() for j in o]]; RES = lambda w: [res[near[(X["h0"][w] + k) % 24]] for k in range(R.H)]
    else:
        z = np.linspace(at("2024-07-02"), at("2025-01-01") - 2 * R.H, arg).astype(int); o = z + np.random.default_rng(8).integers(-12, 13, arg); o = o[[not np.isnan(M[j - R.LAG:j + 2 * R.H]).any() for j in o]]; w = np.arange(len(o))
        RES = lambda w: [(lambda n: res[n[np.abs(q[n] - (o[w] + k)) >= 2 * R.H]])(near[(X["h0"][w] + k) % 24]) for k in range(R.H)]
    X = dict(hr=(ix[o] - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta("1h"), wf=pickle.load(open("../wf/workflows.pkl", "rb")), Y=np.maximum(1., np.stack([M[j:j + R.H] for j in o])), hat=np.stack([f(np.arange(j, j + R.H)) for j in o]), h0=ix[o].hour.values, RES=RES)
    size = [len(d["topo"]) for d in X["wf"]]; Q = sorted([(i, b) for b in range(len(o)) for i in range(len(size))], key=lambda a: -size[a[0]]); job(int(np.argmin(size)), 0); print("compiled", round(time.time() - t0), "starts", len(o), "jobs", len(Q), flush=True)
    k, n = map(int, os.environ.get("SHARD", "0/1").split("/")); lim = int(os.environ.get("MAXJOBS", "0")); Z = []; t1 = time.time()
    for a in Q[k::n][-lim:] if lim else Q[k::n]: Z += job(*a)
    d = pd.DataFrame(Z, columns="wf w D arm k co2 mk start base L now_hat now now_mk".split()); d["week"] = w[d.w.values]; os.makedirs("rows", exist_ok=True); d.to_pickle(f"rows/{what}_{arg}_{k}of{n}.pkl.gz"); print(what, k, n, len(d), "rows, s", round(time.time() - t1), "of", round(time.time() - t0), flush=True)
