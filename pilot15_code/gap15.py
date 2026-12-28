"""Search result, cut result and lower bound on many cases. usage: gap15.py OUT.csv SHARD/OF REGEX SEARCH_SECONDS BOUND_SECONDS [BINARY] [key=val ...]"""
import csv, glob, os, re, subprocess, sys, pathlib
from lb15 import bound
H = pathlib.Path.home() / "CARBONLGMH_P3/p15"; E = H / "experiments"; out, sh, rx, a, b = sys.argv[1:6]; B = sys.argv[6] if len(sys.argv) > 6 else "ours"; k, m = map(int, sh.split("/")); C = []
for d in sorted(glob.glob(str(E / "Profiles/*_*[el]"))):
    if not os.path.isdir(d): continue
    n = os.path.basename(d); g, z = n.rsplit("_", 1); s = {"small": "s1", "large": "s2"}[z]; C += [(f"{n}/{os.path.basename(f)[:-6]}", str(E / f"SchedulingGraphs/{g}{s}.dot"), str(E / f"Mappings/{g}_mapping_{z}.txt"), f) for f in sorted(glob.glob(d + "/setting*.input"))]
C = [c for c in C if re.search(rx, c[0])][k::m]; done = {r[0] for r in csv.reader(open(out))} if os.path.exists(out) else set()
with open(out, "a", newline="") as h:
    W = csv.writer(h)
    for c in C:
        if c[0] in done: continue
        o = f"/tmp/p15_{os.getpid()}.txt"; r = subprocess.run([str(H / B), *c[1:], a, f"out={o}", *sys.argv[7:]], capture_output=True, text=True).stdout.strip().split(","); x = bound(*c[1:], list(map(int, open(o).read().split())), float(b)); W.writerow([c[0], r[3], x["lb"], x["cut_ub"], x["it"], x["s"], x["nodes"], x["tasks"], x["T"], x["ties"], x["outside"]]); h.flush()
