from pathlib import Path
import sys,numpy as np,json,hashlib
sys.path.insert(0,str(Path(__file__).parent))
from b16 import get16,p16,k,geom,coords,C,B
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parents[1];T=R/'Temp';A=R/'Audit'
pool=np.load(R.parent/'V53.14/Temp/showTargetsB1.npz')
ind=pool['faces'][482]-len(k.v);weights=pool['bary'][482]
az,el=np.radians([-45,25]);d=np.array([np.sin(az)*np.cos(el),-np.cos(az)*np.cos(el),np.sin(el)]);r=np.array([np.cos(az),np.sin(az),0.]);M=np.array([r,np.cross(d,r),d]).T
sample=np.load(T/'pixel16-D1-134.npz')
assert sample['sha'].item()==hashlib.sha256(p16.read_bytes()).hexdigest()
points=json.loads((A/'pixel16class.json').read_text())['data']['16.75']
s,o,_=get16('D1')
clip=o['0972'].copy()
for m in list(clip.modifiers):
 if m.type=='MASK':clip.modifiers.remove(m)
s.collection.objects.link(clip)
def bvh(p,t):return BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
fac=o['Facing'];me=fac.data
s.frame_set(171);dg=C.evaluated_depsgraph_get();p,t=geom(fac,dg)
for i in [178,181]:
 print('sym',i,np.linalg.norm(p-p[i]*[-1,1,1],axis=1).argmin())
for i in [178,181,179,*range(337,347)]:print(i,me.attributes['anchor0'].data[i].value,me.attributes['anchor1'].data[i].value,me.attributes['mix5311'].data[i].value)
for eps in [.0009]:
 me.attributes['mix5311'].data[178].value=.987
 me.attributes['mix5311'].data[181].value=.84
 for i in [178,181]:me.attributes['lay5311'].data[i].value=eps*.001
 me.update();fac.update_tag()
 for frame in [16.625,16.75]:
  s.frame_set(16,subframe=frame-16);dg=C.evaluated_depsgraph_get()
  v=coords(clip,dg);tri=v[ind];n=np.cross(tri[1]-tri[0],tri[2]-tri[0]);n=n/np.linalg.norm(n)
  p,t=geom(fac,dg);bt=bvh(p,t)
  print(eps,frame,'hit',[(label,bt.ray_cast(np.array(a['bary'])@tri,d)[3])for label,a in points.items()],'skin',len(bt.overlap(bvh(*geom(o['0972'],dg)))))
