from pathlib import Path
import sys
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()/'Tools'))
from core11 import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
rr.load(U/'t2.blend')
sc=B.scenes[-1];activate(sc,1);ob=ids(sc)
for n in ['0940','Dress','0938']:
 o=ob[n];print(n,[(m.name,m.type,m.use_deform_preserve_volume if m.type=='ARMATURE'else '')for m in o.modifiers])
print([(n,[b.name for b in ob[n].data.shape_keys.key_blocks][-4:])for n in ['0940','0938','0937']])
def tree(n):
 o=ob[n].evaluated_get(C.evaluated_depsgraph_get());m=o.data;m.calc_loop_triangles()
 t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel())
 return BVHTree.FromPolygons(morph10.coords(m.vertices).tolist(),t.tolist(),all_triangles=True)
bs=rigof(sc).pose.bones
for f in [140,150,160]:
 activate(sc,f);skin,short=tree('0972'),tree('0973')
 buckets=[bs['Drape_946_'+str(i)+'_1']for i in (5,4,1,2)]
 loc=[b.location.copy()for b in buckets]
 for x,y in [(0,0),(10,0),(20,0),(30,0),(40,0),(50,0),(40,10),(35,20),(30,30),(35,40),(50,40)]:
  for i,b in enumerate(buckets):b.location=loc[i]+b.bone.matrix_local.to_3x3().normalized().transposed()@Vector(((1 if i%2==0 else -1)*x*.001,y*.001 if i>1 else 0.,0.))
  C.view_layer.update()
  dress=tree('Dress');p=len(skin.overlap(dress));r=len(short.overlap(dress));print(f,x,y,p,r,flush=True)
