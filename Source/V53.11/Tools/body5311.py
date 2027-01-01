"""Pose-conditioned gluteal and knee fold reshaping in bind space."""
import numpy as np
from pathlib import Path
from math import pi
def apply(sc,oo,src):
 data=np.load(Path(__file__).with_suffix('.npz'))
 def ramp(a,b):
  return '(0.5-0.5*cos(pi*min(1.0,max(0.0,(angle-%0.9f)/%0.9f))) )'%(a*pi/180,(b-a)*pi/180)
 for name in ('0972','0973'):
  o=oo[name]
  if not o.data.shape_keys:o.shape_key_add(name='Basis',from_mix=False)
  raw=np.array([v.co[:]for v in o.data.vertices])
  ratio=np.clip(.5+raw[:,0]/.065,0.,1.)
  ratio=ratio*ratio*(3.-2.*ratio)
  for side,w in [('左',ratio),('右',1-ratio)]:
   def add(key,tag,expr,links):
    positions=raw+data[key]*w[:,None]*.001
    block=o.shape_key_add(name='V53.11 · '+side+tag,from_mix=False)
    block.data.foreach_set('co',positions.astype('f').ravel())
    drive=block.driver_add('value').driver
    drive.type='SCRIPTED'
    var=drive.variables.new();var.name='angle';var.type='ROTATION_DIFF'
    for tg,b in zip(var.targets,links):tg.id=src;tg.bone_target=b
    drive.expression=expr
   add('hip' if name=='0972'else 'short','髋下承压',ramp(26.,79.),['下半身',side+'足D'])
   if name=='0972':
    links=[side+'足D',side+'ひざD']
    add('bend','膝后折叠',ramp(34,69)+'*(1-'+'(min(1.,max(0.,(angle-1.239184)/0.322885))**1.29)'+')',links)
    add('closed','膝窝贴合','(min(1.,max(0.,(angle-1.239184)/0.322885))**1.29)'+'*(1-'+ramp(89.10,94.10)+')',links)
  o.update_tag()
