"""R7 compiled engine: same semantics as the R1 simulator, CA-HEFT, Greedy-CA-ST, seed builder, R2 strict score and the
R4 rel_tol_1e-09 tie rule, plus an optional whole-workflow start delay. With delay 0 it must equal R6 (r7_parity.py)."""
import numpy as np, heapq
from numba import njit
W = np.array([[.1, .9], [.3, .7], [.5, .5], [.7, .3], [.9, .1]])
SLOT = 3600.0

@njit(cache=True)
def _lt(a0, a1, ai, b0, b1, bi):
    if abs(a0 - b0) > 1e-9 * max(1., abs(a0), abs(b0)): return a0 < b0
    if abs(a1 - b1) > 1e-9 * max(1., abs(a1), abs(b1)): return a1 < b1
    return ai < bi

@njit(cache=True)
def _carb(st, dur, pw, tr, z, off, slot):
    if dur <= 0.: return 0.
    end = st + dur; n = tr.shape[0] - off; tot = 0.; t = st
    while t < end - 1e-15:
        s = int(t // slot); dt = min(end, (s + 1) * slot) - t
        if dt <= 0.: s += 1; dt = min(end, (s + 1) * slot) - t
        tot += pw * (dt / 3600.) * tr[off + min(s, n - 1), z]; t += dt
    return tot

@njit(cache=True)
def _ready(tid, v, ptr, pi, pc, fin, asg):
    r = 0.
    for q in range(ptr[tid], ptr[tid + 1]):
        p = pi[q]; a = fin[p] + (0. if asg[p] == v else pc[q])
        if a > r: r = a
    return r

@njit(cache=True)
def evaluate(asg, order, dur, pw, vz, ptr, pi, pc, tr, off, slot, fin):
    V = dur.shape[1]; vr = np.zeros(V); tot = 0.; ms = 0.
    for tid in order:
        v = asg[tid]; st = max(vr[v], _ready(tid, v, ptr, pi, pc, fin, asg)); ft = st + dur[tid, v]
        fin[tid] = ft; vr[v] = ft; tot += _carb(st, dur[tid, v], pw[v], tr, vz[v], off, slot)
        if ft > ms: ms = ft
    return ms, tot

@njit(cache=True)
def greedy(mode, topo, dur, pw, vz, ptr, pi, pc, tr, off, slot, asg):
    """mode 0: least added carbon; 1: earliest finish. Returns the carbon total."""
    N, V = dur.shape; vr = np.zeros(V); fin = np.zeros(N); tot = 0.
    for tid in topo:
        bv = -1; b0 = b1 = bf = bc = 0.
        for v in range(V):
            ft = max(vr[v], _ready(tid, v, ptr, pi, pc, fin, asg)); st = ft; ft = st + dur[tid, v]
            c = _carb(st, dur[tid, v], pw[v], tr, vz[v], off, slot)
            k0, k1 = (c, ft) if mode == 0 else (ft, c)
            if bv < 0 or _lt(k0, k1, v, b0, b1, bv): bv = v; b0 = k0; b1 = k1; bf = ft; bc = c
        asg[tid] = bv; fin[tid] = bf; vr[bv] = bf; tot += bc
    return tot

@njit(cache=True)
def _list(cw, order, dur, pw, vz, ptr, pi, pc, tr, off, slot, B, asg):
    """cw < 0: Greedy-CA-ST; otherwise CA-HEFT(cw)."""
    N, V = dur.shape; vr = np.zeros(V); fin = np.zeros(N); used = 0.
    mx = np.zeros(V)
    for v in range(V): mx[v] = tr[off:, vz[v]].max()
    suf = np.zeros(N); acc = 0.
    for i in range(N - 1, -1, -1):
        suf[i] = acc; b = np.inf
        for v in range(V):
            c = pw[v] * (dur[order[i], v] / 3600.) * mx[v]
            if c < b: b = c
        acc += b
    F = np.zeros(V); C = np.zeros(V)
    for i in range(N):
        tid = order[i]; rem = B - used - suf[i]; nf = 0
        fl = cl = np.inf; fh = ch = -np.inf
        for v in range(V):
            st = max(vr[v], _ready(tid, v, ptr, pi, pc, fin, asg)); F[v] = st + dur[tid, v]
            C[v] = _carb(st, dur[tid, v], pw[v], tr, vz[v], off, slot)
            if C[v] <= rem + 1e-9:
                nf += 1; fl = min(fl, F[v]); fh = max(fh, F[v]); cl = min(cl, C[v]); ch = max(ch, C[v])
        bv = -1; b0 = b1 = 0.
        fs = max(1e-9, fh - fl); cs = max(1e-9, ch - cl)
        for v in range(V):
            if nf == 0: k0 = C[v]; k1 = F[v]
            elif C[v] > rem + 1e-9: continue
            elif cw < 0: k0 = F[v]; k1 = C[v]
            else: k0 = (1. - cw) * ((F[v] - fl) / fs) + cw * ((C[v] - cl) / cs); k1 = F[v]
            if bv < 0 or _lt(k0, k1, v, b0, b1, bv): bv = v; b0 = k0; b1 = k1
        asg[tid] = bv; fin[tid] = F[bv]; vr[bv] = F[bv]; used += C[bv]
    ms, e = evaluate(asg, order, dur, pw, vz, ptr, pi, pc, tr, off, slot, fin)
    if e > B + 1e-9:
        # R1 rule: fall back to the least-carbon schedule only if that one meets the cap
        return ms, e, False
    return ms, e, True

@njit(cache=True)
def schedule(cw, order, topo, dur, pw, vz, ptr, pi, pc, tr, off, slot, B, asg):
    ms, e, ok = _list(cw, order, dur, pw, vz, ptr, pi, pc, tr, off, slot, B, asg)
    if ok: return ms, e, ok
    a2 = np.zeros_like(asg); greedy(0, topo, dur, pw, vz, ptr, pi, pc, tr, off, slot, a2)
    m2, e2 = evaluate(a2, order, dur, pw, vz, ptr, pi, pc, tr, off, slot, np.zeros(len(asg)))
    if e2 <= B + 1e-9: asg[:] = a2; return m2, e2, True
    return ms, e, ok

@njit(cache=True)
def seed(topo, dur, pw, vz, ptr, pi, pc, tr, off, slot, B, passes=2):
    N, V = dur.shape; cur = np.zeros(N, np.int64); fin = np.zeros(N); f2 = np.zeros(N)
    greedy(0, topo, dur, pw, vz, ptr, pi, pc, tr, off, slot, cur)
    ms, e = evaluate(cur, topo, dur, pw, vz, ptr, pi, pc, tr, off, slot, fin)
    if e > B + 1e-9: return ms, e, False
    for _ in range(passes):
        imp = False; pr = np.argsort(-fin, kind="mergesort")
        for tid in pr:
            o = cur[tid]; bv = o; bm = ms; be = e
            for v in range(V):
                if v == o: continue
                cur[tid] = v; m, c = evaluate(cur, topo, dur, pw, vz, ptr, pi, pc, tr, off, slot, f2)
                if c <= B + 1e-9 and _lt(m, c, v, bm, be, bv): bv = v; bm = m; be = c
            cur[tid] = bv
            if bv != o: ms, e = evaluate(cur, topo, dur, pw, vz, ptr, pi, pc, tr, off, slot, fin); imp = True
        if not imp: break
    return ms, e, True

@njit(cache=True)
def bounds(topo, dur, pw, vz, ptr, pi, pc, tr, D, slot):
    a = np.zeros(dur.shape[0], np.int64); L = np.inf; kL = 0
    for k in range(D + 1):
        c = greedy(0, topo, dur, pw, vz, ptr, pi, pc, tr, k, slot, a)
        if c < L: L = c; kL = k
    U = max(greedy(1, topo, dur, pw, vz, ptr, pi, pc, tr, 0, slot, a), L * 1.05 + 1e-6)
    return L, U, kL

@njit(cache=True)
def bank(order, topo, dur, pw, vz, ptr, pi, pc, tr, D, kL, slot, B, W):
    n = 6 * (D + 1) + 2; T = np.full(n, np.inf); E = np.full(n, np.inf); ok = np.zeros(n, np.bool_); a = np.zeros(dur.shape[0], np.int64)
    T[0], E[0], ok[0] = seed(topo, dur, pw, vz, ptr, pi, pc, tr, kL, slot, B); T[0] += kL * slot; j = 1
    if kL != 0: T[1], E[1], ok[1] = seed(topo, dur, pw, vz, ptr, pi, pc, tr, 0, slot, B); j = 2
    for k in range(D + 1):
        for i in range(6):
            cw = -1. if i == 0 else W[i - 1, 1]
            T[j], E[j], ok[j] = schedule(cw, topo if i == 0 else order, topo, dur, pw, vz, ptr, pi, pc, tr, k, slot, B, a); T[j] += k * slot; j += 1
    if not ok.any(): ok[0] = True
    tn = T[ok].min(); tx = T[ok].max() + 1e-6; en = E[ok].min(); ex = E[ok].max() + 1e-6
    ts = max(tx - tn, 1e-9); es = max(ex - en, 1e-9); J = np.zeros(len(W))
    for q in range(len(W)):
        b = np.inf
        for i in range(n):
            if ok[i]: b = min(b, W[q, 0] * ((T[i] - tn) / ts) + W[q, 1] * ((E[i] - en) / es))
        J[q] = b
    return J, tn, ts, en, es

@njit(cache=True)
def decide(order, topo, dur, pw, vz, ptr, pi, pc, hat, D, slot, B, out):
    """CA-HEFT(0.5) at every allowed start hour; the start is the best 0.5/0.5 min-max trade-off of forecast finish time
    (from submission) and forecast carbon among forecast-feasible starts, else the least forecast carbon."""
    N = dur.shape[0]; A = np.zeros((D + 1, N), np.int64); T = np.zeros(D + 1); E = np.zeros(D + 1); ok = np.zeros(D + 1, np.bool_)
    for k in range(D + 1):
        T[k], E[k], ok[k] = schedule(.5, order, topo, dur, pw, vz, ptr, pi, pc, hat, k, slot, B, A[k]); T[k] += k * slot
    any_ok = ok.any(); b = -1; b0 = b1 = 0.
    if any_ok: tl = T[ok].min(); ts = max(1e-9, T[ok].max() - tl); el = E[ok].min(); es = max(1e-9, E[ok].max() - el)
    else: tl = el = 0.; ts = es = 1.
    for k in range(D + 1):
        if any_ok and not ok[k]: continue
        k0 = .5 * ((T[k] - tl) / ts) + .5 * ((E[k] - el) / es) if any_ok else E[k]
        if b < 0 or _lt(k0, T[k], k, b0, b1, b): b = k; b0 = k0; b1 = T[k]
    out[:] = A[b]; return b

@njit(cache=True)
def score(asg, k, topo, dur, pw, vz, ptr, pi, pc, tr, slot, B, J, tn, ts, en, es, tub, W):
    ms, e = evaluate(asg, topo, dur, pw, vz, ptr, pi, pc, tr, k, slot, np.zeros(len(asg))); ms += k * slot
    ok = e <= B + 1e-9; T = ms if ok else max(tub, ms); C = e if ok else B; r = 0.
    for q in range(len(W)): r += max(0., W[q, 0] * ((T - tn) / ts) + W[q, 1] * ((C - en) / es) - J[q])
    return r / len(W), ok, ms, e

def make(dur, pw, vz, preds, comm):
    """preds: list of lists; comm: list of lists of seconds. Task ids must be 0..N-1."""
    N = len(preds); ptr = np.zeros(N + 1, np.int64); ptr[1:] = np.cumsum([len(p) for p in preds])
    pi = np.array([q for p in preds for q in p], np.int64); pc = np.array([c for x in comm for c in x], float)
    suc = [[] for _ in range(N)]
    for t in range(N):
        for q, c in zip(preds[t], comm[t]): suc[q].append((t, c))
    deg = [len(p) for p in preds]; h = [i for i in range(N) if deg[i] == 0]; heapq.heapify(h); topo = []
    while h:
        t = heapq.heappop(h); topo.append(t)
        for s, _ in suc[t]:
            deg[s] -= 1
            if deg[s] == 0: heapq.heappush(h, s)
    if len(topo) != N: raise ValueError("cycle")
    av = [float(np.mean(dur[i])) for i in range(N)]; rk = [0.] * N
    for t in reversed(topo): rk[t] = av[t] + max([0.] + [c + rk[s] for s, c in suc[t]])
    order = np.array(sorted(range(N), key=lambda t: (-rk[t], t)), np.int64)
    pos = np.empty(N, int); pos[order] = np.arange(N)
    if any(pos[q] > pos[t] for t in range(N) for q in preds[t]): raise ValueError("rank order is not topological")
    tub = float(sum(dur[i].max() + max([0.] + list(comm[i])) for i in range(N)))
    return dict(dur=np.ascontiguousarray(dur, float), pw=np.asarray(pw, float), vz=np.asarray(vz, np.int64), ptr=ptr, pi=pi, pc=pc, topo=np.array(topo, np.int64), order=order, tub=tub)
