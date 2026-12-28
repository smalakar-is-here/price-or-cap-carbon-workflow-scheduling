"""Exact check of PriceCut on small development cases: time-indexed integer program and its linear relaxation, solved with HiGHS (scipy). Variables z[i,t] = 1 if task or transfer i has started by t.
usage: ilp15.py OUT.csv GRAPHS SECONDS SHARD/N      GRAPHS: chipseq,chipseq200      columns: case, our cost, our bound, proven by us, best integer cost, bound of the integer program, its status, value of the linear relaxation"""
import csv, glob, math, os, re, subprocess, sys, time, numpy as np, scipy.sparse as sp
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from lb15 import build, es_ls
def model(f):
    N, d, pw, A, T, r, bcc, amb = build(*f); es, ls = es_ls(d, A, T); n = len(d)
    if (ls < es).any(): return None
    off = np.concatenate([[0], np.cumsum(ls - es)]); nz = int(off[-1]); one = lambda i, t: (None, 1.) if t >= ls[i] else (None, 0.) if t < es[i] else (int(off[i] + t - es[i]), 0.)       # z[i,t] for es <= t < ls is a variable; it is 0 before and 1 from ls on
    I, J, V, ub = [], [], [], []; row = 0
    def add(terms, b):
        nonlocal row
        for (k, c), a in terms:
            if k is None: b -= a * c
            else: I.append(row); J.append(k); V.append(a)
        ub.append(b); row += 1
    for i in range(n):
        for t in range(es[i], ls[i] - 1): add([(one(i, t), 1), (one(i, t + 1), -1)], 0)
    for a, b in A:
        for t in range(es[b], min(ls[b], ls[a] + d[a])): add([(one(b, t), 1), (one(a, t - d[a]), -1)], 0)
    P = [[] for _ in range(T)]
    for i in range(n):
        for t in range(es[i], ls[i] + d[i]): P[t] += [(one(i, t), pw[i]), (one(i, t - d[i]), -pw[i])]
    for t in range(T): add(P[t] + [((nz + t, 0.), -1)], float(r[t]))                              # power - free budget <= overrun
    return sp.csr_matrix((V, (I, J)), shape=(row, nz + T)), np.array(ub, float), nz, T, bcc
if __name__ == "__main__":
    out, gs, lim, sh = sys.argv[1:5]; k, m = map(int, sh.split("/")); assert all(g.startswith("chipseq") for g in gs.split(",")); E = "experiments"; F = []
    for g in gs.split(","):
        for z, s in (("small", "s1"), ("large", "s2")): F += [(f"{g}_{z}/{os.path.basename(p)[:-6]}", (f"{E}/SchedulingGraphs/{g}{s}.dot", f"{E}/Mappings/{g}_mapping_{z}.txt", p)) for p in sorted(glob.glob(f"{E}/Profiles/{g}_{z}/*.input"))]
    w = csv.writer(open(out, "w", newline=""))
    for c, f in F[k::m]:
        o = subprocess.run(["./pricecut", *f, "20"], capture_output=True, text=True).stdout.strip().split(","); M = model(f)
        if M is None or len(o) < 13: w.writerow([c, "infeasible", M is None, o[0]]); continue
        A, b, nz, T, bcc = M; cost = np.concatenate([np.zeros(nz), np.full(T, float(bcc))]); ub = np.concatenate([np.ones(nz), np.full(T, np.inf)]); t = time.time()
        L = linprog(cost, A_ub=A, b_ub=b, bounds=np.column_stack([np.zeros(nz + T), ub]), method="highs"); q = milp(cost, constraints=LinearConstraint(A, -np.inf, b), bounds=Bounds(0, ub), integrality=np.concatenate([np.ones(nz), np.zeros(T)]), options=dict(time_limit=float(lim)))
        w.writerow([c, *o, "|", None if q.x is None else round(q.fun), q.mip_dual_bound, q.status, L.fun, nz, round(time.time() - t, 1)]); print(c, o[2], o[10:13], "| ilp", None if q.x is None else round(q.fun), q.mip_dual_bound, "status", q.status, "lp", L.fun, "vars", nz, f"{time.time() - t:.1f}s", flush=True)
