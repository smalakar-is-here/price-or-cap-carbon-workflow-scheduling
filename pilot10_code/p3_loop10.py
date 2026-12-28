"""Pilot 10 adds ls = moves per start of p3_ls.improve (0: equal to pilot 6), sp = paths used inside the search ("paths" or "point").
Pilot 6 adds rule="chance" (risk) and loop=False to the pilot 5 planner; defaults unchanged.
Paper 3 pilot 5: schedules generated from the planner's own failures (gen="fail") or from random error paths (gen="rand", control),
and a multiplier lam on the cap used while choosing (tuned only by replaying past starts). gen=None, lam=1 equals p3_loop.run(mode="scen")."""
import numpy as np, p3_ls as LS
from p3_loop import cands, costs, best, energy, CUTS, CWS

def groups(E, c, b, lim, gen, rng, G):
    """G groups of error paths. fail: the paths on which the current best plan misses the cap (worst first), else its costliest paths."""
    S = E.shape[1]
    if gen == "rand": i = rng.permutation(S)[:max(G, S // 4)]
    else:
        over = E[b] - lim; i = np.where(over > 1e-9)[0]
        if len(i) < G: i = np.argsort(-over, kind="stable")[:max(G, S // 10)]
        i = i[np.argsort(-over[i], kind="stable")]
    return np.array_split(i, G)

def choose(T, E, point, A, bank, lim, W, pen, risk):
    z0 = (E > lim + 1e-9).mean(1); ok = np.where(z0 <= risk)[0]; c0 = costs(T, A @ point, bank[0], bank[1] @ point, lim, W, pen)[:, 0]
    return (ok[best(c0[ok], T[ok])] if len(ok) else int(np.lexsort((E.mean(1), z0))[0])), z0

def succ(d):
    N = len(d["order"]); S = [[] for _ in range(N)]
    for t in range(N):
        for k in range(d["ptr"][t], d["ptr"][t + 1]): S[d["pi"][k]].append(t)
    q = np.zeros(N + 1, np.int64); q[1:] = np.cumsum([len(x) for x in S]); return q, np.array([y for x in S for y in x], np.int64)

def run(d, vz, Y, HAT, RES, D, slot, B, W, gen=None, lam=1., pen=1., rounds=2, G=3, tops=3, S=120, seed=0, rule='scen', risk=.1, loop=True, ls=0, sp='paths'):
    H, Z = Y.shape; N = len(d["order"]); has = False; a0 = np.zeros(N, np.int64); s0 = np.zeros(N); f0 = np.zeros(N); lim = B * lam; bank = None; info = np.nan; rng = np.random.default_rng(seed)
    make = lambda t, D, tr: cands(d["order"], t, D, has, a0, s0, f0, d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"], tr, slot, B, CUTS, CWS)
    if ls: SP, SI = succ(d); rank = np.argsort(d['order'])
    for t in range(H):
        if has and not (s0 >= t * slot - 1e-6).any(): break
        h = np.maximum(1., HAT[t][:H - t]); pool = make(t, D, np.concatenate([Y[:t], h])); point = np.concatenate([Y[:t], h]).reshape(-1, 1)
        r = RES[t]; r = r[np.linspace(0, len(r) - 1, min(S, len(r))).astype(int)]; x = np.maximum(1., h[None] + r[:, :H - t]); P = np.concatenate([np.broadcast_to(Y[:t], (len(r), t, Z)), x], 1).reshape(len(r), -1).T
        if bank is None: bank = (pool[4], pool[5])
        Eb = bank[1] @ P; E = pool[5] @ P
        for j in range(1 + (rounds if gen else 0)):
            T, K = pool[4], pool[3]; c = costs(T, E, bank[0], Eb, lim, W, pen).mean(1); none = not (E <= lim + 1e-9).any(); b = int(np.argmin(E.mean(1))) if none else best(c, T)
            if j == (rounds if gen else 0): break
            o = np.argsort(E.mean(1) if none else c, kind="stable"); ks = [t] if has else list(dict.fromkeys(K[o].tolist()))[:tops]; new = []
            for g in groups(E, c, b, lim, gen, rng, G):
                tr = P[:, g].mean(1).reshape(H, Z).copy()
                for k in ks:
                    q = make(t if has else k, D if has else k, tr); new.append(tuple(u[1:] for u in q) if has else q)
            add = [np.concatenate(u) for u in zip(*new)]; pool = tuple(np.concatenate([u, v]) for u, v in zip(pool, add)); E = np.concatenate([E, add[5] @ P])
        if ls:                                                          # start from the plan the rule would choose, the safest one and a random one
            T = pool[4]; e0 = pool[5] @ point[:, 0]; m = int(np.floor(risk * E.shape[1] + 1e-9)); b0, z0 = choose(T, E, point, pool[5], bank, lim, W, pen, risk); qs = np.partition(E, E.shape[1] - 1 - m, 1)[:, E.shape[1] - 1 - m]; g = np.where(e0 <= lim + 1e-9)[0]; g = g if len(g) else np.arange(len(T)); new = []
            ts = max(np.ptp(T[g]), .05 * T.min()); es = max(np.ptp(e0[g]), .02 * e0.min()); Q, mq = (P, m) if sp == "paths" else (point, 0); Q = np.ascontiguousarray(Q)
            for i, j in enumerate((b0, int(np.argmin(qs)), int(rng.integers(len(T))))):
                a, s, f, ok, _ = LS.improve(pool[0][j].copy(), pool[1][j].copy(), t * slot * 1., D, has, a0, s0, f0, d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"], SP, SI, rank, Q, point[:, 0].copy(), slot * 1., lim, W[:, 0].mean(), W[:, 1].mean(), ts, es, mq, ls, seed * 7 % 100003 + 1000 * t + i)
                new += [(a[k], s[k], f[k]) for k in ((0, 1) if ok else (1,))]
            na, ns, nf = (np.stack(u) for u in zip(*new)); F = np.zeros((len(na), H * Z))
            for i in range(len(na)): energy(na[i], ns[i], d["dur"], d["pw"], vz, slot, H, Z, F[i])
            und = ns.min(1) if not has else np.full(len(na), t * slot); pool = tuple(np.concatenate(u) for u in zip(pool, (na, ns, nf, ((und + 1e-6) // slot).astype(np.int64), nf.max(1), F))); T, K = pool[4], pool[3]; E = np.concatenate([E, F @ P])
        if t == 0: info = c[b]
        if rule == "chance":                                            # same rule as p3_loop.run(mode="chance")
            b, _ = choose(T, E, point, pool[5], bank, lim, W, pen, risk)
        if loop and not has and K[b] > t: continue
        a0, s0, f0 = pool[0][b].copy(), pool[1][b].copy(), pool[2][b].copy(); has = True
        if not loop: break
    A1 = np.zeros(H * Z); energy(a0, s0, d["dur"], d["pw"], vz, slot, H, Z, A1); assert f0.max() <= H * slot + 1e-6, "schedule outlasts the data"
    return f0.max(), float(A1 @ Y.reshape(-1)), int(s0.min() // slot), info, (a0, s0, f0)
