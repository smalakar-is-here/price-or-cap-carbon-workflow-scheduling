// Pilot 15: start-time search for the CaWoSched problem (fixed mapping, deadline, green power budget).
// Instances are built by the authors' own class (CaWoSched, commit dfc8e49), so both methods see the same problem.
// usage: ours DAG MAPPING SETUP SECONDS [key=value ...]   prints one CSV line; out=FILE writes the start times
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <functional>
#include <iostream>
#include <iterator>
#include <map>
#include <numeric>
#include <optional>
#include <queue>
#include <set>
#include <sstream>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
#define private public
#include <lib/multipleProcessors/multiple_processors.h>
#undef private
#include "cut.hpp"
using namespace std; typedef long long ll; 
struct Clk { typedef chrono::duration<double> duration; static double now() { timespec t; clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &t); return t.tv_sec + t.tv_nsec * 1e-9; } };                                       // processor time of this process, not wall time, so that a busy machine does not matter
static uint64_t X = 88172645463325252ull; static inline uint64_t rnd() { X ^= X << 7; X ^= X >> 9; return X; }
static inline double u01() { return (rnd() >> 11) * 0x1.0p-53; } static inline int rint_(int n) { return int((__uint128_t(rnd()) * n) >> 64); }

struct Inst { int n, T; vector<int> d, w, es, ls, r; vector<int> ph, pa, sh, sa; };          // tasks, horizon, duration, power, earliest and latest start, free green power, neighbours in flat lists
struct State {
  const Inst& I; vector<int> s, ex; ll cost = 0; vector<int> tch, old; vector<char> in;
  State(const Inst& I_) : I(I_), s(I_.n), ex(I_.T), in(I_.n, 0) {}
  void load(const vector<int>& s0) { s = s0; for (int t = 0; t < I.T; t++) ex[t] = -I.r[t]; for (int i = 0; i < I.n; i++) for (int t = s[i]; t < s[i] + I.d[i]; t++) ex[t] += I.w[i]; cost = 0; for (int e : ex) cost += max(0, e); }
  inline ll sub(int a, int b, int w) { ll g = 0; for (int t = a; t < b; t++) { int e = ex[t]; g -= max(0, e); e -= w; ex[t] = e; g += max(0, e); } return g; }
  inline ll add(int a, int b, int w) { ll g = 0; for (int t = a; t < b; t++) { int e = ex[t]; g -= max(0, e); e += w; ex[t] = e; g += max(0, e); } return g; }
  inline ll mv(int i, int a, int b) {                                                        // change of cost when task i moves from a to b; applies it
    int d = I.d[i], w = I.w[i]; if (a == b || !w) return 0;
    if (b > a) { if (b >= a + d) return sub(a, a + d, w) + add(b, b + d, w); return sub(a, b, w) + add(a + d, b + d, w); }
    if (b + d <= a) return sub(a, a + d, w) + add(b, b + d, w); return sub(b + d, a + d, w) + add(b, a, w);
  }
  inline int lo(int i) const { int x = 0; for (int k = I.ph[i]; k < I.ph[i + 1]; k++) { int p = I.pa[k]; x = max(x, s[p] + I.d[p]); } return x; }
  inline int hi(int i) const { int x = I.T; for (int k = I.sh[i]; k < I.sh[i + 1]; k++) x = min(x, s[I.sa[k]]); return x - I.d[i]; }
  inline void touch(int i, int b) { if (!in[i]) { in[i] = 1; tch.push_back(i); old.push_back(s[i]); } s[i] = b; }
  bool push(int i, int b, int lim) {                                                         // moves task i to b and pushes neighbours only as far as needed
    tch.clear(); old.clear(); bool f = b > s[i]; touch(i, b);
    for (size_t q = 0; q < tch.size() && q < 100000; q++) {}
    vector<int>& Q = st; Q.clear(); Q.push_back(i);
    for (size_t q = 0; q < Q.size(); q++) { int a = Q[q];
      if (f) { int e = s[a] + I.d[a]; for (int k = I.sh[a]; k < I.sh[a + 1]; k++) { int j = I.sa[k]; if (s[j] < e) { touch(j, e); Q.push_back(j); } } }
      else for (int k = I.ph[a]; k < I.ph[a + 1]; k++) { int j = I.pa[k]; if (s[j] + I.d[j] > s[a]) { touch(j, s[a] - I.d[j]); Q.push_back(j); } }
      if ((int)Q.size() > lim) { undo_pos(); return false; } }
    return true;
  }
  vector<int> st;
  void undo_pos() { for (size_t k = 0; k < tch.size(); k++) { s[tch[k]] = old[k]; in[tch[k]] = 0; } }
};

