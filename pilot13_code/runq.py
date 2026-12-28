"""Push parts to any Kaggle account with a free slot, wait, pull, report. usage: runq.py HOURS FILES_PER_PART RUN/REGION:1,2,.. ...   State: runq_state.json in the run folder."""
import subprocess, sys, time, json, pathlib, re
from concurrent.futures import ThreadPoolExecutor
T = time.time() + 3600 * float(sys.argv[1]); need = int(sys.argv[2]); Q = [(f, int(p)) for x in sys.argv[3:] for f, ps in [x.rsplit(":", 1)] for p in ps.split(",")]; run = {}; done = []; full = {}; py = sys.executable
st = pathlib.Path(Q[0][0]).parent / "runq_state.json"; say = lambda *a: print(time.strftime("%H:%M"), *a, flush=True)
if st.exists(): run = {tuple(json.loads(k)): v for k, v in json.loads(st.read_text()).items()}; run = {k: v for k, v in run.items() if k in Q}; Q = [q for q in Q if q not in run]
sh = lambda c, f, p, n: subprocess.run([py, "pilot13_code/shardpool.py", c, f, f"{p}:{n}"], capture_output=True, text=True).stdout
def save(): st.write_text(json.dumps({json.dumps(k): v for k, v in run.items()}))
def poll(k): m = re.search(r"KernelWorkerStatus\.(\w+)", sh("status", *k, run[k])); return k, m.group(1) if m else "?"
while (Q or run) and time.time() < T:
    acc = sorted(range(1, 11), key=lambda n: (full.get(n, 0) > time.time(), sum(v == n for v in run.values())))
    for n in acc:
        if not Q or full.get(n, 0) > time.time(): continue
        o = sh("push", *Q[0], n)
        if "PUSHED " in o: run[Q.pop(0)] = n; save()
        else: full[n] = time.time() + 75; say("no slot", n, o.strip()[-90:]) if n not in full else None
    with ThreadPoolExecutor(5) as ex: S = list(ex.map(poll, list(run)))
    for k, s in S:
        if s in ("COMPLETE", "ERROR") or s.startswith("CANCEL"):
            if s.startswith("CANCEL"): Q.append(k); run.pop(k); save(); say("cancelled, queued again", *k); continue
            sh("pull", *k, run[k]); c = len(list(pathlib.Path(k[0]).glob(f"out/a{k[1]:02d}/rows/*"))); say(*k, s, "files", c, "" if c == need else "INCOMPLETE"); done.append((k, c)); run.pop(k); save()
    if len(sys.argv) and int(time.time()) % 600 < 45: say("waiting", len(Q), "running", len(run), "done", len(done))
    time.sleep(20 if any(full.get(n, 0) <= time.time() for n in range(1, 11)) and Q else 45)
say("ALL FINISHED" if not Q and not run else f"TIME LIMIT, open {Q} {list(run)}", "incomplete:", [k for k, c in done if c != need])
