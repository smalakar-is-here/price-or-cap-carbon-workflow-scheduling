"""Paper 3 pilot 1: development data only (2025-01..06, period S of R7). No file after 2025-06-30 is opened.
usage: p3_pilot1.py CFG [nweeks]   CFG = main or only_<area>"""
import sys, os, time, pickle
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, pandas as pd, multiprocessing as mp, r7_engine as G, r7_final as R, p3_plan as P
CUTS = np.array([1., .9, .8, .6, .3]); BASE = [1., .9, .8, .7, .6, .4, .2]
def job(a):
    i, w = a; d = X["wf"][i]; t = d["dur"], d["pw"], X["vz"] if X["vz"] is not None else d["vz"], d["ptr"], d["pi"], d["pc"]; tr = X["Y"][w]; h = X["hat"][w]; mg = X["mar"][w]; out = np.zeros(len(d["topo"]), np.int64); rows = []
    RS = X["res"][X["rh"][w]]; SC = np.maximum(1., h[None] + RS).reshape(len(RS), -1).T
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
            b, ec, em, u = P.pick(T, A @ SC, B, G.W, 1.); put("scen", S[b].astype(np.int64), K[b], ec, em)
            b, *_ = P.pick(T, (A @ tr.reshape(-1))[:, None], B, G.W, 1.); put("best_of_candidates", S[b].astype(np.int64), K[b])
            S, K, T, A = P.candidates(d["order"], d["topo"], *t, tr, D, G.SLOT, B, CUTS, G.W); b, *_ = P.pick(T, (A @ tr.reshape(-1))[:, None], B, G.W, 1.); put("plan_truth", S[b].astype(np.int64), K[b])
    return rows
if __name__ == "__main__":
    cfg = sys.argv[1]; t0 = time.time(); m = R.matrix("main", False); M, ix = m.values, m.index; w, o = R.starts(m, "S")
    if len(sys.argv) > 2: s = np.isin(w, np.unique(w)[::max(1, len(np.unique(w)) // int(sys.argv[2]))][:int(sys.argv[2])]); w, o = w[s], o[s]
    mod = pickle.load(open("models/main.pkl", "rb")); f = lambda j: R.predict({**mod, "nets": {}}, R.feats(M, ix, j))["ridge"][0]
    at = lambda s: ix.get_loc(pd.Timestamp(s, tz="UTC")); q = np.array([j for j in range(at("2024-07-01"), at("2025-01-01") - R.H + 1, 5) if not np.isnan(M[j - R.LAG:j + R.H]).any()])
    res = np.stack([M[j:j + R.H] for j in q]) - f(q); hq = ix[q].hour.values; hat = f(o); c = slice(None) if cfg == "main" else slice(R.ONLY[cfg], R.ONLY[cfg] + 1)
    dh = lambda a: np.minimum((hq - a) % 24, (a - hq) % 24)
    X = dict(wf=pickle.load(open("../../CARBONLGMH_R7/out2/workflows.pkl", "rb")), Y=np.maximum(1., np.stack([M[j:j + R.H] for j in o]))[..., c].copy(), hat=np.maximum(1., hat)[..., c].copy(), mar=np.clip(hat + mod["q"]["ridge"][0], 1., 1200.)[..., c].copy(), res=res[..., c].copy(), rh=[np.where(dh(ix[j].hour) <= 2)[0] for j in o], vz=None if cfg == "main" else np.zeros(6, np.int64))
    print("residual paths per start", min(map(len, X["rh"])), max(map(len, X["rh"])), "starts", len(o), flush=True)
    N = lambda a: len(X["wf"][a[0]]["topo"]); Q = sorted([(a, b) for b in range(len(o)) for a in range(len(X["wf"]))], key=lambda a: -N(a)); job(min(Q, key=N)); print("compiled", round(time.time() - t0), flush=True)
    with mp.get_context("fork").Pool(7) as p: Z = [r for x in p.imap_unordered(job, Q, chunksize=1) for r in x]
    d = pd.DataFrame(Z, columns="wf w D gamma arm r feas mk co2 start B ec em".split()); d["week"] = w[d.w.values]; os.makedirs("rows", exist_ok=True); d.to_pickle(f"rows/{cfg}{'_t' if len(sys.argv) > 2 else ''}.pkl.gz"); print(cfg, len(d), "s", round(time.time() - t0))
    d["fix"] = np.where(d.feas, d.r, 1.); print(d.groupby("arm").agg(fix=("fix", "mean"), strict=("r", "mean"), feas=("feas", "mean"), mk=("mk", "mean"), co2=("co2", "mean")).round(4).sort_values("fix").to_string())
    if cfg == "main":
        k = "wf w D gamma".split()
        z = pd.read_pickle("../../CARBONLGMH_R7/final/rows/main_S.pkl.gz"); z = z[z.fc == "ridge"]
        if len(sys.argv) == 2:
            for a, b in (("old_raw", "raw"), ("old_cut0.2", "cut"), ("old_margin", "margin")): e = d[d.arm == a].merge(z[z.kind == b], on=k); print("parity", a, len(e), "max diff", abs(e.r_x - e.r_y).max(), "feasibility mismatches", (e.feas_x != e.feas_y).sum())
