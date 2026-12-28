"""Kaggle pool for pilot 15. The kernels fetch the authors' public repository at the fixed commit, compile their program and ours with the same compiler and flags, and run a list of jobs, four at a time.
usage: kag15.py make RUN JOBS.csv KERNELS      JOBS: case,program,seconds,estimated seconds      programs as in run15.py; 'pair:KEY=VAL,..' = authors' eight variants, then ours in the time they took (1 s to 'cap' s)
       kag15.py feed RUN CAP      pushes kernels whenever an account has room (at most CAP of ours per account, other projects' kernels are left alone), fetches results, ends when all are done
       kag15.py push|status|pull RUN KERNEL ACCOUNT"""
import base64, csv, io, json, pathlib, re, sys, tarfile
from concurrent.futures import ThreadPoolExecutor
P = pathlib.Path(__file__).resolve().parent; W = P.parent.parent; R = P / "kag" / sys.argv[2].split(",")[0]; sys.path.insert(0, str(W / "99_WORKSPACE_TMP/kaggle_ops"))
SRC = ["pricecut.cpp", "pricecut.hpp", "cut.hpp", "ours.cpp", "check15.py", "cwmcut.cpp", "gen_cwm.py", "cwm_ci.npz", "cwm_spec.csv"]; TEST = re.compile("atacseq|bacass|eager|methylseq")
BODY = r'''
import base64, csv, glob, hashlib, io, json, os, queue, re, resource, subprocess, sys, tarfile, threading, time
t0 = time.time(); W = "/tmp/w"; os.makedirs(W, exist_ok=True); os.chdir(W); tarfile.open(fileobj=io.BytesIO(base64.b85decode(CODE)), mode="r:xz").extractall(W)
run = lambda c: subprocess.run(c, shell=True, check=True)
run("git clone -q https://github.com/KIT-EAE/CaWoSched && cd CaWoSched && git checkout -q dfc8e49")
print(open("/proc/cpuinfo").read().split("model name")[1].split("\n")[0], os.cpu_count(), flush=True); run("g++ --version | head -1"); E = W + "/CaWoSched/experiments"; inc = W + "/CaWoSched/CaWoSched"; lib = inc + "/lib/multipleProcessors/multiple_processors.cpp"
if not os.path.isdir(E + "/SchedulingGraphs"): E = os.path.dirname(glob.glob(W + "/CaWoSched/**/SchedulingGraphs", recursive=True)[0])
F = "-std=c++20 -O3 -march=x86-64-v3 -s"; print(E, flush=True); run(f"g++ {F} -I{inc} -o cawo {inc}/app/main_multiple_processors.cpp {lib}")
for b in ("pricecut", "ours"): run(f"g++ {F} -I{inc} -I{W} -o {b} {b}.cpp {lib}")
J = [r for r in csv.reader(open("jobs.csv")) if int(r[4]) == K]
if any(r[1].startswith("cwm") for r in J):
    run("git clone -q https://github.com/KIT-EAE/CWM && cd CWM && git checkout -q 50e9ef5 && mkdir -p inc/nlohmann && curl -sL -o inc/nlohmann/json.hpp https://raw.githubusercontent.com/nlohmann/json/v3.11.3/single_include/nlohmann/json.hpp && curl -sL -o inc/robin_hood.h https://raw.githubusercontent.com/martinus/robin-hood-hashing/3.11.5/src/include/robin_hood.h")
    run(f"g++ {F} -funroll-loops -include queue -ICWM/lib -ICWM/inc -I{W} -o cwmcut cwmcut.cpp $(find CWM/lib -name '*.cpp')")
def cwm(c, prog, lim, i):                                                                     # c = GRAPH_CLUSTER/COUNTRY/FACTOR; the profile covers twice the HEFT-SL makespan
    g, co, f = c.split("/"); g, z = g.rsplit("_", 1); d = f"/tmp/c{i}"; wm = prog.split(":")[0][3:] or "n10"; gen = lambda H: subprocess.run([sys.executable, W + "/gen_cwm.py", E, d, g, z, co, str(H), wm], check=True); gen(100000); A = [W + "/cwmcut", d + "/dag.dot", d + "/cluster.json", z, d + "/profile.json"]; M = int(go([*A, "1", "1", "makespan=1"])[0]); gen(2 * M + 1)
    kv = [x for x in prog.partition(":")[2].split("/") if x]; o, cpu, mb = go([*A, f, str(lim), f"dump={d}", *kv]); put([[c, prog, *l.split(","), f"MB{mb:.0f}"] for l in o.strip().splitlines()])
    if "cws=1" in kv:
        o, cpu, mb = go([W + "/cawo", d + "/g.dot", d + "/m.txt", d + "/s.input"]); L = o.splitlines(); n0 = next((n for n, x in enumerate(L) if x.startswith("Variant,")), None); put([[c, prog, "H-CWS " + r[0], r[7], float(r[8]) / 1000, r[9]] for r in (x.split(",") for x in L[n0 + 1:])] if n0 is not None else [[c, prog, "H-CWS", "ERROR", o[-200:]]])
def paths(c): p, f = c.split("/"); g, z = p.rsplit("_", 1); s = {"small": "s1", "large": "s2"}[z]; return [f"{E}/SchedulingGraphs/{g}{s}.dot", f"{E}/Mappings/{g}_mapping_{z}.txt", f"{E}/Profiles/{p}/{f}.input"]
def go(a):                                                                                    # output, processor seconds, memory in MB
    if STOP: raise RuntimeError("stopped")
    q = subprocess.Popen(a, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True); RUN.add(q); o = q.stdout.read(); _, st, ru = os.wait4(q.pid, 0); q.returncode = st; RUN.discard(q); return o, ru.ru_utime + ru.ru_stime, ru.ru_maxrss / 1024
Q = queue.Queue(); [Q.put(j) for j in J]; out = open("/kaggle/working/rows.csv", "w", newline=""); wr = csv.writer(out); lock = threading.Lock()
RUN = set(); STOP = []; LEFT = []                                                               # the kernel ends before Kaggle's 12 hours: a job that would not fit is not started, one that still runs at 42,600 s is stopped and writes no more rows; both can be run again elsewhere
def put(rows):
    with lock:
        if not STOP: wr.writerows(rows); out.flush()
def ours(c, prog, lim, tag, i):
    b, _, kv = prog.partition(":"); f = f"/tmp/o{i}.txt"; o, cpu, mb = go([W + "/" + b, *paths(c), f"{lim:.3f}", *filter(None, kv.split("/")), f"out={f}"]); r = o.strip().split(","); chk = "-"
    if len(r) > 9: chk = subprocess.run([sys.executable, W + "/check15.py", *paths(c), f], capture_output=True, text=True).stdout.strip().replace(",", ";")[:80]
    put([[c, tag, "ours", r[3] if len(r) > 9 else -1, f"{lim:.3f}", f"{cpu:.2f}", f"{mb:.0f}", chk, *r]])
def work(i):
    while not STOP:
        try: c, prog, lim, est, _ = Q.get_nowait()
        except queue.Empty: return
        if time.time() - t0 + 1.5 * float(est) > 42000: LEFT.append(c); continue
        t = time.time()
        try:
            if prog.startswith("cwm"): cwm(c, prog, float(lim), i)
            elif prog.startswith(("cawo", "pair")):
                o, cpu, mb = go([W + "/cawo", *paths(c)]); L = o.splitlines(); L = [x.split(",") for x in L[next(n for n, x in enumerate(L) if x.startswith("Variant,")) + 1:]]; put([[c, "cawo", r[0], r[7], r[8], r[9], r[3], f"{cpu:.2f}", f"{mb:.0f}"] for r in L]); T = min(cpu, sum(float(r[8]) for r in L if r[0].endswith("-LS")) / 1000)
                if prog.startswith("pair"):                                                        # ours in the time of all eight variants (1 s to 'cap'), in the time of pressWR-LS alone, in 120 s, and annealing without cuts in the first of these times
                    one = next((float(r[8]) / 1000 for r in L if r[0] == "pressWR-LS"), 0); kv = prog.partition(":")[2]; [ours(c, "pricecut:" + k, t, tag, i) for t, tag, k in ((min(max(1., T), float(lim)), "ours@pair", kv), (min(max(1., one), float(lim)), "ours@one", kv), (120., "ours@120", kv), (min(max(1., T), float(lim)), "ours@search", kv + "/cut=0"))]
            else: ours(c, prog, float(lim), f"{prog}@{lim}", i)
        except Exception as e: put([[c, prog, "ERROR", repr(e)[:200]]])
        if STOP: LEFT.append(c)
        print(f"{time.time() - t0:.0f} {c} {prog} {time.time() - t:.0f}s", flush=True)
T_ = [threading.Thread(target=work, args=(i,)) for i in range(4)]; [t.start() for t in T_]; [t.join(max(1, 42600 - (time.time() - t0))) for t in T_]
if any(t.is_alive() for t in T_):
    with lock: STOP.append(1)
    [q.kill() for q in list(RUN)]; [t.join(60) for t in T_]
out.close(); print("left", len(LEFT), LEFT, "sha", hashlib.sha256(open("/kaggle/working/rows.csv", "rb").read()).hexdigest(), flush=True)
'''
def make(jobs, nk):
    J = [r for r in csv.reader(open(jobs)) if r]; R.mkdir(parents=True, exist_ok=False)
    if any(TEST.search(r[0]) for r in J): assert (P / "FROZEN15.txt").exists(), "test cases before the freeze"
    load = [[0] * 4 for _ in range(nk)]; A = []
    for r in sorted(J, key=lambda r: -float(r[3])):                                           # longest first to the least loaded kernel
        k = min(range(nk), key=lambda k: min(load[k])); w = min(range(4), key=lambda w: load[k][w]); load[k][w] += float(r[3]); A.append([*r, k])
    print("jobs", len(A), "kernels", nk, "longest kernel about %.0f s, total %.1f processor hours" % (max(map(max, load)), sum(map(sum, load)) / 3600)); (R / "jobs.csv").write_text("\n".join(",".join(map(str, r)) for r in A) + "\n", newline="\n")
    b = io.BytesIO(); t = tarfile.open(fileobj=b, mode="w:xz", preset=9); [t.add(P / f, f) for f in SRC]; t.add(R / "jobs.csv", "jobs.csv"); t.close(); (R / "q.tar.xz").write_bytes(b.getvalue()); (R / "n.txt").write_text(str(nk))
