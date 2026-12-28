"""Pilot 13: hourly planning at a fixed carbon price with better schedules. A plan is chosen by finish (h) + price x mean emissions over the error paths, as in pilot 11.
usage: p3_plan13.py replay NSTARTS EVERY "arm,arm" "k,k"   (env SHARD=k/n). Arms: list | cutC_annA (C cut iterations, A thousand annealing moves; 0 switches a part off)."""
import sys, os, time, re
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, pandas as pd, r7_engine as G, r7_final as R, p3_loop as P, p3_ls as LS, p3_cut as K, p3_data13 as DT
CW = np.array([0., .02, .05, .1, .2, .35, .5, .65, .8, .9, .97, 1.]); ONE = np.array([1.]); PRICE = np.concatenate([[0.], np.geomspace(1e-3, 30, 28)]); S = 120
def succ(d):
    N = len(d["order"]); S = [[] for _ in range(N)]
    for t in range(N):
        for k in range(d["ptr"][t], d["ptr"][t + 1]): S[d["pi"][k]].append(t)
    q = np.zeros(N + 1, np.int64); q[1:] = np.cumsum([len(x) for x in S]); return q, np.array([y for x in S for y in x], np.int64)
def paths(Y, HAT, RES, t, memo):
    if ("Q", t) not in memo: H, Z = Y.shape; h = np.maximum(1., HAT[t][:H - t]); r = RES[t]; r = r[np.linspace(0, len(r) - 1, min(S, len(r))).astype(int)]; x = np.maximum(1., h[None] + r[:, :H - t]); q = np.concatenate([np.broadcast_to(Y[:t], (len(r), t, Z)), x], 1).reshape(len(r), -1).T; memo["Q", t] = (np.concatenate([Y[:t], h]), q.mean(1), q)
    return memo["Q", t]
