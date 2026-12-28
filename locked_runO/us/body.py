import base64, io, tarfile, subprocess, sys, os, time, hashlib, glob, shutil
t0 = time.time(); os.chdir("/kaggle/working"); b = glob.glob("/kaggle/input/**/bundle.bin", recursive=True); assert len(b) == 1, b; assert hashlib.sha256(open(b[0], "rb").read()).hexdigest() == "c0a071194e2cd78a390f1b9ab4859f141fea0cc7a471631948d2b5dab142708e"; tarfile.open(b[0], mode="r:xz").extractall("src"); tarfile.open(fileobj=io.BytesIO(base64.b85decode(CODE)), mode="r:xz").extractall("src")
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-deps", "--target", "/tmp/ort", "ortools==9.15.6755"], check=True)
for m in ("numba", "absl", "immutabledict"):
    try: __import__(m)
    except ImportError: subprocess.run([sys.executable, "-m", "pip", "install", "-q", {"absl": "absl-py"}.get(m, m)], check=True)
import numba, numpy, pandas, scipy; print("numba", numba.__version__, "numpy", numpy.__version__, "pandas", pandas.__version__, "cpus", os.cpu_count(), flush=True)
os.chdir("src/lite/us")
P = [subprocess.Popen([sys.executable, "p3_err14b.py", *['test', '0', '1']], env={**os.environ, "SHARD": f"{4 * ACCT + j}/24", "PYTHONPATH": "/tmp/ort"}, stdout=open(f"/kaggle/working/log_{4 * ACCT + j}.txt", "w"), stderr=subprocess.STDOUT) for j in range(4)]
print("exit codes", [q.wait() for q in P], round(time.time() - t0), "s", flush=True)
os.makedirs("/kaggle/working/rows", exist_ok=True)
for f in sorted(glob.glob("rows1[34]/*.gz")): n = os.path.basename(f); shutil.copy(f, "/kaggle/working/rows/" + n); print(n, hashlib.sha256(open(f, "rb").read()).hexdigest(), flush=True)
os.chdir("/kaggle/working"); shutil.rmtree("src")
