"""Price solved again at every group for the whole remaining period, with last year's plans as guide for the groups still to come."""
import numpy as np, pandas as pd, p3_pooled as P
def dates(t, col): t["t0"] = pd.DatetimeIndex(col); return t
def guide(c, when, half):
    """Mean planned emissions per price and mean run-at-once emissions of last year's groups within half days of the same day of the year."""
    a, b = c["t0"].dayofyear.values, when.dayofyear; g = np.abs(a - b); g = np.minimum(g, 365 - g); s = np.where(g <= half)[0]; s = s if len(s) >= 4 else np.argsort(g)[:4]; return c["E0"][s].sum(1).mean(0), c["now"][s].sum(1).mean()
def run(t, c, share, half=21, k=6., reserve=0., wait=96, realised=None):
    """k: weight, in groups, of 'this year is like last year' in the scale factors. realised: emitted/planned of an earlier stream (default 1)."""
    G = len(t["hr"]); E0 = t["E0"].sum(1); E = t["E"].sum(1); now = t["now"].sum(1); g = [guide(c, x, half) for x in t["t0"]]; ge = np.array([x[0] for x in g]); gn = np.array([x[1] for x in g]); share = share * (1 - reserve); pick = []; r0 = 1. if realised is None else realised
    for b in range(G):
        fin = [i for i in range(b) if t["hr"][i] + wait <= t["hr"][b]]; m = gn[:b + 1].mean(); sn = (k * m + now[:b + 1].sum()) / (k * m + gn[:b + 1].sum()); q = ge[:b + 1].mean(0); se = (k * q + E0[:b + 1].sum(0)) / (k * q + ge[:b + 1].sum(0)); pl = sum(E0[i, pick[i]] for i in fin); r = (k * r0 * m * share + sum(E[i, pick[i]] for i in fin)) / (k * m * share + pl)
        spent = sum(E[i, pick[i]] if i in fin else r * E0[i, pick[i]] for i in range(b)); e = np.minimum.accumulate(spent + r * (E0[b] + se * ge[b + 1:].sum(0))); ok = np.where(e <= share * (now[:b + 1].sum() + sn * gn[b + 1:].sum()))[0]; pick.append(int(ok[0]) if len(ok) else int(np.argmin(e)))
    return np.array(pick)
