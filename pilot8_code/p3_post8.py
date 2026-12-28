"""Post hoc, after pilot 8 was scored: uncertainty of the quote ratio from resampling the replay starts, and coverage by week. usage: p3_post8.py de|us"""
import sys, io, contextlib, math, numpy as np, pandas as pd
z = sys.argv[1]; sys.argv = ["x", f"kaggle_run8/{z}/out", z]; g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open("pilot8_code/p3_report8.py").read(), g)
s, q, n, lev = g["s"], g["q"], g["n"], g["lev"]; rng = np.random.default_rng(8); u = np.array(sorted(s.index.get_level_values("w").unique())); V = {D: s.xs(D, level="D").unstack("w")[[(a, w) for a in g["ARMS"] for w in u]].values.reshape(-1, len(g["ARMS"]), len(u)) for D in (0, 6, 24)}
def fac(i): return np.array([[np.sort(V[D][:, a, i].ravel())[min(V[D].shape[0] * len(i) - 1, math.ceil(lev * V[D].shape[0] * len(i)) - 1)] for a in range(4)] for D in V])
f0 = np.log(fac(np.arange(len(u)))); B = np.log(np.stack([fac(rng.integers(0, len(u), len(u))) for _ in range(2000)]))
assert np.allclose(np.exp(f0), g["fac"][g["ARMS"]].values)
for a, b in ((3, 0), (3, 1), (3, 2), (2, 0)): d = (B[:, :, a] - B[:, :, b]).mean(1); print(z, "log quote %s - %s: %+.4f, replay starts resampled [%+.4f, %+.4f]" % (g["ARMS"][a], g["ARMS"][b], (f0[:, a] - f0[:, b]).mean(), *np.quantile(d, [.025, .975])))
k = q.groupby(["week", "arm"]).kept.mean().unstack(); print(z, "weeks with loop_cap below 0.87:", int((k.loop_cap < .87).sum()), "of", len(k), "\n", k.sort_values("loop_cap").head(4).round(3).to_string())
