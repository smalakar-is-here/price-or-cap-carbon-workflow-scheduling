"""Figure: where equal caps cost time, with a perfect forecast (rows of pilot 14, January to June 2025, cap of 0.6). (a) emission share under one price, by submission time and by workflow; (b) finish time when the caps' emissions are kept for all together, per workflow, per submission time, and per submission (numbers from pilot14_results/where_split.txt)."""
import glob, re, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
K = ["wf", "w", "D"]; plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "font.size": 8, "axes.spines.right": False, "axes.spines.top": False, "axes.linewidth": .8, "legend.frameon": False, "pdf.fonttype": 42})
fig, ax = plt.subplots(1, 2, figsize=(3.5, 2.05), gridspec_kw={"width_ratios": [1, 1.1]}); COL = {"de": "#0F4D92", "us": "#42949E"}; NAME = {"de": "Germany", "us": "US"}
for z in ("de", "us"):
    d = pd.concat(map(pd.read_csv, glob.glob(f"kaggle_run14/{z}/out/a*/rows/eval_*.csv.gz")), ignore_index=True); d = d[d.s == 0]; n = d[(d.arm == "cap_H") & np.isclose(d.v, .5)].set_index(K).B * 2; p = d[d.arm == "price"].set_index(["v"] + K).co2; c = d[(d.arm == "cap_H") & np.isclose(d.v, .6)].co2.sum(); k = (p.groupby("v").sum() - c).abs().idxmin(); x = p.loc[k] / n.loc[p.loc[k].index]
    for q, ls in (("w", "-"), ("wf", ":")): y = np.sort(x.groupby(q).mean().values); ax[0].plot(np.linspace(0, 1, len(y)), y, color=COL[z], ls=ls, lw=1.4); print(z, q, y.min().round(2), y.max().round(2))
ax[0].axhline(.6, color="#B64342", lw=1.)
ax[0].set_ylim(0, 1.05); ax[0].set_xticks([0, 1], ["lowest", "highest"]); ax[0].set_ylabel("emissions / run at once"); ax[0].set_xlabel("sorted by share")
H = [plt.Line2D([], [], color="#4D4D4D", ls=l, lw=1.3) for l in ("-", ":")] + [plt.Line2D([], [], color="#B64342", lw=1.)]; ax[0].legend(H, ["submission times", "workflows", "equal cap"], fontsize=6.5, loc="lower right", handlelength=1.5, borderaxespad=0.)
t = open("pilot14_results/where_split.txt", encoding="utf-8").read(); L = ["all", "work-\nflow", "time", "each"]
for i, z in enumerate(("de", "us")):
    m = re.search(rf"{z} 2025:.*?caps ([\d.]+) h.*?\n.*?all together ([\d.]+) h.*?workflow ([\d.]+) h.*?start ([\d.]+) h", t); y = [float(m.group(j)) for j in (2, 3, 4, 1)]; b = ax[1].bar(np.arange(4) + .4 * i - .2, y, .38, color=COL[z], label=NAME[z]); [ax[1].text(r.get_x() + r.get_width() / 2, v + .06, f"{v:.1f}", ha="center", fontsize=6) for r, v in zip(b, y)]
ax[1].set_xticks(range(4), L, fontsize=7.5); ax[1].set_xlabel("emissions fixed per"); ax[1].set_ylabel("finish time (h)"); ax[1].legend(fontsize=6.5, loc="upper left", handlelength=1., borderaxespad=0.); ax[1].set_ylim(0, 5)
for a, l in zip(ax, "ab"): a.text(-.05, 1.05, f"({l})", transform=a.transAxes, weight="bold", ha="right")
fig.tight_layout(pad=.3, w_pad=.9); fig.savefig("paper3_draft/figures/split.pdf"); fig.savefig("paper3_draft/figures/split.png", dpi=220)
