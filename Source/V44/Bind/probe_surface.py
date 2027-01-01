"""Use original camera rays on the post-modifier mesh. Flag draw layer, orientation and interpolated normal."""
import bpy,json,sys,numpy as np
from pathlib import Path
from mathutils import Euler,Vector
import math
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from mathutils.bvhtree import BVHTree
from collar import world
src=next((p.parent).glob('*游戏运行版.blend'))
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
s=bpy.context.scene
plan=json.loads((p/'Game_receipt.json').read_text('utf8'))
results={}
for f,xy in [(1057,[(233,378),(223,375),(231,382),(246,375),(244,379),(211,375),(236,369),(239,387),(260,379)]),(1062,[(261,267),(269,268),(274,267),(278,266),(282,267),(281,271),(266,273),(276,275)])]:
 s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
 d=plan['frames'][f'zoom{f}_on']
 a,b=d['yaw'],d['pitch']
 R=Euler((math.pi*.5-b,0,a)).to_matrix();dist=1/.18
 start=Vector(d['camera']);w,h=d['w'],d['h']
 candidates=[s.objects['Game_%04d'%n] for n in [844,848,940,944,946,948,949,950,951,952,953,959,960]]
 surfaces={o.name:BVHTree.FromPolygons(world(o),[t.vertices[:] for t in o.data.polygons])for o in candidates}
 for x,y in xy:
  direction=(R@Vector(((x+.5-.5*w)*d['span']/h,(.5*h-y-.5)*d['span']/h,-dist))).normalized()
  seen=[]
  for name,mesh in surfaces.items():
   along=0
   for j in range(7):
    pt,n,k,u=mesh.ray_cast(start+along*direction,direction)
    if pt is None:break
    seen.append((round((u+along)*1000,2),name,k,round(n.dot(-direction),2)))
    along+=u+.000003
  seen.sort()
  results[f'{f}_{x}_{y}']=seen
  print(f,x,y,seen[:3],flush=True)
(p/'surface-rays-final.json').write_text(json.dumps(results,indent=1),'utf8')