def one(cmd, k, n):
    from kx import run as kx
    U = json.loads((P / "kag" / "users.json").read_text()); s = f"p15-{sys.argv[2]}-k{k:02d}"
    if cmd == "push":
        d = R / f"kernels/k{k:02d}"; d.mkdir(parents=True, exist_ok=True); (d / "kernel-metadata.json").write_text(json.dumps(dict(id=f"{U[n-1]}/{s}", title=s, code_file="run.py", language="python", kernel_type="script", is_private=True, enable_gpu=False, enable_tpu=False, enable_internet=True, dataset_sources=[], competition_sources=[], kernel_sources=[])))
        (d / "run.py").write_text(f'CODE = "{base64.b85encode((R / "q.tar.xz").read_bytes()).decode()}"\nK = {k}\n' + BODY, encoding="utf-8", newline="\n"); return kx(n, ["kernels", "push", "-p", str(d)])[1]
    if cmd == "status": return kx(n, ["kernels", "status", f"{U[n-1]}/{s}"])[1]
    return kx(n, ["kernels", "output", f"{U[n-1]}/{s}", "-p", str(R / f"out/k{k:02d}")])[1]
def feed(cap):
    """Gentle: a push every 60 s and another call every 10 s at most, a push round every 5 minutes, a full stop of 15 minutes when Kaggle says too many requests; runs may be a list RUN1,RUN2 (earlier runs first)."""
    import time
    global R
    t0 = time.time(); runs = sys.argv[2].split(","); dirs = {r: P / "kag" / r for r in runs}; S = {r: json.loads((d / "state.json").read_text()) if (d / "state.json").exists() else {} for r, d in dirs.items()}; nk = {r: int((d / "n.txt").read_text()) for r, d in dirs.items()}; say = lambda *x: print(f"{time.time() - t0:.0f}s", *x, flush=True); rest = P / "kag/rest.json"; full = {int(k): v for k, v in json.loads(rest.read_text()).items()} if rest.exists() else {}      # rests outlive a restart of the feeder
    def call(cmd, r, k, n):
        global R
        R = dirs[r]; sys.argv[2] = r; time.sleep(60 if cmd == "push" else 10); o = one(cmd, k, n)
        if "429" in o or "Too Many" in o: say(f"a{n:02d} rate limit on {cmd}, all calls wait 15 minutes, this account an hour"); full[n] = time.time() + 3600; rest.write_text(json.dumps(full)); time.sleep(900); return "LIMIT"      # a refusal is a request to slow down: no other account is tried in the meantime
        return o
    while True:
        for r in runs:
            for k, x in S[r].items():
                if x[1] != "on": continue
                o = call("status", r, int(k), x[0])
                if "COMPLETE" in o or "ERROR" in o or "CANCEL" in o:
                    call("pull", r, int(k), x[0]); ok = (dirs[r] / f"out/k{int(k):02d}/rows.csv").exists(); x[1] = "done" if ok and "COMPLETE" in o else "failed"; say(r, "k" + k, f"a{x[0]}", x[1]); (dirs[r] / "state.json").write_text(json.dumps(S[r])); full.pop(x[0], 0)
        left = [(r, k) for r in runs for k in range(nk[r]) if str(k) not in S[r]]
        for n in range(1, 11):
            while left and full.get(n, 0) < time.time() and sum(x[0] == n and x[1] == "on" for r in runs for x in S[r].values()) < cap:
                r, k = left[0]; o = call("push", r, k, n)
                if o == "LIMIT": break
                if "successfully pushed" in o and "session count" not in o: left.pop(0); S[r][str(k)] = [n, "on"]; (dirs[r] / "state.json").write_text(json.dumps(S[r])); say(r, f"k{k:02d} pushed to a{n:02d}")
                else: full[n] = time.time() + 600; break
        if not left and all(x[1] != "on" for r in runs for x in S[r].values()): say("all done,", sum(x[1] == "failed" for r in runs for x in S[r].values()), "failed"); return
        time.sleep(120)
if sys.argv[1] == "make": make(sys.argv[3], int(sys.argv[4]))
elif sys.argv[1] == "feed": feed(int(sys.argv[3]))
else: print(one(sys.argv[1], int(sys.argv[3]), int(sys.argv[4]))[-300:])
