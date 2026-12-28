"""usage (from the Paper 3 folder): make_run.py RUNFOLDER SLUG "what:arg,what:arg". Bundles pilot 10 code with the data files of the pilot 9 bundle and writes pool.py and body.py."""
import sys, tarfile, pathlib
run, slug, work = sys.argv[1:4]; work = [(a, int(b)) for a, b in (x.split(":") for x in work.split(","))]
for r in ("de", "us"):
    d = pathlib.Path(run) / r; d.mkdir(parents=True, exist_ok=True); s = pathlib.Path(f"kaggle_run9/{r}"); src = tarfile.open(s / "q9.tar.xz"); out = tarfile.open(d / "q.tar.xz", "w:xz", preset=9)
    for m in src.getmembers():
        if not m.name.endswith(("p3_pilot9.py", "p3_rivals.py")): out.addfile(m, src.extractfile(m) if m.isfile() else None)
    for f in ("p3_ls.py", "p3_loop10.py", "p3_pilot10.py"): out.add(f"pilot10_code/{f}", f"lite/{r}/{f}")
    out.close(); print(r, (d / "q.tar.xz").stat().st_size)
    t = (s / "pool.py").read_text(encoding="utf-8"); assert t.count("p3-pilot9-") == 1 and t.count("q9.tar.xz") == 1; (d / "pool.py").write_text(t.replace("p3-pilot9-", slug + "-").replace("q9.tar.xz", "q.tar.xz"), encoding="utf-8", newline="\n")
    b = (s / "body.py").read_text(encoding="utf-8")
    for x, y in (("for arg in (0, 1):", f"for what, arg in {work!r}:"), ('"p3_pilot9.py", str(arg)', '"p3_pilot10.py", what, str(arg)'), ("log_{arg}_", "log_{what}_{arg}_"), ("print(arg,", "print(what, arg,"), ("rows9/", "rows/")): assert b.count(x) == 1, x; b = b.replace(x, y)
    compile(b, "b", "exec"); (d / "body.py").write_text(b, encoding="utf-8", newline="\n")
