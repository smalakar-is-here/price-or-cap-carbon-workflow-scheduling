cd ~/CARBONLGMH_P3/pilot2b; PY=../../CARBONLGMH_R7/.venv/bin/python
for i in $(seq 1 300); do pgrep -f 'bash.*/pilot3/run3.sh' > /dev/null || break; sleep 5; done
bash shards.sh $PY main 12 0 8; tail -qn 1 log_main_12_0_*.txt; $PY p3_report2.py main_12_0
$PY - <<'P'
import pandas as pd, numpy as np, glob
a=pd.concat(map(pd.read_pickle,glob.glob('rows/main_12_0_*'))); b=pd.read_pickle('../pilot1/rows/main.pkl.gz'); b=b[b.week.isin(a.week.unique())]
for d in (a,b): d['fix']=np.where(d.feas,d.r,1.)
W=a.groupby(['arm','week']).fix.mean().unstack(0); V=b.groupby(['arm','week']).fix.mean().unstack(0); rng=np.random.default_rng(7)
print('open-loop baselines, here vs pilot 1:', {c:(round(W['open_cut'+c].mean(),4),round(V['plan_cut'+c].mean(),4)) for c in ('0.9','0.2')})
for n in ('loop_scen','loop_option'):
    x=(W[n]-V['plan_cut0.9']).values; print(n,'- pilot 1 plan_cut0.9: %+.4f [%+.4f, %+.4f]'%(x.mean(),*np.quantile(x[rng.integers(0,len(x),(10000,len(x)))].mean(1),[.025,.975])))
P
