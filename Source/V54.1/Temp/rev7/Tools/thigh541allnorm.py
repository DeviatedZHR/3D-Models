from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from b16 import geom,coords,hits,tree,selfcheck
from studio535 import shot,engine
import thigh541
R=ROOT541;T=R/'Temp'
s,o=load541('B1',out);b16.activate(s,171)
ob=o['0972']

def get():
 out=[]
 for time in range(172):
  b16.activate(s,time);dg=C.evaluated_depsgraph_get()
  p,f=geom(ob,dg);m=ob.evaluated_get(dg).data
  n=np.empty((len(m.loops),3),'f');m.corner_normals.foreach_get('vector',n.ravel());i=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',i);out.append((p,f,n,i))
 return out
assert not ob.get('KS541Thigh');a=get();b16.activate(s,171);thigh541.apply(s,o);b=get()
for j,((p,f,n,i),(v,w,q,r))in enumerate(zip(a,b)):
 xyz=a[171][0]
 assert np.array_equal(f,w)and np.array_equal(i,r)
 z=xyz[i,2];x=xyz[i,0];m=(z<680)|(z>860)|(x>=0)
 dn=np.linalg.norm(q-n,axis=1)
 d=np.linalg.norm(p-v,axis=1)
 bad=np.flatnonzero(m&(dn>.001))
 for kk in bad[:8]:
  print('bad_normal',kk,int(i[kk]),xyz[i[kk]],n[kk],q[kk],flush=True)
 print(j,'outside',dn[m].max(),'affected',np.count_nonzero(dn>.00001), 'moved',np.count_nonzero(d>.0001),d.max(),flush=True)
