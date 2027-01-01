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

print('visible',bpy.context.scene.name,s.frame_current,'libs',len(bpy.data.libraries),'notpacked',[(im.name,im.filepath) for im in bpy.data.images if im.source=='FILE' and not im.packed_file][:6])
print('missing external',[(v)for v in bpy.utils.blend_paths(absolute=True,packed=False)if v and not Path(v).exists()][:6])
o=objects['out'];v=np.load(dest/'out.npz')['p']
p=o.modifiers[-1]
for use in [False,True]:
 p.show_viewport=use
 for i in [0,145,158,161,171]:
  s.frame_set(i)
  xyz=read(o,bpy.context.evaluated_depsgraph_get())[0];err=np.linalg.norm(xyz-v[i],axis=1).max()
  print('use',use,i,err)
  if not use:assert err<.001
