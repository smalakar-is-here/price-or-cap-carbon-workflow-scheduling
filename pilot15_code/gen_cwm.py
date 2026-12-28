"""Rebuilds instances for the CWM comparison from the description in the CWM paper (Section 5.1, Table 1, Appendix C); the authors did not publish their instances.
Graphs, node powers and link powers: from the CaWoSched repository. Work of a task: its duration on the small cluster times the speed of its machine there. Carbon intensity: hourly 2024 series for Germany (50Hertz area) and California (CAISO).
usage: gen_cwm.py EXPERIMENTS_DIR OUT_DIR GRAPH small|large germany|california HORIZON [WEIGHTS]   WEIGHTS: cws (default, see above) or nK: normal with K times the mean and deviation of the machine speeds, at least 1, or sK: the same with speeds and powers of six machines from the SPEC results named in the paper (cwm_spec.csv)
     writes dag.dot, cluster.json, profile.json (one profile per case, fixed seed)"""
import hashlib, json, pathlib, re, sys, numpy as np
SP = [4, 6, 8, 12, 16, 32]; FR = {"small": .2, "large": .4}; NP = {"small": 72, "large": 144}
def graph(E, g):
    w, e = {}, []
    for l in open(f"{E}/SchedulingGraphs/{g}s1.dot"):
        m = re.match(r"\s*(\d+)\s*->\s*(\d+)\s*\[size=(\d+)", l)
        if m: e.append(tuple(map(int, m.groups()))); continue
        m = re.match(r"\s*(\d+)\s*\[weight=(\d+)", l)
        if m: w[int(m[1])] = int(m[2])
    L = open(f"{E}/Mappings/{g}_mapping_small.txt").read().split("\n"); p = {t: k for k, x in enumerate(L[1:int(L[0]) + 1]) for t in map(int, x.split())}
    return [w[t] * SP[p[t] // 12] for t in range(len(w))], e
def powers(E, g, z):
    f = sorted(pathlib.Path(f"{E}/Profiles/{g}_{z}").glob("setting*.input"))[0]; L = f.read_text().split("\n"); return [list(map(int, L[k].split())) for k in (2, 3)]
def spec():                                                                                    # six machine types from the SPECpower results the CWM paper names: speed, idle power, work power
    R = [l.split(",") for l in open(pathlib.Path(__file__).with_name("cwm_spec.csv")) if l[0].isdigit()]; R = [r for r in R if r[3].strip() == "1"]; return [round(int(r[0]) / 1e4) for r in R], [round(float(r[2])) for r in R], [round(float(r[1])) for r in R]
def make(E, out, g, z, c, H, wm="cws"):
    SP = globals()["SP"]; sp = wm.startswith("s") and spec()
    if sp: SP = sp[0]; wm = "n" + wm[1:]                                                        # sK: as nK with the SPEC machines
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True); w, e = graph(E, g)
    if wm != "cws": k = float(wm[1:]); w = [max(1, int(round(x))) for x in np.random.default_rng(int(hashlib.sha256(g.encode()).hexdigest()[:8], 16)).normal(k * np.mean(SP), k * np.std(SP), len(w))]
    idle, work = powers(E, g, z); P = NP[z]; n = P // 6
    if sp: idle, work = [v for v in sp[1] for _ in range(n)] + idle[P:], [v for v in sp[2] for _ in range(n)] + work[P:]
    assert len(idle) == P * P, (len(idle), P)
    (out / "dag.dot").write_text("".join(f"{t} [weight={x}]\n" for t, x in enumerate(w)) + "".join(f"{a} -> {b} [size={s}]\n" for a, b, s in e))
    json.dump(dict(number_of_processor_types=6, processors=[dict(speed_value=s, idle_power=idle[k * n], work_power=work[k * n]) for k, s in enumerate(SP)], clusters=[dict(cluster_id=z, processors_per_type=n, communication_idle_powers=idle[P:], communication_work_powers=work[P:])]), open(out / "cluster.json", "w"))
    r = np.random.default_rng(int(hashlib.sha256(f"{g} {z} {c}".encode()).hexdigest()[:8], 16)); S = [0]
    while S[-1] < H: S.append(S[-1] + int(r.integers(10, 51)))
    S[-1] = H; J = len(S) - 1; x = np.load(pathlib.Path(__file__).with_name("cwm_ci.npz"))[c].astype(float); k = int(r.integers(0, len(x) - J)); x = x[k:k + J]; lo = sum(idle); hi = lo + FR[z] * sum(work); b = hi - (x - x.min()) / max(1e-9, x.max() - x.min()) * (hi - lo)
    json.dump(dict(horizon=H, number_of_intervals=J, intervals=S, budgets=[int(v) for v in b]), open(out / "profile.json", "w"))
if __name__ == "__main__": make(*sys.argv[1:6], int(sys.argv[6]), *sys.argv[7:8])
