"""Adaptations of CaWoSched and CWM to several areas and a carbon cap; see PILOT9_PLAN.md. Machines run tasks one at a time and new tasks are appended."""
import numpy as np
from numba import njit
from p3_loop import plist, cost

@njit(cache=True)
def heft_from(keep, asg, st, fin, order, dur, ptr, pi, pc, sub, nI, slot, tries):
    """HEFT for tasks not in keep. sub[hour, machine] = machine allowed in that hour (nI = 0: all machines, no hours)."""
    N, V = dur.shape; vr = np.zeros(V)
    for i in range(N):
        if keep[i]: vr[asg[i]] = max(vr[asg[i]], fin[i])
    for q in range(N):
        t = order[q]
        if keep[t]: continue
        e0 = 0.
        for k in range(ptr[t], ptr[t + 1]): e0 = max(e0, fin[pi[k]])
        h = min(int((e0 + 1e-6) // slot), max(nI - 1, 0)); lo = 0.; c = 0
        while True:
            bv = -1; bf = np.inf; bs = 0.
            for v in range(V):
                if nI > 0 and not sub[h, v]: continue
                r = max(vr[v], lo)
                for k in range(ptr[t], ptr[t + 1]): p = pi[k]; r = max(r, fin[p] + (0. if asg[p] == v else pc[k]))
                if r + dur[t, v] < bf - 1e-9: bf = r + dur[t, v]; bv = v; bs = r
            if nI == 0 or c >= tries or h + 1 >= nI or bs < (h + 1) * slot: break
            h += 1; lo = h * slot; c += 1
        asg[t] = bv; st[t] = bs; fin[t] = bf; vr[bv] = bf

@njit(cache=True)
def carbon(asg, st, dur, pw, vz, tr, slot):
    c = 0.
    for i in range(len(asg)): c += cost(st[i], dur[i, asg[i]], pw[asg[i]], tr, vz[asg[i]], slot)
    return c

@njit(cache=True)
def shift_out(asg, st, fin, dur, pw, vz, ptr, pi, tr, bud, slot, T, seed, iters):
    """CWM local search: find the first hour in which an area draws more than its budget, move a random task there and everything that depends on it to the next hour."""
    np.random.seed(seed); N, V = dur.shape; H, Z = tr.shape; bs = st.copy(); bc = carbon(asg, st, dur, pw, vz, tr, slot); P = np.zeros((H, Z)); inS = np.zeros(N, np.bool_)
    for it in range(iters):
        P[:] = 0.
        for i in range(N):
            v = asg[i]; t = st[i]; end = fin[i]
            while t < end - 1e-9: s = int((t + 1e-9) // slot); dt = min(end, (s + 1) * slot) - t; P[min(s, H - 1), vz[v]] += pw[v] * dt / slot; t += dt
        h = z = -1
        for a in range(H):
            for b in range(Z):
                if P[a, b] > bud[a, b] + 1e-9: h = a; z = b; break
            if h >= 0: break
        if h < 0: break
        e = (h + 1) * slot; n = 0; pick = -1
        for i in range(N):
            if vz[asg[i]] == z and st[i] < e - 1e-6 and fin[i] > h * slot + 1e-6 and st[i] >= h * slot - 1e-6:
                n += 1
                if np.random.random() < 1. / n: pick = i
        if pick < 0:                                          # only tasks from an earlier hour run here: accept this hour and go on
            bud[h, z] = np.inf; continue
        o = np.argsort(st); inS[:] = False; seen = np.zeros(V, np.bool_)
        for i in o:
            g = i == pick or st[i] >= e - 1e-6 or (seen[asg[i]] and st[i] >= st[pick])
            if not g:
                for k in range(ptr[i], ptr[i + 1]):
                    if inS[pi[k]]: g = True; break
            if g: inS[i] = True; seen[asg[i]] = True
        m = 0.
        for i in range(N):
            if inS[i]: m = max(m, fin[i])
        mv = min(e - st[pick], T - m)
        if mv <= 1e-6: break
        for i in range(N):
            if inS[i]: st[i] += mv; fin[i] += mv
        c = carbon(asg, st, dur, pw, vz, tr, slot)
        if c < bc - 1e-12: bc = c; bs = st.copy()
    st[:] = bs
    for i in range(N): fin[i] = st[i] + dur[i, asg[i]]

def subset(pw, sp, vz, bud, tr, tau=.8):
    H, Z = tr.shape; V = len(pw); sub = np.zeros((H, V), bool); zs = [np.where(vz == z)[0] for z in range(Z)]
    for h in range(H):
        for z in range(Z):
            best = (0., ())
            for b in range(1, 1 << len(zs[z])):
                c = [zs[z][k] for k in range(len(zs[z])) if b >> k & 1]
                if pw[c].sum() <= tau * bud[h, z] + 1e-9: best = max(best, (float(sp[c].sum()), tuple(c)))
            sub[h, list(best[1])] = True
        if not sub[h].any(): sub[h, np.argmin(pw / sp * tr[h, vz])] = True      # smallest carbon rate per unit of work
    return sub

def cwm(d, vz, tr, slot, T, M0, frac, seed=0, iters=500):
    dur, pw, ptr, pi, pc, order = d["dur"], d["pw"], d["ptr"], d["pi"], d["pc"], d["order"]; N, V = dur.shape; H, Z = tr.shape; w = tr[:max(1, min(H, int(np.ceil(T / slot))))]; x0, x1 = w.min(), w.max()
    pz = np.array([pw[vz == z].sum() for z in range(Z)]); bud = np.clip(1 - (tr - x0) / max(1e-9, x1 - x0), 0, 1) * pz * frac; sp = (dur.mean(1, keepdims=True) / dur).mean(0); sub = subset(pw, sp, vz, bud, tr)
    a, s, f = np.zeros(N, np.int64), np.zeros(N), np.zeros(N); heft_from(np.zeros(N, bool), a, s, f, order, dur, ptr, pi, pc, sub, H, slot, 3)
    if f.max() <= H * slot: shift_out(a, s, f, dur, pw, vz, ptr, pi, tr, bud.copy(), slot, H * slot, seed, iters)
    if f.max() > T + 1e-6:
        def fix(x):
            R = f > x + 1e-6
            for t in order: R[t] |= any(R[pi[k]] for k in range(ptr[t], ptr[t + 1]))
            A, S, F = a.copy(), s.copy(), f.copy(); heft_from(~R, A, S, F, order, dur, ptr, pi, pc, sub, 0, slot, 0); return A, S, F
        b = fix(T)
        if b[2].max() > T + 1e-6:
            lo, hi = 0., T; b = fix(0.)
            for _ in range(12):
                m = (lo + hi) / 2; q = fix(m)
                if q[2].max() <= T + 1e-6: lo, b = m, q
                else: hi = m
        a, s, f = b
        shift_out(a, s, f, dur, pw, vz, ptr, pi, tr, bud.copy(), slot, max(T, f.max()), seed + 1, iters)
    return a, s, f

@njit(cache=True)
def windows(asg, seq, pos, done, st, dur, ptr, pi, pc, sptr, si, sc, topo, T, E, L, nxt, prv):
    N = len(asg)
    for q in range(N):
        t = topo[q]
        if done[t]: E[t] = st[t]; continue
        e = 0. if prv[t] < 0 else E[prv[t]] + dur[prv[t], asg[prv[t]]]
        for k in range(ptr[t], ptr[t + 1]): p = pi[k]; e = max(e, E[p] + dur[p, asg[p]] + (0. if asg[p] == asg[t] else pc[k]))
        E[t] = e
    for q in range(N - 1, -1, -1):
        t = topo[q]
        if done[t]: L[t] = st[t]; continue
        l = T if nxt[t] < 0 else L[nxt[t]]
        for k in range(sptr[t], sptr[t + 1]): u = si[k]; l = min(l, L[u] - (0. if asg[u] == asg[t] else sc[k]))
        L[t] = l - dur[t, asg[t]]

@njit(cache=True)
def cawo_core(press, asg, st0, dur, pw, vz, ptr, pi, pc, sptr, si, sc, topo, nxt, prv, tr, slot, T, sweeps):
    N = len(asg); st = st0.copy(); done = np.zeros(N, np.bool_); E = np.zeros(N); L = np.zeros(N); z = np.zeros(1, np.int64); H = tr.shape[0]
    windows(asg, z, z, done, st, dur, ptr, pi, pc, sptr, si, sc, topo, T, E, L, nxt, prv); sl = L - E; key = np.zeros(N)
    for i in range(N): w = dur[i, asg[i]]; key[i] = -w / max(1e-9, sl[i] + w) if press else sl[i]
    for t in np.argsort(key):
        w = dur[t, asg[t]]; v = asg[t]; lo = E[t]; hi = max(L[t], lo); bs = lo; bc = cost(lo, w, pw[v], tr, vz[v], slot)
        for h in range(int(lo // slot), min(H, int((hi + w) // slot) + 1) + 1):
            for x in (h * slot, h * slot - w):
                if lo - 1e-9 <= x <= hi + 1e-9:
                    c = cost(x, w, pw[v], tr, vz[v], slot)
                    if c < bc - 1e-12 or (c < bc + 1e-12 and x < bs): bc = c; bs = x
        st[t] = bs; done[t] = True; windows(asg, z, z, done, st, dur, ptr, pi, pc, sptr, si, sc, topo, T, E, L, nxt, prv)
    o = np.argsort(-pw[asg] * 1e9 + st)
    for _ in range(sweeps):                                    # local search: up to one hour either way while carbon falls
        gain = False
        for t in o:
            v = asg[t]; w = dur[t, v]; lo = 0. if prv[t] < 0 else st[prv[t]] + dur[prv[t], asg[prv[t]]]; hi = (T if nxt[t] < 0 else st[nxt[t]]) - w
            for k in range(ptr[t], ptr[t + 1]): p = pi[k]; lo = max(lo, st[p] + dur[p, asg[p]] + (0. if asg[p] == v else pc[k]))
            for k in range(sptr[t], sptr[t + 1]): u = si[k]; hi = min(hi, st[u] - (0. if asg[u] == v else sc[k]) - w)
            c0 = cost(st[t], w, pw[v], tr, vz[v], slot); b = st[t]
            for j in range(-6, 7):
                x = min(max(st[t] + j * slot / 6, lo), max(lo, hi))
                if lo - 1e-9 <= x <= hi + 1e-9:
                    c = cost(x, w, pw[v], tr, vz[v], slot)
                    if c < c0 - 1e-9: c0 = c; b = x
            if b != st[t]: st[t] = b; gain = True
        if not gain: break
    return st

def succ(d):
    N = len(d["order"]); ptr, pi, pc = d["ptr"], d["pi"], d["pc"]; S = [[] for _ in range(N)]
    for t in range(N):
        for k in range(ptr[t], ptr[t + 1]): S[pi[k]].append((t, pc[k]))
    q = np.zeros(N + 1, np.int64); q[1:] = np.cumsum([len(x) for x in S]); f = [y for x in S for y in x]; return q, np.array([y[0] for y in f], np.int64), np.array([y[1] for y in f], float)

def pool(d, vz, tr, D, slot, which, seed=0):
    """All schedules of one rival for one case: arrays asg, st, fin."""
    dur, pw, ptr, pi, pc, order = d["dur"], d["pw"], d["ptr"], d["pi"], d["pc"], d["order"]; N, V = dur.shape; a, s, f = np.zeros(N, np.int64), np.zeros(N), np.zeros(N)
    heft_from(np.zeros(N, bool), a, s, f, order, dur, ptr, pi, pc, np.ones((1, V), bool), 0, slot, 0); M = f.max(); out = []
    if which == "cawo":
        sp, si, sc = succ(d); nx, pv = np.full(N, -1), np.full(N, -1)
        for v in range(V):
            i = np.where(a == v)[0]; i = i[np.argsort(s[i], kind="stable")]; nx[i[:-1]] = i[1:]; pv[i[1:]] = i[:-1]
        topo = np.lexsort((np.argsort(order), s))                 # start order respects both the graph and the machine order
    for al in (1., 1.2, 1.5, 2., 3., 4.):
        T = min(D * slot + al * M, tr.shape[0] * slot)
        if which == "cawo":
            for pr in (True, False): q = cawo_core(pr, a, s, dur, pw, vz, ptr, pi, pc, sp, si, sc, topo, nx, pv, tr, slot, T, 20); out.append((a, q, q + dur[np.arange(N), a]))
        else:
            for fr in (.4, .7, 1.): out.append(cwm(d, vz, tr, slot, T, M, fr, seed))
    return [np.stack(x) for x in zip(*out)]

def shifted(d, vz, tr, D, slot, which):
    """Pilot 9b: a rival started from every allowed hour k. which: cawo (HEFT mapping on all machines and on each area), cwm, hybrid (least-carbon mapping)."""
    dur, pw, ptr, pi, pc, order = d["dur"], d["pw"], d["ptr"], d["pi"], d["pc"], d["order"]; N, V = dur.shape; H = tr.shape[0]; z0 = np.zeros(N); new = lambda: (np.zeros(N, np.int64), np.zeros(N), np.zeros(N)); out = []
    b = new(); heft_from(np.zeros(N, bool), *b, order, dur, ptr, pi, pc, np.ones((1, V), bool), 0, slot, 0); M = b[2].max(); maps = [b]
    if which == "cawo":
        for z in np.unique(vz): m = new(); heft_from(np.zeros(N, bool), *m, order, dur, ptr, pi, pc, (vz == z)[None].copy(), 1, slot, 0); maps.append(m)
    if which != "cwm": sp, si, sc = succ(d); rank = np.argsort(order)
    for k in range(D + 1):
        x = tr[k:]; Hk = (H - k) * slot
        if which == "cwm":
            for al in (1., 1.5, 3.):
                for fr in (.4, .7, 1.): a, s, f = cwm(d, vz, x, slot, min(al * M, Hk), M, fr, k); out.append((a, s + k * slot, f + k * slot))
            continue
        if which == "hybrid": m = new(); plist(-1., order, 0., False, np.zeros(N, np.int64), z0, z0, dur, pw, vz, ptr, pi, pc, x, slot, 0., *m); maps = [m]
        for a, s, f in maps:
            if f.max() > Hk: continue
            nx, pv = np.full(N, -1), np.full(N, -1)
            for v in range(V): i = np.where(a == v)[0]; i = i[np.argsort(s[i], kind="stable")]; nx[i[:-1]] = i[1:]; pv[i[1:]] = i[:-1]
            topo = np.lexsort((rank, s))
            for al in (1., 1.5, 3.):
                for pr in (True, False): q = cawo_core(pr, a, s, dur, pw, vz, ptr, pi, pc, sp, si, sc, topo, nx, pv, x, slot, max(f.max(), min(al * M, Hk)), 20); out.append((a, q + k * slot, q + dur[np.arange(N), a] + k * slot))
    return [np.stack(x) for x in zip(*out)]
