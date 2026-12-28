"""Paper 3 pilot 1. Candidate schedules are built on the point forecast at several cap cuts, start hours and weights.
A fixed schedule's emissions are linear in the carbon trace, so each candidate is scored on many forecast-error scenarios at once."""
import numpy as np, r7_engine as G
from numba import njit

@njit(cache=True)
def amat(asg, topo, dur, pw, vz, ptr, pi, pc, off, slot, H, Z, A):
    """Energy (kWh) by trace hour and zone; same clock and hold-last-hour rule as G._carb. Returns finish time from submission."""
    V = dur.shape[1]; vr = np.zeros(V); fin = np.zeros(len(asg)); ms = 0.; A[:] = 0.; n = H - off
    for tid in topo:
        v = asg[tid]; st = max(vr[v], G._ready(tid, v, ptr, pi, pc, fin, asg)); end = st + dur[tid, v]; fin[tid] = end; vr[v] = end
        if end > ms: ms = end
        t = st
        while t < end - 1e-15:
            s = int(t // slot); dt = min(end, (s + 1) * slot) - t
            if dt <= 0.: s += 1; dt = min(end, (s + 1) * slot) - t
            A[(off + min(s, n - 1)) * Z + vz[v]] += pw[v] * dt / 3600.; t += dt
    return ms + off * slot

@njit(cache=True)
def candidates(order, topo, dur, pw, vz, ptr, pi, pc, hat, D, slot, B, cuts, W):
    H, Z = hat.shape; m = (D + 1) * (1 + 5 * len(cuts)); N = dur.shape[0]
    S = np.zeros((m, N), np.int32); K = np.zeros(m, np.int64); T = np.zeros(m); A = np.zeros((m, H * Z)); a = np.zeros(N, np.int64); j = 0
    for k in range(D + 1):
        G.greedy(0, topo, dur, pw, vz, ptr, pi, pc, hat, k, slot, a)
        S[j] = a; K[j] = k; T[j] = amat(a, topo, dur, pw, vz, ptr, pi, pc, k, slot, H, Z, A[j]); j += 1
        for c in cuts:
            for i in range(5):
                G.schedule(W[i, 1], order, topo, dur, pw, vz, ptr, pi, pc, hat, k, slot, B * c, a)
                S[j] = a; K[j] = k; T[j] = amat(a, topo, dur, pw, vz, ptr, pi, pc, k, slot, H, Z, A[j]); j += 1
    return S, K, T, A

@njit(cache=True)
def pick(T, E, B, W, pen):
    """T[j]; E[j, s]. Mean over scenarios of (regret if the cap is met, else pen); regret uses the scenario's own feasible set as bank.
    Scenarios in which no candidate meets the cap are skipped. Returns best index, its expected cost, its miss share, scenarios used."""
    m, S = E.shape; cost = np.zeros(m); miss = np.zeros(m); used = 0; nq = len(W); x = np.zeros((m, nq)); J = np.zeros(nq)
    for s in range(S):
        tn = en = np.inf; tx = ex = -np.inf
        for j in range(m):
            if E[j, s] <= B + 1e-9: tn = min(tn, T[j]); tx = max(tx, T[j]); en = min(en, E[j, s]); ex = max(ex, E[j, s])
        if tn == np.inf: continue
        used += 1; ts = max(tx - tn + 1e-6, 1e-9); es = max(ex - en + 1e-6, 1e-9); J[:] = np.inf
        for j in range(m):
            if E[j, s] <= B + 1e-9:
                for q in range(nq): x[j, q] = W[q, 0] * (T[j] - tn) / ts + W[q, 1] * (E[j, s] - en) / es; J[q] = min(J[q], x[j, q])
        for j in range(m):
            if E[j, s] <= B + 1e-9:
                r = 0.
                for q in range(nq): r += x[j, q] - J[q]
                cost[j] += r / nq
            else: cost[j] += pen; miss[j] += 1.
    if used == 0: b = int(np.argmin(E.sum(1))); return b, np.nan, 1., 0
    b = 0
    for j in range(1, m):
        if G._lt(cost[j], T[j], j, cost[b], T[b], b): b = j
    return b, cost[b] / used, miss[b] / used, used
