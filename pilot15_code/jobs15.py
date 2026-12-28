"""Job lists for kag15.py. usage: jobs15.py OUT.csv REGEX SECONDS PROGRAM...   [half] keeps every second case; programs 'cawo' and 'pair' get an estimated time from the task count.
       jobs15.py OUT.csv REGEX 60 cwm SETTING      the CWM cases: two clusters, two countries, three deadlines for every workflow; times estimated from development runs"""
import csv, re, sys, tarfile, pathlib
P = pathlib.Path(__file__).resolve().parent; C = sorted({m.group(1) for n in tarfile.open(P / "CaWoSched_dfc8e49.tar.gz").getnames() if (m := re.search(r"Profiles/([a-z]+\d*_(?:small|large)/setting.*)\.input$", n))})
def key(c): m = re.match(r"([a-z]+)(\d*)_(small|large)/setting(\d)_\w+?_(\d+)_(\d+)_(\d+)_\d_(\d)$", c); return m.group(1), int(m.group(2) or 50), m.group(3), int(m.group(4)), int(m.group(5)), int(m.group(6)), m.group(8)
if __name__ == "__main__":
    if sys.argv[4] == "cwm":
        G = sorted({(re.match(r"[a-z]+\d*", c)[0], key(c)[1]) for c in C if re.search(sys.argv[2], c)}); J = [[f"{g}_{z}/{y}/{f}", f"cwm{sys.argv[5]}:eq=60/variant=local-search/cws=1/do=heft+free", 60, round(140 + (.3 if z == "large" else .035) * n + 1400 * (n / 15000) ** 1.9)] for g, n in G for z in ("small", "large") for y in ("germany", "california") for f in ("1.2", "1.5", "2.0")]
        csv.writer(open(sys.argv[1], "w", newline="")).writerows(J); print(len(G), "workflows,", len(J), "jobs, hours", round(sum(j[3] for j in J) / 3600, 1)); sys.exit()
    out, rx, lim = sys.argv[1:4]; pr = [a for a in sys.argv[4:] if a != "half"]; S = [c for c in C if re.search(rx, c)]
    if "half" in sys.argv:
        T = {}; [T.setdefault((key(c)[1], key(c)[2]), set()).add(key(c)[5]) for c in S]; Z = sorted({key(c)[1] for c in S}); S = [c for c in S if (Z.index(key(c)[1]) + sorted(T[key(c)[1], key(c)[2]]).index(key(c)[5]) + (key(c)[2] == "large")) % 2 == 0]
    J = []
    for c in S:
        t = max(2, 220 * (key(c)[1] / 4000) ** 1.9)
        for p in pr: J.append([c, p, lim, round(t if p == "cawo" else t + 2.2 * min(t, float(lim)) + 122 if p.startswith("pair") else float(lim) + 2, 1)])
    csv.writer(open(out, "w", newline="")).writerows(J); print(len(C), "cases in all,", len(S), "chosen,", len(J), "jobs, hours", round(sum(j[3] for j in J) / 3600, 1))
