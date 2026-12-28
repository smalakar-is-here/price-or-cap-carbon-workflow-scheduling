"""Random numeric checks of propositions 1 to 3 in THEORY_NOTE.md."""
import numpy as np
g = np.random.default_rng(1); bad = [0, 0, 0, 0]; n = 20000
for _ in range(n):
    m, k = g.integers(3, 40), g.integers(2, 12); a = g.exponential(1, (m, k)); c = g.uniform(50, 600, k); e = g.normal(0, g.uniform(1, 120), k); T = g.uniform(1, 20, m); p = 10 ** g.uniform(-3, 0); J = T + p * a @ c; x = J.argmin(); y = (T + p * a @ (c + e)).argmin(); L = J[y] - J[x]; bad[0] += not (-1e-9 <= L <= p * (a[x] - a[y]) @ e + 1e-9)
    pw = p * 10 ** g.uniform(-1, 1); y = (T + pw * a @ (c + e)).argmin(); y0 = (T + pw * a @ c).argmin(); bad[3] += not (J[y] - J[x] <= (pw - p) * (a[x] - a[y]) @ c + pw * (a[x] - a[y]) @ e + 1e-7) or not (-1e-9 <= J[y0] - J[x] <= (pw - p) * (a[x] - a[y0]) @ c + 1e-7)
    E = a @ c; o = np.lexsort((T, E)); hull = []                                   # lower convex envelope of finish time against emissions, not increasing
    for i in o:
        if hull and T[i] >= T[hull[-1]]: continue
        while len(hull) > 1 and (T[hull[-1]] - T[hull[-2]]) * (E[i] - E[hull[-2]]) >= (T[i] - T[hull[-2]]) * (E[hull[-1]] - E[hull[-2]]): hull.pop()
        hull.append(i)
    if len(hull) < 2: continue
    j = g.integers(1, len(hull)); u = g.uniform(); B = u * E[hull[j - 1]] + (1 - u) * E[hull[j]]; F = u * T[hull[j - 1]] + (1 - u) * T[hull[j]]; q = -(T[hull[j]] - T[hull[j - 1]]) / (E[hull[j]] - E[hull[j - 1]]); M = g.uniform(0, 200); ok = a @ (c + e) <= B - M; bad[1] += int((T[ok] < F + q * (M + a[ok] @ e) - 1e-7).any())
for _ in range(300): N, r, sd = g.integers(2, 60), g.uniform(0, 1), g.uniform(.1, 5); S = sd ** 2 * (r + (1 - r) * np.eye(N)); bad[2] += abs(np.sqrt(S.sum()) / N - sd * np.sqrt((1 + (N - 1) * r) / N)) > 1e-9
print("cases", n, "violations of proposition 1:", bad[0], "| proposition 2:", bad[1], "| section 3 formula:", bad[2], "| proposition 3, both forms:", bad[3])
