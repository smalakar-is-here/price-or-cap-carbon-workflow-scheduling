"""usage: p3_test5.py PART. 0: gen=None, lam=1 equals p3_loop.run('scen'). 1: schedules valid and blind to later carbon values, for fail and rand."""
import sys, numpy as np, pickle, r7_engine as G, p3_loop as P, p3_loop5 as P5
part = int(sys.argv[1]); wf = sorted(pickle.load(open("../wf/workflows.pkl", "rb")), key=lambda d: len(d["topo"]))[:12]; rng = np.random.default_rng(part + 3); H = 72; n = 0
for d in wf:
    Y = rng.uniform(50, 700, (H, 3)); HAT = [np.concatenate([Y[k:], np.zeros((k, 3))]) + rng.normal(0, 60, (H, 3)) for k in range(H)]; RES = [rng.normal(0, 60, (40, H, 3)) for _ in range(H)]; t = d["dur"], d["pw"], d["vz"], d["ptr"], d["pi"], d["pc"]; L, U, _ = G.bounds(d["topo"], *t, Y, 6, G.SLOT); B = L + .1 * (U - L); a = d, d["vz"], Y, HAT, RES, 6, G.SLOT, B, G.W
    if part == 0:
        x = P.run(*a, "scen"); s = P.LAST[0]; y = P5.run(*a); assert x[:3] == y[:3] and np.isclose(x[3], y[3], atol=1e-12) and (s[0] == y[4][0]).all() and (s[1] == y[4][1]).all(); n += 1; continue
    for gen in ("fail", "rand"):
        y = P5.run(*a, gen=gen, lam=.95); g, s, f = y[4]; P.check(d, g, s, f); assert y[2] <= 6; z = int(s.max() // G.SLOT) + 1; Y2 = Y.copy(); Y2[z:] = rng.uniform(50, 700, Y2[z:].shape)
        y2 = P5.run(d, d["vz"], Y2, HAT, RES, 6, G.SLOT, B, G.W, gen=gen, lam=.95); assert (y2[4][0] == g).all() and np.allclose(y2[4][1], s); n += 1
print("part", part, "passed", n, "cases")
