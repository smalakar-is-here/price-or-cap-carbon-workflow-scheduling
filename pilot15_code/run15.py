"""Runs programs on benchmark cases. usage: run15.py OUT.csv SHARD/OF PROG[:key=val,...]@SECONDS ... -- FILTER_REGEX
PROG 'cawo' = the authors' program (all eight variants with local search, no limit); 'base' = their ASAP baseline; otherwise one of our binaries.
SECONDS may be 'eq' (time of all eight variants of this case, at least 1 s; needs cawo in the same OUT) or 'one' (time of pressWR-LS, at least 1 s)."""
import csv, glob, os, re, subprocess, sys, time, pathlib
H = pathlib.Path.home() / "CARBONLGMH_P3/p15"; E = H / "experiments"; out, sh = sys.argv[1:3]; k, m = map(int, sh.split("/")); a = sys.argv[3:]; i = a.index("--"); progs, rx = a[:i], re.compile(a[i + 1])
C = []
for d in sorted(glob.glob(str(E / "Profiles/*_*[el]"))):
    n = os.path.basename(d)
    if not os.path.isdir(d): continue
    g, z = n.rsplit("_", 1); s = {"small": "s1", "large": "s2"}[z]
    for f in sorted(glob.glob(d + "/setting*.input")): C.append((f"{n}/{os.path.basename(f)[:-6]}", str(E / f"SchedulingGraphs/{g}{s}.dot"), str(E / f"Mappings/{g}_mapping_{z}.txt"), f))
C = [c for c in C if rx.search(c[0])]; C = C[k::m]; seen = {}
if os.path.exists(out):
    for r in csv.reader(open(out)): seen.setdefault((r[0], r[1]), []).append(r)
def T(c, w):
    r = seen.get((c, "cawo")); t = [float(x[4]) / 1000 for x in r if w == "eq" or x[2] == "pressWR-LS"]; return max(1., sum(t))
with open(out, "a", newline="") as h:
    W = csv.writer(h)
    for c in C:
        for p in progs:
            n, _, lim = p.partition("@")
            if (c[0], p) in seen or (c[0], n) in seen and not lim: continue
            t = time.time()
            if n in ("cawo", "base"):
                o = subprocess.run([str(H / "multi_machine_scheduler"), *c[1:], *(["--baseline_only"] if n == "base" else [])], capture_output=True, text=True).stdout.splitlines(); R = [r.split(",") for r in o[o.index(next(x for x in o if x.startswith("Variant,"))) + 1:]]; R = [[c[0], n, r[0], r[7], r[8], r[9], r[3]] for r in R]
            else:
                b, _, kv = n.partition(":"); L = T(c[0], lim) if lim in ("eq", "one") else float(lim); o = subprocess.run([str(H / b), *c[1:], f"{L:.3f}", *filter(None, kv.split(","))], capture_output=True, text=True).stdout.strip().split(","); R = [[c[0], p, "ours", o[3], float(o[6]) * 1000, o[9], *o]] if len(o) > 9 else [[c[0], p, "ERROR", -1, 0, 0, *o]]
            W.writerows(R); h.flush(); seen[c[0], n if not lim else p] = R
