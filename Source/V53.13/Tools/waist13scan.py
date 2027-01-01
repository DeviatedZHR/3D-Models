from pathlib import Path
import sys,time
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R.parent/'V53.12/Tools'))
from b12 import *
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'Tools'))
s,o,src=get12('Z1')
from mathutils.bvhtree import BVHTree
import json,math

dg=C.evaluated_depsgraph_get()
clip=o['0972'].copy()
for m in list(clip.modifiers):
 if m.type=='MASK':clip.modifiers.remove(m)
s.collection.objects.link(clip)
C.view_layer.update()
def vtx(ob,dg):
 m=ob.evaluated_get(dg).data
 normals=np.array([v.normal[:] for v in m.vertices])
 return (*geom(ob,dg),normals)
dg=C.evaluated_depsgraph_get()
u,t,n=vtx(o['0972'],dg)
r=coords(clip,dg);raw=r
Rz=np.array([918,950,980,1000,1030,1075,1140,1180])
a=u[t].mean(1);f=t[(a[:,2]>910)&(a[:,2]<1195)&(abs(a[:,0])<172)]
i=np.unique(f);allp=np.array([np.linalg.norm(r-p,axis=1).argmin()for p in u[i]])
print('coord id check',len(i),i.min(),i.max(),np.max(abs(r[allp]-u[i])),np.max(abs(i-allp)),(i!=allp).sum(),flush=True)
print('skin patches',len(f),np.min(u[f,2]),np.max(u[f,2]),flush=True)
B.objects.remove(clip,do_unlink=True)
for j in [0,155,160,138,163,150,165,37,85,171]:
 s.frame_set(j);dg=C.evaluated_depsgraph_get()
 v,t,n=vtx(o['0972'],dg)
 tr={l:tree(*geom(o[l],dg)) for l in ['0972','0973','Dress','0940']}
 for thick in [.3,.09,.03]:
  q=v+thick*n
  a=tree(q,f)
  log={l:hits(a,tr[l])for l in tr}
  log['self']=selfcheck(a,f)
  out=[(l,len(x),u[f[x[:,0]],2].min().round(1),u[f[x[:,0]],2].max().round(1))for l,x in log.items()if len(x)]
  print('scan',j,thick,out,flush=True)

