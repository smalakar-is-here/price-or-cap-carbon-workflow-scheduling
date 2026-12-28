// PriceCut: least green-budget overrun for tasks with a fixed order, a deadline and a power budget that changes over time.
// Input: Inst (durations, powers, order constraints, start windows, free green power per time unit). The solver knows nothing about where the instance comes from.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <map>
#include <numeric>
#include <string>
#include <vector>
#include "cut.hpp"
namespace pc {
using namespace std; typedef long long ll;
struct Clk { static double now() { timespec t; clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &t); return t.tv_sec + t.tv_nsec * 1e-9; } };                                       // processor time of this process, not wall time, so that a busy machine does not matter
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

struct Opt { map<string, string> o; bool count(const char* k) const { return o.count(k); } double operator()(const char* k, double x) const { auto i = o.find(k); return i == o.end() ? x : atof(i->second.c_str()); }
  Opt(int c, char** v, int from) { for (int i = from; i < c; i++) { string a = v[i]; auto e = a.find('='); o[a.substr(0, e)] = a.substr(e + 1); } } };
struct Result { vector<int> start; ll cost, asap, alap, bound, cutbest; bool bounded, proven; double time, acc; ll its; int win, all; string how; };

inline Result solve(const Inst& I, double lim, const Opt& num, const vector<int>* from = nullptr) {
  const int n = I.n; double t0 = Clk::now(); auto el = [&] { return Clk::now() - t0; };
  double T0 = num("t0", 30), T1 = num("t1", .3), pp = num("push", .5), far = num("far", .25); int plim = (int)num("plim", 60); X ^= (uint64_t)num("seed", 1) * 0x9E3779B97F4A7C15ull; for (int i = 0; i < 9; i++) rnd();
  State S(I); S.load(I.es); ll c_es = S.cost; vector<int> best = S.s; ll bc = S.cost; S.load(I.ls); ll c_ls = S.cost; if (S.cost < bc) { bc = S.cost; best = S.s; } if (from) { S.load(*from); if (S.cost < bc) { bc = S.cost; best = S.s; } } S.load(best);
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
  const int Q = (int)num("Q", 1000); const bool lg = num.count("log"); ll lb = 0, cub = -1, tot = 0; int ncut[2] = {0, 0}; double used[2] = {0, 0}, last[2] = {0, 0}; bool bounded = false; string how = "search";
  for (int i = 0; i < n; i++) tot += I.ls[i] - I.es[i] + 2;
  search(T0, T1, lim * num("s1", .03)); if (lg) fprintf(stderr, "%.2f start: asap %lld alap %lld search %lld samples %d nodes %lld\n", el(), c_es, c_ls, bc, smp, tot);
  struct Cut { StartCut K; vector<int> l; vector<double> q, bq, m; double val = -1e300, th = 1; int bad = 0, B = 1; bool on = true; Cut(const Inst& I, const vector<double>& q0) : K(I.n, I.ph, I.pa, I.sh, I.sa), l(I.n), q(q0), bq(q0), m(I.T, 0.) {} };
  const ll capw = (ll)max(num("capw", 5e5), num("cwn", 17) * n); const double fs = num("fs", .25), th0 = num("th", 1); double stopat = lim; vector<int> kl(n), kh(n), st, cen, qi(I.T), ord(n), s2(n), g; vector<ll> C(I.T + 1);
  double frac = 1; int radw = 0; vector<char> mvb(n, 1);
  auto fl = [](int x, int y) { return x >= 0 ? x / y : -((-x + y - 1) / y); };
  auto grid = [&](Cut& c, int step, ll cap) {                                                // allowed starts: best schedule plus multiples of the step, as far as the node budget goes; cap 0: all starts
    int B = c.B = step, rad = I.T; cen = cap ? best : I.es; iota(ord.begin(), ord.end(), 0); sort(ord.begin(), ord.end(), [&](int x, int y) { return cen[x] < cen[y]; });
    fill(mvb.begin(), mvb.end(), 1); if (cap && frac < 1) {                                   // only tasks of one time block may move; the block lies around an hour drawn by its overrun
      S.load(best); ll y = ll(u01() * S.cost); int h = 0; for (; h < I.T - 1; h++) { y -= max(0, S.ex[h]); if (y < 0) break; } int L = max(2, int(frac * I.T)), lo = h - rint_(L); lo = min(max(lo, 0), I.T - L); for (int i = 0; i < n; i++) mvb[i] = cen[i] + I.d[i] > lo && cen[i] < lo + L; }
    if (cap) { rad = 1; for (int r = 1; r < I.T; r = r * 5 / 4 + 1) { ll z = 0; for (int i = 0; i < n; i++) z += mvb[i] ? min(r, (cen[i] - I.es[i]) / B) + min(r, (I.ls[i] - cen[i]) / B) + 2 : 2; if (z > cap) break; rad = r; } radw = rad; }
    for (int i : ord) { kl[i] = mvb[i] ? -min(rad, (cen[i] - I.es[i]) / B) : 0; for (int k = I.ph[i]; k < I.ph[i + 1]; k++) { int p = I.pa[k]; kl[i] = max(kl[i], kl[p] - (cen[i] - cen[p] - I.d[p]) / B); } }
    for (int z = n - 1; z >= 0; z--) { int i = ord[z]; kh[i] = mvb[i] ? min(rad, (I.ls[i] - cen[i]) / B) : 0; for (int k = I.sh[i]; k < I.sh[i + 1]; k++) { int j = I.sa[k]; kh[i] = min(kh[i], kh[j] + (cen[j] - cen[i] - I.d[i]) / B); } }
    for (int i = 0; i < n; i++) { c.l[i] = cen[i] + kl[i] * B; c.K.K[i] = kh[i] - kl[i]; } for (int i = 0; i < n; i++) for (int k = I.sh[i]; k < I.sh[i + 1]; k++) c.K.a[k] = -fl(c.l[I.sa[k]] - c.l[i] - I.d[i], B);
    c.K.shape(); c.K.sat = cap ? num("satw", 0) > 0 : num("sata", 0) > 0; c.K.stop = [&] { return el() > stopat; }; c.val = -1e300; c.th = th0; c.bad = 0; fill(c.m.begin(), c.m.end(), 0.);
  };
  auto cut = [&](Cut& c, bool all, double guard) {                                           // one cut, one polished schedule, one step of the prices; false if stopped by the clock
    double b0 = el(); for (int t = 0; t < I.T; t++) qi[t] = (int)lround(min(1., max(0., c.q[t])) * Q); C[0] = 0; for (int t = 0; t < I.T; t++) C[t + 1] = C[t] + qi[t];
    for (int i = 0; i < n; i++) for (int k = 0, x = c.l[i]; k <= c.K.K[i]; k++, x += c.B) c.K.cost(i, k) = int(I.w[i] * (C[x + I.d[i]] - C[x]));
    stopat = min(lim, b0 + guard); ll v = c.K.solve(st); if (c.K.aborted) { used[all] += el() - b0; if (lg) fprintf(stderr, "%.2f cut stopped, nodes %lld step %d block %.3f reach %d globals %lld relabels %lld\n", el(), c.K.N, c.B, all ? 1. : frac, all ? 0 : radw, c.K.globals, c.K.relabels); return false; }
    ncut[all]++; for (int t = 0; t < I.T; t++) v -= ll(qi[t]) * I.r[t]; double val = double(v) / Q; if (all) { bounded = true; lb = max(lb, v > 0 ? (v + Q - 1) / Q : 0); }
    for (int i = 0; i < n; i++) { st[i] = c.l[i] + st[i] * c.B; s2[i] = c.l[i] + c.K.s2[i] * c.B; }
    S.load(s2); g = S.ex; ll c2 = S.cost; S.load(st); for (int t = 0; t < I.T; t++) g[t] += S.ex[t]; if (c2 < S.cost) S.load(s2); ll cs = S.cost; if (cub < 0 || cs < cub) cub = cs; if (cs < bc) { bc = cs; best = S.s; how = all ? "all" : "win"; }
    double e = el(); last[all] = e - b0; if (bc > lb) search(num("p0", 3), num("p1", .2), min(lim, e + max(.002 * lim, last[all] * num("pr", .5)))); used[all] += el() - b0;
    if (lg) fprintf(stderr, "%.2f cut took %.3f nodes %lld step %d block %.3f reach %d value %.1f bound %lld schedule %lld polished %lld best %lld globals %lld relabels %lld\n", el(), last[all], c.K.N, c.B, all ? 1. : frac, all ? 0 : radw, val, lb, cs, S.cost, bc, c.K.globals, c.K.relabels);
    if (val > c.val + 1e-9) { c.val = val; for (int t = 0; t < I.T; t++) c.bq[t] = double(qi[t]) / Q; c.bad = 0; } else if (all && ++c.bad >= 6) { c.th /= 2; c.bad = 0; c.q = c.bq; fill(c.m.begin(), c.m.end(), 0.); return true; }
    double nn = 0; for (int t = 0; t < I.T; t++) { double x = .5 * g[t]; if ((qi[t] == 0 && x < 0) || (qi[t] == Q && x > 0)) x = 0; c.m[t] = .7 * c.m[t] + x; nn += c.m[t] * c.m[t]; }
    double step = nn > 0 ? c.th * max(double(bc) - val, .5) / nn : 0; for (int t = 0; t < I.T; t++) c.q[t] = min(1., max(0., double(qi[t]) / Q + step * c.m[t])); return true;
  };
  if (bc > 0 && !act.empty() && num("cut", 1) > 0) {
    bool all = num("all", 1) > 0 && tot <= (ll)num("cap", 4e7) && double(tot) * 3e-7 <= num("setup", .1) * lim, win = num("win", 1) > 0, small = all && tot <= capw; Cut W(I, ov), A(I, ov); int B = 1, Bmax = 1, idle = 0; { double big = double(tot) / n; while (Bmax * num("reach", 16) < big) Bmax *= 2; }
    int round = 0; bool ready = false; double scale = 1;
    while (el() < lim * .999 && bc > lb) {
      bool turn = all && (small || !win || (round > 0 && used[1] <= fs * (used[0] + used[1])));
      if (turn) {
        if (!ready) { if (!small && win) A.q = A.bq = W.q; grid(A, 1, 0); ready = true; } if (!cut(A, true, ncut[1] ? lim : max(num("guard", .25) * lim, .05))) { all = false; continue; }
        if (A.th < 1e-3) { if (small || !win) all = false; else { A.th = th0; A.q = W.q; } }
      } else if (win && !small) {
        B = B > 1 ? B / 2 : Bmax; grid(W, B, ll(capw * scale)); ll was = bc; if (!cut(W, false, num("wguard", .08) * lim)) { if (radw > 4 && num("blk", 1) < 2) scale *= .4; else if (num("blk", 1) > 0) frac = max(frac * .4, 2. / I.T); else scale *= .4; B = min(2 * B, Bmax); continue; } if (last[0] < .02 * lim) { if (frac < 1) frac = min(1., frac * 1.3); else scale = min(1., scale * 1.3); } idle = bc < was ? 0 : idle + 1; if (B == 1) round++;
        if (idle > 8 + 4 / max(frac, .05)) { S.load(best); was = bc; search(num("r0", 8), num("r1", .2), min(lim, el() + max(.02 * lim, 3 * last[0]))); if (bc < was) how = "search"; for (int t = 0; t < I.T; t++) W.q[t] = .5 * (W.q[t] + ov[t]); idle = 0; }
      } else break;
    }
  }
  while (bc > lb && !act.empty() && el() < lim * .999) { S.load(best); ll was = bc; double e = el(); search(num("r0", 8), num("r1", .2), min(lim, e + max(.2 * lim, .05))); if (bc < was) how = "search"; }
  if (S.cost < bc) { bc = S.cost; best = S.s; } double tt = el();
  return {best, bc, c_es, c_ls, lb, cub, bounded || bc == 0, bc <= lb || act.empty(), tt, double(acc) / max(1ll, it), it, ncut[0], ncut[1], how};
}
inline bool valid(const Inst& I, const vector<int>& s, ll cost) { State F(I); F.load(s); bool ok = F.cost == cost; for (int i = 0; i < I.n && ok; i++) ok = s[i] >= F.lo(i) && s[i] <= F.hi(i) && s[i] >= I.es[i] && s[i] <= I.ls[i]; return ok; }
}
