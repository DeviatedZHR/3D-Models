import sys
sys.path.insert(0,'Tools')
from core13 import *
from mathutils.bvhtree import BVHTree
rr.load(U/'test3.blend');sc=next(s for s in B.scenes if s['trial']=='U1');activate(sc,171);obs=ids(sc)
from sleeve12 import points,mesh
def surf(n):
 m=mesh(obs[n]);m.calc_loop_triangles();f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 return points(m),f.tolist()
def tree(p,f):return BVHTree.FromPolygons((p*.001).tolist(),f,all_triangles=True)
ts={n:tree(*surf(n)) for n in ['0940','0953','0972','0935','0936','0941','0942']}
for n in ['0938','0939']:
 p,f=surf(n);m=obs[n].data.shape_keys
 k=next(k for k in m.key_blocks if '袖内缘' in k.name);k.mute=True;C.view_layer.update()
 b,_=surf(n)
 for end in (225,230,235,240,245,250,265):
  w=np.clip((end-np.abs(b[:,0]))/42,0,1)
  q=b+(p-b)*(w*w*(3.-2.*w))[:,None]
  t=tree(q,f)
  print(n,end,{j:len(t.overlap(tt)) for j,tt in ts.items() if len(t.overlap(tt))})

