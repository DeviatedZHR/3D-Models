from pathlib import Path
import sys
root=Path('D:/model/V53.1')
sys.path[:0]=[str(root/'Tools'),str(root.parent/'V53/Tools')];sys.dont_write_bytecode=True
from core53 import *
from sleeve12 import points,spin,mesh,frame
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='P3');activate(sc,171)
ob=ids(sc);o=ob['0972'];m=o.data;sk=m.shape_keys
import hits53 as hit,body531
p=points(mesh(o));pars=[float(z)for z in args]
print('action',body531.apply(sc,ob,*pars),flush=True)
hit.parts={k:v for k,v in hit.parts.items()if '0972' in v}
names=set('/'.join(hit.parts.values()).split('/'));hits={}
for j in [171,0,1,2,3,5,8,10,13,14,25,37,61,65,75,85,100,105,110,115,120,121,130,137,150,160,170]+[i for i in range(171)]:
 activate(sc,j);v=[];g={};i=0
 for n in names:
  m=mesh(ob[n]);q=points(m);v.append(q);m.calc_loop_triangles();ix=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',ix.ravel())
  g[n]=(slice(i,i+len(q)),ix,ix.tolist());i+=len(q)
  if j==171 and n=='0972':np.savez(root/'Temp/bodyposed.npz',p=q,f=ix)
 xyz=np.concatenate(v)
 info={n:t for n,t in hit.sample(xyz,g).items()if t}
 if info:
  for n,t in info.items():hits.setdefault(n,{})[j]=t
  if j>0 and len(hits)<6:print(j,info,flush=True)
 if j==170:print('HITS',hits,flush=True)
