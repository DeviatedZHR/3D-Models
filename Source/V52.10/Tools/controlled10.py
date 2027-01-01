"""Evaluate uncorrected A0 upper-arm drivers on every variant. No scene saves."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).parent))
from core10 import *
rr.load(P);src=next(s for s in B.scenes if s['trial']=='A0')
ns=['DEF-'+u+'.'+s for s in 'LR'for u in ['UpperArm_1','Forearm_1','Shoulder']]
poses={}
for f in [1,37]:
 activate(src,f);poses[f]={n:rigof(src).pose.bones[n].matrix_basis.copy()for n in ns}
for s in B.scenes:
 k=s['trial'];obs=ids(s);p=[];j=[];a=np.load(U/(k+'.npz'))
 for f in [1,37]:
  activate(s,f);arm=rigof(s)
  for name,v in poses[f].items():arm.pose.bones[name].matrix_basis=v
  C.view_layer.update();dg=C.evaluated_depsgraph_get()
  v=[]
  for n in sorted(obs):
   o=obs[n].evaluated_get(dg);mat=np.array(o.matrix_world)
   v.append(morph10.coords(o.data.vertices)@mat[:3,:3].T+1000*mat[:3,3])
  p.append(np.concatenate(v).astype('f'))
  j.append([np.array(arm.pose.bones['DEF-'+key+'.L'].head)*1000 for key in ['UpperArm_1','Forearm_1','Wrist']])
  print(k,f,np.round(j[-1],1),abs(p[-1]-a['v'][a['frames'].tolist().index(f)]).max(),flush=True)
 np.savez(U/('fixed'+k+'.npz'),v=p,joints=j)

