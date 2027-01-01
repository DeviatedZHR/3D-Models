import bpy,json,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parent/'v39/base.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
r=s.objects['RIG_FEMEND'];B=r.pose.bones
obj={}
for t in [1,25,818,941]:
 s.frame_set(t);bpy.context.view_layer.update()
 F={}
 for k in B:
  n=k.name
  F[n]=dict(parent=k.parent.name if k.parent else '',M=np.array(k.matrix).tolist(),m=np.array(k.bone.matrix_local).tolist(),basis=np.array(k.matrix_basis).tolist(),head=k.head[:],tail=k.tail[:],q=k.rotation_quaternion[:],p=k.location[:],constraints=[(c.type,c.influence,getattr(c,'subtarget','')) for c in k.constraints])
 obj[t]=F
obj['world']=np.array(r.matrix_world).tolist()
obj['keyed']=sorted({c.data_path for l in r.animation_data.action.layers for st in l.strips for bg in st.channelbags for c in bg.fcurves})
(p/'rig.json').write_text(json.dumps(obj),'utf8')
