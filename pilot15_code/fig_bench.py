"""Figure of the benchmark section. (a) cost ratio of PriceCut to the best CaWoSched variant, by workflow size, equal time; (b) share of cases solved to proven optimality in 120 s, and share of these that the best CaWoSched variant solved optimally.
usage (from the Paper 3 folder): python pilot15_code/fig_bench.py OUT_NAME ROWS.csv [ROWS.csv ...]"""
import collections, csv, glob, re, sys, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "font.size": 8, "axes.spines.right": False, "axes.spines.top": False, "axes.linewidth": .8, "legend.frameon": False, "pdf.fonttype": 42})
R = collections.defaultdict(list); O = collections.defaultdict(dict)
for f in [x for a in sys.argv[2:] for x in glob.glob(a)]:
    for r in csv.reader(open(f)):
        if r[1] == "cawo" and r[2].endswith("-LS") and r[5] == "1": R[r[0]].append(int(r[3]))
        elif r[1] in ("ours@pair", "ours@120") and len(r) > 20: O[r[0]][r[1]] = (int(r[3]), r[20] == "1")
size = lambda c: int(re.match(r"[a-z]+(\d*)_", c)[1] or 50); C = [c for c in R if len(O[c]) == 2]; Z = sorted({size(c) for c in C}); x = np.arange(len(Z)); fig, ax = plt.subplots(1, 2, figsize=(3.5, 1.95), gridspec_kw={"width_ratios": [1.15, 1]}); g = np.random.default_rng(1)
Q = {z: np.array([(O[c]["ours@pair"][0] + 1) / (min(R[c]) + 1) for c in C if size(c) == z and min(R[c]) > 0]) for z in Z}
for i, z in enumerate(Z):
    if len(Q[z]): ax[0].scatter(i + g.uniform(-.28, .28, len(Q[z])), np.maximum(Q[z], 1e-4), s=3, color="#0F4D92", alpha=.35, lw=0); ax[0].plot([i - .36, i + .36], [np.median(Q[z])] * 2, color="#B64342", lw=1.5)
ax[0].axhline(1, color="#4D4D4D", lw=.8, ls=":"); ax[0].set_yscale("log"); ax[0].set_ylim(5e-5, 3); ax[0].set_ylabel("cost ratio"); lab = [str(z) if z < 1000 else f"{z // 1000}k" for z in Z]
P = [np.mean([O[c]["ours@120"][1] for c in C if size(c) == z]) * 100 for z in Z]; B = [np.mean([O[c]["ours@120"][1] and min(R[c]) == O[c]["ours@120"][0] for c in C if size(c) == z]) * 100 for z in Z]
ax[1].plot(x, P, "-o", ms=3, lw=1.3, color="#0F4D92"); ax[1].plot(x, B, "--s", ms=3, lw=1.3, color="#42949E"); ax[1].set_ylim(0, 105); ax[1].set_ylabel("cases at a proven optimum (%)"); ax[1].text(x[-1], 58, "PriceCut", color="#0F4D92", ha="right", fontsize=7); ax[1].text(x[-1], 9, "best CaWoSched", color="#42949E", ha="right", fontsize=7)
for a, l in zip(ax, "ab"): a.set_xticks(x, lab, rotation=90, fontsize=6.5); a.set_xlabel("tasks"); a.text(-.05, 1.05, f"({l})", transform=a.transAxes, weight="bold", ha="right")
fig.tight_layout(pad=.3, w_pad=.8); [fig.savefig(f"paper3_draft/figures/{sys.argv[1]}.{e}", **k) for e, k in (("pdf", {}), ("png", {"dpi": 220}))]
print({z: (len(Q[z]), round(float(np.median(Q[z])), 3) if len(Q[z]) else None, round(p), round(b)) for z, p, b in zip(Z, P, B)})
