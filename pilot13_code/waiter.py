"""Wait until all parts of the given run folders have output, pull them, stop. usage: waiter.py HOURS RUN/REGION:parts ... (parts: comma list pushed by pool.py; others are read from RUN/parts.json)"""
import subprocess, sys, time, json, pathlib, re
T = time.time() + 3600 * float(sys.argv[1]); left = {}; py = sys.executable
for x in sys.argv[2:]:
    f, p = x.rsplit(":", 1)
    for q in p.split(","): left[f, int(q)] = None
def parts(f): j = pathlib.Path(f).parent / "parts.json"; return {int(k.split(":")[1]): v for k, v in json.loads(j.read_text()).items() if k.split(":")[0] == pathlib.Path(f).name} if j.exists() else {}
while left and time.time() < T:
    for (f, q) in list(left):
        w = parts(f).get(q); cmd = lambda c: ([py, "pilot13_code/shardpool.py", c, f, f"{q}:{w}"] if w else [py, f"{f}/pool.py", c, str(q)]); o = subprocess.run(cmd("status"), capture_output=True, text=True).stdout
        m = re.search(r"KernelWorkerStatus\.(\w+)", o); s = m.group(1) if m else "?"
        if s in ("COMPLETE", "ERROR") or (s.startswith("CANCEL") and w): subprocess.run(cmd("pull"), capture_output=True, text=True); n = len(list(pathlib.Path(f).glob(f"out/a{q:02d}/rows/*"))); print(time.strftime("%H:%M"), f, q, s, "files", n, flush=True); del left[f, q]
    if left: time.sleep(60)
print("ALL FINISHED" if not left else f"STILL OPEN {list(left)}", flush=True)
