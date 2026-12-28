"""Later parts of the locked test (Part E, Part X) on Kaggle. Test data come from the private dataset p3-locked-bundle; only programs are packed here.
usage (from the Paper 3 folder): locked_run/make_test.py RUNFOLDER SLUG SCRIPT "arguments" NPARTS. Then runq.py HOURS 4 RUNFOLDER/us:1,2,..."""
import sys, tarfile, pathlib, hashlib
run, slug, script, args, na = sys.argv[1:6]; na = int(na); d = pathlib.Path(run) / "us"; d.mkdir(parents=True, exist_ok=True); SHA = hashlib.sha256(pathlib.Path("locked_run/bundle.bin").read_bytes()).hexdigest()
with tarfile.open(d / "q.tar.xz", "w:xz", preset=9) as out:
    for f in ("pilot10_code/p3_ls.py", *map(str, sorted([*pathlib.Path("pilot13_code").glob("p3_*.py"), *pathlib.Path("pilot14_code").glob("p3_*.py")]))): out.add(f, f"lite/us/{pathlib.Path(f).name}")
t = pathlib.Path("kaggle_run11c/us/pool.py").read_text(encoding="utf-8"); old = "p3-pilot11c-us"; assert t.count(old) == 1; (d / "pool.py").write_text(t.replace(old, slug).replace("\nW = [int(x)", '\nDATA = "p3-locked-bundle"\nW = [int(x)', 1), encoding="utf-8", newline="\n"); assert 'DATA = "p3-locked-bundle"' in (d / "pool.py").read_text(encoding="utf-8")
(d / "body.py").write_text(f'''import base64, io, tarfile, subprocess, sys, os, time, hashlib, glob, shutil
t0 = time.time(); os.chdir("/kaggle/working"); b = glob.glob("/kaggle/input/**/bundle.bin", recursive=True); assert len(b) == 1, b; assert hashlib.sha256(open(b[0], "rb").read()).hexdigest() == "{SHA}"; tarfile.open(b[0], mode="r:xz").extractall("src"); tarfile.open(fileobj=io.BytesIO(base64.b85decode(CODE)), mode="r:xz").extractall("src")
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-deps", "--target", "/tmp/ort", "ortools==9.15.6755"], check=True)
for m in ("numba", "absl", "immutabledict"):
    try: __import__(m)
    except ImportError: subprocess.run([sys.executable, "-m", "pip", "install", "-q", {{"absl": "absl-py"}}.get(m, m)], check=True)
import numba, numpy, pandas, scipy; print("numba", numba.__version__, "numpy", numpy.__version__, "pandas", pandas.__version__, "cpus", os.cpu_count(), flush=True)
os.chdir("src/lite/us")
P = [subprocess.Popen([sys.executable, "{script}", *{args.split()!r}], env={{**os.environ, "SHARD": f"{{4 * ACCT + j}}/{4 * na}", "PYTHONPATH": "/tmp/ort"}}, stdout=open(f"/kaggle/working/log_{{4 * ACCT + j}}.txt", "w"), stderr=subprocess.STDOUT) for j in range(4)]
print("exit codes", [q.wait() for q in P], round(time.time() - t0), "s", flush=True)
os.makedirs("/kaggle/working/rows", exist_ok=True)
for f in sorted(glob.glob("rows1[34]/*.gz")): n = os.path.basename(f); shutil.copy(f, "/kaggle/working/rows/" + n); print(n, hashlib.sha256(open(f, "rb").read()).hexdigest(), flush=True)
os.chdir("/kaggle/working"); shutil.rmtree("src")
''', encoding="utf-8", newline="\n"); compile((d / "body.py").read_text(encoding="utf-8"), "b", "exec"); print(run, script, args, na, "parts,", (d / "q.tar.xz").stat().st_size, "bytes")
