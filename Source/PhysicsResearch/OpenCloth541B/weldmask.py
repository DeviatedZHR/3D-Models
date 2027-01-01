"""Read-only export of the signed V54.1 B1 evaluations. No save operation."""
from pathlib import Path
import bpy,hashlib,numpy as np,time
root=Path(__file__).resolve().parent
p=root/'B1-source.blend'
sha=hashlib.sha256(p.read_bytes()).hexdigest()
assert sha=='be37dcd5673c6bdc0bbd2a1a2195b368d92d036457f1513fcec6c71698d436a7'
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=next(s for s in bpy.data.scenes if s.get('trial')=='B1')
bpy.context.window.scene=s
names={'out':'K2 / 0940.','in':'B1 / Dress','body':'K2 / 0972.','short':'K2 / 0973.','side':'K2 / Cascade.','turn':'K2 / Turn.','mid':'K2 / Middle.','flap':'K2 / 0953.'}
names.update({u:'K2 / '+u+'.'for u in '0938 0939 0937 0943 0941 0942 0948 0949 0950 0952 0954 0958 0000 0009 0010'.split()})
objects={k:next(o for o in s.objects if o.name.startswith(st)) for k,st in names.items()}
objects['rim']=next(o for o in s.objects if '白裙折边'in o.name)
objects['facing']=next(o for o in s.objects if 'Facing'in o.name)
dest=root/'Temp'
dest.mkdir(exist_ok=True)
print('PROJECT',bpy.app.version_string,s.name,s.render.fps,sha)
def read(o,dg):
 e=o.evaluated_get(dg);m=e.data;p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel());t=np.array(e.matrix_world);v=(p@t[:3,:3].T+t[:3,3])*1000
 f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 a=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',a)
 return v.astype('f'),f,hashlib.sha256(a.tobytes()).hexdigest()[:12]

import sys,json
sys.path.insert(0,str(root))
from mathutils.kdtree import KDTree
for k in ['0938','0939']:
 o=objects[k];mods=list(o.modifiers)
 m=next(u for u in mods if u.type=='WELD')
 for u in mods[mods.index(m):]:u.show_viewport=False
 print(k,m.merge_threshold,m.vertex_group,[(i.type,i.name)for i in mods])
 a=set()
 for i in [0,13,37,55,85,130,155,160,171]:
  s.frame_set(i);v,f,_=read(o,bpy.context.evaluated_depsgraph_get());kt=KDTree(len(v))
  for j,p in enumerate(v):kt.insert(p,j)
  kt.balance()
  for j,p in enumerate(v):
   if len(kt.find_range(p,1000*m.merge_threshold+.12))>1:a.add(j)
 print(k,len(v),len(a),flush=True)
 np.savez(dest/(k+'_seam.npz'),indices=np.array(sorted(a),dtype='i'),f=f)
 for u in mods[mods.index(m):]:u.show_viewport=True
