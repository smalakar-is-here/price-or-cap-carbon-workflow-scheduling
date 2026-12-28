"""Checksums of pulled files against the kernel logs. usage: sha_check.py RUN/REGION ..."""
import sys, glob, re, json, hashlib, os
for r in sys.argv[1:]:
    ok = n = 0
    for d in sorted(glob.glob(r + "/out/a*")):
        t = ""
        for l in glob.glob(d + "/*.log"):
            raw = open(l, encoding="utf-8").read()
            try: t += "".join(x["data"] for x in json.loads(raw))
            except ValueError: t += raw
        sha = dict(re.findall(r"(\S+\.csv\.gz) ([0-9a-f]{64})", t))
        for f in glob.glob(d + "/rows/*.gz"): n += 1; ok += sha.get(os.path.basename(f)) == hashlib.sha256(open(f, "rb").read()).hexdigest()
    print(r, "files", n, "checksums right", ok)
