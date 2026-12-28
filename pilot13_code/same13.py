"""Equality of rows computed on uiu and on Kaggle. usage: same13.py UIU_GLOB KAGGLE_GLOB key,key,.. value,value,.."""
import sys, glob, numpy as np, pandas as pd
a, b = (pd.concat(map(pd.read_csv, glob.glob(g, recursive=True)), ignore_index=True) for g in sys.argv[1:3]); K, V = (x.split(",") for x in sys.argv[3:5]); m = a.merge(b, on=K, suffixes=("", "_k")); print("uiu rows", len(a), "matched", len(m))
for v in V: x, y = m[v].values.astype(float), m[v + "_k"].values.astype(float); d = np.abs(x - y) / np.maximum(np.abs(x), 1e-9); print(v, "equal within 1e-9:", int(((d < 1e-9) | (np.isnan(x) & np.isnan(y))).sum()), "largest relative difference", f"{np.nanmax(d):.2g}")
