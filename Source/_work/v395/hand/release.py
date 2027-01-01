"""Residual contact in the moving chest frame. Use once after satin.py."""
import bpy,runpy,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
def apply(s):
 curve=runpy.run_path(str(p/'satin.py'))['curve']
 prev=s.frame_current;s.frame_set(1);result={}
 data=np.load(p/'release.npz')
 T=np.arange(1040,1076)
 for i,h in enumerate(('右叶','左叶','蓝缎'),8):
  o=next(o for o in s.objects if o.name.startswith('31 · '+h))
  d=data[str(i)];assert d.shape==(36,len(o.data.vertices),3)
  assert not np.any(d[[0,-1]])
  U,Q,V=np.linalg.svd(d.reshape(36,-1).astype(float),full_matrices=False)
  count=0
  for j,val in enumerate(Q):
   if val<.02:break
   amp=U[:,j]*val;w=max(np.abs(amp))
   curve(o,V[j].reshape(-1,3)*w,'领巾接触 · '+str(j+1),T,amp/w)
   count+=1
  o.data.shape_keys.update_tag();o.data.update()
  result[h]=[count,float(np.linalg.norm(d,axis=-1).max())]
 s.frame_set(prev);bpy.context.view_layer.update()
 return result
