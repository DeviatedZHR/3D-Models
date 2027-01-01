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
activate(sc,0)
q0,g0,b0=mesh(ob['0940'])
o1=ob['0940'];x0=body12._base(o1)
print(o1.matrix_world)
print('base error',np.max(abs(q0-x0)))
print([x.name for x in o1.data.shape_keys.key_blocks]);print([n.name for n in o1.modifiers])
for i in [161,162,163]:
    activate(sc,i)
    p,f,b=mesh(o);q,g,c=mesh(o1)
    pairs=b.overlap(c)
    if pairs:
        ids=np.unique(g[np.array(pairs)[:,1]])
        print(i,len(pairs),len(ids))
        print("xyz box",x0[ids].min(0),x0[ids].max(0),q[ids].min(0),q[ids].max(0))
        for n in ids[::max(1,len(ids)//3)]:
            print(n,x0[n].round(1),q[n].round(1),[(o1.vertex_groups[x.group].name,round(x.weight,2))for x in o1.data.vertices[int(n)].groups])

