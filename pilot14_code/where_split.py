"""Description, no rule: where does the shared budget divide emissions unevenly? Rows of pilot 14 with a perfect forecast (s = 0). Share = emissions / emissions of running at once (B of cap_H 0.5 times 2). For each cap setting: the price level nearest to the caps' total. Then the finish time the price planner needs if it must give every group (workflow, start, delay) the same emission share as the caps. usage: where_split.py de|us ..."""
import sys, glob, numpy as np, pandas as pd
for z in sys.argv[1:]:
    for run, g in (("2024", f"kaggle_run14r/{z}/out/a*/rows/*.csv.gz"), ("2025", f"kaggle_run14/{z}/out/a*/rows/eval_*.csv.gz")):
        d = pd.concat(map(pd.read_csv, glob.glob(g)), ignore_index=True); d = d[d.s == 0]; K = ["wf", "w", "D"]; n = d[(d.arm == "cap_H") & np.isclose(d.v, .5)].set_index(K).B * 2; p = d[d.arm == "price"].set_index(["v"] + K)[["mk", "co2"]]; c = d[(d.arm == "cap_H") & np.isclose(d.v, .6)].set_index(K); tot = p.co2.groupby("v").sum(); k = (tot - c.co2.sum()).abs().idxmin(); x = p.loc[k].co2 / n.loc[p.loc[k].index]; v = x.var(ddof=0); m = x.mean()
        eff = {q: ((x.groupby(q).transform("mean") - m) ** 2).mean() / v for q in ("wf", "w", "D")}; print(f"{z} {run}: level {k}, share mean {m:.3f}, sd {v ** .5:.3f}, 10 to 90% {x.quantile(.1):.2f} to {x.quantile(.9):.2f} | variance explained by workflow {100 * eff['wf']:.0f}%, start {100 * eff['w']:.0f}%, delay {100 * eff['D']:.0f}% | caps {c.mk.mean():.2f} h, price {p.loc[k].mk.mean():.2f} h, allowed share met by caps in {100 * (c.co2 <= c.B + 1e-9).mean():.0f}%")
        # one price for each group value instead of one for all, each group value at the emissions the caps gave it: which grouping brings the price planner to the finish time of the caps?
        def grouped(q):
            T = E = 0.; N = len(c)
            for key, i in c.groupby(q).groups.items():
                a = p[p.index.droplevel("v").isin(i)].groupby("v").sum(); e = c.loc[i].co2.sum(); Ev, Tv = a.co2.values, a.mk.values; j = next((j for j in range(len(Ev) - 1) if Ev[j] >= e >= Ev[j + 1]), None)
                if j is None: r = 0 if e > Ev.max() else int(np.argmin(Ev)); T += Tv[r]; E += Ev[r]; continue
                u = (e - Ev[j + 1]) / max(Ev[j] - Ev[j + 1], 1e-12); T += u * Tv[j] + (1 - u) * Tv[j + 1]; E += e
            return T / N, E / c.co2.sum()
        print("    finish time of the price planner if the caps' emissions are kept per:", ", ".join(f"{nme} {grouped(q)[0]:.2f} h (emitted {grouped(q)[1]:.3f})" for nme, q in (("all together", lambda i: 0), ("workflow", "wf"), ("delay", "D"), ("start", "w"))), flush=True)
