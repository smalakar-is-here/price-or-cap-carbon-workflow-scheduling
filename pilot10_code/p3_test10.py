"""Checks: ls=0 equals pilot 6; schedules valid; started tasks never move; decisions blind to later values; speed. usage: p3_test10.py (synthetic carbon only)"""
import time, pickle, numpy as np, r7_engine as G, p3_loop as P, p3_loop6 as P6, p3_loop10 as PX
wf = sorted(pickle.load(open("../wf/workflows.pkl", "rb")), key=lambda d: len(d["topo"])); rng = np.random.default_rng(3); eq = va = bl = 0; sec = {}; out = []
for d in [wf[0], wf[4], wf[9], wf[14], wf[-1]]:
    vz = d["vz"]; N = len(d["order"]); t = d["dur"], d["pw"], vz, d["ptr"], d["pi"], d["pc"]; h = np.arange(144)[:, None]; tru = 300 + 150 * np.sin(h / 24 * 2 * np.pi + np.array([0, 1, 2.])) + rng.normal(0, 15, (144, 3)); Y = tru[:72].copy(); HAT = [np.maximum(1., tru[k:k + 72] + rng.normal(0, 25, (72, 3)).cumsum(0) * .1) for k in range(72)]; RES = [rng.normal(0, 25, (120, 72, 3)).cumsum(1) * .15 for _ in range(72)]
    for D in (0, 6):
        L, U, _ = G.bounds(d["topo"], *t, np.ascontiguousarray(HAT[0]), D, G.SLOT); B = L + .05 * (U - L); kw = dict(gen="rand", rule="chance", seed=11)
        a = P6.run(d, vz, Y, HAT, RES, D, G.SLOT, B, G.W, **kw); b = PX.run(d, vz, Y, HAT, RES, D, G.SLOT, B, G.W, **kw); assert a[:3] == b[:3] and all((u == v).all() for u, v in zip(a[4], b[4])); eq += 1
        t0 = time.time(); r = PX.run(d, vz, Y, HAT, RES, D, G.SLOT, B, G.W, ls=500, **kw); sec[N, D] = round(time.time() - t0, 2); P.check(d, *r[4]); assert r[4][1].min() <= D * G.SLOT + 1e-6; va += 1
        out.append((N, D, round(a[1] / B, 3), round(r[1] / B, 3), round(a[0] / 3600, 2), round(r[0] / 3600, 2)))
        c = int(r[0] / 3600 * .5); Y2, H2 = Y.copy(), list(HAT); Y2[c + 1:] *= 1.7; H2[c + 1:] = [x * .5 for x in HAT[c + 1:]]; q = PX.run(d, vz, Y2, H2, RES, D, G.SLOT, B, G.W, ls=500, **kw); e = r[4][1] < (c + 1) * G.SLOT - 1e-6; assert (q[4][1][e] == r[4][1][e]).all() and (q[4][0][e] == r[4][0][e]).all(); bl += 1
print("equal to pilot 6 with ls=0:", eq, "| valid:", va, "| tasks started before the change identical:", bl, "\nseconds with ls=500 by (tasks, delay):", sec, "\n(tasks, delay, carbon/cap full, ls, finish h full, ls)"); print(*out, sep="\n")
