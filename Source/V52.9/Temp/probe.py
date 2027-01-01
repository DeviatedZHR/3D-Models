from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path.cwd().parent/'V52.8'/'Tools'))
from rig import *
import validate
load(dst);s={a['trial']:a for a in B.scenes}
for k in ['AR2','RR2','UR2','BR2']:
 sc=s[k];C.window.scene=sc;C.view_layer.update();r=next(o for o in sc.objects if o.type=='ARMATURE')
 print(k,len(r.pose.bones),r.name,r.animation_data,r.matrix_world)
 print(' '.join(b.name for b in r.pose.bones if b.name.startswith('DEF-')) if k=='AR2' else '')
 for b in r.pose.bones:
  if (b.matrix_basis-__import__('mathutils').Matrix.Identity(4)).magnitude if False else np.max(abs(np.array(b.matrix_basis)-np.eye(4)))>1e-4:
   print(b.name,np.round(np.rad2deg(b.matrix_basis.to_euler()[:]),1),np.round(b.location[:],3))
 if k=='AR2':
  for b in r.pose.bones:
   if b.name.endswith('.L') or not b.name.startswith('DEF-'):continue
   print(b.name,b.parent.name if b.parent else '-',np.round(np.array(b.head[:])*1000,1),np.round(np.array(b.tail[:])*1000,1))
  print("nverts",sum(len(o.data.vertices)for o in sc.objects if o.type=='MESH'))
  print([(validate.getid(o),len(o.data.vertices),len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0,[m.type for m in o.modifiers])for o in sc.objects if o.type=='MESH' and (validate.getid(o) in ['0972','Dress','0940','0937','0538','Metal','0000','0958','0938','0943'] or o.animation_data)])
  print('shape calls',[(validate.getid(o),[(b.name,b.value)for b in o.data.shape_keys.key_blocks if b.value>.001])for o in sc.objects if o.type=='MESH' and o.data.shape_keys and any(b.value>.001 for b in o.data.shape_keys.key_blocks)][:10])
