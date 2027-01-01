from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
import chestFit
from renders541 import *
T=ROOT541/'Temp'
s,o=load541('B1',next((T/'rev6').glob('*.blend')));prep(s)
for tag in sys.argv[sys.argv.index('--')+1:]:
 if tag!='old':
  if tag=='latest':s,o=load541('B1');prep(s)
  else:
   if o['0940'].modifiers[-1].name.endswith('胸侧裁片顺形'):
    s,o=load541('B1',next((T/'rev6').glob('*.blend')));prep(s)
   chestFit.apply(s,o,tag)
 for k in ['bench','render']:
  s.render.engine='BLENDER_WORKBENCH' if k=='bench' else 'CYCLES'
  sh=s.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.studio_light='paint.sl';sh.show_specular_highlight=True;sh.show_cavity=False
  s.render.resolution_percentage=100;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1
  for name,az,el,cen,w in [('main',58.12,20.76,(131.085,-41.898,1277.378),356.145),('ob',31,9,(103,-101,1278),226),('other',-52,14,(-100,-93,1270),240)]:
   shot(s,T/(tag+k+name+'.webp'),171,az,cen,w,(602,449),10,el)
 s.render.use_persistent_data=False
