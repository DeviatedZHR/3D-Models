"""Read-only comparison of final file and all meshes underlying published motion frames."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent));sys.dont_write_bytecode=True
from core533 import *
from sleeve12 import mesh,points
rr.load(P)
report={}
for sc in B.scenes:
 k=sc['trial'];d=np.load(U/(k+'.npz'));tags=d['ids'].tolist();ob=ids(sc)
 v=np.load(U/('film'+k+'.npy'),mmap_mode='r');rest=np.load(U/('natural'+k+'.npz'))['v']
 assert tags==sorted(ob)
 delta=0.;extra=0.
 if k in ('S0','S1'):
  sewn=next(o for o in sc.objects if o.get('surface53'))
  assert sewn.data.materials[0]==ob['Dress'].data.materials[0]
  assert {'UVMap','Panel','Cut'}==set(sewn.data.uv_layers.keys())
  vv=np.load(U/('sewn'+k+'.npz'))['v']
 for f in range(175):
  activate(sc,f);dg=C.evaluated_depsgraph_get()
  pos=[]
  for n in tags:
   o=ob[n].evaluated_get(dg);w=np.asarray(o.matrix_world)
   pos.append(morph10.coords(o.data.vertices)@w[:3,:3].T+w[:3,3]*1000)
  expect=v[f] if f<171 else rest[f-171]
  delta=max(delta,float(abs(np.concatenate(pos).astype('f')-expect).max()))
  if k in ('S0','S1') and f<172:extra=max(extra,float(abs(points(mesh(sewn))-vv[f]).max()))
 assert max(delta,extra)<.001,(k,delta,extra)
 report[k]=dict(tracked=len(v[0]),frames=175,error_mm=delta,sewn_frames=172 if k in ('S0','S1')else 0,sewn_error_mm=extra)
 print(k,report[k],flush=True)
rr.dump(D/'Audit/reopened.json',dict(sha256=rr.sha(P),models=report))
