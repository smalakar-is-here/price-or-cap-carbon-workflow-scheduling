"""CWM comparison on uiu. usage: wrun.py OUT.csv SHARD/OF CASES.txt WEIGHTS key=val ...     a case: GRAPH_CLUSTER/COUNTRY/FACTOR; with cws=1 the CaWoSched program runs on the HEFT-SL schedule too"""
import csv, os, re, subprocess, sys, pathlib
H = pathlib.Path.home() / "CARBONLGMH_P3/p15"; out, sh, cs, wm, *kv = sys.argv[1:]; k, m = map(int, sh.split("/")); C = open(cs).read().split()[k::m]; PY = sys.executable
if any(re.search("atacseq|bacass|eager|methylseq", c) for c in C): assert (H / "FROZEN15.txt").exists(), "test cases before the freeze"
B = str(H / ([x[4:] for x in kv if x.startswith("bin=")] + ["cwmcut"])[0]); kv = [x for x in kv if not x.startswith("bin=")]; tag = " ".join([os.path.basename(B), *kv])
with open(out, "a", newline="") as h:
    W = csv.writer(h)
    for c in C:
        g, co, f = c.split("/"); g, z = g.rsplit("_", 1); d = f"/tmp/p15c_{os.getpid()}"; gen = lambda T: subprocess.run([PY, str(H / "gen_cwm.py"), str(H / "experiments"), d, g, z, co, str(T), wm], check=True); gen(100000); A = [B, d + "/dag.dot", d + "/cluster.json", z, d + "/profile.json"]
        M = int(subprocess.run([*A, "1", "1", "makespan=1"], capture_output=True, text=True).stdout); gen(2 * M + 1); o = subprocess.run([*A, f, "60", f"dump={d}", *kv], capture_output=True, text=True).stdout; W.writerows([c, wm, tag, *l.split(",")] for l in o.strip().splitlines())
        if "cws=1" in kv:
            L = subprocess.run([str(H / "multi_machine_scheduler"), d + "/g.dot", d + "/m.txt", d + "/s.input"], capture_output=True, text=True).stdout.splitlines(); n = next((n for n, x in enumerate(L) if x.startswith("Variant,")), None); W.writerows([c, wm, tag, "H-CWS " + r[0], r[7], float(r[8]) / 1000, r[9]] for r in (x.split(",") for x in (L[n + 1:] if n is not None else [])))
        h.flush()
