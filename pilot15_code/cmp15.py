"""Compares versions of our solver on development cases whose rival results are known. usage: cmp15.py SHARD/OF REGEX LIMIT(eq|seconds) NAME[:key=val,...] ...
Prints one line per case and version: case, version, cost, best rival, lower bound, optimal, cuts, seconds of one cut, best cut schedule, where the best came from."""
import csv, glob, os, re, subprocess, sys, pathlib
H = pathlib.Path.home() / "CARBONLGMH_P3/p15"; E = H / "experiments"; k, m = map(int, sys.argv[1].split("/")); R = {}
assert not re.search("atacseq|bacass|eager|methylseq", sys.argv[2])                          # test cases stay closed
for f in glob.glob(str(H / "dev/a*.csv")):
    for r in csv.reader(open(f)):
        if len(r) > 5 and r[1] == "cawo" and r[2].endswith("-LS"): R.setdefault(r[0], []).append((int(r[3]), float(r[4]) / 1e3))
C = [c for c in sorted(R) if len(R[c]) == 8 and c.startswith("chipseq") and re.search(sys.argv[2], c)][k::m]
for c in C:
    p, f = c.split("/"); g, z = p.rsplit("_", 1); s = {"small": "s1", "large": "s2"}[z]; F = [str(E / f"SchedulingGraphs/{g}{s}.dot"), str(E / f"Mappings/{g}_mapping_{z}.txt"), str(E / f"Profiles/{p}/{f}.input")]
    L = max(1., sum(t for _, t in R[c])) if sys.argv[3] == "eq" else float(sys.argv[3])
    for v in sys.argv[4:]:
        b, _, kv = v.partition(":"); o = subprocess.run([str(H / b), *F, f"{L:.2f}", *filter(None, kv.split(","))], capture_output=True, text=True).stdout.strip().split(","); print("|".join(map(str, [c, v, o[3] if len(o) > 3 else o, min(x for x, _ in R[c]), f"{L:.1f}", *o[11:]])), flush=True)
