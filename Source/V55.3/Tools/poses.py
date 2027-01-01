from pathlib import Path
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('data=base/')[0])
print('fps',s.render.fps, s.render.fps_base)
import numpy as np
for f in range(0,172,4):
 s.frame_set(f);update()
 a,b=centers();d=(b-a).normalized()
 print('%3d'%f,np.round((a+b)*.5,3),np.round(d,2))
for t in [bpy.types.ActionSlots,bpy.types.ActionChannelbagFCurves]:
 print(t,[f.identifier for f in t.bl_rna.functions['new'].parameters])
