"""Pilot 13 step 1: one plan at submission. usage: p3_diag13.py replay NSTARTS EVERY  (env SHARD=k/n)"""
import sys, os, time
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, pandas as pd, r7_engine as G, p3_loop as P, p3_ls as LS, p3_cut as K, p3_data13 as DT
CW = np.array([0., .02, .05, .1, .2, .35, .5, .65, .8, .9, .97, 1.]); ONE = np.array([1.]); LAM = (.031, .098, .31)
def succ(d):
    N = len(d["order"]); S = [[] for _ in range(N)]
    for t in range(N):
        for k in range(d["ptr"][t], d["ptr"][t + 1]): S[d["pi"][k]].append(t)
    q = np.zeros(N + 1, np.int64); q[1:] = np.cumsum([len(x) for x in S]); return q, np.array([y for x in S for y in x], np.int64)
def one(i, w, D):
    d = X["wf"][i]; vz = d["vz"]; H, Z = X["Y"][w].shape; N = len(d["order"]); z = np.zeros(N, np.int64); f = np.zeros(N); rows = []; sp, si = succ(d); rank = np.argsort(d["order"])
    for info, tr in (("forecast", np.maximum(1., X["hat"][w][0])), ("true", X["Y"][w])):
        t = time.time(); c = P.cands(d["order"], 0, D, False, z, f, f.copy(), d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"], tr, G.SLOT, 1e15, ONE, CW); e = c[5] @ tr.reshape(-1); t1 = time.time() - t; val = lambda s: (s[2].max() / 3600., K.emit(s[0], s[1], s[2], d["pw"], vz, X["Y"][w], G.SLOT))
        for lam in LAM:
            J = c[4] / 3600. + lam * e; b = int(np.argmin(J)); s0 = (c[0][b], c[1][b], c[2][b]); P.check(d, *s0); r = [("list", J[b], s0, t1)]; t = time.time(); best, s1, lb, mu, log = K.solve(d, vz, tr, lam, D, J[b]); s1 = s1 or s0; P.check(d, *s1); assert D * G.SLOT + 1e-6 >= s1[1].min(); r.append(("cut", best, s1, time.time() - t)); t = time.time()
            q = min(3, len(log) - 1); r.append(("cut4", log[q][1], None, np.nan)); x = tr.reshape(-1, 1).copy(); a, s, g, ok, _ = LS.improve(s0[0].copy(), s0[1].copy(), 0., D, False, z, f, f, d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"], sp, si, rank, x, x[:, 0].copy(), G.SLOT * 1., 1e15, 1., 1., J[b] * 3600., J[b] / lam, 0, IT, 1); s2 = (a[0], s[0], g[0]); P.check(d, *s2); r.append(("anneal", g[0].max() / 3600. + lam * K.emit(*s2, d["pw"], vz, tr, G.SLOT), s2, time.time() - t))
            for nm, it, ref in (("cut+anneal", IT, s1), ("cut+anneal/4", IT // 4, s1), ("anneal/4", IT // 4, s0)): t = time.time(); a, s, g, ok, _ = LS.improve(ref[0].copy(), ref[1].copy(), 0., D, False, z, f, f, d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"], sp, si, rank, x, x[:, 0].copy(), G.SLOT * 1., 1e15, 1., 1., J[b] * 3600., J[b] / lam, 0, it, 1); s2 = (a[0], s[0], g[0]); P.check(d, *s2); r.append((nm, g[0].max() / 3600. + lam * K.emit(*s2, d["pw"], vz, tr, G.SLOT), s2, time.time() - t))
            for n, j, s, sec in r: rows.append((i, w, D, info, lam, n, j, lb, *((np.nan, np.nan) if s is None else val(s)), sec, len(log)))
    return rows
if __name__ == "__main__":
    IT = int(os.environ.get("IT", "20000")); X = DT.load(sys.argv[1], int(sys.argv[2])); ev = int(sys.argv[3]); k, n = map(int, os.environ.get("SHARD", "0/1").split("/")); size = [len(d["topo"]) for d in X["wf"]]; Q = sorted([(i, w, D) for w in range(0, len(X["Y"]), ev) for i in range(len(size)) for D in (0, 6, 24)], key=lambda a: -size[a[0]])[k::n]; t0 = time.time(); one(int(np.argmin(size)), 0, 0); print("compiled", round(time.time() - t0), "jobs", len(Q), flush=True); Z = []; t0 = time.time(); lim = float(os.environ.get("MAXS", "1e9")); Q = Q[::-1] if lim < 1e9 else Q
    for a in Q:
        if time.time() - t0 > lim: print("stopped at the time limit after", len(Z), "rows"); break
        Z += one(*a)
    d = pd.DataFrame(Z, columns="wf w D info lam arm J lb T E sec it".split()); os.makedirs("rows13", exist_ok=True); d.to_csv(f"rows13/diag_{k}of{n}.csv.gz", index=False, float_format="%.17g"); print("done", len(d), round(time.time() - t0), "s", flush=True)
    if os.environ.get("SHOW"): g = d.groupby(["info", "lam", "arm"])[["J", "lb", "T", "E", "sec", "it"]].mean(); g["gap"] = g.J / g.lb - 1; print(g.round(4).to_string()); bad = d[d.J < d.lb * (1 - 1e-6)]; print("rows below the bound:", len(bad)); print(bad.head(8).to_string())
