"""Paper 3 pilot 3: which past forecast errors should the scenario planner use? Shards instead of a pool. Development data only (2025-01..06, period S of R7). No file after 2025-06-30 is opened.
usage: p3_pilot1.py CFG [nweeks]   CFG = main or only_<area>"""
import sys, os, time, pickle
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, pandas as pd, multiprocessing as mp, r7_engine as G, r7_final as R, p3_plan as P
CUTS = np.array([1., .9, .8, .6, .3]); BASE = [1., .9, .8, .7, .6, .4, .2]
def job(a):
    i, w = a; d = X["wf"][i]; t = d["dur"], d["pw"], X["vz"] if X["vz"] is not None else d["vz"], d["ptr"], d["pi"], d["pc"]; tr = X["Y"][w]; h = X["hat"][w]; mg = X["mar"][w]; out = np.zeros(len(d["topo"]), np.int64); rows = []
    SC = {n: np.maximum(1., h[None] + q * X["res"][ii[w]]).reshape(len(ii[w]), -1).T for n, (ii, q) in X["sets"].items()}
    for D in R.DL:
        L, U, kL = G.bounds(d["topo"], *t, tr, D, G.SLOT); tub = d["tub"] + D * G.SLOT
        for g in R.GAM:
            B = L + g * max(0., U - L); J = G.bank(d["order"], d["topo"], *t, tr, D, kL, G.SLOT, B, G.W)
            def put(name, asg, k, ec=np.nan, em=np.nan):
                r, ok, ms, e = G.score(asg, k, d["topo"], *t, tr, G.SLOT, B, *J, tub, G.W); rows.append((i, w, D, g, name, r, ok, ms / 3600, e, k, B, ec, em))
            for n, f, c in [("old_raw", h, 1.), ("old_cut0.2", h, .2), ("old_margin", mg, 1.), ("old_truth", tr, 1.)]:
                k = G.decide(d["order"], d["topo"], *t, f, D, G.SLOT, B * c, out); put(n, out.copy(), k)
            S, K, T, A = P.candidates(d["order"], d["topo"], *t, h, D, G.SLOT, B, CUTS, G.W); E1 = A @ h.reshape(-1)
            for c in BASE:
                b, *_ = P.pick(T, E1[:, None], B * c, G.W, 1.); put(f"plan_cut{c}", S[b].astype(np.int64), K[b])
            b, *_ = P.pick(T, (A @ mg.reshape(-1))[:, None], B, G.W, 1.); put("plan_margin", S[b].astype(np.int64), K[b])
            for n, sc in SC.items(): b, ec, em, u = P.pick(T, A @ sc, B, G.W, 1.); put(n, S[b].astype(np.int64), K[b], ec, em)
            b, *_ = P.pick(T, (A @ tr.reshape(-1))[:, None], B, G.W, 1.); put("best_of_candidates", S[b].astype(np.int64), K[b])
            S, K, T, A = P.candidates(d["order"], d["topo"], *t, tr, D, G.SLOT, B, CUTS, G.W); b, *_ = P.pick(T, (A @ tr.reshape(-1))[:, None], B, G.W, 1.); put("plan_truth", S[b].astype(np.int64), K[b])
    return rows
if __name__ == "__main__":
    cfg = sys.argv[1]; t0 = time.time(); m = R.matrix("main", False); M, ix = m.values, m.index; w, o = R.starts(m, "S")
    if len(sys.argv) > 2: s = np.isin(w, np.unique(w)[::max(1, len(np.unique(w)) // int(sys.argv[2]))][:int(sys.argv[2])]); w, o = w[s], o[s]
    mod = pickle.load(open("models/main.pkl", "rb")); f = lambda j: R.predict({**mod, "nets": {}}, R.feats(M, ix, j))["ridge"][0]
    at = lambda s: ix.get_loc(pd.Timestamp(s, tz="UTC")); q = np.array([j for j in range(at("2024-07-01"), at("2025-06-30"), 5) if j + R.H <= len(M) and not np.isnan(M[j - R.LAG:j + R.H]).any()])
    res = np.stack([M[j:j + R.H] for j in q]) - f(q); hq = ix[q].hour.values; hat = f(o); c = slice(None) if cfg == "main" else slice(R.ONLY[cfg], R.ONLY[cfg] + 1)
    dh = lambda a: np.minimum((hq - a) % 24, (a - hq) % 24)
    old = at("2025-01-01") - R.H; near = lambda j: dh(ix[j].hour) <= 2; past = lambda j: q + R.H <= j      # a path counts only once all of its hours are in the past
    allp = [np.where(near(j) & past(j))[0] for j in o]; first = [np.where(near(j) & (q <= old))[0] for j in o]; rec = [np.where(near(j) & past(j) & (q >= j - R.H - 90 * 24))[0] for j in o]
    sets = {"scen": (first, 1.), "scen_all": (allp, 1.), "scen_recent90": (rec, 1.), "scen_wide1.3": (first, 1.3), "scen_all_wide1.3": (allp, 1.3), "scen_recent90_wide1.3": (rec, 1.3)}
    X = dict(wf=pickle.load(open("../wf/workflows.pkl", "rb")), Y=np.maximum(1., np.stack([M[j:j + R.H] for j in o]))[..., c].copy(), hat=np.maximum(1., hat)[..., c].copy(), mar=np.clip(hat + mod["q"]["ridge"][0], 1., 1200.)[..., c].copy(), res=res[..., c].copy(), sets=sets, vz=None if cfg == "main" else np.zeros(6, np.int64))
    print({n: (min(map(len, a)), max(map(len, a))) for n, (a, _) in sets.items()}, "starts", len(o), flush=True)
    N = lambda a: len(X["wf"][a[0]]["topo"]); Q = sorted([(a, b) for b in range(len(o)) for a in range(len(X["wf"]))], key=lambda a: -N(a)); job(min(Q, key=N)); print("compiled", round(time.time() - t0), flush=True)
    k, n = map(int, os.environ.get('SHARD', '0/1').split('/')); Z = [r for a in Q[k::n] for r in job(a)]
    d = pd.DataFrame(Z, columns="wf w D gamma arm r feas mk co2 start B ec em".split()); d["week"] = w[d.w.values]; os.makedirs("rows", exist_ok=True); d.to_pickle(f"rows/{cfg}_{k}of{n}.pkl.gz"); print(cfg, k, n, len(d), "s", round(time.time() - t0))
