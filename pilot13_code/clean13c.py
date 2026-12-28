"""Delete running double copies of p3-pilot13b-us-part01 and p3-pilot13c-us-part01 (own kernels, pushed several times by a fault in runq.py). Kept: 13c on account 10."""
import subprocess, sys, re
from concurrent.futures import ThreadPoolExecutor
U = ["HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN"]
def kx(n, *a): p = subprocess.run([sys.executable, "../99_WORKSPACE_TMP/kaggle_ops/kx.py", str(n), *a], capture_output=True, text=True, input="yes\n"); return p.stdout + p.stderr
def one(a):
    n, k = a; k = f"{U[n-1]}/{k}"; s = re.search(r"KernelWorkerStatus\.(\w+)", kx(n, "kernels", "status", k)); s = s.group(1) if s else "none"
    return n, k, s, kx(n, "kernels", "delete", k, "-y").strip()[-70:] if s in ("RUNNING", "QUEUED") and not (n == 10 and "13c" in k) else "left"
with ThreadPoolExecutor(10) as ex:
    for r in ex.map(one, [(n, f"p3-pilot13{x}-us-part01") for n in range(1, 11) for x in "bc"]): print(*r)
