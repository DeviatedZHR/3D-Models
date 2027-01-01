import sys,os
from pathlib import Path
sys.path.insert(0,str(Path('../V53.2/Tools').resolve()))
from core532 import *
rr.load(P)
sc=next(x for x in B.scenes if x['trial']=='R1');activate(sc,0)
ob=ids(sc);arm=rigof(sc);o=ob['0972']
sys.path.insert(0,str(Path('Tools').resolve()))
sys.path.insert(0,str(Path('Temp').resolve()))
import armAlt as arms533,hits532,stretch532
res=arms533.apply(sc,ob);print('applied',res,flush=True)
d=dict(np.load(U/'R1.npz'));p=np.load(U/'filmR1.npy',mmap_mode='r');f=np.load(U/'trisR1.npy',mmap_mode='r')
idx=np.flatnonzero(d['ids'][d['part']]=='0972');start=idx[0]
edges=stretch532.groups(d,True)[0]['skinShoulder']-start
hits532.parts={k:v for k,v in hits532.parts.items() if '0972'in v}
def length(p):return np.linalg.norm(p[edges[:,0]]-p[edges[:,1]],axis=-1)
allh={};res=[];raw=[]
for frame in list(range(172)):
 activate(sc,frame);g=o.evaluated_get(C.evaluated_depsgraph_get());m=g.data
 v=morph10.coords(m.vertices).astype('f')
 m.calc_loop_triangles();tri=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',tri.ravel());tri+=start
 if frame==0:np.save("Temp/armAlt.npy",v)
 if frame==1:base=length(v)
 if frame>0:
  val=length(v)/base;res.append([frame,float(val.max()),float(np.quantile(val,.95)),int((val>2).sum())])
 if frame==171:
  q=np.load(U/'naturalR1.npz')['v'][0].copy();t=d['f'].copy()
 else:q=p[frame].copy();t=f[frame].copy()
 q[idx]=v;t[(t[:,0]>=start)&(t[:,0]<=idx[-1])]=tri;raw.append(v)
 a=hits532.sample(q,hits532.faces(d,t))
 count={k:z for k,z in a.items() if z}
 if count:allh[frame]=count
 if frame%30==0:print('frame',frame,'hits',count,flush=True)
print('hits',allh,flush=True);print('F130',res[129],'peak',max(res,key=lambda z:z[1]),flush=True)
np.save('Temp/armAltFull.npy',raw)
