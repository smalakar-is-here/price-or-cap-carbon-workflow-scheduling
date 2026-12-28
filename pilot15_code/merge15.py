"""Merges the result files of the test runs. A case counts from the first run in which it is complete; rows of runs that were stopped are dropped, as the plan says.
usage: merge15.py OUT.csv RUN [RUN ...]      reads kag/RUN/out/*/rows.csv in the given order of runs"""
import collections, csv, glob, pathlib, sys
P = pathlib.Path(__file__).resolve().parent / "kag"; TAG = {"ours@pair", "ours@one", "ours@120", "ours@search"}; keep = {}; seen = collections.Counter(); part = collections.defaultdict(list)
for run in sys.argv[2:]:
    for f in sorted(glob.glob(str(P / run / "out/*/rows.csv"))):
        D = collections.defaultdict(list); [D[r[0], r[1].split(":")[0] if r[1].startswith("cwm") else "pair"].append(r) for r in csv.reader(open(f)) if r]
        for k, R in D.items():
            if k[1] == "pair": ok = TAG <= {r[1] for r in R} and sum(r[1] == "cawo" and r[2].endswith("-LS") for r in R) == 8
            else: n = {r[2] for r in R}; ok = {"instance", "HEFT-SL", "CWM", "HEFT+PriceCut", "PriceCut-free"} <= n and (sum(x.startswith("H-CWS ") and x.endswith("-LS") for x in n) == 8 or any(r[2] == "H-CWS" and r[3] == "ERROR" for r in R))
            if not ok: part[k].append((run, f, [r for r in R if r[2] == "ERROR"])); continue
            seen[k] += 1
            if k not in keep: keep[k] = R
J = {(r[0], r[1].split(":")[0] if r[1].startswith("cwm") else "pair") for run in sys.argv[2:] for r in csv.reader(open(P / run / "jobs.csv"))}; miss = sorted(J - set(keep))
csv.writer(open(sys.argv[1], "w", newline="")).writerows(r for k in sorted(keep) for r in keep[k]); print("cases planned", len(J), "complete", len(keep), "complete more than once", sum(v > 1 for v in seen.values()), "missing", len(miss), miss[:10]); [print("incomplete:", k, [(x[0], x[2]) for x in v]) for k, v in part.items() if k not in keep]
