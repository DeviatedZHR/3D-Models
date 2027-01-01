"""Ease short coat-side return edges; keep pinned partners and all seam vertices intact."""
import numpy as np
from sleeve12 import spin,mesh,frame,points,lengths
def apply(sc,ob):
 o=ob['0940'];arm=next(i for i in sc.objects if i.type=='ARMATURE')
 frame(sc,1);p=points(mesh(o));basis=points(o.data);report={}
 for pose,mode,pairs in [(37,'外展上举',[(93,92,1.91),(2478,2481,1.91),(2479,2480,1.87)]),(13,'肩高展臂',[(2479,2480,1.80)]),(140,'侧摆避袖',[(2487,2490,1.86)])]:
  frame(sc,pose);v=points(mesh(o));rot=spin(arm,o)
  for i,j,t in pairs:
   if mode=='侧摆避袖':
    key=o.shape_key_add(name='V5216 · 左臂后摆松量',from_mix=False)
    dr=key.driver_add('value').driver;dr.type='SCRIPTED'
    for b,n in [('s','UpperArm_1'),('e','Forearm_1')]:
     v1=dr.variables.new();v1.name=b;v1.type='TRANSFORMS';a=v1.targets[0];a.id=arm;a.bone_target='DEF-'+n+'.L';a.transform_type='LOC_Y';a.transform_space='WORLD_SPACE'
    dr.expression='max(0,min(1,(e-s-.020)/.038))'
   else:key=o.data.shape_keys.key_blocks['V5212 · '+mode+(' L'if p[i,0]>0 else ' R')]
   vec=v[j]-v[i];step=vec*max(0.,1.-t*lengths(p[i]-p[j])/lengths(vec))
   duplicate=np.flatnonzero(lengths(basis-basis[i])<.001)
   for h in duplicate:
    assert not o.data.attributes['pin50_2'].data[h].value
    shift=np.linalg.solve(rot[h],step)
    key.data[h].co+=__import__('mathutils').Vector(shift*.001*({93:2.8,2478:2.8,2479:3.7,2487:1.6}.get(i)))
   report[mode+str(i)]=round(float(lengths(step)),4)
  o.data.shape_keys.update_tag();o.data.update()
 frame(sc,0)
 return report
