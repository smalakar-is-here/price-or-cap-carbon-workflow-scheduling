"""Online carbon price on stored rows. Used by the 2024 tuning and by the 2025 test. Interpolates nothing: a price is always one of the grid."""
import numpy as np, pandas as pd
def table(d):
    """Arrays by (group in time order, submission, price): finish, emitted, planned emitted; hours of the groups."""
    p = d[d.arm == "price"].sort_values(["hr", "w", "wf", "D", "v"]); n = p.v.nunique(); g = p.groupby("w").hr.first().sort_values(); T, E, E0 = (np.stack([p[p.w == w][c].values.reshape(-1, n) for w in g.index]) for c in ("mk", "co2", "co20")); return T, E, E0, g.values, g.index.values
def online(tab, budget, prior=None, window=None, wait=96):
    """Returns chosen price index per group. budget: total g for the stream. prior: table of an earlier stream."""
    T, E, E0, hr, _ = tab; G, m, n = E.shape; past = [] if prior is None else [prior[2][i].mean(0) for i in range(len(prior[2]))]; se = 0. if prior is None else prior[1].mean((0, 1)); sp = 0. if prior is None else prior[2].mean((0, 1)); left = budget; pick = []; plan = np.zeros(G); real = E.mean(1)
    for b in range(G):
        past.append(E0[b].mean(0)); e = np.mean(past[-window:] if window else past, 0); fin = [c for c in range(b) if hr[c] + wait <= hr[b]]
        num = sum(real[c, pick[c]] for c in fin); den = sum(E0[c, :, pick[c]].mean() for c in fin); w0 = 8.; r0 = np.ones(n) if prior is None else se / sp; k0 = [int(np.argmin(np.abs(np.arange(n) - i))) for i in range(n)]; ratio = (w0 * r0 * e.mean() + num) / (w0 * e.mean() + den)
        spent = sum(real[c, pick[c]] if c in fin else E0[c, :, pick[c]].mean() * ratio[pick[c]] for c in range(b)); need = (budget / m - spent) / (G - b); x = np.minimum.accumulate(e * ratio); ok = np.where(x <= need)[0]; pick.append(int(ok[0]) if len(ok) else int(np.argmin(x)))
    return np.array(pick)
def result(tab, pick): T, E = tab[0], tab[1]; i = np.arange(len(pick)); return T[i, :, pick], E[i, :, pick]
