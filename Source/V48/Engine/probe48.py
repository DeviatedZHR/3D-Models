"""Capture V47's pre-refit surfaces without touching either reference edition."""
from pathlib import Path
import sys,numpy as np,os,time
root=Path(__file__).resolve().parents[1]
import skin
sys.path.insert(0,str(root/'Baseline'/'Engine'))
skin.root=root
import build,refit
build.surface47.d.D=root/'Baseline'/'Anatomy'
old=refit.refit
def hook(a,X,m):
 v=old(a,X,m)
 save.update({'pre'+str(k):X[k].astype('f') for k in v})
 return v
refit.refit=hook
for id in sys.argv[1:]:
 save={}
 a=skin.read(id)
 raw,p,q,caps,m,cost=build.calc(a,24)
 for k in [938,939,940,941,942,944,946,959,960]:
  for label,v in [('base',raw[k]),('pose',raw[k]+p[k]),('final',raw[k]+p[k]+q[k])]:
   save[label+str(k)]=v.astype('f')
 np.savez(root/'Scratch'/('probe_'+id+'.npz'),**save)
 print(id,cost,flush=True)
