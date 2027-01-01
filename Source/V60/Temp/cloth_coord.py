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
for k in ['0612','0635','0658','0681','0704','0729','0752','0775','0798','0821']:
 o=obj(k)
 p=np.asarray([v.co[:]for v in o.data.vertices]);q=np.asarray([v.co[:]for v in evaluate(o).data.vertices])
 print(k,o.parent.name,np.round(p.min(0),3),np.round(p.max(0),3),np.round(q.max(0),3),np.round(np.asarray(bpy.data.objects['N1 · 步行位移'].matrix_world.inverted()@o.matrix_world)[:3,:3].ravel(),2))

