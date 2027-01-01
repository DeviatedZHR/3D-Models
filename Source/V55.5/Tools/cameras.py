from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
import numpy as np
exec((base/'Tools/dolly.py').read_text('utf8'))
print(len(bpy.data.actions))
for a in bpy.data.actions:
 if a.name.startswith(('N1','M1')):print(a.name,[sl.identifier for sl in a.slots],a.frame_range[:])
print('cam',s.camera.name,s.camera.data.animation_data.action.name,s.camera.animation_data.action.name)
q=[]
for i in (0,22,72,105,140,171):
 s.frame_set(360+i);ang,sz,mid,el=frame(i);R=Euler((radians(90-el),0.,radians(ang)),'XYZ').to_matrix()
 v=Vector(mid)+R@Vector((0,0,2.8))
 q.append((i,(s.camera.matrix_world.translation-v).length,abs(s.camera.data.ortho_scale-sz)))
print(q)
assert max(max(a,b)for i,a,b in q)<.00001
