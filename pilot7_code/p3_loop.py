"""Paper 3 pilot 2: closed-loop planning. Times are seconds from submission. A task that has started is never moved.
A task moved to another machine after its inputs were ready pays the transfer from the time of the move."""
import numpy as np, r7_engine as G
from numba import njit

@njit(cache=True)
def energy(asg, st, dur, pw, vz, slot, H, Z, A):
    A[:] = 0.
    for i in range(len(asg)):
        v = asg[i]; t = st[i]; end = t + dur[i, v]
        while t < end - 1e-9:
            s = int((t + 1e-9) // slot); dt = min(end, (s + 1) * slot) - t
            A[min(s, H - 1) * Z + vz[v]] += pw[v] * dt / 3600.; t += dt

@njit(cache=True)
def cost(st, d, p, tr, z, slot):
    end = st + d; H = tr.shape[0]; t = st; c = 0.
    while t < end - 1e-9:
        s = int((t + 1e-9) // slot); dt = min(end, (s + 1) * slot) - t; c += p * dt / 3600. * tr[min(s, H - 1), z]; t += dt
    return c

@njit(cache=True)
def plist(cw, order, now, has, asg0, st0, fin0, dur, pw, vz, ptr, pi, pc, tr, slot, B, asg, st, fin):
    """List schedule of the tasks not started before `now`. cw < 0: least added carbon, no cap; else CA-HEFT(cw) with cap B."""
    N, V = dur.shape; vr = np.full(V, now); used = 0.; done = np.zeros(N, np.bool_)
    if has:
        for i in range(N):
            if st0[i] < now - 1e-6:
                done[i] = True; v = asg0[i]; asg[i] = v; st[i] = st0[i]; fin[i] = fin0[i]; vr[v] = max(vr[v], fin0[i]); used += cost(st0[i], dur[i, v], pw[v], tr, vz[v], slot)
    h0 = min(int((now + 1e-6) // slot), tr.shape[0] - 1); suf = np.zeros(N)
    if cw >= 0:
        mx = np.zeros(V); acc = 0.
        for v in range(V): mx[v] = tr[h0:, vz[v]].max()
        for i in range(N - 1, -1, -1):
            suf[i] = acc; t = order[i]
            if not done[t]:
                b = np.inf
                for v in range(V): b = min(b, pw[v] * dur[t, v] / 3600. * mx[v])
                acc += b
    F = np.zeros(V); C = np.zeros(V); S = np.zeros(V)
    for i in range(N):
        t = order[i]
        if done[t]: continue
        nf = 0; fl = cl = np.inf; fh = ch = -np.inf; rem = B - used - suf[i]
        for v in range(V):
            r = vr[v]
            for q in range(ptr[t], ptr[t + 1]):
                p = pi[q]
                if asg[p] == v: a = fin[p]
                elif has and asg0[t] == v: a = fin[p] + pc[q]
                else: a = max(fin[p], now) + pc[q]
                if a > r: r = a
            S[v] = r; F[v] = r + dur[t, v]; C[v] = cost(r, dur[t, v], pw[v], tr, vz[v], slot)
            if cw < 0 or C[v] <= rem + 1e-9: nf += 1; fl = min(fl, F[v]); fh = max(fh, F[v]); cl = min(cl, C[v]); ch = max(ch, C[v])
        bv = -1; b0 = b1 = 0.; fs = max(1e-9, fh - fl); cs = max(1e-9, ch - cl)
        for v in range(V):
            if cw < 0 or nf == 0: k0 = C[v]; k1 = F[v]
            elif C[v] > rem + 1e-9: continue
            else: k0 = (1. - cw) * ((F[v] - fl) / fs) + cw * ((C[v] - cl) / cs); k1 = F[v]
            if bv < 0 or G._lt(k0, k1, v, b0, b1, bv): bv = v; b0 = k0; b1 = k1
        asg[t] = bv; st[t] = S[bv]; fin[t] = F[bv]; vr[bv] = F[bv]; used += C[bv]

@njit(cache=True)
def cands(order, t, D, has, asg0, st0, fin0, dur, pw, vz, ptr, pi, pc, tr, slot, B, cuts, cws):
    """Not started: every start hour t..D. Running: keep the plan, or re-plan what has not started."""
    H, Z = tr.shape; N = dur.shape[0]; nk = 1 if has else D - t + 1; per = 1 + len(cuts) * len(cws); m = nk * per + (1 if has else 0)
    a = np.zeros((m, N), np.int64); s = np.zeros((m, N)); f = np.zeros((m, N)); K = np.zeros(m, np.int64); T = np.zeros(m); A = np.zeros((m, H * Z)); j = 0
    if has: a[0] = asg0; s[0] = st0; f[0] = fin0; K[0] = t; j = 1
    for k in range(t, t + nk):
        for i in range(per):
            cw = -1. if i == 0 else cws[(i - 1) % len(cws)]; c = 1. if i == 0 else cuts[(i - 1) // len(cws)]
            plist(cw, order, k * slot, has, asg0, st0, fin0, dur, pw, vz, ptr, pi, pc, tr, slot, B * c, a[j], s[j], f[j]); K[j] = k; j += 1
    for j in range(m): energy(a[j], s[j], dur, pw, vz, slot, H, Z, A[j]); T[j] = f[j].max()
    return a, s, f, K, T, A

@njit(cache=True)
def costs(T, E, Tb, Eb, B, W, pen):
    """Cost of each candidate in each scenario: regret against the best of (candidates + reference bank) if the cap is met, else pen."""
    m, S = E.shape; n = len(Tb); R = np.zeros((m, S)); nq = len(W); J = np.zeros(nq); lim = B + 1e-9
    for s in range(S):
        tn = en = np.inf; tx = ex = -np.inf
        for j in range(n):
            if Eb[j, s] <= lim: tn = min(tn, Tb[j]); tx = max(tx, Tb[j]); en = min(en, Eb[j, s]); ex = max(ex, Eb[j, s])
        for j in range(m):
            if E[j, s] <= lim: tn = min(tn, T[j]); tx = max(tx, T[j]); en = min(en, E[j, s]); ex = max(ex, E[j, s])
        if tn == np.inf: R[:, s] = pen; continue
        ts = tx - tn + 1e-6; es = ex - en + 1e-6; J[:] = np.inf
        for j in range(n):
            if Eb[j, s] <= lim:
                for q in range(nq): J[q] = min(J[q], W[q, 0] * (Tb[j] - tn) / ts + W[q, 1] * (Eb[j, s] - en) / es)
        for j in range(m):
            if E[j, s] <= lim:
                for q in range(nq): J[q] = min(J[q], W[q, 0] * (T[j] - tn) / ts + W[q, 1] * (E[j, s] - en) / es)
        for j in range(m):
            if E[j, s] > lim: R[j, s] = pen; continue
            r = 0.
            for q in range(nq): r += W[q, 0] * (T[j] - tn) / ts + W[q, 1] * (E[j, s] - en) / es - J[q]
            R[j, s] = r / nq
    return R

def best(c, T):
    m = c.min(); i = np.where(c <= m + 1e-9 * max(1., abs(m)))[0]; return i[np.argmin(T[i])]

def crossfit(R, T, grp):
    """Expected cost when one candidate may be chosen per information group; chosen on one half of the paths, valued on the other."""
    v = 0.
    for g in np.unique(grp):
        s = np.where(grp == g)[0]; a, b = s[::2], s[1::2]
        for x, y in ((a, b), (b, a)): v += R[best(R[:, x].mean(1), T)][y].sum() if len(x) and len(y) else R[:, y].mean(1).min() * len(y)
    return v / R.shape[1]

LAST = [None]
CUTS = np.array([1., .8, .3]); CWS = np.array([.1, .5, .9])
def run(d, vz, Y, HAT, RES, D, slot, B, W, mode, cut=1., pen=1., loop=True, S=120, risk=.1):
    """HAT[t]: forecast issued at hour t for hours t..; RES[t]: past error paths for that clock hour. mode: point | scen | option | cvar | chance | moment | thresh."""
    H, Z = Y.shape; N = len(d["order"]); has = False; a0 = np.zeros(N, np.int64); s0 = np.zeros(N); f0 = np.zeros(N); lim = B * cut; bank = None; info = np.nan
    for t in range(H):
        if has and not (s0 >= t * slot - 1e-6).any(): break
        h = np.maximum(1., HAT[t][:H - t]); tr = np.concatenate([Y[:t], h])
        a, s, f, K, T, A = cands(d["order"], t, D, has, a0, s0, f0, d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"], tr, slot, B, CUTS, CWS)      # same candidate set for every arm; a fixed cut only changes the choice
        if mode in ("point", "thresh"): P = tr.reshape(-1, 1)
        else:
            r = RES[t]; r = r[np.linspace(0, len(r) - 1, min(S, len(r))).astype(int)]; x = np.maximum(1., h[None] + r[:, :H - t]); P = np.concatenate([np.broadcast_to(Y[:t], (len(r), t, Z)), x], 1).reshape(len(r), -1).T
        if bank is None: bank = (T, A)
        E = A @ P; R = costs(T, E, bank[0], bank[1] @ P, lim, W, pen); c = R.mean(1); none = not (E <= lim + 1e-9).any(); b = int(np.argmin(E.mean(1))) if none else best(c, T)      # nothing fits the cap: least carbon, as in pilot 1
        if mode != "point" and t == 0: info = c[b]
        if mode in ("cvar", "chance", "moment"):      # published-style rivals: best point-forecast regret among plans whose risk is acceptable; else least risk
            if mode == "cvar": q = max(1, int(np.ceil((1 - risk) * E.shape[1]))); z0 = np.sort(E, 1)[:, -q:].mean(1); ok = z0 <= lim + 1e-9
            elif mode == "chance": z0 = (E > lim + 1e-9).mean(1); ok = z0 <= risk
            else: z0 = E.mean(1) + np.sqrt((1 - risk) / risk) * E.std(1); ok = z0 <= lim + 1e-9
            c0 = costs(T, A @ tr.reshape(-1, 1), bank[0], bank[1] @ tr.reshape(-1, 1), lim, W, pen)[:, 0]; i = np.where(ok)[0]
            b = i[best(c0[i], T[i])] if len(i) else int(np.lexsort((E.mean(1), z0))[0])
        if mode == "thresh" and not has:              # start once the current hour is among the cleanest quarter still allowed
            if t < D and h[0].min() > np.quantile(h[:D - t + 1].min(1), .25): continue
            n = np.where(K == t)[0]; b = n[int(np.argmin(E[n, 0]))] if not (E[n, 0] <= lim + 1e-9).any() else n[best(c[n], T[n])]
        if not has:
            if mode == "option" and loop and t < D and not none:
                n, w = np.where(K == t)[0], np.where(K > t)[0]; z = x[:, :3].mean((1, 2)); g = np.zeros(len(z), int); g[np.argsort(z, kind="stable")] = np.arange(len(z)) * 4 // len(z)
                if crossfit(R[w], T[w], g) < crossfit(R[n], T[n], np.zeros(len(z), int)) - 1e-9: continue
                b = b if none else n[best(c[n], T[n])]
            if loop and K[b] > t: continue
        a0, s0, f0 = a[b].copy(), s[b].copy(), f[b].copy(); has = True
        if not loop: break
    LAST[0] = (a0, s0); A1 = np.zeros(H * Z); energy(a0, s0, d["dur"], d["pw"], vz, slot, H, Z, A1); return f0.max(), float(A1 @ Y.reshape(-1)), int(s0.min() // slot), info

def check(d, a0, s0, f0): 
    """Independent validity check: precedence with transfers, one task at a time per machine."""
    for t in range(len(a0)):
        for q in range(d["ptr"][t], d["ptr"][t + 1]):
            p = d["pi"][q]; assert s0[t] >= f0[p] + (0. if a0[p] == a0[t] else d["pc"][q]) - 1e-6
    for v in np.unique(a0):
        i = np.where(a0 == v)[0]; i = i[np.argsort(s0[i])]; assert (s0[i][1:] >= f0[i][:-1] - 1e-6).all()

def score(T, E, B, J, tn, ts, en, es, tub, W):
    ok = E <= B + 1e-9; t, c = (T, E) if ok else (max(tub, T), B); return sum(max(0., W[q, 0] * (t - tn) / ts + W[q, 1] * (c - en) / es - J[q]) for q in range(len(W))) / len(W), ok
