"""usage (from the Paper 3 folder): make_run13.py RUNFOLDER SLUG SCRIPT "arguments" ACCOUNTS. Development data only: no test file is bundled."""
import sys, tarfile, pathlib
run, slug, script, args, na = sys.argv[1:6]; na = int(na)
for r in ("de", "us"):
    d = pathlib.Path(run) / r; d.mkdir(parents=True, exist_ok=True); s = pathlib.Path(f"kaggle_run11c/{r}"); src = tarfile.open(s / "q.tar.xz"); out = tarfile.open(d / "q.tar.xz", "w:xz", preset=9)
    for m in src.getmembers(): out.addfile(m, src.extractfile(m) if m.isfile() else None)
    for f in ("pilot10_code/p3_ls.py", *map(str, sorted([*pathlib.Path("pilot13_code").glob("p3_*.py"), *pathlib.Path("pilot14_code").glob("p3_*.py")]))): out.add(f, f"lite/{r}/{pathlib.Path(f).name}")
    out.close(); print(r, (d / "q.tar.xz").stat().st_size); old = f"p3-pilot11c-{r}"
    t = (s / "pool.py").read_text(encoding="utf-8"); assert t.count(old) == 1; (d / "pool.py").write_text(t.replace(old, f"{slug}-{r}"), encoding="utf-8", newline="\n")
    (d / "body.py").write_text(f'''import base64, io, tarfile, subprocess, sys, os, time, hashlib, glob, shutil
t0 = time.time(); os.chdir("/kaggle/working"); tarfile.open(fileobj=io.BytesIO(base64.b85decode(CODE)), mode="r:xz").extractall("src")
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-deps", "--target", "/tmp/ort", "ortools==9.15.6755"], check=True)
for m in ("numba", "absl", "immutabledict"):
    try: __import__(m)
    except ImportError: subprocess.run([sys.executable, "-m", "pip", "install", "-q", {{"absl": "absl-py"}}.get(m, m)], check=True)
import numba, numpy, pandas, scipy; print("numba", numba.__version__, "numpy", numpy.__version__, "pandas", pandas.__version__, "cpus", os.cpu_count(), flush=True)
os.chdir("src/lite/{r}")
P = [subprocess.Popen([sys.executable, "{script}", *{args.split()!r}], env={{**os.environ, "SHARD": f"{{4 * ACCT + j}}/{4 * na}", "PYTHONPATH": "/tmp/ort"}}, stdout=open(f"/kaggle/working/log_{{4 * ACCT + j}}.txt", "w"), stderr=subprocess.STDOUT) for j in range(4)]
print("exit codes", [q.wait() for q in P], round(time.time() - t0), "s", flush=True)
os.makedirs("/kaggle/working/rows", exist_ok=True)
for f in sorted(glob.glob("rows1[34]/*.gz")): n = os.path.basename(f); shutil.copy(f, "/kaggle/working/rows/" + n); print(n, hashlib.sha256(open(f, "rb").read()).hexdigest(), flush=True)
os.chdir("/kaggle/working"); shutil.rmtree("src")
''', encoding="utf-8", newline="\n"); compile((d / "body.py").read_text(encoding="utf-8"), "b", "exec")
