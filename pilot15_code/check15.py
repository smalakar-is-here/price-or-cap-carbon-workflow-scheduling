"""Independent checker, shares no code with the search. Builds the task graph from the files as described in the CaWoSched README and paper, reads start times, returns validity and cost.
The order of transfers on one link: by earliest start of the sender, then of the receiver (as in the authors' program); ties are taken as given only if they do not overlap."""
import re, sys, numpy as np
def read(dag, mp, setup):
    w = {}; E = []
    for l in open(dag):
        m = re.match(r"\s*(\d+)\s*->\s*(\d+)\s*\[size=(\d+)\]", l)
        if m: E.append(tuple(map(int, m.groups()))); continue
        m = re.match(r"\s*(\d+)\s*\[weight=(\d+)\]", l)
        if m: w[int(m.group(1))] = int(m.group(2))
    L = open(mp).read().split("\n"); P = int(L[0]); order = [list(map(int, x.split())) for x in L[1:P + 1]]; order += [[] for _ in range(P - len(order))]; proc = {t: k for k, o in enumerate(order) for t in o}
    S = open(setup).read().split("\n"); T = int(S[0]); idle, work = (np.array(S[k].split(), int) for k in (2, 3)); bcc = int(S[4]); G = list(map(int, S[5].split())); cut = list(map(int, S[6].split()))
    return w, E, P, order, proc, T, idle, work, bcc, G, cut
def link(P, a, b): return P + a * (P - 1) + (b if b < a else b - 1)
def cost(dag, mp, setup, start):
    """start: times of the tasks 0..N-1, then of the transfers, in the order sender id, position in the sender's edge list"""
    w, E, P, order, proc, T, idle, work, bcc, G, cut = read(dag, mp, setup); N = len(w); out = {}
    for a, b, c in E: out.setdefault(a, []).append((b, c))
    pw = np.zeros(T, np.int64); bad = []; k = N; lk = {}
    def run(s, d, p):
        if s < 0 or s + d > T: bad.append("deadline"); return
        pw[s:s + d] += work[p]
    for t in range(N): run(start[t], w[t], proc[t])
    for a in range(N):
        for b, c in out.get(a, []):
            if proc[a] == proc[b]:
                if start[b] < start[a] + w[a]: bad.append(("order", a, b))
            else:
                s = start[k]; run(s, c, link(P, proc[a], proc[b])); lk.setdefault((proc[a], proc[b]), []).append((s, s + c)); k += 1
                if s < start[a] + w[a] or start[b] < s + c: bad.append(("transfer", a, b))
    for o in order:
        for a, b in zip(o, o[1:]):
            if start[b] < start[a] + w[a]: bad.append(("machine", a, b))
    for v in lk.values():
        v.sort()
        for x, y in zip(v, v[1:]):
            if y[0] < x[1]: bad.append("link overlap")
    if k != len(start): bad.append(("length", k, len(start)))
    g = np.zeros(T, np.int64)
    for q, a, b in zip(G, cut, cut[1:]): g[a:b] = q
    return int(np.maximum(0, pw + idle.sum() - g).sum()) * bcc, bad
if __name__ == "__main__":
    c, bad = cost(*sys.argv[1:4], list(map(int, open(sys.argv[4]).read().split()))); print(c, "valid" if not bad else f"INVALID {bad[:3]} ({len(bad)})")
