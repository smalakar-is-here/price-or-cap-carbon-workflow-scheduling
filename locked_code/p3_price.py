"""Pilot 11: hourly planning with a carbon price, and per-workflow caps on the same candidates.
usage: p3_price.py replay NSTARTS | eval 0 | clim 0 | guide 0 | test 0   (env SHARD=k/n, MAXJOBS). replay: 2024 H2 only; eval: January to June 2025, all usable starts."""
import sys, os, time, pickle
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, pandas as pd, r7_engine as G, r7_final as R, p3_loop as P
CW = np.array([0., .02, .05, .1, .2, .35, .5, .65, .8, .9, .97, 1.]); ONE = np.array([1.]); PRICE = np.concatenate([[0.], np.geomspace(1e-3, 30, 28)]); GAM = (.05, .1, .15, .3, .6); SHARE = (.35, .4, .45, .5, .55, .6, .7, .8, .9, 1.); S = 120
def plan(d, vz, Y, HAT, RES, D, rule, memo):
    """rule(T hours, mean emissions, emissions per path) -> index. Returns finish h, emitted g, start h, planned finish h, planned emissions, schedule."""
    H, Z = Y.shape; N = len(d["order"]); has = False; a0 = np.zeros(N, np.int64); s0 = np.zeros(N); f0 = np.zeros(N); first = None
    for t in range(H):
        if has and not (s0 >= t * G.SLOT - 1e-6).any(): break
        if has or t not in memo:
            h = np.maximum(1., HAT[t][:H - t]); r = RES[t]; r = r[np.linspace(0, len(r) - 1, min(S, len(r))).astype(int)]; x = np.maximum(1., h[None] + r[:, :H - t]); Q = np.concatenate([np.broadcast_to(Y[:t], (len(r), t, Z)), x], 1).reshape(len(r), -1).T; mu = Q.mean(1)
            c = P.cands(d["order"], t, D, has, a0, s0, f0, d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"], np.concatenate([Y[:t], h]), G.SLOT, 1e15, ONE, CW); u = c[4] <= H * G.SLOT + 1e-6; c = tuple(v[u] for v in c); c = c + (c[5] @ mu, c[5] @ Q)
            if not has: memo[t] = c
        else: c = memo[t]
        b = rule(c[4] / 3600., c[6], c[7]); first = first or (c[4][b] / 3600., c[6][b])
        if not has and c[3][b] > t: continue
        a0, s0, f0 = c[0][b].copy(), c[1][b].copy(), c[2][b].copy(); has = True
    A = np.zeros(H * Z); P.energy(a0, s0, d["dur"], d["pw"], vz, G.SLOT, H, Z, A); P.check(d, a0, s0, f0); return f0.max() / 3600., float(A @ Y.reshape(-1)), int(s0.min() // G.SLOT), *first
def priced(l): return lambda T, m, E: int(np.argmin(T + l * m))
def capped(B, risk):
    def f(T, m, E):
        z = (E > B + 1e-9).mean(1) if risk else (m > B + 1e-9).astype(float); ok = np.where(z <= (risk or 0.))[0]; return ok[np.lexsort((m[ok], T[ok]))[0]] if len(ok) else int(np.lexsort((m, z))[0])
    return f
def job(i, w):
    d = X["wf"][i]; vz = d["vz"]; t = d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"]; Y = X["Y"][w]; RES = X["RES"](w); rows = []
    for D in R.DL:
        L, U, _ = G.bounds(d["topo"], *t, np.maximum(1., X["hat"][w][0]), D, G.SLOT); memo = {}; go = lambda n, v, B, f: rows.append((i, w, D, n, v, B, *plan(d, vz, Y, X["hat"][w], RES, D, f, memo)))
        for k, l in enumerate(PRICE): go("price", k, np.nan, priced(l))
        if X.get("light"): c = memo[0]; j = np.where(c[3] == 0)[0]; now = float(c[6][j[np.argmin(c[4][j])]]); go("cap_H", 1., now, capped(now, .1)); continue
        for g in GAM: B = L + g * max(0., U - L); go("cap_T", g, B, capped(B, .1)); go("cap_T0", g, B, capped(B, 0.))
        c = memo[0]; j = np.where(c[3] == 0)[0]; now = float(c[6][j[np.argmin(c[4][j])]])      # planned emissions of starting at once at full speed
        for g in SHARE: go("cap_H", g, g * now, capped(g * now, .1)); go("cap_H0", g, g * now, capped(g * now, 0.))
        for k in range(6, 22, 2): B = float(c[6][np.argmin(c[4] / 3600. + PRICE[k] * c[6])]); go("cap_P", k, B, capped(B, .1)); go("cap_P0", k, B, capped(B, 0.))
    return rows
if __name__ == "__main__":
    what, arg = sys.argv[1], int(sys.argv[2]); t0 = time.time(); m = R.matrix("main", False); M, ix = m.values, m.index; mod = pickle.load(open("models/main.pkl", "rb")); f = lambda j: R.predict({**mod, "nets": {}}, R.feats(M, ix, j))["ridge"][0]; at = lambda q: ix.get_loc(pd.Timestamp(q, tz="UTC"))
    q = np.array([j for j in range(at("2024-07-01"), at("2025-01-01") - R.H + 1, 5) if not np.isnan(M[j - R.LAG:j + R.H]).any()]); res = np.stack([M[j:j + R.H] for j in q]) - f(q); hq = ix[q].hour.values; near = {h: np.where(np.minimum((hq - h) % 24, (h - hq) % 24) <= 2)[0] for h in range(24)}
    if what in ("clim", "guide"):                                                # last-year guide: two starts a week, July 2023 to June 2024; error paths are those of 2024 H2, as everywhere
        z = np.load("long_ci.npz"); ml = pd.DataFrame(z["M"], columns=m.columns, index=pd.date_range(str(z["start"]), periods=len(z["M"]), freq="h", tz="UTC")); c = m.dropna().index; assert np.allclose(ml.loc[c].values, m.loc[c].values, rtol=0, atol=1e-9); M, ix = ml.values, ml.index; g = np.random.default_rng(20261226)
        o = np.array([ix.get_loc(q) + int(a) * 24 + int(g.integers(0, 24)) for q in pd.date_range(*(("2023-07-03", "2024-06-24") if what == "clim" else ("2024-07-01", "2025-06-23")), freq="7D", tz="UTC") for a in (g.integers(0, 3), g.integers(3, 5))]); o = o[[not np.isnan(M[j - R.LAG:j + 2 * R.H]).any() for j in o]]; w = np.arange(len(o)); RES = lambda w: [res[near[(X["h0"][w] + k) % 24]] for k in range(R.H)]
    elif what == "test":                                              # locked test; needs test_ci.npz
        z = np.load("test_ci.npz"); mt = pd.DataFrame(z["M"], columns=m.columns, index=pd.date_range(str(z["start"]), periods=len(z["M"]), freq="h", tz="UTC")); c = m.dropna().index; assert np.array_equal(mt.loc[c].values, m.loc[c].values); M, ix = mt.values, mt.index; w, o = R.starts(mt, "T"); RES = lambda w: [res[near[(X["h0"][w] + k) % 24]] for k in range(R.H)]
    elif what == "eval": w, o = R.starts(m, "S"); RES = lambda w: [res[near[(X["h0"][w] + k) % 24]] for k in range(R.H)]
    else:                                                             # same past starts as pilots 6, 7 and 10
        z = np.linspace(at("2024-07-02"), at("2025-01-01") - 2 * R.H, arg).astype(int); o = z + np.random.default_rng(5).integers(-12, 13, arg); o = o[[not np.isnan(M[j - R.LAG:j + 2 * R.H]).any() for j in o]]; w = np.arange(len(o)); RES = lambda w: [(lambda n: res[n[np.abs(q[n] - (o[w] + k)) >= 2 * R.H]])(near[(X["h0"][w] + k) % 24]) for k in range(R.H)]
    X = dict(wf=pickle.load(open("../wf/workflows.pkl", "rb")), Y=np.maximum(1., np.stack([M[j:j + R.H] for j in o])), hat=np.stack([f(np.arange(j, j + R.H)) for j in o]), h0=ix[o].hour.values, RES=RES, light=what in ("clim", "guide"))
    size = [len(d["topo"]) for d in X["wf"]]; Q = sorted([(i, b) for b in range(len(o)) for i in range(len(size))], key=lambda a: -size[a[0]]); job(int(np.argmin(size)), 0); print("compiled", round(time.time() - t0), "starts", len(o), "jobs", len(Q), flush=True)
    k, n = map(int, os.environ.get("SHARD", "0/1").split("/")); lim = int(os.environ.get("MAXJOBS", "0")); Z = []; t1 = time.time()
    for a in Q[k::n][-lim:] if lim else Q[k::n]: Z += job(*a)
    d = pd.DataFrame(Z, columns="wf w D arm v B mk co2 start mk0 co20".split()); d["week"] = w[d.w.values]; d["hr"] = np.asarray(o)[d.w.values]; d["t0"] = ix[o].strftime("%Y-%m-%d %H:%M").values[d.w.values]; os.makedirs("rows", exist_ok=True); d.to_csv(f"rows/{what}_{arg}_{k}of{n}.csv.gz", index=False, float_format="%.17g"); print(what, k, n, len(d), "rows, s", round(time.time() - t1), "of", round(time.time() - t0), flush=True)
