"""Post hoc look at pilot 4 after the score broke on advance caps. usage: p3_report4b.py DIR"""
import sys, glob, numpy as np, pandas as pd
rng = np.random.default_rng(7); k = ["wf", "w", "D", "gamma", "cap"]
def ci(x): x = np.asarray(x); q = np.quantile(x[rng.integers(0, len(x), (10000, len(x)))].mean(1), [.025, .975]); return "%+.4f [%+.4f, %+.4f] weeks %d/%d" % (x.mean(), *q, (x < 0).sum(), (x > 0).sum())
d = pd.concat([pd.read_csv(f, usecols=k + ["arm", "r", "feas", "mk", "week"]).assign(off=int(f.split("main_12_")[1][0])) for f in glob.glob(sys.argv[1] + "/**/main_12_*_*of40.csv.gz", recursive=True)])
f = d[d.feas]; print("scores among met caps: share above 1 and largest\n", f.groupby(["off", "cap"]).r.agg(above1=lambda x: (x > 1).mean(), max="max", n="size").to_string())
b = f[f.r > 1]; print("cases (not rows) with any score above 1:", {c: (len(g.drop_duplicates(["off"] + k)), len(d[d.cap == c].drop_duplicates(["off"] + k))) for c, g in b.groupby("cap")}, "| by delay", b.groupby(["cap", "D"]).size().to_dict())
d["clip"] = np.where(d.feas, np.minimum(d.r, 1.), 1.); poss = d.groupby(["off"] + k).feas.transform("any")
for off in (1, 0):
    for cap in ("hindsight", "advance"):
        for lab, e in (("all cases", d[(d.off == off) & (d.cap == cap)]), ("cases some arm can meet", d[(d.off == off) & (d.cap == cap) & poss])):
            if cap == "hindsight" and lab != "all cases": continue
            W = e.groupby(["arm", "week"]).clip.mean().unstack(0); s = W.mean().sort_values(); riv = [a for a in s.index if a != "new_scen"]; ch = [a for a in riv if a.startswith("chance")]; oth = [a for a in riv if not a.startswith("chance")]
            print(f"\n== {'new' if off else 'repeat'} weeks, {cap}, {lab}: ", s.head(7).round(4).to_dict(), "| met %", (100 * e.groupby("arm").feas.mean()[["new_scen", ch[0], oth[0]]]).round(1).to_dict())
            print("  vs best rival", riv[0], ci(W.new_scen - W[riv[0]]), "\n  vs best chance", ch[0], ci(W.new_scen - W[ch[0]]), "| vs worst chance", ch[-1], ci(W.new_scen - W[ch[-1]]), "\n  vs best other ", oth[0], ci(W.new_scen - W[oth[0]]))
