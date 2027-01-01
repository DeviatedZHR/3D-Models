from pathlib import Path
import sys
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()/'Tools'))
from core11 import *
from rig11 import levels
from mathutils.bvhtree import BVHTree
rr.load(U/'t3.blend');s=B.scenes[-1];activate(s,1);ob=ids(s)
o=ob['0940']
for m in list(o.modifiers):
 if m.type=='SMOOTH':m.show_viewport=False
def read(n):
 w=ob[n].evaluated_get(C.evaluated_depsgraph_get());m=w.data;m.calc_loop_triangles()
 t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel())
 return morph10.coords(m.vertices),t
def tree(m):
 return BVHTree.FromPolygons(m[0].tolist(),m[1].tolist(),all_triangles=True)
p,f=read('0940');e=np.unique(np.sort(np.concatenate([f[:,(0,1)],f[:,(0,2)],f[:,(1,2)]]),1),axis=0)
x,y,z=p[e].mean(1).T;dist=lambda a:np.linalg.norm(a[e[:,1]]-a[e[:,0]],axis=1)
e=e[(abs(x)>=70)&(abs(x)<=200)&(z>=1150)&(z<1390)&(dist(p)>2)];rest=dist(p)
activate(s,37)
skin=tree(read('0972'));dress=tree(read('Dress'));coll=tree(read('0937'))
a=fit=morph10.coords(o.data.shape_keys.key_blocks[0].data)
key=o.shape_key_add(name='test',from_mix=False);key.value=1.
x,y,z=a.T
for length in [15,23,32,42,52,65]:
 for center in [1095,1125,1155,1185]:
  w=levels((abs(x)-14)/70)*np.exp(-((z-center)/115)**2)
  b=a.copy();b[:,2]+=w*length
  morph10.update(key.data,b);o.data.shape_keys.update_tag();o.data.update();C.view_layer.update()
  v=read('0940');q=tree(v);r=dist(v[0])/rest
  print(length,center,(r>2).sum(),round(r.max(),3),round(np.quantile(r,.95),3),len(skin.overlap(q)),len(dress.overlap(q)),len(coll.overlap(q)),flush=True)
