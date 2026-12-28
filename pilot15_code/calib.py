"""Calibration of the rebuilt CWM instances: mean cost of the published baseline HEFT-SL per task on development workflows, for several weight factors K (setting sK). The CWM paper (Fig. 8) reports a mean of 61,714,256.68 over its instances.
usage: calib.py OUT.csv SHARD/OF K,K,.. SIZE,SIZE,..      runs HEFT-SL only, no other method"""
import csv, os, subprocess, sys, pathlib
H = pathlib.Path.home() / "CARBONLGMH_P3/p15"; out, sh, ks, ns = sys.argv[1:]; a, b = map(int, sh.split("/")); d = f"/tmp/p15k_{os.getpid()}"
J = [(n, k, z, c) for n in ns.split(",") for k in ks.split(",") for z in ("small", "large") for c in ("germany", "california")][a::b]
def run(z, T, g, c, k, *x): subprocess.run([sys.executable, str(H / "gen_cwm.py"), str(H / "experiments"), d, g, z, c, str(T), "s" + k], check=True); return subprocess.run([str(H / "cwmcut"), d + "/dag.dot", d + "/cluster.json", z, d + "/profile.json", "1", "1", *x], capture_output=True, text=True).stdout.strip()
with open(out, "a", newline="") as h:
    for n, k, z, c in J: g = "chipseq" + n; M = int(run(z, 200000, g, c, k, "makespan=1")); h.write(f"{n},{k},{z},{c},{run(z, 2 * M + 1, g, c, k, 'heft=1')}\n"); h.flush()
