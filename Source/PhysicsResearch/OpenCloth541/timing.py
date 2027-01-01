"""Read-only export of the signed V54.1 B1 evaluations. No save operation."""
from pathlib import Path
import bpy,hashlib,numpy as np,time
root=Path(__file__).resolve().parent
p=root/'基石少女-V54.1-叠裙修正试验.blend'
sha=hashlib.sha256(p.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=next(s for s in bpy.data.scenes if s.get('trial')=='B1')
bpy.context.window.scene=s
names={'out':'K2 / 0940.','in':'B1 / Dress','body':'K2 / 0972.','short':'K2 / 0973.','side':'K2 / Cascade.','turn':'K2 / Turn.','mid':'K2 / Middle.','flap':'K2 / 0953.'}
objects={k:next(o for o in s.objects if o.name.startswith(st)) for k,st in names.items()}
dest=root/'Temp'
dest.mkdir(exist_ok=True)
print('PROJECT',bpy.app.version_string,s.name,s.render.fps,sha)
def read(o,dg):
 e=o.evaluated_get(dg);m=e.data;p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel());t=np.array(e.matrix_world);v=(p@t[:3,:3].T+t[:3,3])*1000
 f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 a=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',a)
 return v.astype('f'),f,hashlib.sha256(a.tobytes()).hexdigest()[:12]

import csv
o=objects['out'];mod=o.modifiers[-1]
samples=[]
for stage in [-1,0,1,2]:
 for flag in ([True,False] if stage%2 else [False,True]):
  mod.show_viewport=flag
  s.frame_set(129)
  for i in range(130,172):
   t=time.perf_counter()
   s.frame_set(i)
   v=read(o,bpy.context.evaluated_depsgraph_get())[0]
   sec=(time.perf_counter()-t)*1000
   if stage>=0:samples.append([stage,int(flag),i,round(sec,4)])
with open(root/'Results'/'timing.csv','w',newline='')as f:
 w=csv.writer(f); w.writerow(['round','active','frame','ms']);w.writerows(samples)
for flag in [0,1]:
 x=[item[3] for item in samples if item[1]==flag]
 print(flag,len(x),np.percentile(x,[25,50,75,95]),np.mean(x))
