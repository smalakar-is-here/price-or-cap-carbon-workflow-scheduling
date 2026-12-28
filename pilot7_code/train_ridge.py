"""Ridge part of r7_final.do_train, same text. usage: train_ridge.py OUT.pkl   (uses r7_final.matrix of the current folder)"""
import sys, pickle, numpy as np, pandas as pd, r7_final as R
H = R.H; m = R.matrix("main", False); M, ix = m.values, m.index; at = lambda s: ix.get_loc(pd.Timestamp(s, tz="UTC")); ok = lambda o: np.array([i for i in o if not np.isnan(M[i - R.LAG:i + H]).any()])
f = lambda o: R.feats(M, ix, o) + (np.stack([M[i:i + H] for i in o]),); F = f(ok(np.arange(at("2022-01-01"), at("2024-07-01") - H + 1, 5))); Q = f(ok(np.arange(at("2024-07-01"), at("2025-01-01") - H + 1, 5)))
n = (F[0].mean(), F[0].std(), F[2].mean()); X = R.gmat(F, n); best = None
for a in (1, 10, 100, 1e3, 1e4):
    reg = a * np.eye(X.shape[1]); reg[-1, -1] = 0; B = np.linalg.solve(X.T @ X + reg, X.T @ (F[2] / n[2]).reshape(len(X), -1)); e = ((np.clip((R.gmat(Q, n) @ B * n[2]).reshape(-1, H, M.shape[1]), 1., 1200.) - Q[2]) ** 2).mean()
    if best is None or e < best[0]: best = (e, a, B)
d = {"norm": n, "ridge": best[2], "penalty": best[1], "nets": {}}; p = R.predict(d, Q)["ridge"][0]; k = Q[2].size // M.shape[1]
d["q"] = {"ridge": [np.sort((Q[2] - p).reshape(-1, M.shape[1]), 0)[min(k, int(np.ceil((k + 1) * .95))) - 1]]}; pickle.dump(d, open(sys.argv[1], "wb"))
pers = np.tile(Q[0][:, -24:], (1, 3, 1)); print("train", len(F[0]), "tune", len(Q[0]), "penalty", best[1], "rmse on Jul-Dec 2024", round(best[0] ** .5, 1), "| same as yesterday", round(float(np.sqrt(((pers - Q[2]) ** 2).mean())), 1), "| margin", d["q"]["ridge"][0].round(1))
