from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from renders541 import *
label=sys.argv[-1]
s,o=load541('A1' if label=='A1' else 'B1',next((ROOT541/'Temp/rev5').glob('*.blend')) if label in ('before','A1') else out)
import ring541,hood541,cloth541hood
for m in (ring541,hood541,cloth541hood):m.apply(s,o);C.view_layer.update()
prep(s);s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1
for key,f,yaw,pitch,center,span in [
 ('hood',171,85,33,(5,90,1365),147),
 ('hood2',171,-80,31,(0,85,1360),210),
 ('backhood',171,160,40,(0,78,1355),315),
 ('hoody',37,84,34,(0,80,1353),242),
 ('ring',171,-58,39,(-293,-55,847),60),
 ('ring2',171,-105,7,(-293,-55,847),70),
 ('ring3',171,-18,22,(-293,-55,847),58),
 ('finger',37,-68,12,None,104),
 ('finger2',130,-69,25,None,122),
 ('finger3',160,-17,57,None,114)]:
 if center is None:
  b16.activate(s,f);dg=C.evaluated_depsgraph_get()
  center=b16.geom(o['0845'],dg)[0].mean(0)
  if label=='before':np.save(ROOT541/f'Temp/camera{key}.npy',center)
  else:center=np.load(ROOT541/f'Temp/camera{key}.npy')
 shot(s,ROOT541/f'Temp/{label}-{key}.webp',f,yaw,center,span,(450,360),7,pitch)
s.render.use_persistent_data=False
