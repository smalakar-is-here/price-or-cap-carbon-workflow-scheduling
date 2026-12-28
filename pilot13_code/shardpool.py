"""Run given parts of a run folder on other accounts. usage: shardpool.py push|status|pull RUN/REGION part:account [part:account ...]. Output goes to out/aPART as usual."""
import sys, importlib.util, json, pathlib
from concurrent.futures import ThreadPoolExecutor
cmd, folder = sys.argv[1], pathlib.Path(sys.argv[2]).resolve(); W = [tuple(map(int, x.split(":"))) for x in sys.argv[3:]]; sys.argv = ["pool.py", "none"]
src = (folder / "pool.py").read_text(encoding="utf-8").split("\nW = [int(x)")[0]; g = {"__file__": str(folder / "pool.py")}; exec(compile(src, "pool", "exec"), g); H, U, kx, SLUG = g["H"], g["U"], g["kx"], g["SLUG"]
def go(a):
    p, n = a; slug = f"{SLUG}-part{p:02d}"
    if cmd == "push":
        import base64; d = H / f"kernels/p{p:02d}"; d.mkdir(parents=True, exist_ok=True); code = base64.b85encode((H / "q.tar.xz").read_bytes()).decode()
        (d / "kernel-metadata.json").write_text(json.dumps(dict(id=f"{U[n-1]}/{slug}", title=slug, code_file="run.py", language="python", kernel_type="script", is_private=True, enable_gpu=False, enable_tpu=False, enable_internet=True, dataset_sources=[f"{U[n-1]}/{g['DATA']}"] if "DATA" in g else [], competition_sources=[], kernel_sources=[]))); (d / "run.py").write_text(f'CODE = "{code}"\nACCT = {p - 1}\n' + (H / "body.py").read_text(encoding="utf-8"), encoding="utf-8", newline="\n"); return kx(n, "kernels", "push", "-p", str(d))
    if cmd == "status": return kx(n, "kernels", "status", f"{U[n-1]}/{slug}")
    return kx(n, "kernels", "output", f"{U[n-1]}/{slug}", "-p", str(H / f"out/a{p:02d}"), "--file-pattern", r"rows/.*|log_.*|\.log$")
with ThreadPoolExecutor(5) as ex:
    for a, (rc, o) in zip(W, ex.map(go, W)): print(f"part {a[0]} on a{a[1]:02d} rc={rc} {'PUSHED ' if 'successfully pushed' in o and 'session count' not in o else ''}{o[-90:]}")
