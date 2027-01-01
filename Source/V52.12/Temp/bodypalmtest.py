import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path.cwd().parent/'V52.11/Tools'),str(Path.cwd()/'Tools')]
from core11 import *
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='B3');activate(sc,0);ob=ids(sc);ar=rigof(sc)
o=ob['0972'];m=o.data
import body12
from mathutils.bvhtree import BVHTree
def mesh(o):
    dg=C.evaluated_depsgraph_get();m=o.evaluated_get(dg).data;m.calc_loop_triangles()
    p=body12._p(m.vertices);f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
    b=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
    return p,f,b
print(body12.apply(sc,ob))

body12.palm(sc,ob)
activate(sc,160)
o1=ob['0940'];x0=body12._base(o1)
p,f,b=mesh(o)
meshes=[mesh(ob[n])[2] for n in ('Dress','Cascade','Middle','Turn','0952','0953','0973')]
key=o1.data.shape_keys.key_blocks[-1]
x,y,z=x0.T
sm=body12.smooth
w=sm((x-85.)/95.)*sm((-y-60.)/70.)*sm((985.-z)/104.)
for a in [(0,0,j)for j in (0,6,12,16,20,24,28)]+[(0,j,12)for j in (-16,-8,-4,4,8,16)]+[(j,0,12)for j in (-20,-10,10,20)]:
    q=x0+w[:,None]*np.asarray(a)
    key.data.foreach_set('co',np.asarray(q*.001,'f').ravel())
    o1.data.shape_keys.update_tag();o1.data.update();C.view_layer.update()
    p1,f1,c=mesh(o1)
    print(a,round(key.value,2),len(c.overlap(b)),[len(c.overlap(m))for m in meshes],len(c.overlap(c)))

