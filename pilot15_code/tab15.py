"""Table of cmp15 output. usage: tab15.py FILES"""
import sys, numpy as np
D = {}; X = {}; O = {}; V = []; J = {}
for f in sys.argv[1:]:
    for l in open(f):
        r = l.rstrip("\n").split("|")
        if len(r) < 5 or not r[2].isdigit(): continue
        D.setdefault(r[0], {})[r[1]] = int(r[2]); X[r[0]] = int(r[3]); V += [r[1]] * (r[1] not in V); J[r[0], r[1]] = r[4:]
C = [c for c in D if all(v in D[c] for v in V)]; b = {c: min(D[c][v] for v in V) for c in C}; H = [c for c in C if X[c] > 0 or b[c] > 0]; print("cases", len(D), "complete", len(C), "not all zero", len(H))
for v in V: a = np.array([D[c][v] for c in H], float); r = np.array([X[c] for c in H], float); m = np.array([b[c] for c in H], float); q = (a + 1) / (r + 1); print(f"{v:40s} geomean to rival {np.exp(np.log(q).mean()):.4f} median {np.median(q):.4f} worse {np.mean(a > r):.1%} sum {a.sum() / max(1, r.sum()):.4f} | to best version {np.exp(np.log((a + 1) / (m + 1)).mean()):.4f} sum {a.sum() / max(1, m.sum()):.4f} best in {np.mean(a == m):.0%} proven {np.mean([len(J[c, v]) > 2 and J[c, v][2] == '1' for c in H]):.0%}")
