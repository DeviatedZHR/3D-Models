from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from renders541 import *
label=sys.argv[-1]
s,o=load541('A1' if label=='A1' else 'B1',next((ROOT541/'Temp/rev3').glob('*.blend')) if label=='prev' else out)
import cuff541,cloth541cuff,thigh541
for m in (cuff541,cloth541cuff,thigh541):m.apply(s,o);C.view_layer.update()
prep(s);s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1
for key,f,k,yaw,pitch,span in [('fold',171,'0941',85,76,204),('cross',130,'0941',100,32,207),('lift',37,'0941',60,-50,201),('pair',171,'0942',-40,75,204),('leg',171,None,0,-15,311),('side',171,None,-40,-12,240)]:
 b16.activate(s,f);dg=C.evaluated_depsgraph_get()
 v=b16.geom(o[k],dg)[0][:297].mean(0) if k else (-89,-33,751)
 shot(s,ROOT541/f'Temp/{label}-{key}.webp',f,yaw,v,span,(500,374),8,pitch)
s.render.use_persistent_data=False
