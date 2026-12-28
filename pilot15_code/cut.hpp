// Least sum of c_i(k_i) over integers 0 <= k_i <= K_i with k_j >= k_i + a_e for every order e = (i, j).
// This is the start-time problem on any grid: start of task i = base_i + step * k_i. Solved as a minimum cut (Moehring, Schulz, Stork, Uetz 2003) in a network
// with one node per task and grid point, whose arcs are computed and not stored. Highest-label push-relabel, first phase only: gives the cut, not a flow.
// Later calls start from the flow of the call before: capacity that has shrunk leaves too much at its tail and too little at its head, and nodes with too little act as sinks.
#pragma once
#include <cstdint>
#include <vector>
#include <algorithm>
#include <functional>
struct StartCut {
  typedef int64_t ll; struct Node { ll ex, f; int c, lab, nx, tk; }; int n; const std::vector<int>&ph, &pa, &sh, &sa; std::vector<int> pe, pred, K, a; std::vector<ll> off, eo; ll N = 0, work = 0, relabels = 0, globals = 0;   // pe: edge number of each entry of the predecessor list
  std::vector<Node> v; std::vector<uint16_t> cur; std::vector<ll> pf; std::vector<int> head, cnt, bq, s2; std::vector<char> in; int top = 0, LN = 0; bool warm = false, keep = true, aborted = false, sat = false; std::function<bool()> stop;                 // s2: the other extreme among the least cuts
  StartCut(int n_, const std::vector<int>& ph_, const std::vector<int>& pa_, const std::vector<int>& sh_, const std::vector<int>& sa_) : n(n_), ph(ph_), pa(pa_), sh(sh_), sa(sa_) {
    std::vector<int> ptr(ph.begin(), ph.end() - 1); pe.assign(pa.size(), 0); pred.assign(pa.size(), 0); for (int i = 0; i < n; i++) for (int k = sh[i]; k < sh[i + 1]; k++) { int q = ptr[sa[k]]++; pe[q] = k; pred[q] = i; } a.assign(sa.size(), 0); K.assign(n, 0);
  }
  void shape() {                                                                             // after K and a (one shift per entry of the successor list) are set
    off.assign(n + 1, 0); for (int i = 0; i < n; i++) off[i + 1] = off[i] + K[i] + 2; N = off[n]; eo.assign(sa.size() + 1, 0); for (int i = 0; i < n; i++) for (int k = sh[i]; k < sh[i + 1]; k++) eo[k + 1] = K[i] + 1; for (size_t k = 0; k < sa.size(); k++) eo[k + 1] += eo[k];
    v.resize(N); cur.resize(N); in.resize(N); pf.resize(eo.back()); for (int i = 0; i < n; i++) for (ll u = off[i]; u < off[i + 1]; u++) v[u].tk = i; warm = false;
  }
  int& cost(int i, int k) { return v[off[i] + k].c; }
  inline void act(ll u) { int l = v[u].lab; if (l >= LN) return; v[u].nx = head[l]; head[l] = (int)u; if (l > top) top = l; }
  void global() {                                                                            // exact distance to the sinks
    globals++; for (Node& x : v) x.lab = LN; bq.clear(); for (int i = 0; i < n; i++) { v[off[i + 1] - 1].lab = 0; bq.push_back(int(off[i + 1] - 1)); if (warm) for (ll u = off[i] + 1; u < off[i + 1] - 1; u++) if (v[u].ex < 0) { v[u].lab = 0; bq.push_back((int)u); } }
    for (size_t q = 0; q < bq.size(); q++) { ll u = bq[q]; int i = v[u].tk, l = v[u].lab + 1, x = int(u - off[i]); auto go = [&](ll z) { v[z].lab = l; bq.push_back((int)z); };
      if (x > 1 && v[u - 1].lab == LN && v[u - 1].c > v[u - 1].f) go(u - 1);
      if (x <= K[i] && v[u + 1].lab == LN) go(u + 1);
      if (x <= K[i]) for (int k = sh[i]; k < sh[i + 1]; k++) { int y = x + a[k]; if (y < 1) continue; ll z = off[sa[k]] + y; if (v[z].lab == LN && pf[eo[k] + x] > 0) go(z); }
      for (int k = ph[i]; k < ph[i + 1]; k++) { int p = pred[k], y = x - a[pe[k]]; if (y < 1 || y > K[p]) continue; ll z = off[p] + y; if (v[z].lab == LN) go(z); } }
    cnt.assign(LN + 1, 0); std::fill(cur.begin(), cur.end(), 0); std::fill(head.begin(), head.end(), -1); top = 0; for (ll u = 0; u < N; u++) cnt[v[u].lab]++;
    for (int i = 0; i < n; i++) for (ll u = off[i] + 1; u < off[i + 1] - 1; u++) if (v[u].ex > 0) act(u);
  }
  ll solve(std::vector<int>& s) {                                                            // value of the least sum, positions in s and s2; -1 if stopped
    LN = int(std::min<ll>(N + 1, 1 << 22)); head.assign(LN + 1, -1); aborted = false; if (!warm) { for (Node& x : v) x.ex = x.f = 0; std::fill(pf.begin(), pf.end(), 0); if (sat) for (int i = 0; i < n; i++) for (ll u = off[i] + 1; u < off[i + 1] - 1; u++) { v[u].f = v[u].c; v[u].ex -= v[u].c; v[u + 1].ex += v[u].c; } }
    for (int i = 0; i < n; i++) { ll u = off[i]; v[off[i + 1] - 1].c = 0; v[u + 1].ex += v[u].c - v[u].f; v[u].f = v[u].c; if (warm) for (u++; u < off[i + 1] - 1; u++) if (v[u].f > v[u].c) { ll g = v[u].f - v[u].c; v[u].f = v[u].c; v[u].ex += g; v[u + 1].ex -= g; } }
    if (!warm) { warm = true; global(); } else global(); work = 0; ll lim = 6 * N + ll(pf.size()), look = 2000000; if (stop && stop()) { aborted = true; return -1; }
    while (top >= 0) {
      int u0 = head[top]; if (u0 < 0) { top--; continue; } ll u = u0; Node& V = v[u]; head[top] = V.nx; if (V.lab != top || V.ex <= 0) continue; int i = V.tk, x = int(u - off[i]), S0 = sh[i], S1 = sh[i + 1], P0 = ph[i], P1 = ph[i + 1], na = 2 + (S1 - S0) + (P1 - P0);
      while (V.ex > 0) {
        if (cur[u] >= na) {                                                                  // relabel
          int m = LN; if (V.c > V.f) m = std::min(m, v[u + 1].lab); if (x > 1) m = std::min(m, v[u - 1].lab);
          for (int k = S0; k < S1; k++) { int y = x + a[k]; if (y >= 1) m = std::min(m, v[off[sa[k]] + y].lab); }
          for (int k = P0; k < P1; k++) { int p = pred[k], y = x - a[pe[k]]; if (y >= 1 && y <= K[p] && pf[eo[pe[k]] + y] > 0) m = std::min(m, v[off[p] + y].lab); }
          work += na + 4; relabels++; cur[u] = 0; if (--cnt[V.lab] == 0 || m + 1 >= LN) { V.lab = LN; break; } V.lab = m + 1; cnt[m + 1]++; continue;                  // an empty level cuts everything above it off from the sinks
        }
        int e = cur[u], l1 = V.lab - 1; ll z = -1, g = V.ex;
        if (e == 0) { if (V.c > V.f && v[u + 1].lab == l1) { z = u + 1; g = std::min(g, V.c - V.f); V.f += g; } }
        else if (e == 1) { if (x > 1 && v[u - 1].lab == l1) { z = u - 1; v[z].f -= g; } }
        else if (e < 2 + S1 - S0) { int k = S0 + e - 2, y = x + a[k]; if (y >= 1) { ll t = off[sa[k]] + y; if (v[t].lab == l1) { z = t; pf[eo[k] + x] += g; } } }
        else { int k = P0 + e - 2 - (S1 - S0), p = pred[k], y = x - a[pe[k]]; if (y >= 1 && y <= K[p]) { ll& F = pf[eo[pe[k]] + y]; if (F > 0) { ll t = off[p] + y; if (v[t].lab == l1) { z = t; g = std::min(g, F); F -= g; } } } }
        if (z < 0) { cur[u]++; continue; }
        V.ex -= g; Node& Z = v[z]; bool was = Z.ex > 0; Z.ex += g; if (!was && Z.ex > 0 && z < off[Z.tk + 1] - 1) act(z); if (V.ex > 0) cur[u]++;
      }
      if (V.ex > 0) act(u);
      if (work > look) { if (stop && stop()) { aborted = true; warm = keep; return -1; } look = work + 2000000; } if (work > lim) { global(); work = 0; look = 2000000; }
    }
    global(); ll val = 0; s.resize(n); s2.resize(n); for (int i = 0; i < n; i++) { int x = 0; while (x < K[i] && v[off[i] + x + 1].lab == LN) x++; s[i] = x; val += v[off[i] + x].c; }
    std::fill(in.begin(), in.end(), 0); bq.clear(); for (int i = 0; i < n; i++) for (ll u = off[i]; u < off[i + 1] - 1; u++) if (u == off[i] || v[u].ex > 0) { in[u] = 1; bq.push_back((int)u); }      // reached from what is left over
    for (size_t q = 0; q < bq.size(); q++) { ll u = bq[q]; int i = v[u].tk, x = int(u - off[i]); auto go = [&](ll z) { if (!in[z]) { in[z] = 1; bq.push_back((int)z); } };
      if (v[u].c > v[u].f) go(u + 1); if (x > 0) go(u - 1);
      for (int k = sh[i]; k < sh[i + 1]; k++) { int y = x + a[k]; if (y >= 1) go(off[sa[k]] + y); }
      for (int k = ph[i]; k < ph[i + 1]; k++) { int p = pred[k], y = x - a[pe[k]]; if (y >= 1 && y <= K[p] && pf[eo[pe[k]] + y] > 0) go(off[p] + y); } }
    for (int i = 0; i < n; i++) { int x = 0; while (x < K[i] && in[off[i] + x + 1]) x++; s2[i] = x; } warm = keep; return val;
  }
};
