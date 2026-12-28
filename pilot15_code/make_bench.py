"""Writes paper3_draft/tab_bench.tex and paper3_draft/num15.tex from the score files, so that no number of the benchmark section is typed by hand.
usage: make_bench.py SCORE15.json SCORE_CWM.json OUT_DIR T15.csv [C15.csv]        the rows of T15 are only read for the split of the proven cases into cost zero and cost above zero, those of C15 for mean costs beside the numbers of the CWM paper and for the time limits"""
import collections, csv, json, pathlib, sys
A, B = (json.load(open(f)) for f in sys.argv[1:3]); O = pathlib.Path(sys.argv[3]); m, g, c, c1, ab = A["main"], A["groups"], B["s7"], B.get("s1"), A.get("with_cuts_over_search")
r = lambda x, k=2: f"{x:.{k}f}"; p = lambda x, k=0: f"{100 * x:.{k}f}"; iv = lambda a: f"{r(a['geomean'])} [{r(a['lo'])}, {r(a['hi'])}]"
def row(n, a, pr=None): return f"{n} & {format(a['cases'], ',').replace(',', '{,}')} & {iv(a)} & {'' if a.get('positive_median') is None else r(a['positive_median'])} & {r(a['sum_ratio'])} & {p(a['better'])} & {p(a['equal'])} & {p(a['worse'], 1)} & {'' if pr is None else p(pr)} \\\\"
DL = [row(f"\\quad deadline $\\times${d}", g[f"deadline {k}"], g[f"deadline {k}"]["proven"]) for k, d in ((1, "1"), (2, "1.5"), (3, "2"), (4, "3")) if f"deadline {k}" in g]
L = [r"\multicolumn{9}{@{}l}{\emph{Machines fixed, against the best of eight CaWoSched variants}}\\", row("Equal time (1 to 60 s)", m["ours@pair"], m["ours@pair"]["proven"]), *DL, row("120 s", m["ours@120"], m["ours@120"]["proven"]), row(r"Against \texttt{pressWR-LS} alone, its time", m["ours@one"], m["ours@one"]["proven"])]
L += [r"\midrule", r"\multicolumn{9}{@{}l}{\emph{Machines free, rebuilt instances, equal time}}\\", row("Against CWM", c["C1 PriceCut / CWM"])] + [row(f"\\quad deadline $\\times${d.replace('.0', '')}", c[f"C1 PriceCut / CWM D={d}"]) for d in ("1.2", "1.5", "2.0") if c.get(f"C1 PriceCut / CWM D={d}")] + [row("Against the best of CWM and CaWoSched", c["C2 PriceCut / best of both"])]
if c1 and c1.get("C1 PriceCut / CWM"): L += [row("Against CWM, short tasks ($K=1$)", c1["C1 PriceCut / CWM"])]
(O / "tab_bench.tex").write_text(r"""\begin{table*}[t]
\centering
\caption{PriceCut against the published programs. Cost ratio: geometric mean of $(C+1)/(C'+1)$ with 95\% interval over workflows; below 1 is better for PriceCut. Median: median ratio over the cases in which the rival has a cost above zero. Sum: total cost of PriceCut over total cost of the rival. Better, equal, worse, and proven optimal: share of cases in percent, rounded.}\label{tab:bench}
\small
\begin{tabular}{@{}lrlrrrrrr@{}}
\toprule
 & Cases & Cost ratio & Median & Sum & Better & Equal & Worse & Proven \\
\midrule
""" + "\n".join(L) + "\n" + r"""\bottomrule
\end{tabular}
\end{table*}
""", encoding="utf8", newline="\n")
a, b, o, q = m["ours@pair"], m["ours@120"], c["C1 PriceCut / CWM"], c["C2 PriceCut / best of both"]; w = c.get("CWM / CaWoSched D=2.0") or {}; h = lambda s: f"{s / 3600:.0f}"
N = dict(BkCases=f"{A['cases']:,}", BkInf=A["infeasible"], BkGm=r(a["geomean"]), BkLo=r(a["lo"]), BkHi=r(a["hi"]), BkBetter=p(a["better"]), BkEqual=p(a["equal"]), BkWorse=p(a["worse"], 1), BkSum=r(a["sum_ratio"]), BkSaved=p(1 - a["sum_ratio"], 1), BkPos=a["positive_cases"], BkWorseN=round(a["worse"] * a["cases"]), BkRivalZero=p(a["rival_zero"]), BkOursZero=p(a["ours_zero"]), BkPosMed=r(a["positive_median"]), BkTimeOurs=h(a["time_ours"]), BkTimeRival=h(a["time_rival"]), BkWorst=r(a["worst"], 3),
         BlGm=r(b["geomean"]), BlLo=r(b["lo"]), BlHi=r(b["hi"]), BlSum=r(b["sum_ratio"]), BlWorse=p(b["worse"], 1), BlProven=p(b["proven"]), BlBounded=p(b["bounded"]), BkProven=p(a["proven"]), GapMed=r(A["gap"]["median"], 3), GapNine=p(A["gap"]["p90"] - 1, 2), GapZero=p(A["rival_from_optimum"]["cases"] / A["gap"]["cases"]), RivOpt=p(A["rival_from_optimum"]["optimal"]), RivCases=A["rival_from_optimum"]["cases"],
         CwCases=c["cases"], CwGm=r(o["geomean"]), CwLo=r(o["lo"]), CwHi=r(o["hi"]), CwWorse=p(o["worse"], 1), CwSum=r(o["sum_ratio"]), CwBestGm=r(q["geomean"]), CwBestLo=r(q["lo"]), CwBestHi=r(q["hi"]), CwBestWorse=p(q["worse"], 1), CwPattern=r(w.get("median", float("nan"))))
