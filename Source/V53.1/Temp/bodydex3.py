from pathlib import Path
import sys
root=Path('D:/model/V53.1')
sys.path[:0]=[str(root/'Tools'),str(root.parent/'V53/Tools')];sys.dont_write_bytecode=True
from core53 import *
from sleeve12 import points,spin,mesh,frame
rr.load(root/"Temp/all1.blend");sc=next(s for s in B.scenes if s['trial']=='Q1');activate(sc,171)
ob=ids(sc);o=ob['0972'];m=o.data;sk=m.shape_keys
sys.path.insert(0,str(root/"Temp"));import bodyvariant3 as dermis531,hits53 as hit
e=np.empty((len(m.edges),2),'i');m.edges.foreach_get('vertices',e.ravel())
frame(sc,1);p=points(mesh(o));L=lambda a:np.linalg.norm(a[e[:,0]]-a[e[:,1]],axis=1);w=L(p)
x,y,z=p[e].mean(1).T;flag=(w>2)&(abs(x)>=70)&(abs(x)<=200)&(z>=1150)&(z<1390)
print(dermis531.apply(sc,ob,*map(float,args)),flush=True)
hit.parts={k:v for k,v in hit.parts.items()if '0972' in v}
names=set('/'.join(hit.parts.values()).split('/'));hits={};res={}
for j in [37,13,20,25,30,33,85,171]+list(range(12,62))+list(range(78,105)):
 activate(sc,j);v=[];g={};i=0
 for n in names:
  m=mesh(ob[n]);q=points(m);v.append(q);m.calc_loop_triangles();ix=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',ix.ravel())
  g[n]=(slice(i,i+len(q)),ix,ix.tolist());i+=len(q)
  if n=='0972':R=L(q)[flag]/w[flag]
 xyz=np.concatenate(v);info={n:t for n,t in hit.sample(xyz,g).items()if t}
 res[j]=[float(R.max()),int((R>2).sum())]
 if info:hits[j]=info
 if info or j in [37,13,20,25,30,33,85,171]:print(j,info,*res[j],flush=True)
print('HITS',hits,'MAX',max(r[0]for r in res.values()),max(r[1]for r in res.values()),flush=True)