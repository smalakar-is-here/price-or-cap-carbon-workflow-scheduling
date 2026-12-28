"""Figure: finish time of one shared budget and of rules for each workflow at equal emissions. Reads the saved reports of pilot 13, step 2 (January to June 2025)."""
import re, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "font.size": 8, "axes.spines.right": False, "axes.spines.top": False, "axes.linewidth": .8, "legend.frameon": False, "pdf.fonttype": 42})
S = {"cap_H+": ("s", "cap-H+"), "cwm_1.0": ("^", "CWM, adapted"), "cawo": ("v", "CaWoSched, adapted"), "p2_cut0.2": ("D", "prior"), "full": ("P", "full")}
fig, ax = plt.subplots(1, 2, figsize=(3.5, 2.2), sharey=True)
for a, z, n in zip(ax, ("de", "us"), ("Germany", "United States")):
    q = re.findall(r"^(\S+) ([\d.]+): target ([\d.]+) of run at once \| finish ([\d.]+) h against ([\d.]+) h", open(f"pilot13_results/step2_{z}.txt", encoding="utf-8").read(), re.M); assert len(q) == 15; P = []
    for arm, lev, tar, fin, riv in q:
        m, l = S["cawo" if arm.startswith("cawo") else arm]; x, f, r = map(float, (tar, fin, riv)); a.plot([x, x], [f, r], color="#CFCECE", lw=.8, zorder=1); a.plot(x, r, m, color="#B64342", mfc="white", ms=4.5, mew=1., label=l if l not in a.get_legend_handles_labels()[1] else None, zorder=3); P.append((x, f))
    P = np.array(sorted(P)); a.plot(P[:, 0], P[:, 1], "-o", color="#0F4D92", ms=3.2, lw=1.2, label="shared budget", zorder=4); a.set_title(n, fontsize=8); a.set_xlabel("emissions / run at once"); a.set_ylim(0, 19); a.set_xlim(.4, .68)
ax[0].set_ylabel("mean finish time (h)"); ax[1].legend(fontsize=6.3, loc="upper right", handlelength=1.3, borderaxespad=0.); fig.tight_layout(pad=.3, w_pad=.6); fig.savefig("paper3_draft/figures/pool.pdf"); fig.savefig("paper3_draft/figures/pool.png", dpi=220)
