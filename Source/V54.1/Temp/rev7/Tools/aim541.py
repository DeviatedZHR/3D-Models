from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from renders541 import *
s,o=load541('B1',next((ROOT541/'Temp/rev5').glob('*.blend')));prep(s);b16.activate(s,171);dg=C.evaluated_depsgraph_get()
s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1
for k,center,span,angles in [('hood',(0,87,1355),232,[(a,e)for e in [33,55,72]for a in [-80,-112,-148,85,135,180]]),('ring',(-295.5,-52.3,849.3),70,[(a,e)for e in [6,35,63]for a in [-55,-87,-115,-140,179,0]])]:
 for j,(a,e) in enumerate(angles):
  shot(s,ROOT541/f'Temp/cam{k}{j}.webp',171,a,center,span,(330,300),5,e)
s.render.use_persistent_data=False
