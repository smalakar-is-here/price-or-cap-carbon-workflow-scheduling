"""Check the locked-test rows without looking at any result: checksums from the kernel log, number of jobs, equality with the uiu sample. Prints counts and equality only.
usage (from the Paper 3 folder): python locked_run/check_rows.py"""
import glob, hashlib, io, json, os, re, tarfile, numpy as np, pandas as pd
bad = 0; T = {}; nP = 0
for n in range(1, 11):
    d = f"locked_run/out/a{n:02d}"; L = glob.glob(d + "/*.log"); F = glob.glob(d + "/rows/*")
    if not L: print(f"a{n:02d}: not here yet"); continue
    raw = open(L[0], encoding="utf-8").read()
    try: txt = "".join(x["data"] for x in json.loads(raw))
    except ValueError: txt = raw
    sha = dict(re.findall(r"(\S+\.(?:csv\.gz|tar)) (?:\d+ )?([0-9a-f]{64})", txt)); ok = [sha.get(os.path.basename(f)) == hashlib.sha256(open(f, "rb").read()).hexdigest() for f in F]
    codes = re.findall(r"T exit code (\d+)", txt), re.findall(r"P exit codes \[([^\]]*)\]", txt); j = int(re.search(r"T jobs here (\d+)", txt).group(1)); t = tarfile.open(d + f"/rows/T_a{n:02d}.tar"); m = [x for x in t.getmembers() if x.isfile()]
    for x in m: T[os.path.basename(x.name)] = t.extractfile(x).read()
    nP += len(F) - 1; good = all(ok) and len(F) == 5 and len(m) == j and codes == (["0"], ["0, 0, 0, 0"]); bad += not good; print(f"a{n:02d}: files {len(F)}, checksums right {sum(ok)}, exit codes {codes}, jobs {len(m)} of {j}: {'OK' if good else 'PROBLEM'}")
s = tarfile.open("locked_run/uiu_check/sampleT.tar"); same = diff = miss = picks = 0; worst = 0.
for x in s.getmembers():
    n = os.path.basename(x.name)
    if not n.endswith(".csv.gz"): continue
    if n not in T: miss += 1; continue
    a, b = (pd.read_csv(io.BytesIO(y), compression="gzip") for y in (s.extractfile(x).read(), T[n])); c = [k for k in a.columns if k not in ("sec", "job_s", "pick", "info")]; assert list(a.columns) == list(b.columns) and len(a) == len(b); k = a[c].select_dtypes("number").columns; o = [q for q in c if q not in k]
    u, v = a[k].astype(float).values, b[k].astype(float).values; e = np.nanmax(np.abs(u - v) / np.maximum(np.abs(u), 1e-9)); worst = max(worst, e); picks += int((a.pick.fillna(-1) != b.pick.fillna(-1)).sum()); eq = a[o].astype(str).equals(b[o].astype(str)) and (a[k].isna().values == b[k].isna().values).all() and e < 1e-9; same += eq; diff += not eq
print(f"Part T jobs here {len(T)} of 3857, Part P files {nP} of 40 | uiu sample: {same} jobs equal within 1e-9 (relative), {diff} different, largest relative difference {worst:.2g}, rows with another plan number of the same outcome {picks}, {miss} not here yet | problems {bad}")
