"""Report for pilot 15. usage: rep15.py GLOB.csv   cost ratio = (ours+1)/(rival+1); unit of the interval: workflow (both clusters and all 16 profiles together)."""
import csv, glob, sys, re, numpy as np
R = {}
for f in glob.glob(sys.argv[1]):
    for r in csv.reader(open(f)):
        if len(r) < 6: continue
        c, p, v, cost, ms, ok = r[:6]; R.setdefault(c, {})[p if p not in ("cawo",) else v] = (int(cost), float(ms), ok == "1"); R[c].setdefault("T", int(re.search(r"_(\d+)_\d+_\d+_\d+$", c).group(1)))
arms = sorted({a for d in R.values() for a in d if a.startswith("ours")}); cw = sorted({a for d in R.values() for a in d if a.endswith("-LS")}); bad = [(c, a) for c, d in R.items() for a in d if a != "T" and not d[a][2]]
F = {c: d for c, d in R.items() if len([a for a in d if a in cw]) == 8 and all(a in d for a in arms)}; print("cases", len(R), "complete", len(F), "invalid", len(bad), bad[:3])
wf = lambda c: re.match(r"([a-z]+\d*)_", c).group(1); best = {c: min(d[a][0] for a in cw) for c, d in F.items()}; tot = {c: sum(d[a][1] for a in cw) for c, d in F.items()}
g = lambda x: float(np.exp(np.mean(np.log(x)))); rng = np.random.default_rng(1)
def line(n, C, a, ref):
    if not C: return
    q = np.array([(F[c][a][0] + 1) / (ref(c) + 1) for c in C]); w = np.array([wf(c) for c in C]); U = sorted(set(w)); L = {u: np.log(q[w == u]) for u in U}; B = [np.exp(np.concatenate([L[u] for u in rng.choice(U, len(U))]).mean()) for _ in range(2000)] if len(U) > 2 else [np.nan]
    d = np.array([F[c][a][0] - ref(c) for c in C]); o, r = sum(F[c][a][0] for c in C), sum(ref(c) for c in C); print(f"{n:34s} n={len(C):4d} geomean {g(q):.3f} [{np.percentile(B, 2.5):.3f}, {np.percentile(B, 97.5):.3f}] median {np.median(q):.3f} | better {np.mean(d < 0):.0%} equal {np.mean(d == 0):.0%} worse {np.mean(d > 0):.1%} | sum of costs {o / max(1, r):.3f}")
C = list(F); hard = [c for c in C if best[c] > 0]; print("rivals at zero cost already:", len(C) - len(hard), "| time of all eight, s: median %.1f, max %.1f" % (np.median([tot[c] / 1e3 for c in C]), max(tot[c] / 1e3 for c in C)))
for a in arms:
    line(a + " / best of 8", C, a, lambda c: best[c]); line("   cases with rival cost > 0", hard, a, lambda c: best[c]); line("   / pressWR-LS", C, a, lambda c: F[c]["pressWR-LS"][0])
a = sys.argv[2] if len(sys.argv) > 2 else arms[-1]; print("by group,", a)
D = {}; [D.setdefault(c.split("/")[0], set()).add(F[c]["T"]) for c in C]
for k in range(4): line(f"  deadline {k + 1} of 4", [c for c in C if sorted(D[c.split('/')[0]]).index(F[c]["T"]) == k], a, lambda c: best[c])
for k in "1234": line(f"  profile shape {k}", [c for c in C if f"setting{k}_" in c], a, lambda c: best[c])
for u in sorted({c.split("/")[0] for c in C}): line("  " + u, [c for c in C if c.startswith(u + "/")], a, lambda c: best[c])
