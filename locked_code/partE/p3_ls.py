"""Pilot 10: improve a schedule by simulated annealing; every move is checked on all error paths through its energy by hour and area."""
import numpy as np
from numba import njit

@njit(cache=True)
def decode(seq, asg, rel, now, has, done, asg0, st0, fin0, dur, ptr, pi, pc, st, fin, vr):
    """Start each task as early as its release, machine and inputs allow, in the order seq. Same transfer rules as p3_loop.plist."""
    N, V = dur.shape; vr[:] = now; m = 0.
    for i in range(N):
        if done[i]: st[i] = st0[i]; fin[i] = fin0[i]; vr[asg[i]] = max(vr[asg[i]], fin0[i]); m = max(m, fin0[i])
    for q in range(N):
        t = seq[q]
        if done[t]: continue
        v = asg[t]; r = max(vr[v], rel[t])
        for k in range(ptr[t], ptr[t + 1]):
            p = pi[k]
            if asg[p] == v: a = fin[p]
            elif has and asg0[t] == v: a = fin[p] + pc[k]
            else: a = max(fin[p], now) + pc[k]
            if a > r: r = a
        st[t] = r; fin[t] = r + dur[t, v]; vr[v] = fin[t]; m = max(m, fin[t])
    return m

@njit(cache=True)
def value(asg, st, fin, pw, vz, slot, H, Z, P, x, m, A, E):
    """Point-forecast emissions and the (m+1)-th largest emissions over the paths."""
    A[:] = 0.; hi = 0
    for i in range(len(asg)):
        v = asg[i]; t = st[i]; end = fin[i]
        while t < end - 1e-9: s = int((t + 1e-9) // slot); dt = min(end, (s + 1) * slot) - t; j = min(s, H - 1) * Z + vz[v]; A[j] += pw[v] * dt / 3600.; hi = max(hi, j); t += dt
    E[:] = 0.; e = 0.
    for j in range(hi + 1):
        if A[j] > 0.:
            a = A[j]; e += a * x[j]
            for s in range(P.shape[1]): E[s] += a * P[j, s]
    n = len(E) - 1 - m; return e, np.partition(E, n)[n]

@njit(cache=True)
def improve(a, s, now, D, has, asg0, st0, fin0, dur, pw, vz, ptr, pi, pc, sptr, si, rank, P, x, slot, lim, wt, we, ts, es, m, iters, seed):
    """Returns two schedules: best score with the cap risk met, and lowest cap risk."""
    np.random.seed(seed); N, V = dur.shape; Z = vz.max() + 1; H = P.shape[0] // Z; S = P.shape[1]; A = np.zeros(H * Z); E = np.zeros(S); vr = np.zeros(V); st = np.zeros(N); fin = np.zeros(N); done = np.zeros(N, np.bool_)
    if has:
        for i in range(N): done[i] = st0[i] < now - 1e-6
    seq = np.argsort(rank); seq = seq[np.argsort(s[seq], kind="mergesort")]; asg = a.copy(); rel = np.zeros(N); f = np.zeros(N); vr[:] = now; free = np.zeros(N, np.int64); n = 0
    for i in range(N): f[i] = s[i] + dur[i, asg[i]]
    for i in range(N):
        if done[i]: vr[asg[i]] = max(vr[asg[i]], fin0[i])
    for q in range(N):                                           # a delay is kept only where the task starts later than it could
        t = seq[q]
        if done[t]: continue
        v = asg[t]; r = vr[v]; free[n] = q; n += 1
        for k in range(ptr[t], ptr[t + 1]): p = pi[k]; r = max(r, f[p] if asg[p] == v else ((f[p] if has and asg0[t] == v else max(f[p], now)) + pc[k]))
        if s[t] > r + 1e-6: rel[t] = s[t]
        vr[v] = f[t]
    ba = [asg.copy(), asg.copy()]; bs = [s.copy(), s.copy()]; bf = [f.copy(), f.copy()]; found = False; pos = np.zeros(N, np.int64)
    if n == 0: return ba, bs, bf, found, 0
    T = decode(seq, asg, rel, now, has, done, asg0, st0, fin0, dur, ptr, pi, pc, st, fin, vr); e, q9 = value(asg, st, fin, pw, vz, slot, H, Z, P, x, m, A, E)
    J = wt * T / ts + we * e / es; cur = J + 10. * max(0., q9 / lim - 1.); bj = np.inf; bq = q9; ba[1][:] = asg; bs[1][:] = st; bf[1][:] = fin
    if q9 <= lim: bj = J; found = True; ba[0][:] = asg; bs[0][:] = st; bf[0][:] = fin
    cs, ca, cr = seq.copy(), asg.copy(), rel.copy(); acc = 0; h0 = int((now + 1e-6) // slot)
    for it in range(iters):
        u = np.random.random(); p = np.random.randint(n); L = 1 + int(np.random.random() ** 3 * n)
        if u < .35: asg[seq[free[p]]] = np.random.randint(V)
        elif u < .55:
            v = np.random.randint(V)
            for j in range(p, min(n, p + L)): asg[seq[free[j]]] = v
        elif u < .75:
            h = np.random.randint(h0, min(H, int(T // slot) + 4)) * slot * 1.; c = np.random.random(); e1 = n if c < .4 else min(n, p + L)
            for j in range(p, e1): t = seq[free[j]]; rel[t] = 0. if c > .7 else (h if fin[t] > now and st[t] < h else rel[t])
        elif u < .9:
            for q in range(N): pos[seq[q]] = q
            q = free[p]; t = seq[q]; lo = 0; hi = N - 1
            for k in range(ptr[t], ptr[t + 1]): lo = max(lo, pos[pi[k]] + 1)
            for k in range(sptr[t], sptr[t + 1]): hi = min(hi, pos[si[k]] - 1)
            if hi > lo:
                g = np.random.randint(lo, hi + 1)
                if g < q:
                    for j in range(q, g, -1): seq[j] = seq[j - 1]
                else:
                    for j in range(q, g): seq[j] = seq[j + 1]
                seq[g] = t
        else:
            dl = slot if np.random.random() < .5 else -slot
            for j in range(n):
                t = seq[free[j]]
                if rel[t] > 0.: rel[t] = max(0., rel[t] + dl)
        T2 = decode(seq, asg, rel, now, has, done, asg0, st0, fin0, dur, ptr, pi, pc, st, fin, vr); ok = T2 <= H * slot
        if ok and not has: ok = st.min() <= D * slot + 1e-6
        new = np.inf
        if ok: e, q9 = value(asg, st, fin, pw, vz, slot, H, Z, P, x, m, A, E); J = wt * T2 / ts + we * e / es; new = J + 10. * max(0., q9 / lim - 1.)
        if ok and (new <= cur or np.random.random() < np.exp((cur - new) / (.03 * .01 ** (it / iters)))):
            cur = new; T = T2; acc += 1; cs[:] = seq; ca[:] = asg; cr[:] = rel
            if q9 <= lim and J < bj - 1e-12: bj = J; found = True; ba[0][:] = asg; bs[0][:] = st; bf[0][:] = fin
            if q9 < bq - 1e-9: bq = q9; ba[1][:] = asg; bs[1][:] = st; bf[1][:] = fin
            for q in range(N): pos[seq[q]] = q
            n = 0
            for q in range(N):
                if not done[seq[q]]: free[n] = q; n += 1
        else: seq[:] = cs; asg[:] = ca; rel[:] = cr
    return ba, bs, bf, found, acc
