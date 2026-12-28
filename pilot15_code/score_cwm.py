"""Scores rules C1 to C3 of PILOT15_PLAN.md (machines free, against CWM). Written before any test case was run.
usage: score_cwm.py OUT.json ROWS.csv [ROWS.csv ...]      rows as written by the 'cwm' jobs of kag15.py; every weight setting is scored on its own, the rules hold for the calibrated setting s7, s1 is reported beside it
Unit: workflow; interval: bootstrap over workflows. Ratio: (ours + 1) / (rival + 1)."""
import collections, csv, glob, json, re, sys
import numpy as np
D = collections.defaultdict(lambda: collections.defaultdict(dict)); err = []
for f in [x for a in sys.argv[2:] for x in glob.glob(a)]:
    for r in csv.reader(open(f)):
        wm = r[1].split(":")[0].replace("cwm", "") or "n10"
        if r[2] == "ERROR": err.append(r[:4]); continue
        d = D[wm][r[0]]
        if r[2] == "instance": d["M"], d["D"], d["n"], d["P"] = map(int, r[3:7])
        elif r[2] == "H-CWS" and r[3] == "ERROR": d["cawo"] = {f"none{k}": (None, 0.) for k in range(8)}      # their program gives no table when the deadline cannot be met
        elif r[2].startswith("H-CWS"): d.setdefault("cawo", {})[r[2][6:]] = (int(r[3]) if r[5] == "1" else None, float(r[4]))
        else: d[r[2]] = (int(r[3]) if r[5] == "1" and int(r[3]) >= 0 else None, float(r[4]), [x for x in r[6:] if not x.startswith("MB")])
def stat(D, a, b, S):
    S = [c for c in S if D[c][b][0] is not None]
    if not S: return None
    q = {c: 10. if D[c][a][0] is None else (D[c][a][0] + 1) / (D[c][b][0] + 1) for c in S}; U = collections.defaultdict(list); [U[c.rsplit("_", 1)[0]].append(np.log(v)) for c, v in q.items()]; W = sorted(U); m = np.array([np.mean(U[w]) for w in W])
    g = np.random.default_rng(15); s = np.exp([m[g.integers(0, len(W), len(W))].mean() for _ in range(10000)]); x = np.array(list(q.values())); pos = [c for c in S if D[c][b][0] > 0]; ok = [c for c in S if D[c][a][0] is not None]
    return dict(cases=len(S), workflows=len(W), geomean=float(np.exp(m.mean())), lo=float(np.quantile(s, .025)), hi=float(np.quantile(s, .975)), better=float(np.mean(x < 1)), equal=float(np.mean(x == 1)), worse=float(np.mean(x > 1)), worst=float(x.max()), median=float(np.median(x)), sum_ratio=sum(D[c][a][0] for c in ok) / max(1, sum(D[c][b][0] for c in ok)), positive_cases=len(pos), positive_median=float(np.median([q[c] for c in pos])) if pos else None, a_zero=float(np.mean([D[c][a][0] == 0 for c in S])), b_zero=float(np.mean([D[c][b][0] == 0 for c in S])))
out = {"errors": len(err)}
for wm, d in sorted(D.items()):
    C = sorted(c for c in d if all(k in d[c] for k in ("CWM", "HEFT-SL", "PriceCut-free", "HEFT+PriceCut", "cawo")) and len(d[c]["cawo"]) >= 8); o = out[wm] = {"cases": len(C), "seen": len(d)}
    for c in C:
        v = [x[0] for k, x in d[c]["cawo"].items() if k.endswith("-LS") and x[0] is not None]; d[c]["CaWoSched"] = (min(v) if v else None, sum(x[1] for x in d[c]["cawo"].values())); w = [x for x in (d[c]["CWM"][0], d[c]["CaWoSched"][0]) if x is not None]; d[c]["best"] = (min(w) if w else None, 0)
    print(f"== {wm}: {len(C)} of {len(d)} cases complete, errors {len(err)}, CWM without a valid schedule {sum(d[c]['CWM'][0] is None for c in C)}, CaWoSched {sum(d[c]['CaWoSched'][0] is None for c in C)}, ours {sum(d[c]['PriceCut-free'][0] is None for c in C)}")
    for n, a, b in (("C1 PriceCut / CWM", "PriceCut-free", "CWM"), ("C2 PriceCut / best of both", "PriceCut-free", "best"), ("PriceCut, HEFT machines / CaWoSched", "HEFT+PriceCut", "CaWoSched"), ("CWM / CaWoSched", "CWM", "CaWoSched"), ("CWM / HEFT-SL", "CWM", "HEFT-SL"), ("PriceCut / HEFT-SL", "PriceCut-free", "HEFT-SL")):
        for f in ("", "1.2", "1.5", "2.0"):
            S = [c for c in C if c.endswith(f)]; x = o[f"{n}{' D=' + f if f else ''}"] = stat(d, a, b, S) if S else None
            if x: print(f"{n + (' D=' + f if f else ''):44s} n={x['cases']:<4d} geomean {x['geomean']:.3f} [{x['lo']:.3f}, {x['hi']:.3f}] median {x['median']:.3f} worse {x['worse']:.1%} (worst {x['worst']:.2f}) sum {x['sum_ratio']:.3f} zero {x['a_zero']:.0%} / {x['b_zero']:.0%}, rival > 0: n={x['positive_cases']} median {x['positive_median'] if x['positive_median'] is None else round(x['positive_median'], 3)}")
    if C:
        o["time"] = {k: float(sum(d[c][k][1] for c in C)) for k in ("CWM", "PriceCut-free", "CaWoSched")}; a, b = o["C1 PriceCut / CWM"], o["C2 PriceCut / best of both"]
        o["rules"] = r = {"C1": a["geomean"] <= .9 and a["hi"] < 1, "C2": b["geomean"] <= .9 and b["hi"] < 1, "C3": a["worse"] <= .05}; p = o.get("CWM / CaWoSched D=2.0"); o["pattern"] = bool(p and p["median"] < 1); print("rules", r, "| CWM ahead of CaWoSched at the loose deadline (median):", o["pattern"], "| seconds", o["time"])
json.dump(out, open(sys.argv[1], "w"), indent=1)
