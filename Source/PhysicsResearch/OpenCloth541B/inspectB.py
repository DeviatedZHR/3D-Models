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
objects={k:next(o for o in s.objects if o.name.startswith(st)) for k,st in names.items()}
dest=root/'Temp'
dest.mkdir(exist_ok=True)
print('PROJECT',bpy.app.version_string,s.name,s.render.fps,sha)
def read(o,dg):
 e=o.evaluated_get(dg);m=e.data;p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel());t=np.array(e.matrix_world);v=(p@t[:3,:3].T+t[:3,3])*1000
 f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 a=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',a)
 return v.astype('f'),f,hashlib.sha256(a.tobytes()).hexdigest()[:12]
import json
v=[]
for o in s.objects:
 if o.type!='MESH' or o.hide_render: continue
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 b=read(o,bpy.context.evaluated_depsgraph_get())[0]
 if not len(b):continue
 v.append([o.name,len(o.data.vertices),len(b),b.min(0).round().astype(int).tolist(),b.max(0).round().astype(int).tolist(),len(o.vertex_groups),len(o.modifiers),[a.name for a in o.data.materials if a][:3]])
(root/'inventory.json').write_text(json.dumps(v,ensure_ascii=False),'utf8')
print(len(v),'visible meshes',s.render.engine,s.camera)
for k in ['0009','0972','0940','0943','0937','0938','0939','0953']:
 o=next((u for u in s.objects if u.type=='MESH' and k in u.name),None)
 if o:print(k,o.name,'keys',len(o.data.shape_keys.key_blocks)if o.data.shape_keys else '-',o.matrix_world.translation[:])
