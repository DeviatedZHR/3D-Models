from pathlib import Path
import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath=str(Path('V59/Blender/基石少女-V59-U1.blend').resolve()),load_ui=False,use_scripts=False)
s=next(x for x in bpy.data.scenes if x.get('trial')=='B1');bpy.context.window.scene=s;s.frame_set(354)
for o in s.objects:
 if o.hide_render or o.type!='MESH':continue
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.data
 v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get("co",v);m0=np.asarray(e.matrix_world);v=(v.reshape(-1,3)@m0[:3,:3].T+m0[:3,3])*1000
 if len(v)==0:continue
 if (v[:,2].max()>960 and v[:,2].min()<1350 and v[:,1].min()<-100 and max(v[:,0].min(),-v[:,0].max())<110) or '丝带'in o.name:
  print(o.name,len(o.data.vertices),len(v),v.min(0).round(1),v.max(0).round(1),[m.name for m in o.data.materials][:5],[m.name for m in o.modifiers],[m.name for m in o.vertex_groups][:12])
