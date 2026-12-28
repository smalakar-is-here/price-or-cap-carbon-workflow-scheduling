"""Checks of p3_cut on random small problems. usage: p3_test13.py CASES SEED"""
import sys, itertools, numpy as np, p3_cut as K, p3_loop as P, p3_ls as LS
def rand(g, N, long_):
    V = 6; dur = g.uniform(60, 9000 if long_ else 2500, (N, 1)) * g.uniform(.5, 1.6, (1, V)) * g.uniform(.9, 1.1, (N, V)); E = [(i, j) for j in range(N) for i in range(j) if g.random() < .35]; ptr = np.zeros(N + 1, np.int64); pi = []; pc = []
    for j in range(N): p = [i for i, k in E if k == j]; pi += p; pc += list(g.uniform(0, 200, len(p))); ptr[j + 1] = len(pi)
    return dict(dur=dur, pw=g.uniform(.05, .4, V), vz=np.array([0, 0, 1, 1, 2, 2]), ptr=ptr, pi=np.array(pi, np.int64), pc=np.array(pc, float), topo=np.arange(N), order=np.arange(N))
sl = 3600.
if __name__ != "__main__": sys.argv = ["", "0", "0"]
bad = 0; gaps = [0.]; g = np.random.default_rng(int(sys.argv[2]))
for s in range(int(sys.argv[1])):
    # 1. the cut equals full enumeration of all labels
    N, H = 4, 3; d = rand(g, N, s % 2 == 1); rate = g.uniform(0, 5, (H, 6)) / sl; C = np.full((N, 2 * H), np.inf); V_ = np.zeros((N, 2 * H), np.int64); S_ = np.zeros((N, 2 * H)); K.table(np.arange(N), d["dur"], rate, 0, H, sl, C, V_, S_); tail = K.tails(d); m = d["dur"].min(1); lab, val = K.Cut(d, np.arange(N), 0, H, sl, tail, 0.).solve(C); b = np.inf
    for L in itertools.product(range(2 * H), repeat=N):
        c = sum(C[i, L[i]] for i in range(N))
        if not np.isfinite(c): continue
        if any(L[j] < (2 * (L[i] // 2 + max(1, int(m[i] // sl))) if L[i] % 2 else L[i]) for j in range(N) for i in d["pi"][d["ptr"][j]:d["ptr"][j + 1]]): continue
        t = max(np.floor((max(L[i] // 2 + 1 + (tail[i] - m[i]) / sl, L[i] // 2 + tail[i] / sl) if L[i] % 2 else L[i] // 2 + tail[i] / sl) * K.Q + 1e-9) / K.Q for i in range(N)); b = min(b, c + max(t, tail.max() / sl)) if t < H else b
    if np.isfinite(b) and abs(b - val) > 1e-4: bad += 1; print("cut differs from enumeration", s, b, val)
    # 2. no schedule may be below the bound, also part-way through a run
    N = 12; d = rand(g, N, s % 2 == 1); Y = g.uniform(20, 600, (48, 3)); lam = 10 ** g.uniform(-2.5, 0); z = np.zeros(N, np.int64); f = np.zeros(N); c = P.cands(d["order"], 0, 0, False, z, f, f.copy(), d["dur"], d["pw"], d["vz"], d["ptr"], d["pi"], d["pc"], Y, sl, 1e15, np.array([1.]), np.array([0., .2, .5, .8, 1.])); J = c[4] / sl + lam * (c[5] @ Y.reshape(-1)); i = int(np.argmin(J)); st = (False, z, f, f.copy()); now = 0.
    for part in (0, 1):
        r = K.solve(d, d["vz"], Y, lam, 0 if part == 0 else 99, J[i] if part == 0 else ub, now=now, has=st[0], asg0=st[1], st0=st[2], fin0=st[3], iters=40); a = r[1] or ((c[0][i], c[1][i], c[2][i]) if part == 0 else st[1:]); P.check(d, *a); j = a[2].max() / sl + lam * K.emit(*a, d["pw"], d["vz"], Y, sl); low = r[2]; assert abs(j - r[0]) < 1e-6, (j, r[0]); h = P.cost
        from p3_plan13 import succ
        q, u, w, ok, _ = LS.improve(a[0].copy(), a[1].copy(), now, 0 if part == 0 else 99, st[0], st[1], st[2], st[3], d["dur"], d["pw"], d["vz"], d["ptr"], d["pi"], d["pc"], *succ(d), np.arange(N), Y.reshape(-1, 1).copy(), Y.reshape(-1).copy(), sl, 1e15, 1., 1., j * sl, j / lam, 0, 40000, s); e = w[0].max() / sl + lam * K.emit(q[0], u[0], w[0], d["pw"], d["vz"], Y, sl); P.check(d, q[0], u[0], w[0])
        if min(e, j) < low - 1e-6: bad += 1; print("schedule below the bound", s, part, e, j, low)
        gaps.append((min(e, j) - low) / low); now = 3600.; st = (True, *a); ub = j
        if not (a[1] >= now - 1e-6).any(): break
print("cases", int(sys.argv[1]), "failures", bad, "gap median", np.median(gaps).round(3), "max", np.max(gaps).round(3))
