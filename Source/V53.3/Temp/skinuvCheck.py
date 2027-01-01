import bpy,numpy as np,sys,os
from pathlib import Path
sys.path.insert(0,str(Path('Tools').resolve()))
sys.dont_write_bytecode=True
bpy.ops.wm.open_mainfile(filepath=str(Path('Temp/all3.blend').resolve()))
sc=next(x for x in bpy.data.scenes if x.get('trial')=='S1')
bpy.context.window.scene=sc;sc.frame_set(0)
o=next(x for x in sc.objects if x.name.endswith(' / 0972'))
bpy.context.view_layer.objects.active=o
o.select_set(True)

sys.path.insert(0,str(Path('Temp').resolve()))
import skinuvModule as mod,hashlib,json,time
def digest(m):
 h=hashlib.sha256()
 for b in m.shape_keys.key_blocks:
  p=np.zeros((len(m.vertices),3),'f');b.data.foreach_get('co',p.ravel());h.update(p.tobytes())
 for n in [np.array([v.co[:]for v in m.vertices]), np.array([ed.vertices[:]for ed in m.edges]),np.array([v.vertex_index for v in m.loops]),np.array([(v.index,j.group,j.weight)for v in m.vertices for j in v.groups])]:
  h.update(n.tobytes())
 return h.hexdigest()
d=digest(o.data);before=len(bpy.data.meshes),len(bpy.data.shape_keys)
t0=time.time();m=mod.apply(o);print('UV',json.dumps(m),time.time()-t0)
print(d,digest(o.data),before,(len(bpy.data.meshes),len(bpy.data.shape_keys)))
assert digest(o.data)==d

