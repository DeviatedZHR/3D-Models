import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from b14 import *
from studio535 import engine,shot
sc,o,src=get14('B1',True)
engine();sc.render.image_settings.file_format='WEBP'
for ob in sc.objects:
 if ob.type=='MESH' and ob not in [o['0972'],o['Dress']]and not ob.hide_render:ob.hide_render=True
for a in [90,20,-142]:
 shot(sc,temp/(str(a)+'test.webp'),171,a,(0,-18,1265),407,(576,572),6,0)
sc.render.use_persistent_data=False