if ab: N |= dict(AbGm=r(ab["geomean"]), AbLo=r(ab["lo"]), AbHi=r(ab["hi"]), AbBetter=p(ab["better"]), AbWorse=p(ab["worse"], 1), AbSaved=p(1 - ab["sum_ratio"], 1), AsSaved=p(1 - m["ours@search"]["sum_ratio"], 1), AsGm=r(m["ours@search"]["geomean"]), AsWorse=p(m["ours@search"]["worse"], 1))
N |= {k: r(g[n]["positive_median"], d) for k, n, d in (("BkMedOne", "deadline 1", 2), ("BkMedTwo", "deadline 2", 2), ("BkMedThree", "deadline 3", 2), ("BkMedFour", "deadline 4", 2), ("BkProfTwo", "profile 2", 2), ("BkProfThree", "profile 3", 2)) if n in g and g[n]["positive_median"] is not None}
H = {}; W8 = collections.defaultdict(lambda: 10 ** 18)
for x in csv.reader(open(sys.argv[4])):
    if x[1] == "ours@120": H[x[0]] = (int(x[3]), int(x[19]), x[20] == "1")
    elif x[1] == "cawo" and x[2].endswith("-LS") and x[5] == "1": W8[x[0]] = min(W8[x[0]], int(x[3]))
P1 = [k for k in H if H[k][0] > 0]; P2 = [k for k in P1 if H[k][1] >= 0]; P3 = [k for k in P1 if H[k][2]]; near = [k for k in P2 if H[k][1] > 0 and H[k][0] <= 1.001 * H[k][1]]; mid = sorted(W8[k] / H[k][0] for k in P3)[len(P3) // 2]
N |= dict(PbZero=len(H) - len(P1), PbPos=len(P1), PbBound=len(P2), PbNear=len(near), PbProven=len(P3), PbRival=sum(W8[k] == H[k][0] for k in P3), PbRivalOver=p(mid - 1), PbNone=len(P1) - len(P2), PbShare=p((len(H) - len(P1) + len(near)) / len(H)))
N |= dict(BkCputimes=f"{a['time_rival'] / a['time_ours']:.0f}", CwRivalMid=r((c.get("CWM / CaWoSched D=1.5") or {}).get("median", float("nan"))), CwRivalTight=r((c.get("CWM / CaWoSched D=1.2") or {}).get("median", float("nan"))))
if len(sys.argv) > 5:
    X = collections.defaultdict(dict); md = lambda v: sorted(v)[len(v) // 2] if len(v) % 2 else sum(sorted(v)[len(v) // 2 - 1:len(v) // 2 + 1]) / 2
    for x in csv.reader(open(sys.argv[5])):
        if x[1].split(":")[0] == "cwms7" and x[2] != "instance": X[x[0]][x[2]] = (int(x[3]), float(x[4]))
    for n, d in (("Tight", "1.2"), ("Mid", "1.5"), ("Loose", "2.0")):
        S = [v for k, v in X.items() if k.endswith(d)]; mean = lambda a: f"{sum(v[a][0] for v in S) / len(S) / 1e6:.1f}"
        N |= {f"CwMean{n}": mean("CWM"), f"CwSlack{n}": mean("H-CWS slack-LS"), f"CwOurs{n}": mean("PriceCut-free"), f"CwDrop{n}": p(1 - md([(v["CWM"][0] + 1) / (v["H-CWS slack-LS"][0] + 1) for v in S]), 1), "CwHeft": mean("HEFT-SL")}
    lim = {k: min(60, max(1, v["CWM"][1])) for k, v in X.items()}; ov = {k: X[k]["PriceCut-free"][1] / lim[k] - 1 for k in X}; far = [k for k in X if ov[k] > .05]; big = [k for k in far if lim[k] == 60]
    N |= dict(CwOver=len(big), CwOverMax=p(max(ov[k] for k in big)), CwOverRival=f"{min(X[k]['CWM'][1] for k in big):.0f}", CwOverRest=len(far) - len(big), CwOverRestOurs="/".join(r(X[k]["PriceCut-free"][1], 1) for k in far if k not in big), CwOverRestRival="/".join(r(X[k]["CWM"][1], 1) for k in far if k not in big), CwWorseN=round(o["worse"] * o["cases"]), CwWorstPct=p(o["worst"] - 1), CwSaved=p(1 - o["sum_ratio"]), CwFixSaved=p(1 - c["PriceCut, HEFT machines / CaWoSched"]["sum_ratio"], 1), CwHours=h(c["time"]["CWM"]), CwHoursOurs=h(c["time"]["PriceCut-free"]))
    if c1: N |= {f"CoRival{n}": r(c1[f"CWM / CaWoSched D={d}"]["median"]) for n, d in (("Tight", "1.2"), ("Mid", "1.5"), ("Loose", "2.0"))} | dict(CoNone=c1["C1 PriceCut / CWM"]["cases"] - c1["CWM / CaWoSched"]["cases"])
(O / "num15.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{str(v).replace(',', '{,}')}}}\n" for k, v in N.items()), encoding="utf8", newline="\n"); print("\n".join(f"{k} {v}" for k, v in N.items())); print("rules", A["rules"], c["rules"], "pattern", c["pattern"])
