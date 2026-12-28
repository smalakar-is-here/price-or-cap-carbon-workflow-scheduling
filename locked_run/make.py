"""Bundle for the locked test: frozen 9b bundle + frozen programs + test_ci.npz. Run from the Paper 3 folder."""
import tarfile, hashlib, pathlib
o = pathlib.Path("locked_run/bundle.bin"); src = tarfile.open("kaggle_run9b/us/q9b.tar.xz"); out = tarfile.open(o, "w:xz", preset=6)
for m in src.getmembers(): out.addfile(m, src.extractfile(m) if m.isfile() else None)
for f in ("pilot7_code/p3_pilot7.py", "locked_code/p3_locked.py", "locked_code/p3_price.py", "locked_data/test_ci.npz"): out.add(f, "lite/us/" + pathlib.Path(f).name)
out.close(); print(o.stat().st_size, hashlib.sha256(o.read_bytes()).hexdigest())
