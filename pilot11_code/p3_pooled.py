"""Pooled reduction target: total emissions stay below share x (emissions of running everything at once). The price follows from past and current plans; nothing about the future is used."""
import numpy as np
def table(d):
    p = d[d.arm == "price"].sort_values(["hr", "w", "wf", "D", "v"]); n = p.v.nunique(); g = p.groupby("w").hr.first().sort_values(); T, E, E0 = (np.stack([p[p.w == w][c].values.reshape(-1, n) for w in g.index]) for c in ("mk", "co2", "co20"))
    q = d[(d.arm == "cap_H") & np.isclose(d.v, 1.)].sort_values(["hr", "w", "wf", "D"]); now = np.stack([q[q.w == w].B.values for w in g.index]); return dict(T=T, E=E, E0=E0, now=now, hr=g.values, w=g.index.values)
def run(t, share, W=8, M=4, prior=None, wait=96):
    """W groups of plans set the price; a debt or credit is paid back over M groups. Emissions of a group count as planned until 96 h after its start."""
    G = len(t["hr"]); E0 = t["E0"].sum(1); E = t["E"].sum(1); now = t["now"].sum(1); H = [] if prior is None else [(prior["E0"][i].sum(0), prior["now"][i].sum()) for i in range(len(prior["hr"]))]; a, b = (1., 1.) if prior is None else (prior["E"].sum(), prior["E0"].sum()); pick = []
    for g in range(G):
        H.append((E0[g], now[g])); fin = [c for c in range(g) if t["hr"][c] + wait <= t["hr"][g]]; r = a / b if not fin else (a / b * 4 * now[:g + 1].mean() + sum(E[c, pick[c]] for c in fin)) / (4 * now[:g + 1].mean() + sum(E0[c, pick[c]] for c in fin))
        debt = sum(E[c, pick[c]] if c in fin else r * E0[c, pick[c]] for c in range(g)) - share * now[:g].sum(); h = H[-W:]; e = r * np.sum([x[0] for x in h], 0); need = share * sum(x[1] for x in h) - debt * len(h) / M; e = np.minimum.accumulate(e); ok = np.where(e <= need)[0]; pick.append(int(ok[0]) if len(ok) else int(np.argmin(e)))
    return np.array(pick)
def outcome(t, pick): i = np.arange(len(pick)); return t["T"][i, :, pick], t["E"][i, :, pick]
def fixed(t, share):
    """Lowest single price that keeps the target, chosen with hindsight."""
    e = t["E"].sum((0, 1)); k = np.where(e <= share * t["now"].sum())[0]; return None if not len(k) else int(k[0])