int main(int c, char** v) {
  if (c < 5) { fprintf(stderr, "usage: ours DAG MAPPING SETUP SECONDS [key=value]\n"); return 1; }
  double lim = atof(v[4]); map<string, string> o; for (int i = 5; i < c; i++) { string a = v[i]; auto e = a.find('='); o[a.substr(0, e)] = a.substr(e + 1); }
  auto num = [&](const char* k, double x) { return o.count(k) ? atof(o[k].c_str()) : x; };
  double T0 = num("t0", 30), T1 = num("t1", .3), pp = num("push", .5), far = num("far", .25); int plim = (int)num("plim", 60); X ^= (uint64_t)num("seed", 1) * 0x9E3779B97F4A7C15ull; for (int i = 0; i < 9; i++) rnd();
  MultiMachineSchedulingWithoutFreezing M(v[1], v[2], v[3], 1); auto t0 = Clk::now(); auto el = [&] { return Clk::now() - t0; };
  Inst I; I.n = M.G.getNumNodes(); I.T = M.deadline; int n = I.n; I.d.resize(n); I.w.resize(n); I.es.resize(n); I.ls.resize(n); I.r.resize(I.T); I.ph = I.sh = vector<int>(n + 1);
  for (int i = 0; i < n; i++) { I.d[i] = M.G.nodeWeights[i]; I.w[i] = M.PDynamic[M.processors_of_tasks[i]]; I.es[i] = M.EST_LST[i].first; I.ls[i] = M.EST_LST[i].second; for (auto& x : M.G.adjList_inNeighbors[i]) I.pa.push_back(x.id); I.ph[i + 1] = I.pa.size(); for (auto& x : M.G.adjList_outNeighbors[i]) I.sa.push_back(x.id); I.sh[i + 1] = I.sa.size(); }
  for (int l = 0; l < M.numSubintervals; l++) for (int t = M.splitPoints[l]; t < M.splitPoints[l + 1] && t < I.T; t++) I.r[t] = M.subintervalBudgets[l] - M.basePower;
  for (int i = 0; i < n; i++) if (I.ls[i] < I.es[i]) { printf("INFEASIBLE\n"); return 2; }
  State S(I); S.load(I.es); ll c_es = S.cost; vector<int> best = S.s; ll bc = S.cost; S.load(I.ls); ll c_ls = S.cost; if (S.cost < bc) { bc = S.cost; best = S.s; } S.load(best);
  vector<int> act; for (int i = 0; i < n; i++) if (I.ls[i] > I.es[i]) act.push_back(i); ll it = 0, acc = 0; vector<double> cum; vector<ll> G; vector<double> ov(I.T, .5); vector<int> hits(I.T); int smp = 0; const ll every = 256;      // ov: share of samples in which an hour is over its green budget
  auto search = [&](double Ta, double Tb, double until) {                                    // simulated annealing from the present state until the given time; keeps the best schedule
    fill(hits.begin(), hits.end(), 0); smp = 0; double beg = el(), tm = beg, lr = log(Tb / Ta), temp = Ta; ll k0 = 0; if (act.empty()) return;
    while (bc > 0) {
      if (!(k0 & 255)) { tm = el(); if (S.cost < bc) { bc = S.cost; best = S.s; } if (tm > until) break; temp = Ta * exp(lr * (tm - beg) / max(1e-9, until - beg)); if (tm - beg > .5 * (until - beg) && k0 % every == 0) { smp++; for (int t = 0; t < I.T; t++) hits[t] += (S.ex[t] > 0) + (S.ex[t] >= 0); } }
      k0++; it++; int i = act[rint_(act.size())], a = S.s[i], d = I.d[i], w = I.w[i];
      if (u01() >= pp) {                                                                        // one task, whole free range, position drawn by its cost
        int l = S.lo(i), h = S.hi(i); if (h <= l) continue; int b;
        if (h - l > 400) { l = max(l, a - 200); h = min(h, a + 200); }
        S.sub(a, a + d, w); int m = h - l + 1; cum.assign(m, 0.); ll g = 0; auto f = [&](int t) { int e = S.ex[t]; return max(0, e + w) - max(0, e); };
        for (int t = l; t < l + d; t++) g += f(t); ll g0 = g, mn = g; G.assign(m, 0); G[0] = g; for (int k = 1; k < m; k++) { g += f(l + k + d - 1) - f(l + k - 1); G[k] = g; mn = min(mn, g); } (void)g0;
        double z = 0; for (int k = 0; k < m; k++) { double x = (G[k] - mn) / temp; z += x > 30 ? 0 : exp(-x); cum[k] = z; } double y = u01() * z; b = l + int(lower_bound(cum.begin(), cum.end(), y) - cum.begin()); if (b > h) b = h;
        S.add(b, b + d, w); S.s[i] = b; S.cost += G[b - l] - G[a - l]; acc += b != a;
      } else {                                                                                 // shift a task and push the tasks in its way
        int R = max(1, int(far * (I.ls[i] - I.es[i]) * u01() * u01()) + 1), b = a + ((rnd() & 1) ? 1 : -1) * (1 + rint_(R)); b = min(max(b, I.es[i]), I.ls[i]); if (b == a) continue;
        if (!S.push(i, b, plim)) continue; ll g = 0; for (size_t k = 0; k < S.tch.size(); k++) g += S.mv(S.tch[k], S.old[k], S.s[S.tch[k]]);
        if (g <= 0 || u01() < exp(-double(g) / temp)) { S.cost += g; acc++; for (int j : S.tch) S.in[j] = 0; } else { for (size_t k = 0; k < S.tch.size(); k++) S.mv(S.tch[k], S.s[S.tch[k]], S.old[k]); S.undo_pos(); }
      }
    }
    if (S.cost < bc) { bc = S.cost; best = S.s; } if (smp >= 5) for (int t = 0; t < I.T; t++) ov[t] = hits[t] / (2. * smp);
  };
  // prices and minimum cuts: lower bound from full windows, schedules from every cut
  // Prices and minimum cuts. A price q[t] in [0, 1] per hour replaces max(0, x) by q x, which is never more; for given prices the best starts are a minimum cut.
  // "all": every start allowed, gives a lower bound for the problem. "win": present best schedule plus multiples of a step, the step going from coarse to 1.
  const int Q = 1000; const bool lg = o.count("log"); ll lb = 0, cub = -1, tot = 0; int ncut[2] = {0, 0}; double used[2] = {0, 0}, last[2] = {0, 0}; bool bounded = false; string how = "search";
  for (int i = 0; i < n; i++) tot += I.ls[i] - I.es[i] + 2;
  search(T0, T1, lim * num("s1", .03)); if (lg) fprintf(stderr, "%.2f start: asap %lld alap %lld search %lld samples %d nodes %lld\n", el(), c_es, c_ls, bc, smp, tot);
  struct Cut { StartCut K; vector<int> l; vector<double> q, bq, m; double val = -1e300, th = 1; int bad = 0, B = 1; bool on = true; Cut(const Inst& I, const vector<double>& q0) : K(I.n, I.ph, I.pa, I.sh, I.sa), l(I.n), q(q0), bq(q0), m(I.T, 0.) {} };
  const ll capw = (ll)max(num("capw", 5e5), num("cwn", 17) * n); const double fs = num("fs", .5), th0 = num("th", 1); double stopat = lim; vector<int> kl(n), kh(n), st, cen, qi(I.T), ord(n), s2(n), g; vector<ll> C(I.T + 1);
  auto fl = [](int x, int y) { return x >= 0 ? x / y : -((-x + y - 1) / y); };
  auto grid = [&](Cut& c, int step, ll cap) {                                                // allowed starts: best schedule plus multiples of the step, as far as the node budget goes; cap 0: all starts
    int B = c.B = step, rad = I.T; cen = cap ? best : I.es; iota(ord.begin(), ord.end(), 0); sort(ord.begin(), ord.end(), [&](int x, int y) { return cen[x] < cen[y]; });
    if (cap) { rad = 1; for (int r = 1; r < I.T; r = r * 5 / 4 + 1) { ll z = 0; for (int i = 0; i < n; i++) z += min(r, (cen[i] - I.es[i]) / B) + min(r, (I.ls[i] - cen[i]) / B) + 2; if (z > cap) break; rad = r; } }
    for (int i : ord) { kl[i] = -min(rad, (cen[i] - I.es[i]) / B); for (int k = I.ph[i]; k < I.ph[i + 1]; k++) { int p = I.pa[k]; kl[i] = max(kl[i], kl[p] - (cen[i] - cen[p] - I.d[p]) / B); } }
    for (int z = n - 1; z >= 0; z--) { int i = ord[z]; kh[i] = min(rad, (I.ls[i] - cen[i]) / B); for (int k = I.sh[i]; k < I.sh[i + 1]; k++) { int j = I.sa[k]; kh[i] = min(kh[i], kh[j] + (cen[j] - cen[i] - I.d[i]) / B); } }
    for (int i = 0; i < n; i++) { c.l[i] = cen[i] + kl[i] * B; c.K.K[i] = kh[i] - kl[i]; } for (int i = 0; i < n; i++) for (int k = I.sh[i]; k < I.sh[i + 1]; k++) c.K.a[k] = -fl(c.l[I.sa[k]] - c.l[i] - I.d[i], B);
    c.K.shape(); c.K.stop = [&] { return el() > stopat; }; c.val = -1e300; c.th = th0; c.bad = 0; fill(c.m.begin(), c.m.end(), 0.);
  };
  auto cut = [&](Cut& c, bool all, double guard) {                                           // one cut, one polished schedule, one step of the prices; false if stopped by the clock
    double b0 = el(); for (int t = 0; t < I.T; t++) qi[t] = (int)lround(min(1., max(0., c.q[t])) * Q); C[0] = 0; for (int t = 0; t < I.T; t++) C[t + 1] = C[t] + qi[t];
    for (int i = 0; i < n; i++) for (int k = 0, x = c.l[i]; k <= c.K.K[i]; k++, x += c.B) c.K.cost(i, k) = int(I.w[i] * (C[x + I.d[i]] - C[x]));
    stopat = min(lim, b0 + guard); ll v = c.K.solve(st); if (c.K.aborted) { used[all] += el() - b0; if (lg) fprintf(stderr, "%.2f cut stopped, nodes %lld step %d\n", el(), c.K.N, c.B); return false; }
    ncut[all]++; for (int t = 0; t < I.T; t++) v -= ll(qi[t]) * I.r[t]; double val = double(v) / Q; if (all) { bounded = true; lb = max(lb, v > 0 ? (v + Q - 1) / Q : 0); }
    for (int i = 0; i < n; i++) { st[i] = c.l[i] + st[i] * c.B; s2[i] = c.l[i] + c.K.s2[i] * c.B; }
    S.load(s2); g = S.ex; ll c2 = S.cost; S.load(st); for (int t = 0; t < I.T; t++) g[t] += S.ex[t]; if (c2 < S.cost) S.load(s2); ll cs = S.cost; if (cub < 0 || cs < cub) cub = cs; if (cs < bc) { bc = cs; best = S.s; how = all ? "all" : "win"; }
    double e = el(); last[all] = e - b0; if (bc > lb) search(num("p0", 3), num("p1", .2), min(lim, e + max(.002 * lim, last[all] * num("pr", .5)))); used[all] += el() - b0;
    if (lg) fprintf(stderr, "%.2f cut took %.3f nodes %lld step %d value %.1f bound %lld schedule %lld polished %lld best %lld globals %lld relabels %lld\n", el(), last[all], c.K.N, c.B, val, lb, cs, S.cost, bc, c.K.globals, c.K.relabels);
    if (val > c.val + 1e-9) { c.val = val; for (int t = 0; t < I.T; t++) c.bq[t] = double(qi[t]) / Q; c.bad = 0; } else if (all && ++c.bad >= 6) { c.th /= 2; c.bad = 0; c.q = c.bq; fill(c.m.begin(), c.m.end(), 0.); return true; }
    double nn = 0; for (int t = 0; t < I.T; t++) { double x = .5 * g[t]; if ((qi[t] == 0 && x < 0) || (qi[t] == Q && x > 0)) x = 0; c.m[t] = .7 * c.m[t] + x; nn += c.m[t] * c.m[t]; }
    double step = nn > 0 ? c.th * max(double(bc) - val, .5) / nn : 0; for (int t = 0; t < I.T; t++) c.q[t] = min(1., max(0., double(qi[t]) / Q + step * c.m[t])); return true;
  };
  if (bc > 0 && !act.empty() && num("cut", 1) > 0) {
    bool all = num("all", 1) > 0 && tot <= (ll)num("cap", 4e7), win = num("win", 1) > 0, small = all && tot <= capw; Cut W(I, ov), A(I, ov); int B = 1, Bmax = 1, idle = 0; { double big = double(tot) / n; while (Bmax * num("reach", 16) < big) Bmax *= 2; }
    int round = 0; bool ready = false;
    while (el() < lim * .999 && bc > lb) {
      bool turn = all && (small || !win || (round > 0 && used[1] <= fs * (used[0] + used[1])));
      if (turn) {
        if (!ready) { if (!small && win) A.q = A.bq = W.q; grid(A, 1, 0); ready = true; } if (!cut(A, true, ncut[1] ? lim : max(.5 * (lim - el()), .05))) { all = false; continue; }
        if (A.th < 1e-3) { if (small || !win) all = false; else { A.th = th0; A.q = W.q; } }
      } else if (win && !small) {
        B = B > 1 ? B / 2 : Bmax; grid(W, B, capw); ll was = bc; if (!cut(W, false, lim)) break; idle = bc < was ? 0 : idle + 1; if (B == 1) round++;
        if (idle > 8) { S.load(best); was = bc; search(num("r0", 8), num("r1", .2), min(lim, el() + max(.02 * lim, 3 * last[0]))); if (bc < was) how = "search"; for (int t = 0; t < I.T; t++) W.q[t] = .5 * (W.q[t] + ov[t]); idle = 0; }
      } else break;
    }
  }
  while (bc > lb && !act.empty() && el() < lim * .999) { S.load(best); ll was = bc; double e = el(); search(num("r0", 8), num("r1", .2), min(lim, e + max(.2 * lim, .05))); if (bc < was) how = "search"; }
  if (S.cost < bc) { bc = S.cost; best = S.s; } double tt = el();
  if (o.count("out")) { ofstream f(o["out"]); for (int x : best) f << x << "\n"; }
  State F(I); F.load(best); bool ok = F.cost == bc; for (int i = 0; i < n && ok; i++) ok = best[i] >= F.lo(i) && best[i] <= F.hi(i);
  printf("ours,%d,%d,%lld,%lld,%lld,%.3f,%lld,%.3f,%d,%.1f,%lld,%d,%d,%d,%lld,%s\n", n, I.T, bc, c_es, c_ls, tt, it, double(acc) / max(1ll, it), ok, M.setupTimeCommunicationSetting, bounded || bc == 0 ? lb : -1, int(bc <= lb || act.empty()), ncut[0], ncut[1], cub, how.c_str()); return ok ? 0 : 3;
}
