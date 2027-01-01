from pathlib import Path
import bpy,sys,numpy as np,json,hashlib
from mathutils.bvhtree import BVHTree
from mathutils import Vector
v=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
path=Path(args[0]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
for sc in list(bpy.data.scenes):
 if sc!=s:bpy.data.scenes.remove(sc)
bpy.data.orphans_purge(do_recursive=True)

o=next(o for o in s.objects if o.name.startswith('35 · 肩缝'));m=o.data
P=np.array([v.co for v in m.vertices])*1000;F=np.array([t.vertices for t in m.loop_triangles]);T=BVHTree.FromPolygons(P,F,all_triangles=True)
for i,j in T.overlap(T):
 if i<j and not set(F[i])&set(F[j]):
  print(i,j,F[i],F[j],P[F[i]].mean(0),P[F[j]].mean(0))
