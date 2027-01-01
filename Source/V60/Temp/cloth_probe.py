from pathlib import Path
import bpy,sys,json,numpy as np
root=Path('D:/model');base=root/'V60'
from mathutils import Matrix,Vector,Euler
bpy.ops.wm.open_mainfile(filepath=str(root/'V59/Blender/基石少女-V59-U1.blend'),load_ui=False,use_scripts=False)
s=next(q for q in bpy.data.scenes if q.get('trial')=='B1');bpy.context.window.scene=s;s.frame_set(4350)
def obj(id):return next(o for o in s.objects if o.name.startswith('K2 / '+id+'.') or o.name=='K2 / '+id)
def evaluate(o):return o.evaluated_get(bpy.context.evaluated_depsgraph_get())
exec((root/'V59/Tools/actions.py').read_text('utf8'))
dress=next(o for o in s.objects if o.name.startswith('B1 / Dress') and not o.hide_render)
group=next(m.node_group for m in dress.modifiers if m.name.startswith('Q1 · 步幅'))
for ob in (group,ks):
 print(ob.name,ob.animation_data.action,[(t.name,len(t.strips))for t in ob.animation_data.nla_tracks][-8:],flush=True)
 t=ob.animation_data.nla_tracks[-1].strips[-1]
 print([(f.data_path,f.array_index,round(min(k.co.y for k in f.keyframe_points),5),round(max(k.co.y for k in f.keyframe_points),5))for f in t.action.layers[0].strips[0].channelbag(t.action_slot).fcurves],flush=True)
for b in ks.pose.bones:
 if 'Wing' in b.name:print(b.name,b.parent.name,np.array(b.bone.head_local).round(4),np.array(b.bone.tail_local).round(4),b.rotation_mode)
for n in group.nodes:
 if n.label:print(n.type,n.label)
for o in [obj(i)for i in ['0612','0635','0658','0681','0704','0729','0752','0775','0798','0821']]+[dress]:
 print(o.name,len(o.data.vertices),[g.name for g in o.vertex_groups if 'Wing' in g.name],[(m.name,m.type)for m in o.modifiers][-5:])
