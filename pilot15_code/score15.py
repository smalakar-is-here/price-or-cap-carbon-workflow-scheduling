"""Scores rules K1 to K4 of PILOT15_PLAN.md. Written before any test case was run.
usage: score15.py OUT.json ROWS.csv [ROWS.csv ...]      rows as written by the 'pair' jobs of kag15.py
Unit: pair of workflow and cluster; interval: bootstrap over workflows. Ratio: (ours + 1) / (rival + 1)."""
import collections, csv, glob, json, re, sys
import numpy as np
V = ["slack-LS", "slackR-LS", "slackW-LS", "slackWR-LS", "press-LS", "pressR-LS", "pressW-LS", "pressWR-LS"]; TAG = {"ours@pair": "K2, equal time", "ours@120": "K1, 120 s", "ours@one": "time of pressWR-LS alone", "ours@search": "annealing alone, equal time"}
R = collections.defaultdict(dict); O = collections.defaultdict(dict); seen = collections.Counter(); err = []
for f in [x for a in sys.argv[2:] for x in glob.glob(a)]:
    for r in csv.reader(open(f)):
        c, p = r[:2]
        if p == "cawo":
            if r[2] in V: R[c][r[2]] = (int(r[3]) if r[5] == "1" else None, float(r[4]) / 1000, float(r[7]))
        elif p in TAG:
            seen[c, p] += 1; ok = len(r) > 9 and r[7].split(" ")[1:2] == ["valid"] and int(r[7].split(" ")[0]) == int(r[3])
            O[c][p] = dict(cost=int(r[3]) if ok else None, lim=float(r[4]), cpu=float(r[5]), mb=float(r[6]), infeasible=len(r) > 8 and r[8] == "INFEASIBLE", bound=int(r[19]) if ok else -1, proven=ok and r[20] == "1", n=int(r[9]) if ok else None, T=int(r[10]) if ok else None, asap=int(r[12]) if ok else None)
        else: err.append(r)
C = sorted(c for c in R if len(R[c]) == 8 and all(p in O[c] for p in TAG if p != "ours@search")); open_ = sorted(set(R) | set(O)); bad = [c for c in C if all(x[0] is None for x in R[c].values())]
inf = [c for c in bad if O[c]["ours@pair"]["infeasible"]]; print("cases seen", len(open_), "complete", len(C), "no valid schedule for any rival", len(bad), "of these infeasible by our check", len(inf), "error rows", len(err), "run twice", sum(x > 1 for x in seen.values()))
C = [c for c in C if c not in set(inf)]
def key(c): m = re.match(r"([a-z]+)(\d*)_(small|large)/setting(\d)_\w+?_(\d+)_(\d+)_(\d+)_\d_(\d)$", c); return dict(family=m[1], size=int(m[2] or 50), cluster=m[3], profile=int(m[8]), T=int(m[6]), workflow=m[1] + m[2], pair=m[1] + m[2] + "_" + m[3])
K = {c: key(c) for c in C}; best = {c: min((x[0] for x in R[c].values() if x[0] is not None), default=None) for c in C}
F = collections.defaultdict(list); [F[K[c]["pair"]].append(K[c]["T"]) for c in C]; rank = {p: sorted(set(t)) for p, t in F.items()}
def dl(c): T = rank[K[c]["pair"]]; return min(4, 1 + min(range(4), key=lambda k: abs(K[c]["T"] / T[0] - (1, 1.5, 2, 3)[k])))
def ratio(c, p, b):                                                                           # a crash or an invalid schedule of ours counts as ten times the rival
    a = O[c][p]["cost"]; return 10. if a is None else 0. if b is None else (a + 1) / (b + 1)
def agg(S, p, b=best):
    S = [c for c in S if b[c] is not None]; q = {c: ratio(c, p, b[c]) for c in S}; U = collections.defaultdict(list); [U[K[c]["workflow"], K[c]["pair"]].append(np.log(q[c])) for c in S]; m = {k: np.mean(v) for k, v in U.items()}; W = sorted({k[0] for k in m}); by = [[v for k, v in m.items() if k[0] == w] for w in W]
    g = np.random.default_rng(15); s = [np.exp(np.mean(np.concatenate([by[i] for i in g.integers(0, len(W), len(W))]))) for _ in range(10000)]; q_ = np.array(list(q.values())); A = [(O[c][p]["cost"], b[c]) for c in S if O[c][p]["cost"] is not None]
    pos = [c for c in S if b[c] > 0]; x = np.array([q[c] for c in pos])
    return dict(cases=len(S), workflows=len(W), geomean=float(np.exp(np.mean(list(m.values())))), lo=float(np.quantile(s, .025)), hi=float(np.quantile(s, .975)), better=float(np.mean(q_ < 1)), equal=float(np.mean(q_ == 1)), worse=float(np.mean(q_ > 1)), worst=float(q_.max()), median=float(np.median(q_)), sum_ratio=sum(a for a, _ in A) / max(1, sum(v for _, v in A)), rival_zero=float(np.mean([b[c] == 0 for c in S])), ours_zero=float(np.mean([O[c][p]["cost"] == 0 for c in S])), positive_cases=len(pos), positive_geomean=float(np.exp(np.log(x).mean())) if len(pos) else None, positive_median=float(np.median(x)) if len(pos) else None)
