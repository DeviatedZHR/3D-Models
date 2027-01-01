from pathlib import Path
import sys,time
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R.parent/'V53.12/Tools'))
from b12 import *
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'Tools'))
s,o,src=get12('Z1')
from mathutils.bvhtree import BVHTree
import json,math
import waist13
piece=waist13.apply(s,o,src)
print('extra',[(o.name,len(o.data.vertices))for o in add_ons(s,o)],flush=True)
s.frame_set(0);dg=C.evaluated_depsgraph_get()
r,t=geom(o['0972'],dg);w,f=geom(piece,dg)
raw=np.load(R/'Tools/waist13fields.npz')
print('actual gap',np.percentile(np.linalg.norm(w-r[raw['src']],axis=1),[0,1,10,25,50,100]),len(w),len(f),flush=True)
a=r[t].mean(1)
tf=t[(a[:,2]>=940)&(a[:,2]<1180)&(abs(a[:,0])<174)]
pool=np.load(R.parent/'V53.12/Temp/showTargetsY5.npz')['faces'][911:1950]-len(k.v)
print('sample pool',len(pool),len(tf),flush=True)
ang=np.radians(np.arange(-180,180,15));dirs={}
for el in [-20,-35,-50]:
 b=np.radians(el)
 dirs[el]=np.stack([np.sin(ang)*np.cos(b),-np.cos(ang)*np.cos(b),np.full_like(ang,np.sin(b))],axis=1)
st=time.monotonic();out={};covered=[]
for j in [1280,*[i for i in range(156*8,163*8+1)if i!=1280]]:
 s.frame_set(j//8,subframe=j%8*.125);dg=C.evaluated_depsgraph_get()
 r,t=geom(o['0972'],dg);w,f=geom(piece,dg)
 vs=[];fs=[];off=0
 extras={f'Extra{i}':ob for i,ob in enumerate(add_ons(s,o)) if ob not in o.values()}
 for key,ob in {**o,**extras}.items():
  if ob.hide_render or ob.get('stool5311'):continue
  p0,t0=geom(ob,dg)
  if len(t0)==0 or p0[:,2].min()>r[pool,2].max():continue
  vs.append(p0);fs.append(t0+off);off+=len(p0)
 tw=tree(np.vstack(vs),np.vstack(fs))
 samples=r[tf];p=samples.mean(1);n=k.unit(np.cross(samples[:,1]-samples[:,0],samples[:,2]-samples[:,0]))
 pos=p+.025*n
 E={};total=0
 for el,dv in dirs.items():
  alerts={}
  for ai,d in enumerate(dv):
   ix=np.flatnonzero(n@d>1.e-6);total+=len(ix)
   miss=[int(i)for i in ix if tw.ray_cast(pos[i],d)[0] is None]
   if miss:alerts[ai*15-180]=miss
  E[el]=alerts
 out[j/8]=E
 if j%8==0:print('at',j/8,len(out),total,[sum(len(u)for u in e.values())for e in E.values()],round(time.monotonic()-st,1),flush=True)
(R/'Audit/waist13low.json').write_text(json.dumps(dict(method='1664 face centers facing viewer Z 940..1180 mm, all dressed geometry with waist facing. Excludes seat',rows=out)))
print('complete',len(out),sum(any(q.values())for q in out.values()),flush=True)
