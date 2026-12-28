// Minimum cut for start times: least sum of c_i(s_i) with s_j >= s_i + d_i for every order (i,j), start windows [lo_i, hi_i].
// Highest-label push-relabel on the time-expanded network, whose arcs are not stored but computed. First phase only: gives the cut, not a flow.
// Later calls start from the flow of the call before: capacity that has shrunk leaves too much at its tail and too little at its head, and nodes with too little act as sinks.
#pragma once
#include <cstdint>
#include <vector>
#include <algorithm>
#include <functional>
struct StartCut {
  typedef int64_t ll; int n; const std::vector<int>&d, &ph, &pa, &sh, &sa; std::vector<int> lo, hi; std::vector<ll> off, eo; ll N = 0; std::vector<int> pe;      // pe: edge number of each entry of the predecessor list
  std::vector<ll> ex, f, pf; std::vector<int> c, lab, nx, tk, head; std::vector<uint16_t> cur; int top = 0; ll work = 0; std::vector<int> bq; int LN = 0; ll relabels = 0, globals = 0; bool warm = false; std::vector<int> s2;                 // s2: the other extreme among the least cuts
  StartCut(int n_, const std::vector<int>& d_, const std::vector<int>& ph_, const std::vector<int>& pa_, const std::vector<int>& sh_, const std::vector<int>& sa_) : n(n_), d(d_), ph(ph_), pa(pa_), sh(sh_), sa(sa_) {
    std::vector<int> ptr(ph.begin(), ph.end() - 1); pe.assign(pa.size(), 0); for (int i = 0; i < n; i++) for (int k = sh[i]; k < sh[i + 1]; k++) { int j = sa[k]; pe[ptr[j]] = k; ptr[j]++; }
    pred.assign(pa.size(), 0); for (int i = 0; i < n; i++) for (int k = sh[i]; k < sh[i + 1]; k++) from.push_back(i); for (size_t q = 0; q < pa.size(); q++) pred[q] = from[pe[q]];
  }
  std::vector<int> pred, from;
  void window(const std::vector<int>& l, const std::vector<int>& h) {
    lo = l; hi = h; off.assign(n + 1, 0); for (int i = 0; i < n; i++) off[i + 1] = off[i] + (hi[i] - lo[i] + 2); N = off[n]; eo.assign(sa.size() + 1, 0); for (int i = 0; i < n; i++) for (int k = sh[i]; k < sh[i + 1]; k++) eo[k + 1] = hi[i] - lo[i] + 1; for (size_t k = 0; k < sa.size(); k++) eo[k + 1] += eo[k];
    tk.resize(N); for (int i = 0; i < n; i++) for (ll v = off[i]; v < off[i + 1]; v++) tk[v] = i; ex.resize(N); f.resize(N); c.resize(N); lab.resize(N); nx.resize(N); cur.resize(N); pf.resize(eo.back()); warm = false;
  }
  static size_t bytes(ll nodes, ll arcs) { return nodes * 38 + arcs * 8; }
  inline void act(ll v) { int l = lab[v]; if (l >= LN) return; nx[v] = head[l]; head[l] = (int)v; if (l > top) top = l; }
  void global() {                                                                            // exact distance to the sinks
    globals++; std::fill(lab.begin(), lab.end(), LN); bq.clear(); for (int i = 0; i < n; i++) { lab[off[i + 1] - 1] = 0; bq.push_back(int(off[i + 1] - 1)); }
    if (warm || sat) for (int i = 0; i < n; i++) for (ll v = off[i] + 1; v < off[i + 1] - 1; v++) if (ex[v] < 0) { lab[v] = 0; bq.push_back((int)v); }
    for (size_t q = 0; q < bq.size(); q++) { ll u = bq[q]; int i = tk[u], l = lab[u] + 1, t = int(u - off[i]) + lo[i];
      if (u > off[i]) { ll v = u - 1; if (v > off[i] && lab[v] == LN && c[v] > f[v]) { lab[v] = l; bq.push_back((int)v); } }
      if (u + 1 < off[i + 1] && lab[u + 1] == LN) { lab[u + 1] = l; bq.push_back(int(u + 1)); }
      if (t <= hi[i]) for (int k = sh[i]; k < sh[i + 1]; k++) { int j = sa[k], y = t + d[i]; if (y <= lo[j]) continue; ll v = off[j] + y - lo[j]; if (lab[v] == LN && pf[eo[k] + t - lo[i]] > 0) { lab[v] = l; bq.push_back((int)v); } }
      for (int k = ph[i]; k < ph[i + 1]; k++) { int p = pred[k], x = t - d[p]; if (x <= lo[p] || x > hi[p]) continue; ll v = off[p] + x - lo[p]; if (lab[v] == LN) { lab[v] = l; bq.push_back((int)v); } } }
    cnt.assign(LN + 1, 0); for (ll v = 0; v < N; v++) cnt[lab[v]]++;
    std::fill(cur.begin(), cur.end(), 0); std::fill(head.begin(), head.end(), -1); top = 0; for (int i = 0; i < n; i++) for (ll v = off[i] + 1; v < off[i + 1] - 1; v++) if (ex[v] > 0) act(v);
  }
  // cost(i, t) for t in the window must be in c already: c[off[i] + t - lo[i]]. Returns the value of the cut, start times in s.
  ll solve(std::vector<int>& s) {
    LN = int(std::min<ll>(N + 1, 1 << 22)); head.assign(LN + 1, -1); if (!warm) { std::fill(ex.begin(), ex.end(), 0); std::fill(f.begin(), f.end(), 0); std::fill(pf.begin(), pf.end(), 0); if (sat) for (int i = 0; i < n; i++) for (ll v = off[i] + 1; v < off[i + 1] - 1; v++) { f[v] = c[v]; ex[v] -= c[v]; ex[v + 1] += c[v]; } }      // start with every cost arc full: what is too much and too little then lie close together
    for (int i = 0; i < n; i++) { ll v = off[i]; c[off[i + 1] - 1] = 0; ex[v + 1] += c[v] - f[v]; f[v] = c[v]; if (warm) for (v++; v < off[i + 1] - 1; v++) if (f[v] > c[v]) { ll g = f[v] - c[v]; f[v] = c[v]; ex[v] += g; ex[v + 1] -= g; } }
    aborted = false; if (stop && stop()) { aborted = true; return -1; } global(); work = 0; ll lim = 6 * N + ll(pf.size());
    while (top >= 0) {
      int v0 = head[top]; if (v0 < 0) { top--; continue; } ll v = v0; head[top] = nx[v]; if (lab[v] != top || ex[v] <= 0) continue; int i = tk[v], t = int(v - off[i]) + lo[i]; int S0 = sh[i], S1 = sh[i + 1], P0 = ph[i], P1 = ph[i + 1], na = 2 + (S1 - S0) + (P1 - P0);
      while (ex[v] > 0) {
        if (cur[v] >= na) {                                                                  // relabel
          int m = LN; if (c[v] > f[v]) m = std::min(m, lab[v + 1]); if (v - 1 > off[i]) m = std::min(m, lab[v - 1]);
          for (int k = S0; k < S1; k++) { int j = sa[k], y = t + d[i]; if (y > lo[j]) m = std::min(m, lab[off[j] + y - lo[j]]); }
          for (int k = P0; k < P1; k++) { int p = pred[k], x = t - d[p]; if (x > lo[p] && x <= hi[p] && pf[eo[pe[k]] + x - lo[p]] > 0) m = std::min(m, lab[off[p] + x - lo[p]]); }
          work += na + 4; relabels++; cur[v] = 0; if (--cnt[lab[v]] == 0 && gap) { gaps++; lab[v] = LN; break; } if (m + 1 >= LN) { lab[v] = LN; break; } lab[v] = m + 1; cnt[m + 1]++; continue;      // an empty level cuts everything above it off from the sinks
        }
        int a = cur[v]; ll u = -1, *fl = nullptr, g = ex[v]; int l1 = lab[v] - 1;
        if (a == 0) { if (c[v] > f[v] && lab[v + 1] == l1) { u = v + 1; g = std::min(g, ll(c[v]) - f[v]); f[v] += g; } }
        else if (a == 1) { if (v - 1 > off[i] && lab[v - 1] == l1) { u = v - 1; f[v - 1] -= g; } }
        else if (a < 2 + S1 - S0) { int k = S0 + a - 2, j = sa[k], y = t + d[i]; if (y > lo[j]) { ll z = off[j] + y - lo[j]; if (lab[z] == l1) { u = z; pf[eo[k] + t - lo[i]] += g; } } }
        else { int k = P0 + a - 2 - (S1 - S0), p = pred[k], x = t - d[p]; if (x > lo[p] && x <= hi[p]) { fl = &pf[eo[pe[k]] + x - lo[p]]; if (*fl > 0) { ll z = off[p] + x - lo[p]; if (lab[z] == l1) { u = z; g = std::min(g, *fl); *fl -= g; } } } }
        if (u < 0) { cur[v]++; continue; }
        ex[v] -= g; bool was = ex[u] > 0; ex[u] += g; if (!was && ex[u] > 0 && u < off[tk[u] + 1] - 1) act(u); if (ex[v] > 0) cur[v]++;
      }
      if (ex[v] > 0) act(v);
      if (work > lim) { if (stop && stop()) { aborted = true; warm = num_warm; return -1; } global(); work = 0; }
    }
    global(); ll val = 0; s.resize(n); for (int i = 0; i < n; i++) { int x = lo[i]; while (x < hi[i] && lab[off[i] + x + 1 - lo[i]] == LN) x++; s[i] = x; val += c[off[i] + x - lo[i]]; }
    std::vector<char>& in = mark; in.assign(N, 0); bq.clear(); for (int i = 0; i < n; i++) for (ll v = off[i]; v < off[i + 1] - 1; v++) if (v == off[i] || ex[v] > 0) { in[v] = 1; bq.push_back((int)v); }      // reached from what is left over
    for (size_t q = 0; q < bq.size(); q++) { ll v = bq[q]; int i = tk[v], t = int(v - off[i]) + lo[i]; auto go = [&](ll u) { if (!in[u]) { in[u] = 1; bq.push_back((int)u); } };
      if (c[v] > f[v]) go(v + 1); if (v > off[i]) go(v - 1);
      for (int k = sh[i]; k < sh[i + 1]; k++) { int j = sa[k], y = t + d[i]; if (y > lo[j]) go(off[j] + y - lo[j]); }
      for (int k = ph[i]; k < ph[i + 1]; k++) { int p = pred[k], x = t - d[p]; if (x > lo[p] && x <= hi[p] && pf[eo[pe[k]] + x - lo[p]] > 0) go(off[p] + x - lo[p]); } }
    s2.resize(n); for (int i = 0; i < n; i++) { int x = lo[i]; while (x < hi[i] && in[off[i] + x + 1 - lo[i]]) x++; s2[i] = x; } warm = num_warm; return val;
  }
  std::vector<char> mark; std::function<bool()> stop; bool aborted = false; bool num_warm = true, sat = true, gap = true; std::vector<int> cnt; ll gaps = 0;
};
