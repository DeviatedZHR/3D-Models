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
from sleeves import bind
from verify import tree,selfhit
for k in ['0938','0939']:
 o=objects[k]
 for level in [.25,.21,.18,.15,.12]:
  bind(o,k,'joint',level,12)
  bad=[]
  for i in np.arange(28,37.05,.25):
   s.frame_set(int(i),subframe=float(i%1));dg=bpy.context.evaluated_depsgraph_get()
   x,f,h=read(o,dg)
   b=tree(x,f)
   for a,j in b.overlap(b):
    if a<j and not set(f[a])&set(f[j]):
     bad.append(i)
     if len(bad)==1:
      ids=np.unique(f[[a,j]]);e=np.load(dest/(k+'.npz'))['p'][-1,ids]
      print(k,level,ids,'rest',np.mean(e,0).round(2),x[ids].mean(0).round(2))
  print(k,level,len(bad),bad[:6],flush=True)
  if not bad:break