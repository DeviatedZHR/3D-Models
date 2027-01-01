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

def vert(ob,dg):
 mesh=ob.evaluated_get(dg).data
 normals=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('normal',normals.ravel())
 return (*geom(ob,dg),normals)
s.frame_set(0)
u,t,_=vert(o['0972'],C.evaluated_depsgraph_get())
a=u[t].mean(1);f=t[(a[:,2]>915)&(a[:,2]<1172)&(abs(a[:,0])<172)]
ids=np.unique(f);faces=np.searchsorted(ids,f)
print('patch',len(ids),len(f),u[ids].min(0),u[ids].max(0),flush=True)
offset=np.full(len(ids),.24)
worst=[];cut=[]
for j in [0,160*8,*[i*8 for i in range(1,130)],*[i for i in range(1040,1369)if i!=1280]]:
 s.frame_set(j//8,subframe=j%8*.125);dg=C.evaluated_depsgraph_get()
 v,t,n=vert(o['0972'],dg)
 tr={l:tree(*geom(o[l],dg)) for l in ['0973','Dress','0940']}
 for it in range(14):
  p=v[ids]+n[ids]*offset[:,None];tw=tree(p,faces)
  log={l:hits(tw,tr[l])for l in tr}
  bad=[faces[x[:,0]].ravel() for l,x in log.items()if len(x)]
  if not bad:break
  b=np.unique(np.concatenate(bad))
  if it==13:print('WARNING',j/8,len(b),flush=True)
  offset[b]*=.76
  if offset.min()<.024:worst.append((j/8,offset.min(),u[ids[b]].round(1).tolist()))
  cut.append([j/8,it,len(b)])
 if j%160==0:print(j/8,offset.min(),len(cut),len(worst),flush=True)
np.savez(R/'Tools/waist13fields.npz',src=ids,faces=faces,mm=offset,base=u[ids])
print('last',np.percentile(offset,[0,1,3,10,25,50,90]),len(cut),len(worst),worst[:1],flush=True)

