"""Lower bound for one case: maximum over prices q_t in [0,1] of  sum q_t (base - green) + minimum cut (best start times when power in step t costs q_t).
Prices are multiples of 1/Q and the cut is solved with whole numbers, so every value is a valid bound for every valid schedule; the cost is a whole number, so the bound is rounded up.
usage: lb15.py DAG MAPPING SETUP STARTS SECONDS   (STARTS: a valid schedule, gives the upper value and the task graph check)"""
import sys, time, math, numpy as np
try: from ortools.graph.python import max_flow
except ImportError: max_flow = None                                                                # only the bound needs it, not the reader used by ilp15.py
from check15 import read, link, cost
Q = 1000
def graph(dag, mp, setup):
    """tasks, then transfers in the order of the checker; order of transfers on a link by earliest start of sender, then receiver, as in the authors' program"""
    w, E, P, order, proc, T, idle, work, bcc, G, cut = read(dag, mp, setup); N = len(w); d = [w[i] for i in range(N)]; pw = [int(work[proc[i]]) for i in range(N)]; A = []; out = {}
    for a, b, c in E: out.setdefault(a, []).append((b, c))
    chain = [(a, b) for o in order for a, b in zip(o, o[1:])]; tr = []
    for a in range(N):
        for b, c in out.get(a, []):
            if proc[a] == proc[b]: A.append((a, b))
            else: k = N + len(tr); tr.append((a, b)); d.append(c); pw.append(int(work[link(P, proc[a], proc[b])])); A += [(a, k), (k, b)]
    A = sorted(set(A) | set(chain)); g = np.zeros(T, np.int64)
    for q, a, b in zip(G, cut, cut[1:]): g[a:b] = q
    return N, np.array(d), np.array(pw), A, tr, proc, T, g - idle.sum(), bcc
def es_ls(d, A, T):
    n = len(d); su = [[] for _ in range(n)]; dg = [0] * n
    for a, b in A: su[a].append(b); dg[b] += 1
    es = np.zeros(n, int); Z = [i for i in range(n) if not dg[i]]; O = []
    while Z:
        a = Z.pop(); O.append(a)
        for b in su[a]:
            es[b] = max(es[b], es[a] + d[a]); dg[b] -= 1
            if not dg[b]: Z.append(b)
    ls = T - d
    for a in reversed(O):
        for b in su[a]: ls[a] = min(ls[a], ls[b] - d[a])
    return es, ls
def build(dag, mp, setup):
    N, d, pw, A, tr, proc, T, r, bcc = graph(dag, mp, setup); es, _ = es_ls(d, A, T); L = {}      # first pass without link order, as the authors do
    for k, (a, b) in enumerate(tr): L.setdefault((proc[a], proc[b]), []).append((es[a], es[b], N + k))
    amb = 0
    for v in L.values():
        v.sort(key=lambda x: x[:2]); amb += sum(x[:2] == y[:2] for x, y in zip(v, v[1:])); A += [(x[2], y[2]) for x, y in zip(v, v[1:])]
    return N, d, pw, sorted(set(A)), T, r, bcc, amb
class Cut:
    def __init__(s, d, pw, A, T, es, ls):
        s.d, s.pw, s.es, s.ls, s.T = d, pw, es, ls, T; n = len(d); s.m = ls - es + 1; s.off = np.concatenate([[0], np.cumsum(s.m + 1)]); s.nv = int(s.off[-1]); S, Z = s.nv, s.nv + 1; s.S = S; I = 10**15
        s.i = np.repeat(np.arange(n), s.m); s.k = np.arange(len(s.i)) - np.repeat(np.concatenate([[0], np.cumsum(s.m)[:-1]]), s.m); v = s.off[s.i] + s.k; t, h, c = [v, v + 1, np.full(n, S), s.off[1:] - 1], [v + 1, v, s.off[:-1], np.full(n, Z)], [None, np.full(len(v), I), np.full(n, I), np.full(n, I)]
        for a, b in A:                                                                       # a starts at x -> b starts at x + d[a] or later
            x = np.arange(es[a], ls[a] + 1); y = x + d[a]; ok = y > es[b]; x, y = x[ok], y[ok]; t.append(s.off[a] + x - es[a]); h.append(s.off[b] + y - es[b]); c.append(np.full(len(x), I))
        s.na = len(v); s.M = max_flow.SimpleMaxFlow(); s.t, s.h = np.concatenate(t), np.concatenate(h); s.c0 = np.concatenate([np.zeros(s.na, np.int64)] + c[1:]); s.arc = s.M.add_arcs_with_capacity(s.t, s.h, s.c0); s.Z = Z
    def solve(s, q):
        C = np.concatenate([[0], np.cumsum(q)]); st = s.es[s.i] + s.k; c = s.pw[s.i] * (C[st + s.d[s.i]] - C[st])
        s.M.set_arcs_capacity(s.arc[:s.na], c) if hasattr(s.M, "set_arcs_capacity") else [s.M.set_arc_capacity(int(a), int(x)) for a, x in zip(s.arc[:s.na], c)]
        assert s.M.solve(s.S, s.Z) == s.M.OPTIMAL; side = np.zeros(s.nv + 2, bool); side[s.M.get_source_side_min_cut()] = True; f = s.M.optimal_flow()
        start = s.es + np.add.reduceat(side[:s.nv], s.off[:-1]) - 1; return f, start
def bound(dag, mp, setup, start, sec, say=False):
    N, d, pw, A, T, r, bcc, amb = build(dag, mp, setup); es, ls = es_ls(d, A, T); up, bad = cost(dag, mp, setup, start); s0 = np.array(start); assert not bad, bad[:3]; out = ((s0 < es) | (s0 > ls)).sum()
    K = Cut(d, pw, A, T, es, ls); t0 = time.time(); ld = lambda s: np.bincount(np.concatenate([np.arange(a, a + b) for a, b in zip(s, d)]), np.repeat(pw, d), T)
    ex = ld(s0) - r; q = np.where(ex > 0, 1., np.where(ex < 0, 0., .5)); best = -1e18; bq = q; th = 1.; bad_it = 0; it = 0; top = None; m = np.zeros(T)
    while time.time() - t0 < sec:
        qi = np.rint(np.clip(q, 0, 1) * Q).astype(np.int64); f, st = K.solve(qi); v = (f - int((qi * r).sum())) / Q; g = ld(st) - r; it += 1; u = np.maximum(0, g).sum(); top = u if top is None else min(top, u)
        if v > best + 1e-9: best, bq, bad_it = v, qi / Q, 0
        else: bad_it += 1
        if bad_it >= 6: th /= 2; bad_it = 0; q = bq.copy(); m[:] = 0
        if math.ceil(best - 1e-9) >= up / bcc or th < 1e-3: break
        g = np.where((qi == 0) & (g < 0) | (qi == Q) & (g > 0), 0, g); m = .7 * m + g; nn = (m * m).sum()
        if nn == 0: break
        q = np.clip(qi / Q + th * max(up / bcc - v, .5) / nn * m, 0, 1)
        if say and it % 10 == 1: print(it, round(v, 2), round(best, 2), up, round(time.time() - t0, 1), flush=True)
    return dict(ub=up, lb=max(0, math.ceil(best - 1e-9)) * bcc, it=it, s=round(time.time() - t0, 1), nodes=K.nv, cut_ub=int(top) * bcc, tasks=len(d), T=T, ties=amb, outside=int(out))
if __name__ == "__main__": print(bound(*sys.argv[1:4], list(map(int, open(sys.argv[4]).read().split())), float(sys.argv[5]), True))
