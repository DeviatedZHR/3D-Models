"""Check hardware joints by intersections of subassemblies. No cloth contact forces."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig import *
from mathutils.bvhtree import BVHTree
load(dst)
report={'sha256':sha(dst),'labels':{'0':'metal','1':'left','2':'right','3':'bridge','4':'pin'},'triangle_pairs':{}}
for sc in B.scenes:
 k=sc['trial']
 if k[1] not in 'KP':continue
 C.window.scene=sc;sc.frame_set(1);C.view_layer.update()
 dg=C.evaluated_depsgraph_get()
 trees={}
 for n in ('Metal','Seat'):
  ob=piece(sc,n).evaluated_get(dg);m=ob.data;m.calc_loop_triangles()
  pts=[tuple(ob.matrix_world@v.co)for v in m.vertices]
  for part in ([0]if n=='Metal'else [1,2,3,4]):
   faces=[tuple(f.vertices)for f in m.loop_triangles if not part or m.attributes['MountPart'].data[f.polygon_index].value==part]
   trees[part]=BVHTree.FromPolygons(pts,faces,all_triangles=True)
 hits={str(x)+'-'+str(y):len(trees[x].overlap(trees[y])) for x,y in [(0,1),(0,2),(1,3),(2,3),(3,4),(0,4)]}
 print(k,hits)
 report['triangle_pairs'][k]=hits
if '--verify' in args:assert report==json.loads((D/'Audit/mount.json').read_bytes())
else:dump(D/'Audit/mount.json',report)
