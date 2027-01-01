import bpy, numpy as np, math, json, runpy, sys, os
from pathlib import Path
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(v.parent/'base.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s;s.frame_set(1)
B=s.objects['RIG_FEMEND'].pose.bones
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def P(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(ev.data.vertices),3),'f')
 ev.data.vertices.foreach_get('co',X.ravel());M=np.array(ev.matrix_world);return 1000*(X@M[:3,:3].T+M[:3,3])

env=runpy.run_path(str(v.parent/'wind.py'))['config']()
if sys.argv[-1].isdigit():env['end']=int(sys.argv[-1])
env['skirt_log']=v/'trial2.json'
print('SK TEST',runpy.run_path(str(v/'sim2.py'))['apply'](s,env),flush=True)

