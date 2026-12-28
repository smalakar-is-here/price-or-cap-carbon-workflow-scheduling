"""Light stand-in for r7_final.py on Kaggle: same constants and the same text for feats, gmat, ridge prediction and starts; carbon comes from
dev_ci.npz (three areas, 2024-06-20 to 2025-06-30, computed by r7_final.matrix). No torch, no raw data, nothing after 2025-06-30."""
import numpy as np, pandas as pd
LAG, H, SEEDS, DL, GAM, ALPHA = 72, 72, [42, 43, 44, 45, 46], [0, 6, 24], [.05, .1, .15], .05
Z3 = ["50Hertz", "Amprion", "TransnetBW"]; ONLY = {"only_" + z: i for i, z in enumerate(Z3)}
def matrix(cfg, final):
    assert cfg == "main" and not final; z = np.load("dev_ci.npz"); return pd.DataFrame(z["M"], columns=Z3, index=pd.date_range(str(z["start"]), periods=len(z["M"]), freq="h", tz="UTC"))
def feats(M, ix, o):
    x = np.stack([M[i - LAG:i] for i in o]); t = ix[o]; h = t.hour.values / 24 * 2 * np.pi; w = t.dayofweek.values / 7 * 2 * np.pi; y = t.dayofyear.values / 366 * 2 * np.pi
    return x, np.stack([np.sin(h), np.cos(h), np.sin(2 * h), np.cos(2 * h), np.sin(w), np.cos(w), np.sin(2 * w), np.cos(2 * w), np.sin(y), np.cos(y)], 1)
def gmat(A, n): return np.concatenate([((A[0] - n[0]) / n[1]).reshape(len(A[0]), -1), A[1], np.ones((len(A[0]), 1))], 1)
def predict(m, A):
    nz = A[0].shape[2]; return {"ridge": np.clip((gmat(A, m["norm"]) @ m["ridge"] * m["norm"][2]).reshape(-1, H, nz), 1., 1200.)[None]}
def starts(m, per):
    M, ix = m.values, m.index; wk, seed = (pd.date_range("2025-01-06", "2025-06-23", freq="7D", tz="UTC"), 20261224) if per == "S" else (pd.date_range("2025-07-07", "2026-11-23", freq="7D", tz="UTC"), 20261225)
    rng = np.random.default_rng(seed); so = []
    for i, w in enumerate(wk):
        for dd in (rng.integers(0, 3), rng.integers(3, 5)): so.append((i, ix.get_loc(w) + int(dd) * 24 + int(rng.integers(0, 24))))
    k = [(w, i) for w, i in so if i + H <= len(M) and not np.isnan(M[i - LAG:i + H]).any()]; print("starts drawn", len(so), "usable", len(k), "weeks", len({w for w, _ in k})); return map(np.array, zip(*k))
