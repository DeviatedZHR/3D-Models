"""Read-only export of the signed V54.1 B1 evaluations. No save operation."""
from pathlib import Path
import bpy,hashlib,numpy as np,time
root=Path(__file__).resolve().parent
p=next((root.parents[1]/'基石少女-V54.1-定档').glob('*.blend'))
sha=hashlib.sha256(p.read_bytes()).hexdigest()
assert sha=='a49042451d397c69163b17d47b7404322108ee8a2443cafb876eb9e635326fb1'
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=next(s for s in bpy.data.scenes if s.get('trial')=='B1')
bpy.context.window.scene=s
names={'out':'K2 / 0940.','in':'B1 / Dress','body':'K2 / 0972.','short':'K2 / 0973.','side':'K2 / Cascade.','turn':'K2 / Turn.','mid':'K2 / Middle.','flap':'K2 / 0953.'}
objects={k:next(o for o in s.objects if o.name.startswith(st)) for k,st in names.items()}
o=objects['out']
print('name count',o.name,len(o.data.vertices),o.data.users,o.users_scene, 'scale',o.scale)
print([(m.type,m.name)for m in o.modifiers])
print('vis',s.frame_start,s.frame_end,s.frame_current)
for fr in [0,145,155,161,171]:
 s.frame_set(fr)
 print(fr,np.round(np.array(o.matrix_world),6).tolist(),len(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices))
print('items',[(k,u.name) for k,u in objects.items()])