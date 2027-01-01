"""Extract the user's original V46 bind palette, before the new body layer. Reproducible with V47's retained source GLB."""
import sys,numpy as np,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'Engine'))
from skin import *
D={}
for k in [559,844,848,849,850,938,939,959,960,961,962,963,964]:
 p=xyz[sel(k)];f=tris(k)
 _,i,m=np.unique((p*1.e6).round(),axis=0,return_index=True,return_inverse=True);m=m.ravel()
 ix=ids[sel(k)][i];a=w[sel(k)][i]
 # Aggregate seam weights across all coincident exported vertices and compare with their representative.
 wd=np.zeros((len(p),len(bind)),float);np.add.at(wd,(np.arange(len(p))[:,None],ids[sel(k)]),w[sel(k)])
 diff=np.max(abs(wd-wd[i[m]]),axis=1)
 for key,data in dict(pos=p[i],faces=m[f],ids=ix,weights=a,seam=diff).items():D[str(k)+key]=data
for k,v in np.load(P.parent/'Body/support.npz').items():D['971'+k]=v
D['bind']=bind
(P/'Scratch').mkdir(exist_ok=True)
np.savez_compressed(P/'Scratch/f46.npz',**D)

