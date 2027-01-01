import numpy as np,bpy,json
from pathlib import Path
bpy.ops.wm.open_mainfile(filepath=str(Path('Blender/V53.3-基石少女.blend').resolve()))
sc=bpy.context.scene;sc.frame_set(0);bpy.context.view_layer.update()
o=next(o for o in sc.objects if o.name.endswith(' / 0972'))
m=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
v=np.array([m.matrix_world@pt.co for pt in m.data.vertices])*1000
print(o.name,o.matrix_world,len(v))
a=np.load('Temp/S1.npz')
print('base error',abs(v-a['v'][0][a['ids'][a['part']]=='0972']).max(),[u.name for u in o.modifiers])
ar=next(o for o in sc.objects if o.type=='ARMATURE')
bones={b.name:np.array([ar.matrix_world@b.head,ar.matrix_world@b.tail])*1000 for b in ar.pose.bones}
print('names',[k for k,b in bones.items() if b[0,0]>406 and b[0,2]<1005][:35])
print('keys',len(o.data.shape_keys.key_blocks))
g=np.zeros((len(v),len(o.vertex_groups)))
for pt in o.data.vertices:
 for u in pt.groups:g[pt.index,u.group]=u.weight
np.savez('ProbeX/j.npz',bones=list(bones.values()),tags=list(bones),names=[b.name for b in o.vertex_groups],weights=g)
