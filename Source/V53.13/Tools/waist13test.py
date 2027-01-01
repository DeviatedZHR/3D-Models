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
for j in [160*8,0,*[i*8 for i in range(1,130)],*[i for i in range(1040,1369) if i!=1280]]:
 s.frame_set(j//8,subframe=j%8*.125);dg=C.evaluated_depsgraph_get()
 r,t=geom(o['0972'],dg);w,f=geom(piece,dg)
 tw=tree(w,f);gap=np.linalg.norm(w-r[raw['src']],axis=1)
 if not np.allclose(gap,raw['mm'],atol=.00035):print('unexpected',j/8,gap.min(),gap.max(),flush=True)
 err={'self':len(selfcheck(tw,f))}
 for lab in ['0972','0973','Dress','0940']:
  tr=tree(*geom(o[lab],dg));err[lab]=len(hits(tw,tr))
 if any(err.values()):print('flag',j/8,err,flush=True)
 out[j/8]=err
 if j%160==0:print('status',j/8,len(out),round(time.monotonic()-st,1),flush=True)
(R/'Audit/waist13check.json').write_text(json.dumps(dict(faces=len(f),rows=out)))
print('complete',len(out),sum(any(q.values())for q in out.values()),flush=True)

