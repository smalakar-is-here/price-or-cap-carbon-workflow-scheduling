// Front end for CaWoSched instances (fixed mapping). The instance is built by the authors' own class (CaWoSched, commit dfc8e49), so both methods see the same problem.
// usage: pricecut DAG MAPPING SETUP SECONDS [key=value ...]   SECONDS: processor time of the whole run, reading and setup included; prints one CSV line; out=FILE writes the start times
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
#include "pricecut.hpp"
using namespace std;

int main(int c, char** v) {
  if (c < 5) { fprintf(stderr, "usage: pricecut DAG MAPPING SETUP SECONDS [key=value]\n"); return 1; }
  pc::Opt o(c, v, 5); MultiMachineSchedulingWithoutFreezing M(v[1], v[2], v[3], 1); pc::Inst I; int n = I.n = M.G.getNumNodes(); I.T = M.deadline; I.d.resize(n); I.w.resize(n); I.es.resize(n); I.ls.resize(n); I.r.resize(I.T); I.ph = I.sh = vector<int>(n + 1);
  for (int i = 0; i < n; i++) {
    I.d[i] = M.G.nodeWeights[i]; I.w[i] = M.PDynamic[M.processors_of_tasks[i]]; I.es[i] = M.EST_LST[i].first; I.ls[i] = M.EST_LST[i].second;
    for (auto& x : M.G.adjList_inNeighbors[i]) I.pa.push_back(x.id); I.ph[i + 1] = I.pa.size(); for (auto& x : M.G.adjList_outNeighbors[i]) I.sa.push_back(x.id); I.sh[i + 1] = I.sa.size();
  }
  for (int l = 0; l < M.numSubintervals; l++) for (int t = M.splitPoints[l]; t < M.splitPoints[l + 1] && t < I.T; t++) I.r[t] = M.subintervalBudgets[l] - M.basePower;
  for (int i = 0; i < n; i++) if (I.ls[i] < I.es[i]) { printf("INFEASIBLE\n"); return 2; }
  pc::Result R = pc::solve(I, .98 * max(.01, atof(v[4]) - pc::Clk::now()), o); if (o.count("out")) { ofstream f(o.o["out"]); for (int x : R.start) f << x << "\n"; } bool ok = pc::valid(I, R.start, R.cost);
  printf("ours,%d,%d,%lld,%lld,%lld,%.3f,%lld,%.3f,%d,%.1f,%lld,%d,%d,%d,%lld,%s\n", n, I.T, R.cost, R.asap, R.alap, R.time, R.its, R.acc, ok, M.setupTimeCommunicationSetting, R.bounded ? R.bound : -1, R.proven, R.win, R.all, R.cutbest, R.how.c_str()); return ok ? 0 : 3;
}
