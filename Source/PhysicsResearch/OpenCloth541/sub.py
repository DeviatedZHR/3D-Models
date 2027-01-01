"""Read-only export of the signed V54.1 B1 evaluations. No save operation."""
from pathlib import Path
import bpy,hashlib,numpy as np,time
root=Path(__file__).resolve().parent
p=next((root.parents[1]/'基石少女-V54.1-定档').glob('*.blend'))
sha=hashlib.sha256(p.read_bytes()).hexdigest()
assert sha=='a49042451d397c69163b17d47b7404322108ee8a2443cafb876eb9e635326fb1'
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
t=time.perf_counter()
# Actual subframes, no interpolation of vertices. Stream them in the branch to limit peak RAM.
import sys
q=int(sys.argv[-2]);n=int(sys.argv[-1])
sub=dest/'sub';sub.mkdir(exist_ok=True)
for j in range(1368-n+q,-1,-n):
 if j%8==0:continue
 loc=sub/(str(j)+'.npz')
 if loc.exists():continue
 s.frame_set(j//8,subframe=(j%8)/8);dg=bpy.context.evaluated_depsgraph_get()
 a={}
 for k,o in objects.items():
  v,f,h=read(o,dg);a[k]=v;a[k+'_f']=f
 np.savez(loc,**a,sha=sha)
 if j%80<2*n:print(j,round(time.perf_counter()-t,2),flush=True)
print('done',time.perf_counter()-t)