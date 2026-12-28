"""Starts, forecasts and error paths, same rules as pilot11_code/p3_price.py. load("replay", 48): July to December 2024; load("eval", 0): January to June 2025. load("test", 0): locked test."""
import pickle, numpy as np, pandas as pd, r7_final as R
def load(what, arg):
    m = R.matrix("main", False); M, ix = m.values, m.index; mod = pickle.load(open("models/main.pkl", "rb")); f = lambda j: R.predict({**mod, "nets": {}}, R.feats(M, ix, j))["ridge"][0]; at = lambda q: ix.get_loc(pd.Timestamp(q, tz="UTC"))
    if what == "eval": w, o = R.starts(m, "S")
    elif what == "test":                                              # locked test; needs test_ci.npz
        z = np.load("test_ci.npz"); mt = pd.DataFrame(z["M"], columns=m.columns, index=pd.date_range(str(z["start"]), periods=len(z["M"]), freq="h", tz="UTC")); c = m.dropna().index; assert np.array_equal(mt.loc[c].values, m.loc[c].values); M, ix = mt.values, mt.index; w, o = R.starts(mt, "T")
    else: assert what == "replay"; z = np.linspace(at("2024-07-02"), at("2025-01-01") - 2 * R.H, arg).astype(int); o = z + np.random.default_rng(5).integers(-12, 13, arg); o = o[[not np.isnan(M[j - R.LAG:j + 2 * R.H]).any() for j in o]]; w = np.arange(len(o))
    return dict(wf=pickle.load(open("../wf/workflows.pkl", "rb")), Y=np.maximum(1., np.stack([M[j:j + R.H] for j in o])), hat=np.stack([f(np.arange(j, j + R.H)) for j in o]), h0=ix[o].hour.values, week=w, o=np.asarray(o), t0=ix[o].strftime("%Y-%m-%d %H:%M").values)
