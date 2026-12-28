"""Carbon intensity for PJM, ERCO, CISO from Gemini's raw fuel table; rules in PILOT7_PLAN.md. usage: make_us.py RAW.csv.gz OUT.npz"""
import sys, numpy as np, pandas as pd
EF = dict(coal=1047.80, natural_gas=435.45, petroleum=1115.84); ZERO = ["nuclear", "hydro_and_pumped", "solar", "wind"]; F = list(EF) + ZERO
d = pd.read_csv(sys.argv[1]); d["t"] = pd.to_datetime(d.utc_hour_beginning, utc=True); assert d.t.max() <= pd.Timestamp("2025-06-30 23:00", tz="UTC") and not d.duplicated(["ba", "t"]).any()
ix = pd.date_range("2021-12-27", "2025-06-30 23:00", freq="h", tz="UTC"); out = {}
for z in ("PJM", "ERCO", "CISO"):
    g = d[d.ba == z].set_index("t")[F].reindex(ix)
    if z == "ERCO": assert g.petroleum.isna().all(); g["petroleum"] = 0.
    bad = g.isna().any(axis=1); p = g.clip(lower=0.); ci = sum(p[k] * v for k, v in EF.items()) / p.sum(axis=1); ci[bad] = np.nan; run = ci.isna().groupby(ci.notna().cumsum()).transform("sum"); f = ci.interpolate(limit_area="inside"); out[z] = f.where(ci.notna() | (run <= 6))
    s = out[z]["2022-01-01 05:00":]; print(z, "hours marked missing", int(bad["2022-01-01 05:00":"2025-06-30 22:00"].sum()), "left after filling", int(s[:"2025-06-30 22:00"].isna().sum()), "| 2022-2024 mean %.0f, 1%% %.0f, 99%% %.0f" % (s[:"2024-12"].mean(), s[:"2024-12"].quantile(.01), s[:"2024-12"].quantile(.99)))
M = pd.DataFrame(out).values; np.savez_compressed(sys.argv[2], M=M, start=str(ix[0])); print(M.shape)
