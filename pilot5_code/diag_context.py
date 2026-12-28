"""Do the errors of the last 24 h predict the next errors? 2024 H2 only; fit on Jul-Sep, checked on Oct-Dec."""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, pickle, r7_final as R
m=R.matrix("main",False); M,ix=m.values,m.index; mod=pickle.load(open("models/main.pkl","rb")); f=lambda j:R.predict({**mod,"nets":{}},R.feats(M,ix,j))["ridge"][0]
at=lambda q: ix.get_loc(pd.Timestamp(q,tz="UTC"))
q=np.array([j for j in range(at("2024-07-03"),at("2025-01-01")-R.H+1,5) if not np.isnan(M[j-24-R.LAG:j+R.H]).any()])
e=np.stack([M[j:j+R.H] for j in q])-f(q); p=np.stack([M[j-24:j-24+R.H] for j in q])-f(q-24); c=p[:,:24]          # c: errors of yesterday's forecast, all known at j
X=np.concatenate([c.mean(1),c[:,-6:].mean(1)],1); cut=at("2024-10-01"); a=q+R.H<=cut; b=q>=cut; print("paths",len(q),a.sum(),b.sum(),"zones",e.shape[2])
for n,(i,k) in dict(h0_6=(0,6),h6_24=(6,24),h24_48=(24,48),h48_72=(48,72),h0_72=(0,72)).items():
    y=e[:,i:k].mean(1); A=np.c_[np.ones(a.sum()),X[a]]; w=np.linalg.lstsq(A,y[a],rcond=None)[0]; h=np.c_[np.ones(b.sum()),X[b]]@w
    print(n,"sd",y[b].std(0).round(1),"corr",[round(float(np.corrcoef(c.mean(1)[:,z],y[:,z])[0,1]),2) for z in range(e.shape[2])],"held-out R2 vs train mean",(1-((y[b]-h)**2).sum(0)/((y[b]-y[a].mean(0))**2).sum(0)).round(3))
