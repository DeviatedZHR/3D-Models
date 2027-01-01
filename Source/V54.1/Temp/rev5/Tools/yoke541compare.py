from pathlib import Path
import sys,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'V53.16/Tools'))
from b16 import *
sys.path.insert(0,str(Path(__file__).resolve().parent))
import yoke541take as yoke541
p16=next((Path(__file__).resolve().parents[2]/'V54/Blender').glob('*.blend'))
from studio535 import shot, engine
import hashlib
root16=Path(__file__).resolve().parents[1]
savedsha=hashlib.sha256(p16.read_bytes()).hexdigest()
for tag in ['B1']:
 bpy.ops.wm.open_mainfile(filepath=str(p16),load_ui=False);s=next(v for v in B.scenes if v.get('trial')=='A1');activate(s,171);oo=ids(s)
 if tag=='B1':yoke541.apply(s,oo)
 engine()
 s.render.image_settings.file_format='WEBP'
 s.render.image_settings.color_mode='RGBA'
 dr=oo['Dress'];skin=oo['0972']
 for ob in s.objects:
  if ob.type=='MESH' and ob not in [dr,skin]:ob.hide_render=True
 for f,a,ctr,width,pitch,name in [
   (171,0,(0,10,1335),342,0,'front'),
   (171,180,(0,10,1335),342,0,'back'),
   (37,148,(69,26,1319),237,0,'raise')]:
  activate(s,f);dg=C.evaluated_depsgraph_get()
  p,t=geom(dr,dg);v,w=geom(skin,dg)
  np.savez(root16/'Temp'/f'yoke541-final-{tag}-{name}.npz',sha=savedsha,p=p,f=t,v=v,w=w)
  shot(s,root16/'Review'/f'yoke541-final-{tag}-{name}.webp',f,a,ctr,width,(951,653),11,pitch)
 s.render.use_persistent_data=False
