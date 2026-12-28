"""usage: pool.py data|datastatus|push|status|pull [accounts]"""
import json, pathlib, subprocess, sys, shutil, hashlib
from concurrent.futures import ThreadPoolExecutor
H = pathlib.Path(__file__).resolve().parent; KX = H.parents[1] / "99_WORKSPACE_TMP/kaggle_ops/kx.py"; SLUG = "p3-locked-run"; DATA = "p3-locked-bundle"; SHA = hashlib.sha256((H / "bundle.bin").read_bytes()).hexdigest()
U = ["HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN"]
def kx(n, *a): p = subprocess.run([sys.executable, str(KX), str(n), *a], capture_output=True, text=True); return p.returncode, (p.stdout + p.stderr).strip()
def data(n):
    d = H / f"data/a{n:02d}"; d.mkdir(parents=True, exist_ok=True); shutil.copy(H / "bundle.bin", d); (d / "dataset-metadata.json").write_text(json.dumps(dict(title=DATA, id=f"{U[n-1]}/{DATA}", licenses=[dict(name="other")]))); r = kx(n, "datasets", "create", "-p", str(d)); (d / "bundle.bin").unlink(); return r
def datastatus(n): return kx(n, "datasets", "status", f"{U[n-1]}/{DATA}")
def push(n):
    d = H / f"kernels/a{n:02d}"; d.mkdir(parents=True, exist_ok=True)
    (d / "kernel-metadata.json").write_text(json.dumps(dict(id=f"{U[n-1]}/{SLUG}", title=SLUG, code_file="run.py", language="python", kernel_type="script", is_private=True, enable_gpu=False, enable_tpu=False, enable_internet=True, dataset_sources=[f"{U[n-1]}/{DATA}"], competition_sources=[], kernel_sources=[])))
    (d / "run.py").write_text(f'ACCT = {n - 1}\nSHA = "{SHA}"\n' + (H / "body.py").read_text(encoding="utf-8"), encoding="utf-8", newline="\n"); return kx(n, "kernels", "push", "-p", str(d))
def status(n): return kx(n, "kernels", "status", f"{U[n-1]}/{SLUG}")
def pull(n): return kx(n, "kernels", "output", f"{U[n-1]}/{SLUG}", "-p", str(H / f"out/a{n:02d}"), "--file-pattern", r"rows/.*|log_.*|\.log$")
W = [int(x) for x in sys.argv[2:]] or range(1, 11)
with ThreadPoolExecutor(5) as ex:
    for n, (rc, o) in zip(W, ex.map(globals()[sys.argv[1]], W)): print(f"a{n:02d} rc={rc} {o[-200:]}")
