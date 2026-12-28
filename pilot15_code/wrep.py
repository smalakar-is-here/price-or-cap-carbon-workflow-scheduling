"""Table for the CWM comparison. usage: wrep.py "GLOB" [WEIGHTS]"""
import csv, glob, sys, collections, re, numpy as np
D = collections.defaultdict(dict)
for f in glob.glob(sys.argv[1]):
    for r in csv.reader(open(f)):
        if len(sys.argv) > 2 and r[1] != sys.argv[2]: continue
        if r[3] == "instance": D[r[0]]["M"] = int(r[4]); D[r[0]]["n"] = int(r[6]); continue
        try: v = int(r[4]); t = float(r[5]); ok = r[6] == "1"
        except (ValueError, IndexError): D[r[0]]["bad"] = r[2:]; continue
        k = "H-CWS" if r[3].startswith("H-CWS") else r[3]
        if k == "H-CWS": x = D[r[0]].get(k); D[r[0]][k] = (min(v, x[0]) if x and v >= 0 else (v if v >= 0 else x[0] if x else 1 << 60), t + (x[1] if x else 0), True) if ok else x or (1 << 60, t, True)
        else: D[r[0]][k] = (v, t, ok)
A = ["HEFT-SL", "CWM", "H-CWS", "HEFT+PriceCut", "PriceCut-free"]; key = lambda c: (int(re.match(r"[a-z]+(\d*)", c).group(1) or 50), c)
for c in sorted(D, key=key): d = D[c]; print(c.ljust(36), f"M={d.get('M')}".ljust(8), " ".join(f"{a}={d[a][0]}{'' if d[a][2] else '!'} ({d[a][1]:.0f}s)" if a in d and d[a][0] < 1 << 59 else f"{a}=-" for a in A), d.get("bad", ""))
for f in ("1.2", "1.5", "2.0", ""):
    C = [c for c in D if c.endswith(f) and "CWM" in D[c] and "PriceCut-free" in D[c]]
    if not C: continue
    q = lambda a, b: np.array([(D[c][a][0] + 1) / (D[c][b][0] + 1) for c in C if a in D[c] and b in D[c]]); s = lambda a, b: f"{a} / {b}: geomean {np.exp(np.log(q(a, b)).mean()):.3f} median {np.median(q(a, b)):.3f} worse {np.mean(q(a, b) > 1):.0%}"
    print(f"D = {f or 'all'} n={len(C)} |", " | ".join(s(a, b) for a, b in (("PriceCut-free", "CWM"), ("PriceCut-free", "H-CWS"), ("CWM", "H-CWS")) if len(q(a, b))))
