"""Checks: (1) with no plan, plist equals the R7 list scheduler; (2) every executed closed-loop schedule is valid; (3) the future is never read."""
import numpy as np, pickle, r7_engine as G, p3_loop as P
wf = pickle.load(open("../wf/workflows.pkl", "rb")); rng = np.random.default_rng(1); H = 72; n = 0; mx = 0.; same = 0; tot = 0
for d in sorted(wf, key=lambda d: len(d["topo"]))[:20]:
    N = len(d["topo"]); t = d["dur"], d["pw"], d["vz"], d["ptr"], d["pi"], d["pc"]; Y = rng.uniform(50, 700, (H, 3)); L, U, _ = G.bounds(d["topo"], *t, Y, 6, G.SLOT); B = L + .1 * (U - L)
    for k in (0, 3, 6):
        for cw in (.1, .5, .9):
            a, a1 = np.zeros(N, np.int64), np.zeros(N, np.int64); s, f = np.zeros(N), np.zeros(N); ms, e, ok = G._list(cw, d["order"], *t, Y, k, G.SLOT, B, a); P.plist(cw, d["order"], k * G.SLOT, False, a1 * 0, s * 0, f * 0, *t, Y, G.SLOT, B, a1, s, f); A = np.zeros(H * 3); P.energy(a1, s, d["dur"], d["pw"], d["vz"], G.SLOT, H, 3, A)
            same += (a == a1).all(); tot += 1
            if (a == a1).all(): mx = max(mx, abs(A @ Y.reshape(-1) - e) / e, abs(f.max() - k * G.SLOT - ms) / ms)
print("identical assignments", same, "of", tot, "max relative difference in time or carbon %.2g" % mx)
for d in sorted(wf, key=lambda d: len(d["topo"]))[:20]:
    for mode in ("point", "scen", "cvar", "chance", "moment", "thresh"):
        Y = rng.uniform(50, 700, (H, 3)); HAT = [np.concatenate([Y[k:], np.zeros((k, 3))]) + rng.normal(0, 60, (H, 3)) for k in range(H)]; RES = [rng.normal(0, 60, (40, H, 3)) for _ in range(H)]; t = d["dur"], d["pw"], d["vz"], d["ptr"], d["pi"], d["pc"]; L, U, _ = G.bounds(d["topo"], *t, Y, 6, G.SLOT); B = L + .1 * (U - L)
        T, E, k, _ = P.run(d, d["vz"], Y, HAT, RES, 6, G.SLOT, B, G.W, mode); a, s = P.LAST[0]; f = s + d["dur"][np.arange(len(a)), a]; P.check(d, a, s, f); n += 1; assert k <= 6
        # change everything after the last decision hour + 1: the executed schedule may not change
        z = int(s.max() // G.SLOT) + 1; Y2 = Y.copy(); Y2[z:] = rng.uniform(50, 700, Y2[z:].shape); P.run(d, d["vz"], Y2, HAT, RES, 6, G.SLOT, B, G.W, mode); a2, s2 = P.LAST[0]; assert (a == a2).all() and np.allclose(s, s2)
print("valid closed-loop schedules", n, "and unchanged when later carbon values change")
