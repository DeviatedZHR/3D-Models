from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b16 import *
s,o,_=get15('C1')
ob=o['Facing'];m=ob.data
l=m.attributes['lay5311'];r=m.attributes['mix5311']
for i in [133,138,141,175,177,178,179,181]:
 print(i,l.data[i].value,r.data[i].value,[m.attributes['anchor'+str(j)].data[i].value for j in range(4)])
import math
from mathutils.bvhtree import BVHTree
pool=np.load(home.parent/'V53.14/Temp/showTargetsB1.npz')
idx=pool['faces'][482]-len(k.v)
clip=o['0972'].copy()
for mod in list(clip.modifiers):
 if mod.type=='MASK':clip.modifiers.remove(mod)
s.collection.objects.link(clip)
a,b=np.radians([-45,25]);D=np.array([np.sin(a)*np.cos(b),-np.cos(a)*np.cos(b),np.sin(b)])
backup={i:l.data[i].value for i in range(len(l.data))}
for f in (16.625,16.75):
 s.frame_set(int(f),subframe=f%1);dg=C.evaluated_depsgraph_get()
 tri=coords(clip,dg)[idx];ori=pool['bary'][482]@tri
 n=np.cross(tri[1]-tri[0],tri[2]-tri[0]);n=n/np.linalg.norm(n)
 skin=tree(*geom(o['0972'],dg))
 print(f,ori,idx,n,flush=True)
 for opt in ((),(141,),(178,179),(141,178,179),(175,141),(175,141,178,179),(175,141,177,178,179,181)):
  good=[]
  for scale in ([1] if not opt else [.15,.3,.5,.7,.8,.9,1.05,1.1,1.3,1.5,2,3]):
   for i in [175,141,177,178,179,181]:
    l.data[i].value=backup[i]*(scale if i in opt else 1)
   m.update();ob.update_tag();C.view_layer.update()
   dg=C.evaluated_depsgraph_get();p,t=geom(ob,dg)
   bt=tree(p,t)
   passray=[int(bt.ray_cast((ori+ep*n).tolist(),D.tolist())[0]is not None)for ep in [.001,.005,.025,.05]]
   if not opt:print('base',passray)
   if passray[2]:good.append((scale,sum(passray),len(hits(bt,skin))))
  print(opt,good)
