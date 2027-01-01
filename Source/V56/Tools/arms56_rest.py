"""Read P1 calibrated pose only. blender -b --factory-startup --disable-autoexec -P V56/Tools/arms56_rest.py."""
from pathlib import Path
import bpy,json,numpy as np
base=Path(__file__).resolve().parents[1]
p=base.parent/'V55.6/Blender/基石少女-V55.6-P1.blend'
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=next(x for x in bpy.data.scenes if x.get('trial')=='B1');bpy.context.window.scene=s;s.frame_set(354);bpy.context.view_layer.update()
src=next(o for o in s.objects if o.type=='ARMATURE' and len(o.pose.bones)==833)
data={}
for pb in src.pose.bones:
 n=pb.name
 if n.startswith(('上半身','首','頭','下半身','左','右')) and len(n)<7:
  a=dict(parent=pb.parent.name if pb.parent else '', head=list(pb.bone.head_local),pose=list(pb.head),pose_R=np.asarray(pb.matrix.to_3x3()).tolist(), rest_R=np.asarray(pb.bone.matrix_local.to_3x3()).tolist(),local_R=np.asarray(pb.matrix_basis.to_3x3()).tolist())
  data[n]=a
(base/'Tools/arms56_rest.json').write_text(json.dumps(data,ensure_ascii=False),'utf8')
print('wrote',len(data))
