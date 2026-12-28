# size of the full network (starts of all tasks and transfers) in the test cases with the longest deadlines; reads the instances only
import glob,re,os
from lb15 import build, es_ls
E="experiments"; out=[]
for g in ("atacseq30000","methylseq30000","atacseq25000","methylseq25000","eager20000"):
    for z,s in (("small","s1"),("large","s2")):
        F=glob.glob(f"{E}/Profiles/{g}_{z}/*.input"); T=lambda f:int(os.path.basename(f).split("_")[3]); f=max(F,key=T)
        N,d,pw,A,H,r,bcc,amb=build(f"{E}/SchedulingGraphs/{g}{s}.dot",f"{E}/Mappings/{g}_mapping_{z}.txt",f); es,ls=es_ls(d,A,H); out.append((int((ls-es+2).sum()),g,z,H,N,len(d))); print(out[-1],flush=True)
print("largest",max(out))
