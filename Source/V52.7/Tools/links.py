from rig import *
from mathutils.bvhtree import BVHTree
def joints(sc):
 C.window.scene=sc;C.view_layer.update();dg=C.evaluated_depsgraph_get()
 trees={}
 for n in ('Metal','Seat','Pin'):
  try:ob=piece(sc,n).evaluated_get(dg)
  except StopIteration:continue
  m=ob.data;m.calc_loop_triangles()
  pts=[tuple(ob.matrix_world@v.co) for v in m.vertices]
  for tag in ([0]if n=='Metal'else [1,2,3,4] if n=='Seat' else [5]):
   faces=[tuple(f.vertices)for f in m.loop_triangles if n!='Seat' or m.attributes['MountPart'].data[f.polygon_index].value==tag]
   trees[tag]=BVHTree.FromPolygons(pts,faces,all_triangles=True)
 return {str(x)+'-'+str(y):len(trees[x].overlap(trees[y])) for x,y in [(0,1),(0,2),(1,3),(2,3),(3,4),(0,4),(0,5)]if y in trees}

