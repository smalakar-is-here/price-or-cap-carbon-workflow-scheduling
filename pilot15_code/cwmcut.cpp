// Head to head with CWM (Euro-Par 2026, commit 50e9ef5) on one instance. The authors' library is used unchanged for HEFT-SL, CWM, the cost and the validity check.
// usage: cwmcut DAG CLUSTER small|large PROFILE FACTOR SECONDS [key=value]     deadline = ceil(FACTOR x HEFT-SL makespan)
#include <algorithm>
#include <chrono>
#include <climits>
#include <cmath>
#include <fstream>
#include <functional>
#include <iostream>
#include <numeric>
#include <queue>
#include <string>
#include <unordered_map>
#include <vector>
#define private public
#include <algorithms/mapper.hpp>
#undef private
#include "pricecut.hpp"
using namespace std; typedef long long ll;
struct Msg { uint64_t id; int p, t, link, d, s; };
// instance with the machines and the order on machines and links of a given schedule; tasks first, then transfers
static pc::Inst build(CaWoMap& M, const vector<unsigned>& proc, const vector<pair<unsigned, unsigned>>& se, vector<Msg>& ms, int T, vector<int>& s) {
  int N = M.G.getNumNodes(), n = N + ms.size(), P = M._config.getNumProcessors(); pc::Inst I; I.n = n; I.T = T; I.d.resize(n); I.w.resize(n); s.resize(n); vector<pair<int, int>> E; auto& C = M._config; vector<vector<int>> on(P + P * P);
  for (int i = 0; i < N; i++) { I.d[i] = se[i].second - se[i].first; I.w[i] = C.getPWork()[proc[i]]; s[i] = se[i].first; on[proc[i]].push_back(i); }
  vector<pair<int, int>> sent; for (auto& m : ms) sent.push_back({m.p, m.t}); sort(sent.begin(), sent.end());
  for (int i = 0; i < N; i++) for (auto& e : M.G.adjList_inNeighbors[i]) if (!binary_search(sent.begin(), sent.end(), make_pair((int)e.id, i))) E.push_back({(int)e.id, i});
  for (size_t k = 0; k < ms.size(); k++) { int i = N + k; I.d[i] = ms[k].d; { int a = ms[k].link % P, b = ms[k].link / P; I.w[i] = C.getPWorkComm()[a * (P - 1) + (a < b ? b - 1 : b)]; } s[i] = ms[k].s; on[P + ms[k].link].push_back(i); E.push_back({ms[k].p, i}); E.push_back({i, ms[k].t}); }
  for (auto& o : on) { sort(o.begin(), o.end(), [&](int a, int b) { return s[a] < s[b]; }); for (size_t k = 1; k < o.size(); k++) E.push_back({o[k - 1], o[k]}); }
  sort(E.begin(), E.end()); E.erase(unique(E.begin(), E.end()), E.end()); I.sh.assign(n + 1, 0); I.ph.assign(n + 1, 0); for (auto& [a, b] : E) { I.sh[a + 1]++; I.ph[b + 1]++; } for (int i = 0; i < n; i++) { I.sh[i + 1] += I.sh[i]; I.ph[i + 1] += I.ph[i]; }
  I.sa.resize(E.size()); I.pa.resize(E.size()); { auto x = I.sh, y = I.ph; for (auto& [a, b] : E) { I.sa[x[a]++] = b; I.pa[y[b]++] = a; } }
  vector<int> o(n); iota(o.begin(), o.end(), 0); sort(o.begin(), o.end(), [&](int a, int b) { return s[a] < s[b]; }); I.es.assign(n, 0); I.ls.resize(n);
  for (int i : o) for (int k = I.ph[i]; k < I.ph[i + 1]; k++) I.es[i] = max(I.es[i], I.es[I.pa[k]] + I.d[I.pa[k]]);
  for (int z = n - 1; z >= 0; z--) { int i = o[z]; I.ls[i] = T - I.d[i]; for (int k = I.sh[i]; k < I.sh[i + 1]; k++) I.ls[i] = min(I.ls[i], I.ls[I.sa[k]] - I.d[i]); }
  I.r.assign(T, 0); auto& iv = C.getIntervals(); auto& b = C.getBudgets(); for (size_t l = 0; l + 1 < iv.size(); l++) for (int t = iv[l]; t < (int)iv[l + 1] && t < T; t++) I.r[t] = (int)b[l] - (int)C.getBasePower(); return I;
}
// Schedule whose machines may change. busy: per machine and link, start -> number of the task or transfer.
struct Free {
  CaWoMap& M; int N, P, T; vector<int> proc, st, du, we; struct E { int p, t, c; }; vector<E> e; vector<vector<int>> in, out; vector<int> ms, md; vector<map<int, int>> busy; vector<int> ex, rt, wk; ll cost = 0; int sp = 0; vector<int> pw, lw;
  Free(CaWoMap& M_, const vector<unsigned>& p0, const vector<pair<unsigned, unsigned>>& se, const vector<Msg>& m0, int T_) : M(M_), N(M_.G.getNumNodes()), P(M_._config.getNumProcessors()), T(T_), in(N), out(N), busy(P + P * P) {
    for (int i = 0; i < N; i++) for (auto& x : M.G.adjList_inNeighbors[i]) { in[i].push_back(e.size()); out[x.id].push_back(e.size()); e.push_back({(int)x.id, i, (int)x.weight}); }
    for (int p = 0; p < P; p++) pw.push_back(M._config.getPWork()[p]); lw.resize(P * P); for (int l = 0; l < P * P; l++) { int a = l % P, b = l / P; if (a != b) lw[l] = M._config.getPWorkComm()[a * (P - 1) + (a < b ? b - 1 : b)]; }
    proc.assign(p0.begin(), p0.end()); st.resize(N); ms.assign(e.size(), -1); md.assign(e.size(), 0); ex.assign(T, 0); auto& iv = M._config.getIntervals(); auto& b = M._config.getBudgets(); for (size_t l = 0; l + 1 < iv.size(); l++) for (int t = iv[l]; t < (int)iv[l + 1] && t < T; t++) ex[t] = (int)M._config.getBasePower() - (int)b[l];
    for (int x : ex) cost += max(0, x); vector<int> s(N); for (int i = 0; i < N; i++) { st[i] = se[i].first; busy[proc[i]][st[i]] = i; cost += add(st[i], dur(i, proc[i]), pw[proc[i]]); }
    vector<map<int, int>> pos(1); map<pair<int, int>, int> at; for (size_t k = 0; k < e.size(); k++) at[{e[k].p, e[k].t}] = k; for (auto& m : m0) { int k = at[{m.p, m.t}]; ms[k] = m.s; md[k] = m.d; busy[P + m.link][m.s] = N + k; cost += add(m.s, m.d, lw[m.link]); }
  }
  int dur(int i, int p) const { return M.running_times[i][p]; } int link(int a, int b) const { return a + b * P; }
  ll add(int a, int d, int w) { ll g = 0; for (int t = a; t < a + d; t++) { int x = ex[t]; g -= max(0, x); ex[t] = x += w; g += max(0, x); } return g; }
  int endof(int r, int id) const { return id < N ? dur(id, r) : md[id - N]; }
  int early(int r, int t, int d) const { auto& b = busy[r]; auto i = b.upper_bound(t); if (i != b.begin()) { auto j = prev(i); t = max(t, j->first + endof(r, j->second)); } for (; i != b.end() && i->first < t + d; ++i) t = max(t, i->first + endof(r, i->second)); return t; }      // earliest start >= t of a free slot of length d
  int late(int r, int f, int d) const { auto& b = busy[r]; auto i = b.lower_bound(f); while (i != b.begin()) { --i; int z = i->first + endof(r, i->second); if (z <= f - d) break; f = min(f, i->first); } return f - d; }                              // latest start of a free slot that ends by f
  struct Sav { int v, p, s; vector<pair<int, int>> m; };
  ll take(int v) { ll g = add(st[v], dur(v, proc[v]), -pw[proc[v]]); busy[proc[v]].erase(st[v]); for (auto* L : {&in[v], &out[v]}) for (int k : *L) if (md[k]) { int l = link(proc[e[k].p], proc[e[k].t]); g += add(ms[k], md[k], -lw[l]); busy[P + l].erase(ms[k]); md[k] = 0; } return g; }
  ll put(int v, int p, int s, const vector<pair<int, int>>& m) { proc[v] = p; st[v] = s; busy[p][s] = v; ll g = add(s, dur(v, p), pw[p]); for (auto& [k, x] : m) { int l = link(proc[e[k].p], proc[e[k].t]); ms[k] = x; md[k] = e[k].c; busy[P + l][x] = N + k; g += add(x, md[k], lw[l]); } return g; }
  // moves a task to machine p (or a new place on its own): transfers in as early, transfers out as late as possible, start drawn by its cost
  bool move(int v, int p, double temp, vector<ll>& G, vector<double>& cum) {
    int p0 = proc[v], s0 = st[v]; vector<pair<int, int>> m0; for (auto* L : {&in[v], &out[v]}) for (int k : *L) if (md[k]) m0.push_back({k, ms[k]}); ll g = take(v); vector<pair<int, int>> m; int R = 0, F = T; bool ok = true;
    proc[v] = p; for (int k : in[v]) { int u = e[k].p, f = st[u] + dur(u, proc[u]); if (proc[u] != p && e[k].c) { int l = P + link(proc[u], p), x = early(l, f, e[k].c); f = x + e[k].c; if (f > T) { ok = false; break; } m.push_back({k, x}); ms[k] = x; md[k] = e[k].c; busy[l][x] = N + k; } R = max(R, f); }
    if (ok) for (int k : out[v]) { int u = e[k].t, f = st[u]; if (proc[u] != p && e[k].c) { int l = P + link(p, proc[u]), x = late(l, f, e[k].c); f = x; if (x < R) { ok = false; break; } m.push_back({k, x}); ms[k] = x; md[k] = e[k].c; busy[l][x] = N + k; } F = min(F, f); if (F < R) { ok = false; break; } }
    for (auto& [k, x] : m) { busy[P + link(proc[e[k].p], proc[e[k].t])].erase(x); md[k] = 0; } int d = dur(v, p); if (F - R < d) ok = false;
    if (ok) {                                                                                 // free slots of machine p inside [R, F]
      int lo = R, hi = F - d; if (hi - lo > 400) { int c = p == p0 ? min(max(s0, lo), hi) : lo + int(pc::u01() * (hi - lo)); lo = max(lo, c - 200); hi = min(hi, c + 200); } int n = hi - lo + 1; G.assign(n, 0); cum.assign(n, 0.); int w = pw[p]; auto f = [&](int t) { int x = ex[t]; return max(0, x + w) - max(0, x); }; ll y = 0; for (int t = lo; t < lo + d; t++) y += f(t); G[0] = y; for (int k = 1; k < n; k++) { y += f(lo + k + d - 1) - f(lo + k - 1); G[k] = y; }
      auto& b = busy[p]; auto i = b.upper_bound(lo); if (i != b.begin()) --i; vector<char> no(n, 0); for (; i != b.end() && i->first < hi + d; ++i) { int x = i->first, z = x + endof(p, i->second); for (int t = max(lo, x - d + 1); t <= min(hi, z - 1); t++) no[t - lo] = 1; }
      ll mn = LLONG_MAX; for (int k = 0; k < n; k++) if (!no[k]) mn = min(mn, G[k]); if (mn == LLONG_MAX) ok = false; else {
        double z = 0; for (int k = 0; k < n; k++) { if (!no[k]) { double x = (G[k] - mn) / temp; z += x > 30 ? 0 : exp(-x); } cum[k] = z; } int k = lower_bound(cum.begin(), cum.end(), pc::u01() * z) - cum.begin(); while (k < n && no[k]) k++; if (k >= n) ok = false; else { g += put(v, p, lo + k, m); if (g <= 0 || pc::u01() < exp(-double(g) / temp)) { cost += g; return true; } take(v); } }
    }
    put(v, p0, s0, m0); return false;
  }
  void anneal(double Ta, double Tb, double until, ll& bc, Free* keep, vector<int>& bp, vector<int>& bs, vector<int>& bm, vector<int>& bd) {
    vector<ll> G; vector<double> cum; double beg = pc::Clk::now(), tm = beg, temp = Ta, lr = log(Tb / Ta); ll it = 0, acc = 0; (void)keep; auto save = [&] { if (cost < bc) { bc = cost; bp = proc; bs = st; bm = ms; bd = md; } };
    while (true) { if (!(it & 63)) { tm = pc::Clk::now(); if (it % 1024 == 0) save(); if (tm > until || cost == 0) break; temp = Ta * exp(lr * (tm - beg) / max(1e-9, until - beg)); } it++; int v = pc::rint_(N); acc += move(v, pc::u01() < .3 ? proc[v] : pc::rint_(P), temp, G, cum); } save(); its += it; accs += acc;
  }
  ll its = 0, accs = 0;
};
static double cpu() { return pc::Clk::now(); }
int main(int c, char** v) {
  if (c < 7) { cerr << "usage\n"; return 1; }
  double f = atof(v[5]), lim = atof(v[6]); pc::Opt o(c, v, 7); double t0 = cpu(); CaWoMap H(v[1], v[2], v[3], v[4], 42); H.prepare_HEFT_SL(); Schedule h = H.HEFT_SL(); double th = cpu() - t0; unsigned M = h.makespan, D = (unsigned)ceil(f * M);
  if (o.count("makespan")) { printf("%u\n", M); return 0; }
  if (o.count("heft")) { printf("%u,%lld,%u,%.1f\n", M, (ll)H.HEFT_SL_compute_carbon_cost_fast(), (unsigned)H.G.getNumNodes(), th); return 0; }      // calibration of the rebuilt instances
  t0 = cpu(); CaWoMap A(v[1], v[2], v[3], v[4], 42); A.prepare_HEFT_SL(); Schedule a = A.CaWoMap_Init(o.count("variant") ? o.o["variant"] : "default"); A.guarantee_deadline_routine(a, D); double ta = cpu() - t0; bool ok = A.final_correctness() && A.check_deadline(D); ll ca = A.final_compute_carbon_cost_fast(), ch = H.HEFT_SL_compute_carbon_cost_fast();
  printf("instance,%d,%u,%u,%u\nHEFT-SL,%lld,%.3f,1\nCWM,%lld,%.3f,%d\n", (int)M, D, (unsigned)A.G.getNumNodes(), A._config.getNumProcessors(), ch, th, ca, ta, ok);
  if (o.count("eq")) lim = min(o("eq", 60), max(1., ta)); string todo = o.count("do") ? o.o["do"] : "cwm+heft+free"; auto has = [&](const char* k) { return todo.find(k) != string::npos; };
  { // temperatures were set for machines with a mean work power of 50; they grow with the square root of the power of the machines at hand (chosen on development cases: factors 1, 4, 17 differ by at most 1.5%)
    double m = 0; int P = H._config.getNumProcessors(); for (int p = 0; p < P; p++) m += H._config.getPWork()[p]; double ts = o.count("ts") ? o("ts", 1) : max(1., sqrt(m / P / 50)); for (auto [k, x] : {pair<const char*, double>{"t0", 30}, {"t1", .3}, {"p0", 3}, {"p1", .2}, {"r0", 8}, {"r1", .2}, {"m0", 60}, {"m1", 2}}) o.o[k] = to_string(o(k, x) * ts); }
  if (o.count("dump")) {                                                                      // the HEFT-SL schedule as input for the CaWoSched program
    string dir = o.o["dump"]; int N = H.G.getNumNodes(), P = H._config.getNumProcessors(); auto& pr = H.heft_sl_processor_of_task; auto& se = H.heft_sl_start_and_end_times; auto& K = H._config; ofstream g(dir + "/g.dot"), m(dir + "/m.txt"), s(dir + "/s.input"); g << "strict digraph \"G\" {\n"; for (int i = 0; i < N; i++) g << i << " [weight=" << se[i].second - se[i].first << "];\n"; for (int i = 0; i < N; i++) for (auto& e : H.G.adjList_inNeighbors[i]) g << e.id << " -> " << i << " [size=" << e.weight << "];\n"; g << "}\n";
    vector<vector<int>> on(P); for (int i = 0; i < N; i++) on[pr[i]].push_back(i); m << P << "\n"; for (auto& q : on) { sort(q.begin(), q.end(), [&](int a, int b) { return se[a].first < se[b].first; }); for (int i : q) m << i << " "; m << "\n"; }
    vector<unsigned> iv, b; for (size_t l = 0; l + 1 < K.getIntervals().size() && K.getIntervals()[l] < D; l++) { iv.push_back(K.getIntervals()[l]); b.push_back(K.getBudgets()[l]); } iv.push_back(D); s << D << "\n" << b.size() << "\n"; auto w = [&](auto&... x) { bool f = false; ((for_each(x.begin(), x.end(), [&](unsigned y) { s << (f ? " " : "") << y; f = true; })), ...); s << "\n"; }; w(K.getPIdle(), K.getPIdleComm()); w(K.getPWork(), K.getPWorkComm()); s << "1\n"; w(b); w(iv);
  }
  auto run = [&](const char* name, CaWoMap& X, vector<unsigned>& proc, vector<pair<unsigned, unsigned>>& se, Schedule& S) {      // start times by PriceCut for the machines and orders of a schedule, written back into the authors' structure and checked by their code
    double b0 = cpu(); vector<Msg> ms; for (auto& [id, d] : S.messages) { auto q = decode_msg_id(id); if (d.end_time > d.start_time) ms.push_back({id, q.pred, q.task, (int)d.link_id, int(d.end_time - d.start_time), (int)d.start_time}); } sort(ms.begin(), ms.end(), [](const Msg& a, const Msg& b) { return a.id < b.id; });
    vector<int> s; pc::Inst I = build(X, proc, se, ms, D, s); for (int i = 0; i < I.n; i++) if (I.ls[i] < I.es[i]) { printf("%s,-1,0,0\n", name); return; }
    pc::Result R = pc::solve(I, lim, o, &s); bool good = pc::valid(I, R.start, R.cost); int N = X.G.getNumNodes(); vector<pair<unsigned, unsigned>> se2(N); for (int i = 0; i < N; i++) se2[i] = {R.start[i], R.start[i] + I.d[i]};
    A.final_processor_of_task = proc; A.final_start_and_end_times = se2; auto keep = A.final_schedule; A.final_schedule.messages = S.messages; for (size_t k = 0; k < ms.size(); k++) { auto& d = A.final_schedule.messages[ms[k].id]; d.start_time = R.start[N + k]; d.end_time = d.start_time + ms[k].d; }
    for (auto& [id, d] : A.final_schedule.messages) if (d.end_time == d.start_time) { auto q = decode_msg_id(id); d.start_time = d.end_time = se2[q.pred].second; }
    bool ok2 = A.final_correctness() && A.check_deadline(D); ll their = A.final_compute_carbon_cost_fast(); printf("%s,%lld,%.3f,%d,%lld,%lld,%d,%d,%d,%d\n", name, R.cost, cpu() - b0, good && ok2 && their == R.cost, their, R.bounded ? R.bound : -1, R.proven, R.win, R.all, I.n); A.final_schedule = keep;
  };
  auto p1 = A.final_processor_of_task; auto s1 = A.final_start_and_end_times; Schedule S1 = A.final_schedule; double lim0 = lim; if (has("cwm")) run("CWM+PriceCut", A, p1, s1, S1);
  Schedule S2 = H.HEFT_SL_schedule; if (has("heft")) run("HEFT+PriceCut", H, H.heft_sl_processor_of_task, H.heft_sl_start_and_end_times, S2);
  if (has("free")) { // machines free: rounds of PriceCut (start times) and annealing with machine moves, from HEFT-SL
    double b0 = cpu(); int N = H.G.getNumNodes(), P = H._config.getNumProcessors(), rounds = (int)o("rounds", 4); vector<unsigned> proc = H.heft_sl_processor_of_task; auto se = H.heft_sl_start_and_end_times; vector<Msg> ms; for (auto& [id, d] : S2.messages) { auto q = decode_msg_id(id); if (d.end_time > d.start_time) ms.push_back({id, q.pred, q.task, (int)d.link_id, int(d.end_time - d.start_time), (int)d.start_time}); }
    ll cost = -1, hist[64] = {0}; double share = o("mshare", .6); bool good = false; int r = 0;
    double tend = b0 + .95 * lim0, wl = 1; auto slice = [&](double w) { double x = max(.01, (tend - cpu()) * w / wl); wl = max(1e-9, wl - w); return x; };      // every step gets its share of the time that is left, so that setup counts too; 5% stay for writing back and the check
    for (; r < rounds && cost != 0; r++) {
      vector<int> s; pc::Inst I = build(H, proc, se, ms, D, s); pc::Result R = pc::solve(I, slice((1 - share) / rounds), o, &s); for (int i = 0; i < N; i++) se[i] = {R.start[i], R.start[i] + I.d[i]}; for (size_t k = 0; k < ms.size(); k++) ms[k].s = R.start[N + k]; cost = R.cost; good = pc::valid(I, R.start, R.cost); if (o.count("log")) fprintf(stderr, "%.2f round %d starts %lld", cpu() - b0, r, cost); if (cost == 0) break; if (r == rounds - 1 && o("lastmap", 0) <= 0) { r++; break; }
      Free F(H, proc, se, ms, D); if (F.cost != cost) { printf("state cost differs %lld %lld\n", F.cost, cost); return 1; } ll bc = cost; vector<int> bp = F.proc, bs = F.st, bm = F.ms, bd = F.md; double Ta = o("m0", 60) * pow(o("mdec", .5), r); F.anneal(Ta, o("m1", 2), cpu() + slice(share / max(1, rounds - 1)), bc, nullptr, bp, bs, bm, bd);
      for (int i = 0; i < N; i++) { proc[i] = bp[i]; se[i] = {bs[i], bs[i] + F.dur(i, bp[i])}; } ms.clear(); for (size_t k = 0; k < F.e.size(); k++) if (bd[k]) { int a = proc[F.e[k].p], b = proc[F.e[k].t], l = F.link(a, b); ms.push_back({make_message_id(F.e[k].p, F.e[k].t, l, b), F.e[k].p, F.e[k].t, l, bd[k], bm[k]}); } cost = bc; if (o.count("log")) fprintf(stderr, " machines %lld moves %lld accepted %lld\n", bc, F.its, F.accs);
    }
    A.final_processor_of_task = proc; A.final_start_and_end_times = se; A.final_schedule.messages.clear(); for (auto& m : ms) A.final_schedule.messages[m.id] = Transfer_details{(unsigned)m.link, (unsigned)m.s, unsigned(m.s + m.d)};
    for (int i = 0; i < N; i++) for (auto& x : H.G.adjList_inNeighbors[i]) if (x.weight == 0 && proc[x.id] != proc[i]) { int l = proc[x.id] + proc[i] * P; A.final_schedule.messages[make_message_id(x.id, i, l, proc[i])] = Transfer_details{(unsigned)l, se[x.id].second, se[x.id].second}; }
    bool ok2 = A.final_correctness() && A.check_deadline(D); ll their = A.final_compute_carbon_cost_fast(); printf("PriceCut-free,%lld,%.3f,%d,%lld,%d\n", cost, cpu() - b0, good && ok2 && their == cost, their, r); (void)hist;
  }
  return 0;
}
