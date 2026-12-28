// Checks the cut against exhaustive search on small random problems, with prices that change from call to call, on the unit grid and on coarser grids around a feasible schedule.
#include "cut.hpp"
#include <cstdio>
#include <random>
#include <functional>
int main() {
  std::mt19937 g(5); auto R = [&](int a, int b) { return int(g() % (b - a + 1)) + a; }; long bad = 0, tests = 0;
  for (int rep = 0; rep < 5000; rep++) {
    int n = R(1, 6), T = R(8, 14); std::vector<int> d(n), ph(n + 1), pa, sh(n + 1), sa; for (int& x : d) x = R(1, 3); std::vector<std::vector<int>> P(n), Q(n); for (int j = 0; j < n; j++) for (int i = 0; i < j; i++) if (R(0, 2) == 0) { P[j].push_back(i); Q[i].push_back(j); }
    for (int i = 0; i < n; i++) { for (int x : P[i]) pa.push_back(x); ph[i + 1] = pa.size(); for (int x : Q[i]) sa.push_back(x); sh[i + 1] = sa.size(); }
    std::vector<int> es(n, 0), ls(n), b(n); for (int i = 0; i < n; i++) for (int p : P[i]) es[i] = std::max(es[i], es[p] + d[p]); bool ok = true; for (int i = n - 1; i >= 0; i--) { ls[i] = T - d[i]; for (int q : Q[i]) ls[i] = std::min(ls[i], ls[q] - d[i]); ok &= ls[i] >= es[i]; } if (!ok) continue;
    for (int i = 0; i < n; i++) { int lo = es[i]; for (int p : P[i]) lo = std::max(lo, b[p] + d[p]); b[i] = R(lo, ls[i]); } int B = R(1, 3); if (B == 1) b = es;
    std::vector<int> kl(n), kh(n); auto fl = [](int x, int y) { return x >= 0 ? x / y : -((-x + y - 1) / y); }; for (int i = 0; i < n; i++) { kl[i] = -((b[i] - es[i]) / B); for (int p : P[i]) kl[i] = std::max(kl[i], kl[p] - fl(b[i] - b[p] - d[p], B)); } for (int i = n - 1; i >= 0; i--) { kh[i] = (ls[i] - b[i]) / B; for (int q : Q[i]) kh[i] = std::min(kh[i], kh[q] + fl(b[q] - b[i] - d[i], B)); }
    StartCut K(n, ph, pa, sh, sa); std::vector<int> lo(n), hi(n); for (int i = 0; i < n; i++) { K.K[i] = kh[i] - kl[i]; lo[i] = b[i] + kl[i] * B; hi[i] = b[i] + kh[i] * B; if (K.K[i] < 0) bad++; } for (int i = 0; i < n; i++) for (int k = sh[i]; k < sh[i + 1]; k++) K.a[k] = -fl(lo[sa[k]] - lo[i] - d[i], B); K.shape(); K.sat = rep & 1;
    std::vector<int> s; std::vector<std::vector<int>> c(n); for (int i = 0; i < n; i++) for (int t = 0; t < T; t++) c[i].push_back(R(0, 9));
    for (int call = 0; call < 5; call++) {
      for (int i = 0; i < n; i++) for (int k = 0; k <= K.K[i]; k++) { int t = lo[i] + k * B; if (call && R(0, 2) == 0) c[i][t] = R(0, 9); K.cost(i, k) = c[i][t]; }
      long v = K.solve(s), best = 1e9; std::vector<int> x(n); std::function<void(int, long)> go = [&](int i, long z) { if (i == n) { best = std::min(best, z); return; } for (int t = lo[i]; t <= hi[i]; t += B) { bool f = true; for (int p : P[i]) f &= x[p] + d[p] <= t; if (f) { x[i] = t; go(i + 1, z + c[i][t]); } } }; go(0, 0);
      for (auto& q : {s, K.s2}) { long z = 0; bool f = true; for (int i = 0; i < n; i++) { int t = lo[i] + q[i] * B; z += c[i][t]; for (int p : P[i]) f &= lo[p] + q[p] * B + d[p] <= t; } if (z != best || !f || v != best) bad++; } tests++;
    }
  }
  printf("tests %ld wrong %ld\n", tests, bad);
}
