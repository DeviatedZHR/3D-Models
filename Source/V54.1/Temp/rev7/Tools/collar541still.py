from pathlib import Path
import sys,numpy as np,json,hashlib,bpy
here541=Path(__file__).resolve().parents[1];temp541=here541/'Temp'
sys.path.insert(0,str(here541.parent/'V53.16/Tools'))
import b16
sys.path.insert(0,str(here541/'Tools'))
bpy.ops.wm.open_mainfile(filepath=str(next((here541.parent/'V54/Blender').glob('*.blend'))),load_ui=False)
s=next(x for x in bpy.data.scenes if x.get('trial')=='A1')
b16.activate(s,171)
o=b16.ids(s)
dg=bpy.context.evaluated_depsgraph_get()

from studio535 import shot,engine
import collar541
for tag in ['A1','B1']:
 if tag=='B1':collar541.apply(s,o)
 engine();s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.film_transparent=False;s.render.engine='CYCLES'
 s.cycles.use_adaptive_sampling=False;s.cycles.seed=41;s.cycles.use_animated_seed=False
 for title,ang,at,width,elev in [('first',39,(0,-30,1350),443,40),('close',58,(-83,-55,1335),270,43)]:
  shot(s,temp541/f'collar{tag}{title}.png',171,ang,at,width,(672,492),10,elev)
 s.render.use_persistent_data=False

