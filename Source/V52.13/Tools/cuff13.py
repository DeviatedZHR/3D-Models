"""Correct compressible inner cuffs as the neutral arm approaches the waist."""
from core13 import *
from body12 import _base,smooth
from sleeve12 import spin,mesh,points
def apply(sc,ob,mm=21):
 arm=rigof(sc);activate(sc,171);report={}
 # Start with the cuff facing the jacket. The outer seam remains untouched.
 for side,sgn,parts in [('L',1.,['0938','0941','0955']),('R',-1.,['0939','0942','0956'])]:
  for n in parts:
   o=ob[n];q=points(mesh(o));p=_base(o)
   w=np.clip((282.-sgn*q[:,0])/81.,0.,1.5)*smooth((1150.-q[:,2])/92.)
   if n in ('0938','0939'):w*=smooth((245.-abs(q[:,0]))/42.)
   width=mm if side=='R' else mm*.56
   v=np.zeros_like(q);v[:,0]=w*width*sgn
   if w.max()<.01:continue
   M=spin(arm,o);inv=np.linalg.inv(M.transpose((0,2,1))@M+np.eye(3)*.0004)@M.transpose((0,2,1))
   shift=np.einsum('ijk,ik->ij',inv,v)
   key=o.shape_key_add(name='V5213 · 袖内缘松量 '+side,from_mix=False)
   key.data.foreach_set('co',np.ascontiguousarray((p+shift)*.001,'f').ravel())
   dr=key.driver_add('value').driver;dr.type='SCRIPTED'
   for label,bone,axis in [('w','Wrist','X'),('s','UpperArm_1','X'),('u','UpperArm_1','Z'),('v','Wrist','Z'),('a','UpperArm_1','Y'),('b','Wrist','Y')]:
    var=dr.variables.new();var.type='TRANSFORMS';var.name=label;t=var.targets[0];t.id=arm;t.bone_target='DEF-'+bone+'.'+side;t.transform_type='LOC_'+axis;t.transform_space='WORLD_SPACE'
   dr.expression='min(1,max(0,(.197-abs(w-s))/.022))*min(1,max(0,(u-v-.335)/.06))*min(1,max(0,(.19-abs(b-a))/.08))'
   o.data.shape_keys.update_tag();o.data.update()
   report[n]=float(w.max()*width)
 activate(sc,171)
 return report
