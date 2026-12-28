"""Development ablation: every version of PriceCut against the full one, on the cases both have. usage: abl15.py ROWS.csv [ROWS.csv ...]"""
import collections, csv, glob, sys, numpy as np
D = collections.defaultdict(dict)
for f in [x for a in sys.argv[1:] for x in glob.glob(a)]:
    for r in csv.reader(open(f)):
        if r[2] == "ours" and len(r) > 20: D[r[0]][r[1].split("@")[0]] = (int(r[3]), r[20] == "1", " valid" in r[7])
P = sorted({p for d in D.values() for p in d}); b = "pricecut"; print(len(D), "cases")
for p in P:
    C = [c for c in D if p in D[c] and b in D[c]]
    if not C: print(p, "no pairs"); continue
    q = np.array([(D[c][p][0] + 1) / (D[c][b][0] + 1) for c in C]); print(f"{p:22s} n={len(C):3d} cost / full: geomean {np.exp(np.log(q).mean()):.3f} median {np.median(q):.3f} full better {np.mean(q > 1):.0%} worse {np.mean(q < 1):.0%} (range {q.min():.3f} to {q.max():.1f}) sum {sum(D[c][p][0] for c in C) / max(1, sum(D[c][b][0] for c in C)):.3f} proven {np.mean([D[c][p][1] for c in C]):.0%} against {np.mean([D[c][b][1] for c in C]):.0%} all valid {all(D[c][p][2] for c in C)}")
