"""All frozen files unchanged? The plan may only have grown by Parts E, O and X: without them, and without the outcome added after scoring, it must have its first checksum."""
import hashlib, glob, os, sys
h = lambda b: hashlib.sha256(b).hexdigest(); bad = n = 0
for f in sorted(glob.glob("locked_code/SHA256_FROZEN_*.txt")):
    if f.endswith("_first.txt"): continue
    for l in open(f, encoding="utf-8"):
        want, p = l.split(maxsplit=1); p = p.strip().lstrip("*"); q = p if os.path.exists(p) else "locked_code/" + p; b = open(q, "rb").read()
        if p == "LOCKED_TEST_PLAN.md": s = b.decode("utf-8").replace("\r\n", "\n"); s = s.split("\n\n# Outcome (scored once")[0] + ("\n" if "\n\n# Outcome (scored once" in s else ""); b = (s[:s.index("## Part E:")] + s[s.index("**Always reported, whatever the result:**"):]).encode("utf-8")
        ok = h(b) == want; bad += not ok; n += 1
        if not ok: print("CHANGED:", p, "listed in", f)
print(f"{n} frozen files checked, {bad} changed"); sys.exit(bad > 0)
