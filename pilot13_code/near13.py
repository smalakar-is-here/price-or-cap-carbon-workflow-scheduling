"""Rows of the annealing planner computed on two machines: share of equal rows and effect on the means. Files are matched by name. usage: near13.py UIU_GLOB KAGGLE_ROWS_FOLDER_GLOB"""
import sys, glob, os, numpy as np, pandas as pd
K = ["wf", "w", "D", "arm", "v"]; n = eq = 0; D = []
for f in sorted(glob.glob(sys.argv[1])):
    g = glob.glob(sys.argv[2] + "/" + os.path.basename(f))
    if not g: print("not on Kaggle yet:", os.path.basename(f)); continue
    m = pd.read_csv(f).merge(pd.read_csv(g[0]), on=K, suffixes=("", "_k"), validate="1:1"); m = m[m.arm != "cap_H"]; same = np.isclose(m.mk, m.mk_k, rtol=1e-9) & np.isclose(m.co2, m.co2_k, rtol=1e-9); n += len(m); eq += same.sum(); D.append(m.assign(same=same)); print(os.path.basename(f), "rows", len(m), "equal", int(same.sum()))
if D: d = pd.concat(D); print(f"equal {eq} of {n} ({100 * eq / n:.2f}%) | mean finish difference {(d.mk_k - d.mk).mean():+.5f} h, largest {np.abs(d.mk_k - d.mk).max():.3f} h | total emissions ratio {d.co2_k.sum() / d.co2.sum():.6f}")
