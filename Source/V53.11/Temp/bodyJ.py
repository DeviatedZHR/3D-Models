from pathlib import Path
import sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/('V53.'+str(n))/'Tools')for n in range(11,4,-1)]
from base5310 import *
R=Path(__file__).resolve().parents[2]
U=R/'V53.11/Temp'
sc,oo,src=begin(p10,'X1')

def sample(o):
 dg=C.evaluated_depsgraph_get()
 v=np.zeros(3*len(o.data.vertices),'f')
 o.evaluated_get(dg).data.vertices.foreach_get('co',v)
 return v.reshape(-1,3).astype('d')*1000.
for n in ['0972','0973']:
 o=oo[n]
 for m in list(o.modifiers):
  if m.type=='MASK':o.modifiers.remove(m)
 raw=np.array([v.co[:]for v in o.data.vertices])
 D={'rest':raw*1000.}
 for f in [0,140,146,149,150,151,152,153,154,155,156,157,158,159,160,161,162,163,164,165,166,168,171]:
  activate(sc,f);C.view_layer.update()
  u=sample(o);J=np.zeros((len(u),3,3))
  for k in range(3):
   p=raw.copy();p[:,k]+=.003
   o.data.vertices.foreach_set('co',p.astype('f').ravel());o.data.update();o.update_tag();C.view_layer.update()
   J[:,:,k]=(sample(o)-u)/3.
  o.data.vertices.foreach_set('co',raw.astype('f').ravel());o.data.update();o.update_tag();C.view_layer.update()
  D['J'+str(f)]=J;D['p'+str(f)]=u
  D['angles'+str(f)]=np.array([[src.pose.bones[a].matrix.to_quaternion().rotation_difference(src.pose.bones[b].matrix.to_quaternion()).angle for a,b in [('下半身',t+'足D'),(t+'足D',t+'ひざD')]]for t in ['左','右']])
 np.savez(U/('bodyJ'+n+'.npz'),**D)
 print(n,D['angles160'],D['p160'][200],D['J160'][200])
