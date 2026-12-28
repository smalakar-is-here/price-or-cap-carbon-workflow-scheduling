"""Pilot 13 step 2: price levels for the pooled budget, and per-workflow caps that use the same schedule search.
usage: p3_run13.py replay 48 EVERY WHAT CUT ANN | eval 0 EVERY WHAT CUT ANN | test 0 EVERY WHAT CUT ANN   (WHAT: price | caps; env SHARD=k/n, MAXJOBS). Same columns as p3_price.py."""
import sys, os, time
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, pandas as pd, r7_engine as G, r7_final as R, p3_loop as P, p3_cut as K, p3_plan13 as A, p3_data13 as DT
KS = tuple(range(8, 21)); SHARE = (.5, .6, .7); TRY = 4
def capped(d, vz, Y, HAT, RES, D, B, cut, ann, memo, seed=0, risk=.1):
    """Shortest finish among plans that miss the cap on at most 10% of the error paths; else least risk. Each hour the schedule search of the price planner runs at TRY prices, found by bisection on 'risk met'."""
    H, Z = Y.shape; N = len(d["order"]); has = False; a0 = np.zeros(N, np.int64); s0 = np.zeros(N); f0 = np.zeros(N); first = None; prev = None; mu = None; l0 = np.log(A.PRICE[13])
    for t in range(H):
        if has and not (s0 >= t * G.SLOT - 1e-6).any(): break
        h, m, q = A.paths(Y, HAT, RES, t, memo); tr = m.reshape(H, Z)
        if has or t not in memo:
            c = P.cands(d["order"], t, D, has, a0, s0, f0, d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"], h, G.SLOT, 1e15, A.ONE, A.CW); u = c[4] <= H * G.SLOT + 1e-6; c = tuple(v[u] for v in c); c = c + (c[5] @ m,)
            if not has: memo[t] = c
        else: c = memo[t]
        L = [(c[0][j], c[1][j], c[2][j]) for j in range(len(c[4]))]; T = list(c[4] / 3600.); E = list(c[6]); z = list((c[5] @ q > B + 1e-9).mean(1)); F = np.zeros(H * Z)
        def add(a, s, f): P.energy(a, s, d["dur"], d["pw"], vz, G.SLOT, H, Z, F); L.append((a, s, f)); T.append(f.max() / 3600.); E.append(float(F @ m)); z.append((F @ q > B + 1e-9).mean()); return z[-1] <= risk
        if prev is not None and prev[1].min() >= t * G.SLOT - 1e-6: add(*prev)
        lo, hi, l = np.log(A.PRICE[4]), np.log(A.PRICE[25]), l0
        for i in range(TRY):
            lam = np.exp(l); J = np.array(T) + lam * np.array(E); b = int(np.argmin(J)); pool, mu, _ = A.better(d, vz, tr, lam, D, t, (has, a0, s0, f0), [(J[b], *L[b])], cut, ann, seed + 17 * i, mu, memo); ok = add(*pool[0][1:])
            if ok: hi = l
            else: lo = l
            l = (lo + hi) / 2 if min(l - lo, hi - l) == 0 and i else l + (-.8 if ok else .8); l = float(np.clip(l, lo, hi))
        l0 = l; T_, E_, z_ = np.array(T), np.array(E), np.array(z); g = np.where(z_ <= risk)[0]; b = g[np.lexsort((E_[g], T_[g]))[0]] if len(g) else int(np.lexsort((E_, z_))[0]); a, s, f = L[b]; first = first or (T_[b], E_[b])
        if not has and s.min() >= (t + 1) * G.SLOT - 1e-6: prev = (a.copy(), s.copy(), f.copy()); continue
        if has: w = s0 < t * G.SLOT - 1e-6; assert (a[w] == a0[w]).all() and (s[w] == s0[w]).all() and (s[~w] >= t * G.SLOT - 1e-6).all(), "a started task was changed"
        P.check(d, a, s, f); a0, s0, f0 = a.copy(), s.copy(), f.copy(); has = True; prev = None
    P.check(d, a0, s0, f0); assert s0.min() <= D * G.SLOT + 1e-6; return f0.max() / 3600., K.emit(a0, s0, f0, d["pw"], vz, Y, G.SLOT), int(s0.min() // G.SLOT), *first
def job(i, w, what, cut, ann):
    d = X["wf"][i]; vz = d["vz"]; Y = X["Y"][w]; HAT = X["hat"][w]; RES = X["RES"](w); rows = []; z = np.zeros(len(d["order"])); zi = z.astype(np.int64)
    for D in R.DL:
        memo = {}; h, m, _ = A.paths(Y, HAT, RES, 0, memo); c = P.cands(d["order"], 0, 0, False, zi, z, z.copy(), d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"], h, G.SLOT, 1e15, A.ONE, A.CW); now = float((c[5] @ m)[np.argmin(c[4])]); rows.append((i, w, D, "cap_H", 1., now, *[np.nan] * 5, 0.))
        for k in KS if what == "price" else (): t = time.time(); r = A.plan(d, vz, Y, HAT, RES, D, A.PRICE[k], cut, ann, memo, 7 * i + w); rows.append((i, w, D, "price", k, np.nan, *r[:5], time.time() - t))
        for g in SHARE if what == "caps" else (): t = time.time(); r = capped(d, vz, Y, HAT, RES, D, g * now, cut, ann, memo, 7 * i + w); rows.append((i, w, D, "cap_H+", g, g * now, *r, time.time() - t))
    return rows
if __name__ == "__main__":
    what, arg, ev, part, cut, ann = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6]); X = DT.load(what, arg); A.X = X; X["RES"] = A.near_paths(what); size = [len(d["topo"]) for d in X["wf"]]; Q = sorted([(i, w) for w in range(0, len(X["Y"]), ev) for i in range(len(size))], key=lambda a: -size[a[0]]); k, n = map(int, os.environ.get("SHARD", "0/1").split("/")); lim = int(os.environ.get("MAXJOBS", "0")); Q = Q[k::n][-lim:] if lim else Q[k::n]
    job(int(np.argmin(size)), 0, part, cut, ann); print("starts", len(X["Y"]), "jobs", len(Q), flush=True); t0 = time.time(); Z = []
    for q, a in enumerate(Q, 1):
        Z += job(*a, part, cut, ann)
        if q % 10 == 0: print(q, "of", len(Q), "s", round(time.time() - t0), flush=True)
    d = pd.DataFrame(Z, columns="wf w D arm v B mk co2 start mk0 co20 sec".split()); d["week"] = X["week"][d.w.values]; d["hr"] = X["o"][d.w.values]; d["t0"] = X["t0"][d.w.values]; os.makedirs("rows13", exist_ok=True); d.to_csv(f"rows13/{part}_{what}_{arg}_{k}of{n}.csv.gz", index=False, float_format="%.17g"); print("done", len(d), "rows, s", round(time.time() - t0), flush=True)
    if os.environ.get("SHOW"): print(d.groupby(["arm", "v"])[["mk", "co2", "B", "sec"]].mean().round(3).to_string(), "\nmissed", d[d.arm == "cap_H+"].assign(x=lambda q: q.co2 > q.B).groupby("v").x.mean().round(3).to_dict())
