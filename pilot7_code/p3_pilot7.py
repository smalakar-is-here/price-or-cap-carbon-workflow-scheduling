"""Paper 3 pilot 7 (US grids). usage: p3_pilot7.py eval OFFSET | replay NSTARTS   (env SHARD=k/n)
eval: 12 development weeks of 2025 H1. replay: past starts of 2024 H2, used only to choose lam; their own and overlapping error paths are left out."""
import sys, os, time, pickle
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, pandas as pd, r7_engine as G, r7_final as R, p3_loop as P, p3_loop6 as P5
LAMS = (.85, .9, .95, 1., 1.05)
ARMS = [("open_chance", None, dict(loop=False, rule="chance")), ("loop_chance", None, dict(rule="chance")), ("loop_scen", None, {}), ("full", "rand", dict(rule="chance")), ("perfect", None, {})]
SIMPLE = [("loop_raw", 1.), ("loop_cut0.9", .9), ("loop_cut0.8", .8), ("loop_cut0.5", .5)]
def job(i, w, arms):
    d = X["wf"][i]; vz = d["vz"]; t = d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"]; tr = X["Y"][w]; rows = []; RES = X["RES"](w)
    for D in R.DL:
        L, U, kL = G.bounds(d["topo"], *t, tr, D, G.SLOT); tub = d["tub"] + D * G.SLOT; L2, U2, _ = G.bounds(d["topo"], *t, np.maximum(1., X["hat"][w][0]), D, G.SLOT)
        for g in R.GAM:
            for cap, B in (("hindsight", L + g * max(0., U - L)), ("advance", L2 + g * max(0., U2 - L2))):
                J = G.bank(d["order"], d["topo"], *t, tr, D, kL, G.SLOT, B, G.W)
                for n, gen, kw in arms:
                    true = n == "perfect"; HT = [np.concatenate([tr[k:], np.repeat(tr[-1:], k, 0)]) for k in range(R.H)] if true else X["hat"][w]; RS = [np.zeros((2, *tr.shape))] * R.H if true else RES
                    T, E, k, info, _ = P5.run(d, vz, tr, HT, RS, D, G.SLOT, B, G.W, gen=gen, seed=int(X["hr"][w]), **kw); r, ok = P.score(T, E, B, *J, tub, G.W); rows.append((i, w, D, g, cap, n, r, ok, T / 3600, E, k, B, L, info))
                for n, c in SIMPLE: T, E, k, info = P.run(d, vz, tr, X["hat"][w], RES, D, G.SLOT, B, G.W, mode="point", cut=c); r, ok = P.score(T, E, B, *J, tub, G.W); rows.append((i, w, D, g, cap, n, r, ok, T / 3600, E, k, B, L, info))
                for n, c in (("p2_raw", 1.), ("p2_cut0.9", .9), ("p2_cut0.8", .8), ("p2_cut0.5", .5), ("p2_cut0.2", .2), ("p2_margin", 1.)):
                    out = np.zeros(len(d["topo"]), np.int64); h = X["hat"][w][0]; h = np.ascontiguousarray(np.clip(h + X["q"], 1., 1200.) if n == "p2_margin" else np.maximum(1., h)); o = G.decide(d["order"], d["topo"], *t, h, D, G.SLOT, B * c, out)
                    r, ok, ms, e = G.score(out, o, d["topo"], *t, tr, G.SLOT, B, *J, tub, G.W); rows.append((i, w, D, g, cap, n, r, ok, ms / 3600, e, o, B, L, np.nan))
    return rows
if __name__ == "__main__":
    what, arg = sys.argv[1], int(sys.argv[2]); t0 = time.time(); m = R.matrix("main", False); M, ix = m.values, m.index
    mod = pickle.load(open("models/main.pkl", "rb")); f = lambda j: R.predict({**mod, "nets": {}}, R.feats(M, ix, j))["ridge"][0]; at = lambda q: ix.get_loc(pd.Timestamp(q, tz="UTC"))
    q = np.array([j for j in range(at("2024-07-01"), at("2025-01-01") - R.H + 1, 5) if not np.isnan(M[j - R.LAG:j + R.H]).any()]); res = np.stack([M[j:j + R.H] for j in q]) - f(q); hq = ix[q].hour.values
    near = {h: np.where(np.minimum((hq - h) % 24, (h - hq) % 24) <= 2)[0] for h in range(24)}
    if what == "eval":
        w, o = R.starts(m, "S"); s = np.isin(w, np.unique(w)[arg::2]); w, o = w[s], o[s]; RES = lambda w: [res[near[(X["h0"][w] + k) % 24]] for k in range(R.H)]
    else:                                                             # evenly spaced past starts with random clock hours; room for hourly forecasts up to 72 h later inside 2024
        z = np.linspace(at("2024-07-02"), at("2025-01-01") - 2 * R.H, arg).astype(int); o = z + np.random.default_rng(5).integers(-12, 13, arg); o = o[[not np.isnan(M[j - R.LAG:j + 2 * R.H]).any() for j in o]]; w = np.arange(len(o))
        RES = lambda w: [(lambda n: res[n[np.abs(q[n] - (o[w] + k)) >= 2 * R.H]])(near[(X["h0"][w] + k) % 24]) for k in range(R.H)]
    X = dict(q=mod["q"]["ridge"][0], hr=(ix[o] - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta("1h"), wf=pickle.load(open("../wf/workflows.pkl", "rb")), o=o, Y=np.maximum(1., np.stack([M[j:j + R.H] for j in o])), hat=np.stack([f(np.arange(j, j + R.H)) for j in o]), h0=ix[o].hour.values, RES=RES)
    size = [len(d["topo"]) for d in X["wf"]]; Q = sorted([(i, b) for b in range(len(o)) for i in range(len(size))], key=lambda a: -size[a[0]]); arms = ARMS if what == "eval" else ARMS[:-1]
    job(int(np.argmin(size)), 0, arms); print("compiled", round(time.time() - t0), "starts", len(o), "jobs", len(Q), flush=True)
    k, n = map(int, os.environ.get("SHARD", "0/1").split("/")); lim = int(os.environ.get("MAXJOBS", "0")); Z = []; t1 = time.time()
    for a in Q[k::n][-lim:] if lim else Q[k::n]: Z += job(*a, arms)
    d = pd.DataFrame(Z, columns="wf w D gamma cap arm r feas mk co2 start B L info".split()); d["week"] = w[d.w.values]; os.makedirs("rows", exist_ok=True); d.to_pickle(f"rows/{what}_{arg}_{k}of{n}.pkl.gz"); print(what, k, n, len(d), "rows, s", round(time.time() - t1), "of", round(time.time() - t0), flush=True)
