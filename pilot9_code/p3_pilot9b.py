"""Paper 3 pilot 9b (strengthened rivals and the test without a cap): adapted CaWoSched and CWM. usage: p3_pilot9.py OFFSET (env SHARD=k/n, MAXJOBS). Same cases, caps and scores as pilots 6 (German) and 7 (US)."""
import sys, os, time, pickle
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, pandas as pd, r7_engine as G, r7_final as R, p3_loop as P, p3_rivals as V
def pick(T, A, bank, x, Q, B, cut):
    """cut: point rule with cap B*cut; None: chance rule on the error paths Q."""
    lim = B * (cut or 1.); E = (A @ x)[:, None]; c = P.costs(T, E, bank[0], (bank[1] @ x)[:, None], lim, G.W, 1.)[:, 0]
    if cut: return P.best(c, T) if (E <= lim + 1e-9).any() else int(np.argmin(E[:, 0]))
    F = A @ Q; z = (F > lim + 1e-9).mean(1); ok = np.where(z <= .1)[0]; return ok[P.best(c[ok], T[ok])] if len(ok) else int(np.lexsort((F.mean(1), z))[0])
def job(i, w):
    d = X["wf"][i]; vz = d["vz"]; t = d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"]; tr = X["Y"][w]; rows = []; H, Z = tr.shape; N = len(d["topo"]); h = np.maximum(1., X["hat"][w][0]); r = X["RES"](w)
    r = r[np.linspace(0, len(r) - 1, min(120, len(r))).astype(int)]; Q = np.maximum(1., h[None] + r).reshape(len(r), -1).T; x = h.reshape(-1); y = tr.reshape(-1); z = np.zeros(N)
    for D in R.DL:
        L, U, kL = G.bounds(d["topo"], *t, tr, D, G.SLOT); tub = d["tub"] + D * G.SLOT; L2, U2, _ = G.bounds(d["topo"], *t, h, D, G.SLOT); pools = {}; sec = {}; base = []
        for n in ("cawo", "cwm", "hybrid"):
            t0 = time.time(); a, s, f = V.shifted(d, vz, h, D, G.SLOT, n)
            if n != "hybrid": a, s, f = (np.concatenate(u) for u in zip((a, s, f), V.pool(d, vz, h, D, G.SLOT, n)))
            sec[n] = time.time() - t0; u = f.max(1) <= H * G.SLOT + 1e-6; a, s, f = a[u], s[u], f[u]; A = np.zeros((len(a), H * Z))
            for j in range(len(a)): P.check(d, a[j], s[j], f[j]); P.energy(a[j], s[j], d["dur"], d["pw"], vz, G.SLOT, H, Z, A[j])
            pools[n] = f.max(1), A, s.min(1)
        for g in R.GAM:
            for cap, B in (("hindsight", L + g * max(0., U - L)), ("advance", L2 + g * max(0., U2 - L2))):
                J = G.bank(d["order"], d["topo"], *t, tr, D, kL, G.SLOT, B, G.W); q = P.cands(d["order"], 0, D, False, np.zeros(N, np.int64), z, z, d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"], h, G.SLOT, B, P.CUTS, P.CWS); own = q[4], q[5], q[1].min(1)
                S = {**pools, "union": tuple(np.concatenate(u) for u in zip(own, pools["hybrid"]))}
                if cap == "advance": base.append(own)
                for n, c in [(n, c) for n in pools for c in (1., .9, .8, .5, None)] + [("union", None)] + [("own", None)]:
                    T, A, s = own if n == "own" else S[n]; b = pick(T, A, own, x, Q, B, c); E = float(A[b] @ y); v, ok = P.score(T[b], E, B, *J, tub, G.W)
                    rows.append((i, w, D, g, cap, f"{n}_{'chance' if c is None else c}", v, ok, T[b] / 3600, E, s[b] / G.SLOT, B, sec.get(n, np.nan), b if n != "union" else b - len(own[0])))
        e = np.zeros(N, np.int64), np.zeros(N), np.zeros(N); V.heft_from(np.zeros(N, bool), *e, d["order"], d["dur"], d["ptr"], d["pi"], d["pc"], np.ones((1, len(vz)), bool), 0, G.SLOT, 0); A0 = np.zeros((1, H * Z)); P.energy(e[0], e[1], d["dur"], d["pw"], vz, G.SLOT, H, Z, A0[0]); M = e[2].max(); heft = np.array([M]), A0, np.zeros(1)
        for al in (1.2, 2., 4.):                              # the rivals' own goal: least carbon before a deadline, no cap
            for n, p in [("own", tuple(np.concatenate(u) for u in zip(*base)))] + list(pools.items()) + [("heft", heft)]:
                T, A, s = (np.concatenate(u) for u in zip(p, heft)); c = np.where(T <= D * G.SLOT + al * M + 1e-3, A @ x, np.inf); b = int(np.argmin(c)); rows.append((i, w, D, al, "none", n + "_goal", np.nan, True, T[b] / 3600, float(A[b] @ y), s[b] / G.SLOT, np.nan, sec.get(n, np.nan), b))
    return rows
if __name__ == "__main__":
    arg = int(sys.argv[1]); t0 = time.time(); m = R.matrix("main", False); M, ix = m.values, m.index
    mod = pickle.load(open("models/main.pkl", "rb")); f = lambda j: R.predict({**mod, "nets": {}}, R.feats(M, ix, j))["ridge"][0]; at = lambda q: ix.get_loc(pd.Timestamp(q, tz="UTC"))
    q = np.array([j for j in range(at("2024-07-01"), at("2025-01-01") - R.H + 1, 5) if not np.isnan(M[j - R.LAG:j + R.H]).any()]); res = np.stack([M[j:j + R.H] for j in q]) - f(q); hq = ix[q].hour.values
    near = {h: np.where(np.minimum((hq - h) % 24, (h - hq) % 24) <= 2)[0] for h in range(24)}; w, o = R.starts(m, "S"); s = np.isin(w, np.unique(w)[arg::2][:12]); w, o = w[s], o[s]; h0 = ix[o].hour.values
    X = dict(wf=pickle.load(open("../wf/workflows.pkl", "rb")), Y=np.maximum(1., np.stack([M[j:j + R.H] for j in o])), hat=np.stack([f(np.arange(j, j + 1)) for j in o]), RES=lambda w: res[near[h0[w] % 24]])
    size = [len(d["topo"]) for d in X["wf"]]; J = sorted([(i, b) for b in range(len(o)) for i in range(len(size))], key=lambda a: -size[a[0]]); job(int(np.argmin(size)), 0); print("compiled", round(time.time() - t0), "jobs", len(J), flush=True)
    k, n = map(int, os.environ.get("SHARD", "0/1").split("/")); lim = int(os.environ.get("MAXJOBS", "0")); O = []; t1 = time.time()
    for a in J[k::n][-lim:] if lim else J[k::n]: O += job(*a)
    d = pd.DataFrame(O, columns="wf w D gamma cap arm r feas mk co2 start B sec pick".split()); d["week"] = w[d.w.values]; os.makedirs("rows9b", exist_ok=True); p = f"rows9b/eval_{arg}_{k}of{n}.csv.gz"; d.to_csv(p, index=False, float_format="%.17g"); print(p, len(d), "rows, s", round(time.time() - t1), flush=True)