out = {"cases": len(C), "infeasible": len(inf), "errors": len(err), "main": {}, "groups": {}}; show = lambda n, a: print(f"{n:34s} n={a['cases']:<5d} geomean {a['geomean']:.3f} [{a['lo']:.3f}, {a['hi']:.3f}]  better {a['better']:.1%} equal {a['equal']:.1%} worse {a['worse']:.1%} (worst {a['worst']:.3f})  sum {a['sum_ratio']:.3f}  rival > 0: n={a['positive_cases']} median {a['positive_median'] if a['positive_median'] is None else round(a['positive_median'], 3)}")
for p in TAG:
    if any(p not in O[c] for c in C): print("no rows for all cases:", p); continue
    b = best if p != "ours@one" else {c: R[c]["pressWR-LS"][0] for c in C}; out["main"][p] = a = agg(C, p, b); show(TAG[p], a)
    t = np.array([O[c][p]["lim"] for c in C]); u = np.array([O[c][p]["cpu"] for c in C]); a["over"] = float(np.mean((u > 1.05 * t) & (u > t + .2))); a["time_ours"] = float(u.sum()); a["time_rival"] = float(sum(min(x[2] for x in R[c].values()) if p != "ours@one" else R[c]["pressWR-LS"][1] for c in C)); a["proven"] = float(np.mean([O[c][p]["proven"] for c in C])); a["bounded"] = float(np.mean([O[c][p]["bound"] >= 0 for c in C]))
    print(f"    time ours {a['time_ours'] / 3600:.2f} h, rivals {a['time_rival'] / 3600:.2f} h, over the limit {a['over']:.1%}; proven optimal {a['proven']:.1%}, with a bound {a['bounded']:.1%}")
for name, f in (("size", lambda c: K[c]["size"]), ("deadline", dl), ("profile", lambda c: K[c]["profile"]), ("cluster", lambda c: K[c]["cluster"]), ("family", lambda c: K[c]["family"])):
    for g in sorted({f(c) for c in C}):
        S = [c for c in C if f(c) == g]; out["groups"][f"{name} {g}"] = a = agg(S, "ours@pair"); a["proven"] = float(np.mean([O[c]["ours@120"]["proven"] for c in S])); show(f"K2, {name} {g}", a)
m = out["main"]; k = {"K1": m["ours@120"]["geomean"] <= .9 and m["ours@120"]["hi"] < 1, "K2": m["ours@pair"]["geomean"] <= .9 and m["ours@pair"]["hi"] < 1 and m["ours@pair"]["over"] <= .01, "K3": m["ours@pair"]["worse"] <= .05 and m["ours@120"]["worse"] <= .05}
if "ours@search" in out["main"]: ab = {c: O[c]["ours@search"]["cost"] for c in C}; out["with_cuts_over_search"] = a = agg(C, "ours@pair", ab); show("ablation: with cuts / without", a)
g = [(O[c]["ours@120"]["cost"] + 1) / (O[c]["ours@120"]["bound"] + 1) for c in C if O[c]["ours@120"]["cost"] is not None and O[c]["ours@120"]["bound"] >= 0]; out["gap"] = dict(cases=len(g), median=float(np.median(g)), p90=float(np.quantile(g, .9)), max=float(max(g))) if g else None
gb = [(best[c] + 1) / (O[c]["ours@120"]["cost"] + 1) for c in C if O[c]["ours@120"]["proven"] and best[c] is not None]; out["rival_from_optimum"] = dict(cases=len(gb), optimal=float(np.mean(np.array(gb) == 1)), geomean=float(np.exp(np.mean(np.log(gb))))) if gb else None
out["rules"] = k; print("rules", k, "| K4 gap (cost + 1) / (bound + 1):", out["gap"], "| rivals on cases with a proven optimum:", out["rival_from_optimum"]); json.dump(out, open(sys.argv[1], "w"), indent=1)