def better(d, vz, tr, lam, D, t, state, pool, cut, ann, seed, mu, memo):
    """pool: list of (J, asg, st, fin), best first. Adds schedules from the cut and from annealing the best one so far."""
    has, a0, s0, f0 = state; J, a, s, f = pool[0]; slot = G.SLOT; lb = np.nan
    if cut:
        b, k, lb, mu, _ = K.solve(d, vz, tr, lam, D, J, slot, t * slot, has, a0, s0, f0, cut, mu)
        if k is not None: pool.insert(0, (b, *k)); J, a, s, f = pool[0]
    if ann:
        if "succ" not in d: d["succ"] = succ(d); d["rk"] = np.argsort(d["order"])
        x = tr.reshape(-1, 1).copy(); q, u, g, ok, _ = LS.improve(a.copy(), s.copy(), t * slot, D, has, a0, s0, f0, d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"], *d["succ"], d["rk"], x, x[:, 0].copy(), slot, 1e15, 1., 1., J * 3600., J / max(lam, 1e-9), 0, ann, seed * 1000 + t); n = g[0].max() / 3600. + lam * K.emit(q[0], u[0], g[0], d["pw"], vz, tr, slot)
        if ok and n < J - 1e-12: pool.insert(0, (n, q[0].copy(), u[0].copy(), g[0].copy()))
    return pool, mu, lb
def plan(d, vz, Y, HAT, RES, D, lam, cut, ann, memo, seed=0):
    """Returns finish h, emitted g, start h, planned finish h, planned emissions, planned cost, lower bound at submission, hours planned."""
    H, Z = Y.shape; N = len(d["order"]); has = False; a0 = np.zeros(N, np.int64); s0 = np.zeros(N); f0 = np.zeros(N); first = None; prev = None; mu = None; n = 0
    for t in range(H):
        if has and not (s0 >= t * G.SLOT - 1e-6).any(): break
        h, m, _ = paths(Y, HAT, RES, t, memo); tr = m.reshape(H, Z)
        if has or t not in memo:
            c = P.cands(d["order"], t, D, has, a0, s0, f0, d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"], h, G.SLOT, 1e15, ONE, CW); u = c[4] <= H * G.SLOT + 1e-6; c = tuple(v[u] for v in c); c = c + (c[5] @ m,)
            if not has: memo[t] = c
        else: c = memo[t]
        J = c[4] / 3600. + lam * c[6]; b = int(np.argmin(J)); pool = [(J[b], c[0][b], c[1][b], c[2][b])]; n += 1
        if prev is not None and prev[1].min() >= t * G.SLOT - 1e-6: j = prev[2].max() / 3600. + lam * K.emit(*prev, d["pw"], vz, tr, G.SLOT); pool = [(j, *prev)] + pool if j < J[b] - 1e-12 else pool
        if cut or ann: pool, mu, lb = better(d, vz, tr, lam, D, t, (has, a0, s0, f0), pool, cut, ann, seed, mu, memo)
        else: lb = np.nan
        j, a, s, f = pool[0]; first = first or (f.max() / 3600., (j - f.max() / 3600.) / lam if lam else np.nan, j, lb)
        if not has and s.min() >= (t + 1) * G.SLOT - 1e-6: prev = (a.copy(), s.copy(), f.copy()) if cut or ann else None; continue
        if has: q = s0 < t * G.SLOT - 1e-6; assert (a[q] == a0[q]).all() and (s[q] == s0[q]).all() and (s[~q] >= t * G.SLOT - 1e-6).all(), "a started task was changed"
        P.check(d, a, s, f); a0, s0, f0 = a.copy(), s.copy(), f.copy(); has = True; prev = None      # a plan made while waiting must not come back after the start
    P.check(d, a0, s0, f0); assert s0.min() <= D * G.SLOT + 1e-6; return f0.max() / 3600., K.emit(a0, s0, f0, d["pw"], vz, Y, G.SLOT), int(s0.min() // G.SLOT), *first, n
def near_paths(what):
    m = R.matrix("main", False); M, ix = m.values, m.index; import pickle; mod = pickle.load(open("models/main.pkl", "rb")); f = lambda j: R.predict({**mod, "nets": {}}, R.feats(M, ix, j))["ridge"][0]; at = lambda q: ix.get_loc(pd.Timestamp(q, tz="UTC"))
    q = np.array([j for j in range(at("2024-07-01"), at("2025-01-01") - R.H + 1, 5) if not np.isnan(M[j - R.LAG:j + R.H]).any()]); res = np.stack([M[j:j + R.H] for j in q]) - f(q); hq = ix[q].hour.values; near = {h: np.where(np.minimum((hq - h) % 24, (h - hq) % 24) <= 2)[0] for h in range(24)}; h0, o = X["h0"], X["o"]
    return (lambda w: [res[near[(h0[w] + k) % 24]] for k in range(R.H)]) if what in ("eval", "test") else (lambda w: [(lambda n: res[n[np.abs(q[n] - (o[w] + k)) >= 2 * R.H]])(near[(h0[w] + k) % 24]) for k in range(R.H)])
def job(i, w, arms, ks):
    d = X["wf"][i]; rows = []; RES = X["RES"](w)
    for D in R.DL:
        memo = {}
        for k in ks:
            for a in arms: c, n = (0, 0) if a == "list" else map(int, re.fullmatch(r"cut(\d+)_ann(\d+)", a).groups()); t = time.time(); r = plan(d, d["vz"], X["Y"][w], X["hat"][w], RES, D, PRICE[k], c, n * 1000, memo, 7 * i + w); rows.append((i, w, D, a, k, *r, time.time() - t))
    return rows
if __name__ == "__main__":
    what, arg, ev = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); arms = sys.argv[4].split(","); ks = [int(x) for x in sys.argv[5].split(",")]; X = DT.load(what, arg); X["RES"] = near_paths(what); size = [len(d["topo"]) for d in X["wf"]]; Q = sorted([(i, w) for w in range(0, len(X["Y"]), ev) for i in range(len(size))], key=lambda a: -size[a[0]]); k, n = map(int, os.environ.get("SHARD", "0/1").split("/")); Q = Q[k::n]
    t0 = time.time(); job(int(np.argmin(size)), 0, arms, ks[:1]); print("compiled", round(time.time() - t0), "starts", len(X["Y"]), "jobs", len(Q), flush=True); lim = float(os.environ.get("MAXS", "1e9")); Q = Q[::-1] if lim < 1e9 else Q; Z = []; t0 = time.time()
    for a in Q:
        if time.time() - t0 > lim: print("stopped at the time limit"); break
        Z += job(*a, arms, ks)
    d = pd.DataFrame(Z, columns="wf w D arm v mk co2 start mk0 co20 J0 lb0 hours sec".split()); d["week"] = X["week"][d.w.values]; d["hr"] = X["o"][d.w.values]; d["t0"] = X["t0"][d.w.values]; os.makedirs("rows13", exist_ok=True); d.to_csv(f"rows13/{what}_{arg}_{k}of{n}.csv.gz", index=False, float_format="%.17g"); print("done", len(d), "rows, s", round(time.time() - t0), flush=True)
    if os.environ.get("SHOW"): d["J"] = d.mk + PRICE[d.v.values] * d.co2; print(d.groupby(["v", "arm"])[["J", "J0", "lb0", "mk", "co2", "start", "hours", "sec"]].mean().round(4).to_string())
