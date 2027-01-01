import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from skin13base import *
from studio535 import engine,shot
import skin13
sc,oo,src=get12('Z1')
engine();sc.render.image_settings.file_format='WEBP'
for o in sc.objects:
 if o.type=='MESH' and not o.hide_render and o not in [oo['0972'],oo['Dress']]:o.hide_render=True
for tag in ['Z1','A1']:
 if tag=='A1':ob=skin13.apply(sc,oo,src)
 for j,(f,a,e,length) in enumerate([(171,90,0,425),(37,90,0,387),(130,-90,0,446),(160,90,0,447),(37,-125,4,320),(37,55,0,330),(171,-90,0,435)]):
  activate(sc,f);dg=C.evaluated_depsgraph_get()
  mask=(z>=1190)&(z<=1366);pts=geom(oo['Dress'],dg)[0][mask]
  ctr=(pts.max(0)+pts.min(0))/2
  if j==4:ctr=ctr+np.array([-32,43,8])
  if j==5:ctr=ctr+np.array([52,-39,0])
  shot(sc,O/('skin13'+tag+'-'+str(j)+'.webp'),f,a,tuple(ctr),length,(824,712),10,e)
 sc.render.use_persistent_data=False

