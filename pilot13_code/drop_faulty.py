"""Delete the kernels of the faulty first pilot 13 run (created by this project on 2026-12-25) to free their slots."""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
U = ["HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN", "HIDDEN"]
def go(a): n, r = a; p = subprocess.run([sys.executable, "../99_WORKSPACE_TMP/kaggle_ops/kx.py", str(n), "kernels", "delete", f"{U[n-1]}/p3-pilot13-{r}", "-y"], capture_output=True, text=True, input="yes\n"); return a, p.returncode, (p.stdout + p.stderr).strip()[-110:]
with ThreadPoolExecutor(5) as ex:
    for x in ex.map(go, [(n, r) for n in range(1, 11) for r in ("de", "us")]): print(*x)
