"""Test carbon intensity: development series unchanged up to 2025-06-30, then the new raw fuel table with the rules of pilot 7. Prints data-quality counts only, no carbon values.
usage: make_test_ci.py DEV_RAW.csv.gz NEW_RAW.csv.gz DEV_CI.npz OUT.npz"""
import sys, numpy as np, pandas as pd
EF = dict(coal=1047.80, natural_gas=435.45, petroleum=1115.84); ZERO = ["nuclear", "hydro_and_pumped", "solar", "wind"]; F = list(EF) + ZERO; END = pd.Timestamp("2026-11-30 23:00", tz="UTC")
rd = lambda p: pd.read_csv(p).assign(t=lambda d: pd.to_datetime(d.utc_hour_beginning, utc=True))
a, b = rd(sys.argv[1]), rd(sys.argv[2]); b = b[b.t <= END]; cut = a.t.max(); b = b[b.t > cut]; d = pd.concat([a, b]); assert not d.duplicated(["ba", "t"]).any() and set(b.ba) == {"PJM", "ERCO", "CISO"}
z = np.load(sys.argv[3]); s0 = pd.Timestamp(str(z["start"])); ix = pd.date_range(pd.Timestamp("2021-12-27", tz="UTC"), END, freq="h"); out = {}
for g0 in ("PJM", "ERCO", "CISO"):
    g = d[d.ba == g0].set_index("t")[F].reindex(ix); n = ix > cut
    if g0 == "ERCO": print("ERCO oil hours reported in the test period:", int(g.petroleum[n].notna().sum())); g["petroleum"] = g.petroleum.fillna(0.)
    bad = g.isna().any(axis=1); p = g.clip(lower=0.); ci = sum(p[k] * v for k, v in EF.items()) / p.sum(axis=1); ci[bad] = np.nan; run = ci.isna().groupby(ci.notna().cumsum()).transform("sum"); f = ci.interpolate(limit_area="inside"); out[g0] = f.where(ci.notna() | (run <= 6))
    v = out[g0][n]; print(g0, "test hours", int(n.sum()), "marked missing", int(bad[n].sum()), "left after filling", int(v.isna().sum()), "| negative fuel hours", {k: int((g[k][n] < 0).sum()) for k in F if (g[k][n] < 0).any()}, "| hours outside 0 to 1100 g:", int(((v < 0) | (v > 1100)).sum()), "| repeated for 6 h or more:", int((v.diff().eq(0).rolling(6).sum() == 6).sum()))
M = pd.DataFrame(out)[s0:]; D = pd.DataFrame(z["M"], columns=M.columns, index=pd.date_range(s0, periods=len(z["M"]), freq="h", tz="UTC")); k = D.dropna().index; k = k[k <= cut]; print("largest change of the development series", float(np.nanmax((M.loc[k] - D.loc[k]).abs().values))); assert np.allclose(M.loc[k], D.loc[k], rtol=0, atol=1e-9)
M.loc[D.dropna().index] = D.dropna(); np.savez_compressed(sys.argv[4], M=M.values, start=str(s0)); print("saved", M.shape, "from", M.index[0], "to", M.index[-1])
