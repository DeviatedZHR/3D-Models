from __future__ import annotations
import bpy,numpy as np,forge,validate
from pathlib import Path
def xyz(ob):
 me=ob.data
 def coords(v):
  a=np.empty((len(v),3),'f');v.foreach_get('co',a.ravel());return a.astype('d')
 if not me.shape_keys:return coords(me.vertices)*[1000,-1000,1000]
 k=me.shape_keys;t=coords(k.reference_key.data)
 for a in k.key_blocks[1:]:
  if not a.mute and a.value:t+=a.value*(coords(a.data)-coords(a.relative_key.data))
 return t*[1000,-1000,1000]


def shift(ob,delta):
 me=ob.data
 def update(v):
  a=np.empty((len(v),3),'f')
  v.foreach_get('co',a.ravel())
  a[:,1]-=(delta*.001).astype('f')
  v.foreach_set('co',a.ravel())
 update(me.vertices)
 if me.shape_keys:
  for k in me.shape_keys.key_blocks:update(k.data)
  me.shape_keys.update_tag()
 me.update()
def ss(q):
 a=np.clip(q,0,1);return a*a*(3-2*a)
def profile(q,n,level):
 x,d,z=q.T;u=abs(x)
 mag=[0,7.,10.,13.4][level]
 loft=ss((z-1257)/50)*ss((1366-z)/42)
 lat=np.exp(-(u/53)**3)*ss((90-u)/30)
 move=mag*ss((d-16)/25)*loft*lat
 if n=='0972':
  return move*(.76+.22*ss(u/28))
 if n=='Dress':return move
 d0=102-.62*(z-1314)-.012*np.maximum(0,z-1329)**2
 # compress layers in depth while retaining principal silhouette
 t=np.maximum(0,(d-d0)/18.)
 return move*np.maximum(0,1.-t)
def apply(sc,level):
 result={}
 with np.load(Path(__file__).with_suffix('.npz'),allow_pickle=False) as lib:
  fields={k:lib[k] for k in lib}
 for ob in sc.objects:
  if ob.type!='MESH':continue
  n=validate.getid(ob)
  if n not in fields and n!='Metal':continue
  q=xyz(ob)
  if n=='Metal':
   z=q[:,2];h=z-1326.
   step=-.119*np.maximum(0,h)*ss(h/5)
   assert not np.any(step[forge.labels(ob.data)==0])
  else:
   step=fields[n]*([0,7.,10.,13.4][level]/13.4)
   if n=='0937':
    # Tuck the outer fold under the -X wing where the moving shoulder would lift it.
    x,d,z=q.T
    M=ss((-x-37)/18)*ss((90+x)/18)*ss((z-1297)/18)*ss((1356-z)/17)*ss((d+.55*(z-1321)-103)/13)
    step-=6.1*M
    # Lift the leading fold and ease the return, to separate the two central creases.
    step[217]+=.34;step[218]-=.45;step[215]+=.1
   assert not np.any(step[abs(q[:,0])>=90])
  shift(ob,step)
  result[n]=[round(float(np.min(step)),4),round(float(np.max(step)),4)]
 bpy.context.view_layer.update()
 return result

