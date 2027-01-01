"""Independently compare the evaluated B1 greeting on all original M1 frames."""
import bpy,hashlib,numpy as np,json
from pathlib import Path
base=Path(__file__).resolve().parents[1]
def check(f):
 bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
 s=next(o for o in bpy.data.scenes if o.get('trial')=='B1');bpy.context.window.scene=s
 obs=sorted([o for o in s.objects if o.type=='MESH' and not o.hide_render],key=lambda o:o.name)
 result={}
 for j in range(180,355):
  s.frame_set(j);dg=bpy.context.evaluated_depsgraph_get()
  h=hashlib.sha256()
  for o in obs:
   t=o.evaluated_get(dg);v=np.empty(len(t.data.vertices)*3,'f')
   t.data.vertices.foreach_get('co',v)
   h.update(o.name.encode('utf8'));h.update(np.asarray(t.matrix_world,'f').tobytes());h.update(v.tobytes())
  result[j]=h.hexdigest()
  if j%40==0:print(f.name,j,flush=True)
 return result
files=[base.parent/'V55.4/Blender/基石少女-V55.4-M1.blend',base/'Blender/基石少女-V55.5-N1.blend']
a,b=map(check,files);changed=[j for j in a if a[j]!=b[j]]
(base/'Audit/inherit.json').write_text(json.dumps(dict(files=[hashlib.sha256(f.read_bytes()).hexdigest() for f in files],M1=a,N1=b,changed=changed),indent=1),'utf8')
print('changed',changed,flush=True);assert not changed
