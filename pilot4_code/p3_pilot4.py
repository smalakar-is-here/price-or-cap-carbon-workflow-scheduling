"""Paper 3 pilot 4: rivals and two kinds of cap; development period only. usage: p3_pilot4.py CFG NWEEKS [OFFSET]"""
import sys, os, time, pickle
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, pandas as pd, multiprocessing as mp, r7_engine as G, r7_final as R, p3_loop as P
ARMS = {"new_scen": dict(mode="scen"), "raw": dict(mode="point"), "cut0.9": dict(mode="point", cut=.9), "cut0.8": dict(mode="point", cut=.8), "cut0.5": dict(mode="point", cut=.5), "margin": dict(mode="point"), "threshold": dict(mode="thresh")}
ARMS |= {f"cvar{q}": dict(mode="cvar", risk=q) for q in (.5, .8, .9)} | {f"chance{q}": dict(mode="chance", risk=q) for q in (.05, .1, .2, .4)} | {f"moment{q}": dict(mode="moment", risk=q) for q in (.1, .3, .5)}
def job(a):
    i, w = a; d = X["wf"][i]; vz = X["vz"] if X["vz"] is not None else d["vz"]; t = d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"]; tr = X["Y"][w]; rows = []; RES = [X["res"][X["near"][(X["h0"][w] + k) % 24]] for k in range(R.H)]
    for D in R.DL:
        L, U, kL = G.bounds(d["topo"], *t, tr, D, G.SLOT); tub = d["tub"] + D * G.SLOT
        HT = np.maximum(1., X["hat"][w][0]); L2, U2, _ = G.bounds(d["topo"], *t, HT, D, G.SLOT)
        for g in R.GAM:
            for cap, B in (("hindsight", L + g * max(0., U - L)), ("advance", L2 + g * max(0., U2 - L2))):
                J = G.bank(d["order"], d["topo"], *t, tr, D, kL, G.SLOT, B, G.W)
                for n, kw in ARMS.items():
                    T, E, k, info = P.run(d, vz, tr, X["mar"][w] if n == "margin" else X["hat"][w], RES, D, G.SLOT, B, G.W, **kw); r, ok = P.score(T, E, B, *J, tub, G.W); rows.append((i, w, D, g, cap, n, r, ok, T / 3600, E, k, B, L, info))
    return rows
if __name__ == "__main__":
    cfg, nw = sys.argv[1], int(sys.argv[2]); off = int(sys.argv[3]) if len(sys.argv) > 3 else 0; t0 = time.time(); m = R.matrix("main", False); M, ix = m.values, m.index; w, o = R.starts(m, "S"); u = np.unique(w)[off::max(1, 25 // nw)][:nw]; s = np.isin(w, u); w, o = w[s], o[s]
    mod = pickle.load(open("models/main.pkl", "rb")); f = lambda j: R.predict({**mod, "nets": {}}, R.feats(M, ix, j))["ridge"][0]
    at = lambda q: ix.get_loc(pd.Timestamp(q, tz="UTC")); q = np.array([j for j in range(at("2024-07-01"), at("2025-01-01") - R.H + 1, 5) if not np.isnan(M[j - R.LAG:j + R.H]).any()]); res = np.stack([M[j:j + R.H] for j in q]) - f(q); hq = ix[q].hour.values
    c = slice(None) if cfg == "main" else slice(R.ONLY[cfg], R.ONLY[cfg] + 1); near = {h: np.where(np.minimum((hq - h) % 24, (h - hq) % 24) <= 2)[0] for h in range(24)}
    hat = np.stack([f(np.arange(j, j + R.H)) for j in o])[..., c].copy()
    X = dict(wf=pickle.load(open("../wf/workflows.pkl", "rb")), Y=np.maximum(1., np.stack([M[j:j + R.H] for j in o]))[..., c].copy(), hat=hat, mar=np.clip(hat + mod["q"]["ridge"][0][c], 1., 1200.), res=res[..., c].copy(), near=near, h0=ix[o].hour.values, vz=None if cfg == "main" else np.zeros(6, np.int64))
    N = lambda a: len(X["wf"][a[0]]["topo"]); Q = sorted([(a, b) for b in range(len(o)) for a in range(len(X["wf"]))], key=lambda a: -N(a)); job(min(Q, key=N)); print("compiled", round(time.time() - t0), "starts", len(o), flush=True)
    k, n = map(int, os.environ.get('SHARD', '0/1').split('/')); Z = [r for a in Q[k::n] for r in job(a)]
    d = pd.DataFrame(Z, columns="wf w D gamma cap arm r feas mk co2 start B L info".split()); d["week"] = w[d.w.values]; os.makedirs("rows", exist_ok=True); d.to_pickle(f"rows/{cfg}_{nw}_{off}_{k}of{n}.pkl.gz"); print(cfg, k, n, len(d), "s", round(time.time() - t0))
