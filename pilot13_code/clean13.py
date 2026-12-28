"""List (and with 'delete' remove) kernels of pilot 13 made by this project under old or double names: p3-pilot13-*, p3-pilot13b-*, p3-pilot13c-*. Kept: names given as ACCOUNT:NAME. Nothing else is touched."""
import subprocess, sys, re
from concurrent.futures import ThreadPoolExecutor
keep = set(sys.argv[2:]); act = sys.argv[1]
def kx(n, *a): p = subprocess.run([sys.executable, "../99_WORKSPACE_TMP/kaggle_ops/kx.py", str(n), *a], capture_output=True, text=True, input="yes\n"); return p.stdout + p.stderr
def ls(n): return [(n, k) for k in sorted(set(re.findall(r"\S+/p3-pilot13[bc]?-(?:de|us)\S*", kx(n, "kernels", "list", "--mine", "--search", "p3-pilot13", "--page-size", "50"))))]
def one(a):
    n, k = a; s = re.search(r"KernelWorkerStatus\.(\w+)", kx(n, "kernels", "status", k)); s = s.group(1) if s else "?"; m = f"{n}:{k.split('/')[1]}" in keep
    return n, k, s, "kept" if m or act != "delete" else kx(n, "kernels", "delete", k, "-y").strip()[-60:]
with ThreadPoolExecutor(10) as ex: L = [x for y in ex.map(ls, range(1, 11)) for x in y]; R = list(ex.map(one, L))
for r in R: print(*r)
