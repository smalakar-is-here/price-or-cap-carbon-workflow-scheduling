import tarfile, subprocess, sys, os, time, hashlib, glob, shutil
t0 = time.time(); os.chdir("/kaggle/working"); b = glob.glob("/kaggle/input/**/bundle.bin", recursive=True); assert len(b) == 1, b; assert hashlib.sha256(open(b[0], "rb").read()).hexdigest() == SHA; tarfile.open(b[0], mode="r:xz").extractall("src")
try: import numba
except ImportError: subprocess.run([sys.executable, "-m", "pip", "install", "-q", "numba"], check=True)
import numba, numpy, pandas, scipy; print("numba", numba.__version__, "numpy", numpy.__version__, "pandas", pandas.__version__, "cpus", os.cpu_count(), flush=True)
os.chdir("src/lite/us"); sys.path.insert(0, "."); import p3_locked as L
X, WK, T = L.setup("T"); s = [len(d["topo"]) for d in X["wf"]]; Q = sorted([(i, w) for w in range(len(WK)) for i in range(len(s))], key=lambda a: -s[a[0]]); os.makedirs("t"); skip = [f"t/wf{i:02d}_s{w:03d}.csv.gz" for n, (i, w) in enumerate(Q) if n % 10 != ACCT]
for f in skip: open(f, "w").close()                    # the frozen program skips jobs whose file exists; these belong to the other kernels
print("T jobs here", len(Q) - len(skip), "of", len(Q), flush=True)
print("T exit code", subprocess.run([sys.executable, "p3_locked.py", "T", "t", "4"], stdout=open("/kaggle/working/log_T.txt", "w"), stderr=subprocess.STDOUT).returncode, round(time.time() - t0), "s", flush=True)
for f in skip: assert os.path.getsize(f) == 0; os.remove(f)
os.makedirs("/kaggle/working/rows", exist_ok=True); r = f"/kaggle/working/rows/T_a{ACCT + 1:02d}.tar"; f = sorted(glob.glob("t/*.csv.gz")); z = tarfile.open(r, "w"); [z.add(x) for x in f]; z.close(); print(os.path.basename(r), len(f), hashlib.sha256(open(r, "rb").read()).hexdigest(), flush=True)
P = [subprocess.Popen([sys.executable, "p3_price.py", "test", "0"], env={**os.environ, "SHARD": f"{4 * ACCT + j}/40"}, stdout=open(f"/kaggle/working/log_P_{4 * ACCT + j}.txt", "w"), stderr=subprocess.STDOUT) for j in range(4)]
print("P exit codes", [q.wait() for q in P], round(time.time() - t0), "s", flush=True)
for f in sorted(glob.glob("rows/*.gz")): n = os.path.basename(f); shutil.copy(f, "/kaggle/working/rows/" + n); print(n, hashlib.sha256(open(f, "rb").read()).hexdigest(), flush=True)
os.chdir("/kaggle/working"); shutil.rmtree("src")
