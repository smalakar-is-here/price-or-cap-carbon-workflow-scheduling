"""Figure: finish time lost through forecast error, under caps and under a price. Runs the frozen scoring programs and plots their weekly tables. usage: fig_loss.py dev|test"""
import sys, io, runpy, contextlib, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
us = ("133", "locked_runE/us/out/a*/rows/test_*of40.csv.gz", "locked_runO/us/out/a*/rows/oracle_*.csv.gz", "United States, locked test") if sys.argv[1] == "test" else ("47", "kaggle_run14/us/out/a*/rows/eval_*", "kaggle_run14o/us/out/a*/rows/oracle_*", "United States, Jan-Jun 2025")
R = [("50", "kaggle_run14/de/out/a*/rows/eval_*", "kaggle_run14o/de/out/a*/rows/oracle_*", "Germany, Jan-Jun 2025"), us]; what = sys.argv[1]
def run(p, *a):
    sys.argv = [p, *a]
    with contextlib.redirect_stdout(io.StringIO()): return runpy.run_path(p)
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "font.size": 8, "axes.spines.right": False, "axes.spines.top": False, "axes.linewidth": .8, "legend.frameon": False, "pdf.fonttype": 42, "xtick.major.width": .8, "ytick.major.width": .8})
S = [.25, .5, 1., 1.5, 2.]; rng = np.random.default_rng(1); fig, ax = plt.subplots(1, 4, figsize=(7.16, 2.05), sharey=True)
def line(a, x, c, m, l): y = x[S].values; b = y[rng.integers(0, len(y), (4000, len(y)))].mean(1); q = np.maximum(np.quantile(b, [.025, .975], axis=0), 1e-4); a.fill_between(S, *q, color=c, alpha=.18, lw=0); a.plot(S, np.maximum(y.mean(0), 1e-4), color=c, marker=m, ms=4, lw=1.4, label=l)
for j, (n, e, o, t) in enumerate(R):
    w = run("pilot14_code/p3_report14.py", n, e)["w"]; h = ("cap_H", "cap_T"); W = run("pilot14_code/p3_report14b.py", n, e, o)["W"]
    for a, q, p, l in ((ax[j], w["caps", h], w["price", h], "caps set by the operator"), (ax[2 + j], W["cap_O"], W["price"], "caps with a perfect split")):
        line(a, q, "#B64342", "s", l); line(a, p, "#0F4D92", "o", "carbon price"); r = np.array([.25, 2.]); y = p[1.].mean(); a.plot(r, y * r ** 2, color="#767676", lw=.8, ls=":"); a.set_title(t, fontsize=8); a.legend(fontsize=6.5, loc="lower right", handlelength=1.6, borderaxespad=0.)
        print(t, l, "caps", q[S].mean().round(3).tolist(), "price", p[S].mean().round(3).tolist())
for i, a in enumerate(ax): a.set_xscale("log"); a.set_yscale("log"); a.set_xticks(S, ["0.25", "0.5", "1", "1.5", "2"]); a.minorticks_off(); a.set_ylim(1.5e-3, 6); a.set_xlabel("forecast error (1 = real)"); a.text(.03, .95, "(" + "abcd"[i] + ")", transform=a.transAxes, va="top", weight="bold")
ax[0].set_ylabel("finish time lost (h)"); fig.tight_layout(pad=.3, w_pad=.6); fig.savefig(f"paper3_draft/figures/loss_{what}.pdf"); fig.savefig(f"paper3_draft/figures/loss_{what}.png", dpi=200)
