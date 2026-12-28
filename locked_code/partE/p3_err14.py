"""Pilot 14: cost of forecast error under a price and under per-workflow caps. usage: p3_err14.py replay 48 EVERY | eval 0 EVERY   (env SHARD=k/n)"""
import sys, os, time
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, pandas as pd, r7_engine as G, r7_final as R, p3_price as M, p3_plan13 as A, p3_data13 as DT
SC = (0., .25, .5, 1., 1.5, 2.); KS = tuple(range(4, 23))
def job(i, w):
    d = X["wf"][i]; vz = d["vz"]; Y = X["Y"][w]; H = len(Y); hat = X["hat"][w]; RES = X["RES"](w); rows = []; t = d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"]
    for D in R.DL:
        L, U, _ = G.bounds(d["topo"], *t, np.maximum(1., hat[0]), D, G.SLOT); now = None
        for s in (1., *[x for x in SC if x != 1.]):
            memo = {}; h = [np.concatenate([Y[t:] + s * (hat[t][:H - t] - Y[t:]), hat[t][H - t:]]) for t in range(H)]; r = [s * x for x in RES]; go = lambda n, v, B, f: rows.append((i, w, D, s, n, v, B, *M.plan(d, vz, Y, h, r, D, f, memo)))
            for k in KS: go("price", k, np.nan, M.priced(M.PRICE[k]))
            if now is None: c = memo[0]; j = np.where(c[3] == 0)[0]; now = float(c[6][j[np.argmin(c[4][j])]])
            for g in (.5, .6, .7): go("cap_H", g, g * now, M.capped(g * now, .1))
            for g in (.05, .1, .15): B = L + g * max(0., U - L); go("cap_T", g, B, M.capped(B, .1))
    return rows
if __name__ == "__main__":
    what, arg, ev = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); X = DT.load(what, arg); A.X = X; X["RES"] = A.near_paths(what); size = [len(d["topo"]) for d in X["wf"]]; Q = sorted([(i, w) for w in range(0, len(X["Y"]), ev) for i in range(len(size))], key=lambda a: -size[a[0]]); k, n = map(int, os.environ.get("SHARD", "0/1").split("/")); lim = int(os.environ.get("MAXJOBS", "0")); Q = Q[k::n][-lim:] if lim else Q[k::n]
    job(int(np.argmin(size)), 0); print("starts", len(X["Y"]), "jobs", len(Q), flush=True); t0 = time.time(); Z = []
    for q, a in enumerate(Q, 1):
        Z += job(*a)
        if q % 20 == 0: print(q, "of", len(Q), "s", round(time.time() - t0), flush=True)
    d = pd.DataFrame(Z, columns="wf w D s arm v B mk co2 start mk0 co20".split()); d["week"] = X["week"][d.w.values]; os.makedirs("rows14", exist_ok=True); d.to_csv(f"rows14/{what}_{arg}_{k}of{n}.csv.gz", index=False, float_format="%.17g"); print("done", len(d), "rows, s", round(time.time() - t0), flush=True)
