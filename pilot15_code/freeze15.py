"""Freezes pilot 15: writes FROZEN15.txt with the SHA-256 of every file that decides a result. Refuses to overwrite. kag15.py make refuses test cases while the file does not exist.
usage: freeze15.py [check]      check: compares the files with the frozen sums"""
import datetime, hashlib, pathlib, sys
P = pathlib.Path(__file__).resolve().parent; F = ["pricecut.cpp", "pricecut.hpp", "cut.hpp", "cwmcut.cpp", "gen_cwm.py", "cwm_spec.csv", "cwm_ci.npz", "check15.py", "ours.cpp", "kag15.py", "jobs15.py", "score15.py", "score_cwm.py", "merge15.py", "CaWoSched_dfc8e49.tar.gz", "CWM_50e9ef5.tar.gz"]
sha = lambda f: hashlib.sha256((P / f).read_bytes()).hexdigest(); Z = P / "FROZEN15.txt"
if sys.argv[1:] == ["check"]:
    bad = [l.split()[1] for l in Z.read_text().splitlines()[1:] if sha(l.split()[1]) != l.split()[0]]; print("changed since the freeze:", bad or "nothing")
else:
    assert not Z.exists(), "already frozen"; Z.write_text(f"frozen {datetime.datetime.now():%Y-%m-%d %H:%M:%S}\n" + "".join(f"{sha(f)}  {f}\n" for f in F)); print(Z.read_text())
