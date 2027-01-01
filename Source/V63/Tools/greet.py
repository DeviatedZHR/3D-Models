"""Evaluate only the primary poses. The entire X1 secondary layer is detached in memory."""
from pathlib import Path
import numpy as np,json,bpy,hashlib,time
base=Path(__file__).resolve().parents[1];old=base.parent/'V62'
file=old/'Blender/基石少女-V62-X2.blend'
a=json.loads((old/'Audit/build-X2.json').read_bytes());assert a['sha256']==hashlib.sha256(file.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
s=next(x for x in bpy.data.scenes if x.get('trial')=='B1');bpy.context.window.scene=s
objects=sorted([o for o in s.objects if o.type=='MESH' and not o.hide_render],key=lambda o:o.name)
parts=json.loads((old/'Temp/parts-X1.json').read_bytes())
assert [p[0]for p in parts]==[o.name for o in objects]
remove=a['response']['actions'];muted=[]
for o in [*bpy.data.objects,*bpy.data.node_groups,*bpy.data.shape_keys]:
 ad=o.animation_data
 if not ad:continue
 for t in list(ad.nla_tracks):
  if any(st.action and st.action.name in remove for st in t.strips):
   assert all(st.action.name in remove for st in t.strips)
   muted.extend(st.action.name for st in t.strips);ad.nla_tracks.remove(t)
print('muted',muted,flush=True)
assert set(muted)==set(remove)
root=old.parent
import math
from math import radians
from mathutils import Vector,Matrix,Euler
def obj(id):return next(o for o in s.objects if o.name.startswith('K2 / '+id+'.') or o.name=='K2 / '+id)
def evaluate(o):return o.evaluated_get(bpy.context.evaluated_depsgraph_get())
def update():bpy.context.view_layer.update()
def tool(n):return (old/'Tools'/(n+'.py')).read_text('utf8')
exec(tool('actions'));exec(tool('mesh'));exec((base/'Tools/takesPose.py').read_text('utf8'))
carrier=bpy.data.objects['N1 · 步行位移']
pose=install_pose63(5700,384)
print('pose only',pose,flush=True)

p=base/'Temp'
x=np.lib.format.open_memmap(p/'greet.npy',mode='w+',dtype='f',shape=(384,108102,3))
t0=time.time()
for i in range(384):
 s.frame_set(5700+i);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
 for o,(name,l,h,*_)in zip(objects,parts):
  q=o.evaluated_get(g);m=q.data
  v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
  M=np.array(q.matrix_world,dtype='f');x[i,l:h]=v@M[:3,:3].T+M[:3,3]
 if i%64==0:print(i,time.time()-t0,flush=True)
x.flush()

