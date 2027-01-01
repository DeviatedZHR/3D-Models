from pathlib import Path
import sys
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parents[1]/'Tools'),str(here)]
import assembly as A,trial3
A.curve529=trial3
from start529 import *
sc=original();srcs={s['trial']:s for s in B.scenes}
for j in [3,2,1]:
 inst=A.clone(sc,'J'+str(j))
 print(A.create(inst,srcs,j))
 for frame in [1,13,25,37,85,6,18,30,34,90,100,104]:
  inst.frame_set(frame);C.view_layer.update()
  m=v8.meshdata(inst);p=v8.panels(m)
  out={}
  for n in ['0972','Dress','0937','0940','0943']:
   v,f=m[n];v=v*[1000,-1000,1000];g=v[f];h=g.mean(1)
   mask=(abs(h[:,0])<100)&(h[:,2]>1230)&(h[:,2]<1390)&(h[:,1]>20)
   ix=np.flatnonzero(mask)
   mesh=BVHTree.FromPolygons(v.tolist(),f[mask].tolist(),all_triangles=True)
   pairs=np.array(mesh.overlap(mesh),dtype=int).reshape(-1,2);i,a=ix[pairs[pairs[:,0]<pairs[:,1]]].T
   d=np.linalg.norm(g[i,:,None,:]-g[a,None,:,:],axis=3).min((1,2))
   out[n]=np.c_[i[d>.002],a[d>.002]].tolist()
  print('self',j,frame,{k:len(v)for k,v in out.items()},flush=True)
  for n,b in out.items():
   if n=='0937' and len(b)==5 or not b:continue
   print('EXTRA',n,b[:8])
  hits=v8.contacts(m,{'Metal','Seat','Pin'})
  print(j,frame,hits['hits'],{n:len(v)for n,v in p.items()},flush=True)
  for n,v in p.items():
   a,b=n.split('/')
   g=m[a][0][m[a][1][np.array(v)[:,0]]].mean(1)*[1e3,-1e3,1e3]
   print(n,g.min(0).round(2),g.max(0).round(2),g.mean(0).round(2),flush=True)
  for n,ex in hits['examples'].items():print(n,ex[:2],flush=True)

