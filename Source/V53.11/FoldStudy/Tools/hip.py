"""Correct the anterior thigh and abdominal fold through hip flexion."""
from pathlib import Path
import numpy as np
def apply(sc,oo,src):
 data=np.load(Path(__file__).with_suffix('.npz'))
 for name,key in [('0972','body'),('0973','short')]:
  o=oo[name]
  raw=np.array([v.co[:]for v in o.data.vertices])
  ratio=np.clip(.5+raw[:,0]/.065,0.,1.)
  ratio=ratio*ratio*(3.-2.*ratio)
  for side,w in [('左',ratio),('右',1-ratio)]:
   block=o.shape_key_add(name='V53.11 · '+side+'髋前屈曲',from_mix=False)
   block.data.foreach_set('co',(raw+data[key]*w[:,None]*.001).astype('f').ravel())
   drv=block.driver_add('value').driver
   drv.type='SCRIPTED'
   var=drv.variables.new();var.name='a';var.type='ROTATION_DIFF'
   for tg,b in zip(var.targets,['下半身',side+'足D']):tg.id=src;tg.bone_target=b
   drv.expression='0.5-0.5*cos(pi*min(1.,max(0.,(a-0.54)/0.842)))'
  o.update_tag()
