"""Post hoc: the full method against hourly updating with simple rules (pilot 4 rows), and planned against actual risk. Score limited to 1."""
import glob, numpy as np, pandas as pd
rng=np.random.default_rng(7); K=["wf","w","D","gamma","cap"]
def ci(x): x=np.asarray(x); q=np.quantile(x[rng.integers(0,len(x),(10000,len(x)))].mean(1),[.025,.975]); return "%+.4f [%+.4f, %+.4f] weeks %d/%d"%(x.mean(),*q,(x<0).sum(),(x>0).sum())
S=("raw","cut0.9","cut0.8","cut0.5","margin","threshold")
for off in (1,0):
    a=pd.concat(map(pd.read_pickle,glob.glob(f"rows/eval_{off}_*.gz"))); b=pd.concat([pd.read_csv(f) for f in glob.glob(f"../kag/k4/**/main_12_{off}_*of40.csv.gz",recursive=True)]); b=b[b.arm.isin(S)].assign(arm=lambda z:"loop_"+z.arm)
    d=pd.concat([a[a.arm.isin(["full"])|a.arm.str.startswith("p2_")],b]); d["fix"]=np.where(d.feas,np.minimum(d.r,1),1)
    for cap in ("advance","hindsight"):
        W=d[d.cap==cap].groupby(["arm","week"]).fix.mean().unstack(0); L=[c for c in W if c.startswith("loop_")]; l=W[L].mean().idxmin(); p=W[[c for c in W if c[:3]=="p2_"]].mean().idxmin()
        print(off,cap,"simple hourly rules",W[L].mean().round(4).sort_values().to_dict()); print("   full -",l,ci(W.full-W[l]),"|",l,"-",p,ci(W[l]-W[p])); q=d[d.cap==cap].pivot_table(index="wf",columns="arm",values="fix"); print("   workflows better/worse",(q.full<q[l]).sum(),(q.full>q[l]).sum())
