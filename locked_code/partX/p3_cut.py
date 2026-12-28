"""Pilot 13: plan at a carbon price by Lagrangian relaxation of machine capacity; each step is a minimum cut over (task, hour). Gives schedules and a lower bound.
Cost = finish time (h) + price (h/g) x emissions (g). Times in seconds from submission."""
import numpy as np
from numba import njit
from ortools.graph.python import max_flow
Q = 12                                                           # finish-time levels per hour in the bound
@njit(cache=True)
def table(todo, dur, rate, h0, H, slot, C, V_, S_):
    """Least cost over machines for label 2h (starts and ends within hour h) and 2h + 1 (starts in hour h, ends later). rate[h, v]: cost per second.
    The cost of a crossing task is piecewise linear in its start, so breakpoints are enough."""
    V = dur.shape[1]; F = np.zeros((H + 1, V))
    for h in range(H): F[h + 1] = F[h] + rate[h] * slot
    for a in range(len(todo)):
        i = todo[a]
        for h in range(h0, H):
            l = 2 * h; C[a, l] = C[a, l + 1] = np.inf
            for v in range(V):
                d = dur[i, v]
                if d <= slot:
                    c = rate[h, v] * d
                    if c < C[a, l] - 1e-15: C[a, l] = c; V_[a, l] = v; S_[a, l] = h * slot
                r = (-d) % slot
                for s in (max(h * slot, (h + 1) * slot - d), h * slot + r, (h + 1) * slot):
                    e = s + d
                    if s + d < (h + 1) * slot - 1e-6 or e > H * slot + 1e-6: continue
                    p = min(int((s + 1e-9) // slot), H - 1); q = min(int((e + 1e-9) // slot), H - 1); c = F[q, v] + (e - q * slot) * rate[q, v] - F[p, v] - (s - p * slot) * rate[p, v]
                    if c < C[a, l + 1] - 1e-15: C[a, l + 1] = c; V_[a, l + 1] = v; S_[a, l + 1] = s
@njit(cache=True)
def usage(todo, lab, V_, S_, dur, slot, U):
    U[:] = 0.
    for a in range(len(todo)):
        v = V_[a, lab[a]]; t = S_[a, lab[a]]; e = t + dur[todo[a], v]
        while t < e - 1e-9: h = min(int((t + 1e-9) // slot), U.shape[0] - 1); x = min(e, (h + 1) * slot); x = e if h == U.shape[0] - 1 else x; U[h, v] += (x - t) / slot; t = x
@njit(cache=True)
def decode(seq, rel, now, has, asg0, st0, fin0, done, dur, rate, wt, free, ptr, pi, pc, slot, asg, st, fin):
    """List schedule in the order seq; a task may not start before rel; machine with the least cost + wt x finish."""
    N, V = dur.shape; vr = free.copy(); H = rate.shape[0]; m = 0.
    for i in range(N):
        if done[i]: asg[i] = asg0[i]; st[i] = st0[i]; fin[i] = fin0[i]; m = max(m, fin0[i])
    for t in seq:
        b = np.inf; bv = 0; bs = 0.
        for v in range(V):
            r = max(vr[v], rel[t])
            for k in range(ptr[t], ptr[t + 1]):
                p = pi[k]
                if asg[p] == v: a = fin[p]
                elif has and asg0[t] == v: a = fin[p] + pc[k]
                else: a = max(fin[p], now) + pc[k]
                if a > r: r = a
            e = r + dur[t, v]; c = wt * e; x = r
            while x < e - 1e-9: h = int((x + 1e-9) // slot); y = min(e, (h + 1) * slot); c += rate[min(h, H - 1), v] * (y - x); x = y
            if c < b - 1e-12: b = c; bv = v; bs = r
        asg[t] = bv; st[t] = bs; fin[t] = bs + dur[t, bv]; vr[bv] = fin[t]; m = max(m, fin[t])
    return m
@njit(cache=True)
def emit(asg, st, fin, pw, vz, Y, slot):
    c = 0.; H = Y.shape[0]
    for i in range(len(asg)):
        t = st[i]
        while t < fin[i] - 1e-9: h = int((t + 1e-9) // slot); y = min(fin[i], (h + 1) * slot); c += pw[asg[i]] * (y - t) / 3600. * Y[min(h, H - 1), vz[asg[i]]]; t = y
    return c
def tails(d):
    m = d["dur"].min(1); t = m.copy()
    for i in d["topo"][::-1]:
        for k in range(d["ptr"][i], d["ptr"][i + 1]): p = d["pi"][k]; t[p] = max(t[p], m[p] + t[i])
    return t
class Cut:
    """Minimum cut for labels 2 h0 .. 2 H - 1 of the tasks still to do; only capacities change between calls."""
    def __init__(s, d, todo, h0, H, slot, tail, now):
        n = len(todo); s.n, s.h0 = n, h0; s.L = L = 2 * (H - h0); s.K = K = (H - h0) * Q; M = n * (L - 1); s.src, s.snk = M + K, M + K + 1; m = d["dur"].min(1); INF = 1 << 50; A, B, C = [], [], []
        nid = lambda a, l: np.where(l <= 0, s.src, np.where(l >= L, s.snk, a * (L - 1) + l - 1)); mid = lambda q: np.where(q <= 0, s.src, np.where(q >= K, s.snk, M + q - 1))      # node (a, l) is on the source side if label >= l
        def inf(x, y): w = (x != y) & (x != s.snk) & (y != s.src); A.append(x[w]); B.append(y[w]); C.append(np.full(w.sum(), INF))
        a = np.repeat(np.arange(n), L); l = np.tile(np.arange(L), n); A.append(nid(a, l)); B.append(nid(a, l + 1)); C.append(np.zeros(n * L, int)); q = np.arange(K); s.im = n * L; A.append(mid(q)); B.append(mid(q + 1)); C.append(np.zeros(K, int)); inf(nid(a, l), nid(a, l - 1)); inf(mid(q), mid(q - 1))
        pos = -np.ones(len(d["order"]), int); pos[todo] = np.arange(n); J = np.repeat(np.arange(len(d["ptr"]) - 1), np.diff(d["ptr"])); k = (pos[J] >= 0) & (pos[d["pi"]] >= 0); j, i = pos[J[k]], pos[d["pi"][k]]; f = np.maximum(1, (m[d["pi"][k]] // slot).astype(int)); t = tail[todo]; mt = m[todo]; r = np.arange(n)
        for l in range(L):
            h = l // 2; x = l % 2; inf(nid(i, l), nid(j, 2 * (h + f) if x else np.full(len(i), l))); e = np.maximum(h + 1 + (t - mt) / slot, h + t / slot) if x else h + t / slot; inf(nid(r, l), mid(np.floor(e * Q + 1e-9).astype(int)))
        s.C = np.concatenate(C); s.f = max_flow.SimpleMaxFlow(); s.arcs = s.f.add_arcs_with_capacity(np.concatenate(A), np.concatenate(B), s.C); s.fin = np.maximum(h0 + np.arange(K) / Q, now / slot + t.max() / slot)
    def solve(s, C, scale=1e7):
        c = np.floor(np.where(np.isfinite(C), C, 1e9) * scale); s.C[:s.im] = np.minimum(c, 1 << 49).astype(np.int64).reshape(-1); s.C[s.im:s.im + s.K] = np.floor(s.fin * scale).astype(np.int64); s.f.set_arcs_capacity(s.arcs, s.C); assert s.f.solve(s.src, s.snk) == s.f.OPTIMAL
        x = np.zeros(s.snk + 1, bool); x[s.f.get_source_side_min_cut()] = True; return x[:s.n * (s.L - 1)].reshape(s.n, s.L - 1).sum(1) + 2 * s.h0, s.f.optimal_flow() / scale
WT = np.array([0., .003, .01, .03, .1, .3, 1.]) / 3600.
def solve(d, vz, Y, price, D, ub, slot=3600., now=0., has=False, asg0=None, st0=None, fin0=None, iters=30, mu=None):
    """Y[h, area]: carbon used for planning. ub: cost of a known schedule. Returns best cost, (asg, st, fin), lower bound (not counting the start limit), capacity prices, log."""
    N, V = d["dur"].shape; done = np.zeros(N, bool); free = np.full(V, now)
    if not has: asg0 = np.zeros(N, np.int64); st0 = np.zeros(N); fin0 = np.zeros(N)
    else:
        done = st0 < now - 1e-6
        for i in np.where(done)[0]: free[asg0[i]] = max(free[asg0[i]], fin0[i])
    todo = np.where(~done)[0]; h0 = int((now + 1e-6) // slot); past = sum(price * emit(asg0[i:i + 1], st0[i:i + 1], fin0[i:i + 1], d["pw"], vz, Y, slot) for i in np.where(done)[0]); H = int(min(len(Y), max(np.ceil(ub - past) + 1, h0 + 3))); tail = tails(d); order = np.empty(N, int); order[d["order"]] = np.arange(N); C = np.full((len(todo), 2 * H), np.inf); V_ = np.zeros((len(todo), 2 * H), np.int64); S_ = np.zeros((len(todo), 2 * H)); U = np.zeros((H, V)); base = price * d["pw"][None] * Y[:H, vz] / 3600.; cap = np.ones((H, V))
    for v in range(V):
        for h in range(H): cap[h, v] = np.clip(((h + 1) * slot - free[v]) / slot, 0., 1.)
    mu = np.zeros((H, V)) if mu is None else np.pad(mu[:H], ((0, max(0, H - len(mu))), (0, 0))); cut = Cut(d, todo, h0, H, slot, tail, now); best = ub; keep = None; lb = -np.inf; al = 1.; bad = 0; log = []; asg, st, fin = np.zeros(N, np.int64), np.zeros(N), np.zeros(N)
    first = todo[np.lexsort((d["dur"].min(1)[todo], [any(not done[p] for p in d["pi"][d["ptr"][i]:d["ptr"][i + 1]]) for i in todo]))[0]]
    for it in range(iters):
        rate = base + mu / slot; table(todo, d["dur"], rate, h0, H, slot, C, V_, S_); lab, val = cut.solve(C[:, 2 * h0:]); v = past + val - (mu * cap)[h0:].sum(); better = v > lb + 1e-4 * abs(best); lb = max(lb, v); bad = 0 if better else bad + 1
        for r in ("hour", "start", "none"):
            rel = np.full(N, now)
            if r == "hour": rel[todo] = np.maximum(now, lab // 2 * slot)
            elif r == "start": rel[todo] = np.maximum(now, S_[np.arange(len(todo)), lab])
            elif it: continue
            if not has and rel[todo].min() > D * slot: rel[first] = D * slot
            sq = todo[np.lexsort((order[todo], np.floor(rel[todo] / slot)))]
            for w in WT:
                T = decode(sq, rel, now, has, asg0, st0, fin0, done, d["dur"], rate, w, free, d["ptr"], d["pi"], d["pc"], slot, asg, st, fin)
                if T > len(Y) * slot or (not has and st.min() > D * slot + 1e-6): continue
                J = T / 3600. + price * emit(asg, st, fin, d["pw"], vz, Y, slot)
                if J < best - 1e-12: best = J; keep = (asg.copy(), st.copy(), fin.copy())
        log.append((it, best, lb))
        if best - lb <= 1e-3 * best: break
        if bad >= 3: al *= .5; bad = 0
        usage(todo, lab, V_, S_, d["dur"], slot, U); g = U - cap; g[(mu <= 0) & (g < 0)] = 0.; n2 = (g ** 2).sum()
        if n2 < 1e-12: break
        mu = np.maximum(0., mu + al * max(best - v, 1e-6) / n2 * g)
    return best, keep, lb, mu, log
