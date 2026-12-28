"""usage: pool.py push|status|pull"""
import base64, json, pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
H = pathlib.Path(__file__).resolve().parent; KX = H.parents[2] / "99_WORKSPACE_TMP/kaggle_ops/kx.py"; SLUG = "p3-locked-o"
U = ["HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN"]
def kx(n, *a): p = subprocess.run([sys.executable, str(KX), str(n), *a], capture_output=True, text=True); return p.returncode, (p.stdout + p.stderr).strip()
def push(n):
    d = H / f"kernels/a{n:02d}"; d.mkdir(parents=True, exist_ok=True); code = base64.b85encode((H / "q.tar.xz").read_bytes()).decode(); assert "'" not in code and "\\" not in code and '"' not in code
    (d / "kernel-metadata.json").write_text(json.dumps(dict(id=f"{U[n-1]}/{SLUG}", title=SLUG, code_file="run.py", language="python", kernel_type="script", is_private=True, enable_gpu=False, enable_tpu=False, enable_internet=True, dataset_sources=[], competition_sources=[], kernel_sources=[])))
    (d / "run.py").write_text(f'CODE = "{code}"\nACCT = {n - 1}\n' + (H / "body.py").read_text(encoding="utf-8"), encoding="utf-8", newline="\n"); return kx(n, "kernels", "push", "-p", str(d))
def status(n): return kx(n, "kernels", "status", f"{U[n-1]}/{SLUG}")
def pull(n): return kx(n, "kernels", "output", f"{U[n-1]}/{SLUG}", "-p", str(H / f"out/a{n:02d}"), "--file-pattern", r"rows/.*|log_.*|\.log$")
DATA = "p3-locked-bundle"
W = [int(x) for x in sys.argv[2:]] or range(1, 11)
with ThreadPoolExecutor(5) as ex:
    for n, (rc, o) in zip(W, ex.map({"push": push, "status": status, "pull": pull}[sys.argv[1]], W)): print(f"a{n:02d} rc={rc} {o[-170:]}")
