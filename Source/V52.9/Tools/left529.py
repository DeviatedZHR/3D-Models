"""Unilateral wave: retain the relaxed state of the opposite shoulder, sleeve and hand."""
import numpy as np
from validate import getid
def left_keys(sc):
 out=[]
 for ob in sc.objects:
  if ob.type!='MESH' or getid(ob) not in ('0972','0940','0941','0942','0943','0937','0938','0939','0956'):continue
  ks=ob.data.shape_keys
  if ks is None or 'V523_RelaxFit' not in ks.key_blocks:continue
  key=ks.key_blocks['V523_RelaxFit']
  def coords(t):
   z=np.empty((len(t.data),3),'f');t.data.foreach_get('co',z.ravel());return z
  p=coords(ks.reference_key)
  w=np.clip((p[:,0]-.085)/.020,0.,1.)
  dx=(coords(key)-coords(key.relative_key))*(w*w*(3.-2.*w))[:,None]
  if np.max(abs(dx))<1e-8:continue
  corr=ob.shape_key_add(name='529 · 左臂保留垂放',from_mix=False)
  corr.data.foreach_set('co',(p+dx).ravel());ob.data.update()
  out.append(corr)
 return out
