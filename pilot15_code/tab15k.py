"""Table of Kaggle rows. usage: tab15k.py RUN [REFERENCE_PROGRAM]   geometric mean of (cost+1)/(best known+1) on development cases; best known = best of all versions in the run"""
import csv, glob, sys, collections, numpy as np
D = collections.defaultdict(dict); LB = collections.defaultdict(int); P = {}; bad = []
for f in glob.glob(f"kag/{sys.argv[1]}/out/*/rows.csv"):
    for r in csv.reader(open(f)):
        if r[2] != "ours": continue
        c, p, cost = r[0], r[1], int(r[3]); k = r[7].split(" ")
        if cost < 0 or k[1] != "valid" or int(k[0]) != cost: bad.append((c, p, r[3:9])); continue
        D[c][p] = cost; o = r[8:]; LB[c] = max(LB[c], int(o[11])); P[c, p] = (o[12] == "1", float(o[6]), float(r[6]))
V = sorted({p for d in D.values() for p in d}); C = [c for c in D if all(p in D[c] for p in V)]; best = {c: min(D[c].values()) for c in D}; H = [c for c in C if best[c] > 0 or max(D[c].values()) > 0]; print("cases", len(D), "complete", len(C), "not all zero", len(H), "bad rows", len(bad), bad[:4]); q = lambda c, p: np.log((D[c][p] + 1) / (best[c] + 1))
sz = lambda c: int(c.split("_")[0].lstrip("abcdefghijklmnopqrstuvwxyz") or 50)
for p in V: print(f"{p:34s} geomean {np.exp(np.mean([q(c, p) for c in H])):.4f} sum {sum(D[c][p] for c in H) / max(1, sum(best[c] for c in H)):.4f} best {np.mean([D[c][p] == best[c] for c in H]):.0%} proven {np.mean([P[c, p][0] for c in H]):.0%} MB {max(P[c, p][2] for c in H):.0f} |", " ".join(f"{s}:{np.exp(np.mean([q(c, p) for c in H if sz(c) == s])):.3f}" for s in sorted({sz(c) for c in H})))
