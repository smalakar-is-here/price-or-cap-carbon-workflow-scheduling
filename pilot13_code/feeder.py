"""Push the given parts to whichever account has a free slot, then wait until every part of both regions is finished. usage: feeder.py RUN region:part ..."""
import subprocess, sys, time, json, pathlib
RUN = sys.argv[1]; todo = [x.split(":") for x in sys.argv[2:]]; where = {}; f = pathlib.Path(RUN) / "parts.json"; where = json.loads(f.read_text()) if f.exists() else {}; n = 0; t0 = time.time()
go = lambda *a: subprocess.run([sys.executable, "pilot13_code/shardpool.py", *a], capture_output=True, text=True).stdout
while todo and time.time() - t0 < 6 * 3600:
    for q in list(todo):
        for _ in range(3):
            n = n % 10 + 1; o = go("push", f"{RUN}/{q[0]}", f"{q[1]}:{n}")
            if "successfully pushed" in o: where[f"{q[0]}:{q[1]}"] = n; f.write_text(json.dumps(where)); todo.remove(q); print("pushed", q, "on account", n, flush=True); break
    if todo: time.sleep(90)
print("ALL PUSHED" if not todo else f"NOT PUSHED {todo}", round(time.time() - t0), "s", flush=True)
