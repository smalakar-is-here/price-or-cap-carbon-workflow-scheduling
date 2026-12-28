"""Validity, deadline and carbon checks for the two adapted rivals. usage: p3_test9.py cawo|cwm"""
import sys, time, pickle, numpy as np, r7_engine as G, p3_loop as P, p3_rivals as V
w = sys.argv[1]; wf = sorted(pickle.load(open("../wf/workflows.pkl", "rb")), key=lambda d: len(d["topo"])); rng = np.random.default_rng(2); n = 0; sav = []; tm = []
for d in wf[:8] + wf[-1:]:
    Y = 300 + 150 * np.sin(np.arange(72)[:, None] / 24 * 2 * np.pi + np.array([0, 1, 2.])) + rng.normal(0, 15, (72, 3)); vz = d["vz"]; N = len(d["order"])
    for D in (0, 6):
        t0 = time.time(); a, s, f = V.pool(d, vz, Y, D, G.SLOT, w); tm.append(time.time() - t0); h = np.zeros(N, np.int64), np.zeros(N), np.zeros(N); V.heft_from(np.zeros(N, bool), *h, d["order"], d["dur"], d["ptr"], d["pi"], d["pc"], np.ones((1, 6), bool), 0, G.SLOT, 0); c0 = V.carbon(h[0], h[1], d["dur"], d["pw"], vz, Y, G.SLOT); k = len(a) // 6
        for j in range(len(a)):
            P.check(d, a[j], s[j], f[j]); T = D * G.SLOT + (1., 1.2, 1.5, 2., 3., 4.)[j // k] * h[2].max(); assert f[j].max() <= T + 1e-3, (N, D, j, f[j].max(), T); n += 1
        c = [V.carbon(a[j], s[j], d["dur"], d["pw"], vz, Y, G.SLOT) / c0 for j in range(len(a))]; sav.append([min(c[i * k:(i + 1) * k]) for i in range(6)])
print(w, "valid schedules that meet their deadline", n, "| carbon against HEFT by deadline 1, 1.2, 1.5, 2, 3, 4:", np.mean(sav, 0).round(3), "| s per pool", np.round([np.median(tm), max(tm[1:])], 2))
