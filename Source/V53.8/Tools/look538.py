import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ctx538 import *
import master538
from studio535 import engine,shot
s,oo,src=begin();master538.update(s,oo,src)
for f in (37,157):
 for i in (0,.08,.14,.18,.22,.25,.27,.3,.35,.4,.5,.6,.78,.9,1):
  for dr in oo['0940'].data.shape_keys.animation_data.drivers:
   if 'V53.8' in dr.data_path:dr.driver.expression=str(i)
  oo['0940'].data.shape_keys.update_tag()
  _,t,h=chk(s,oo,f)
  print(f,i,[(q[0],q[1])for q in h],flush=True)
for dr in oo['0940'].data.shape_keys.animation_data.drivers:
 if 'V53.8' in dr.data_path:dr.driver.expression='1.0'
oo['0940'].data.shape_keys.update_tag()
engine();s.render.image_settings.file_format='WEBP'
for i,prm in enumerate([(171,40,(0,-89,1251),406,(844,678)),(160,68,(0,-214,553),432,(760,550)),(171,90,(0,-48,1250),457,(814,678))]):
 shot(s,U8/('first'+str(i)+'.webp'),*prm,7)

