from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).parent))
if 'B1' in sys.argv:
 sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'V53.14/Tools'))
 from b14 import *
 get15=get14
else:from b16 import *
dest15=Path(__file__).resolve().parents[1]
tag='B1'if 'B1'in sys.argv else 'D1'
s,o,src=get16();folder=temp/('study_'+hashlib.sha256(p16.read_bytes()).hexdigest()[:10])

from mathutils.bvhtree import BVHTree
import json,math
t0=time.monotonic()
# Reconstruct sample ids from the full-body triangles before the shoe clip mask.
pool=np.load(dest15.parent/'V53.14'/'Temp/showTargetsB1.npz')['faces']
weights=np.load(dest15.parent/'V53.14'/'Temp/showTargetsB1.npz')['bary'][:911]
ids0=np.arange(911)
srcface=pool[ids0]-len(k.v)
assert len(srcface)==911 and weights.shape==(911,3)
assert np.min(srcface)>=0
clip=o['0972'].copy()
for m in list(clip.modifiers):
 if m.type=='MASK':clip.modifiers.remove(m)
s.collection.objects.link(clip)
def bvh(p,f):
 return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)

els=[0,25,40,60,-20,-35,-50];azs=list(range(-180,180,15))
ang=np.array([(a,l) for l in els for a in azs])
a,e=np.radians(ang).T
dirs=np.stack([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)],1)
frames={};hits=[];verts=set()
extras={f'Extra{i}':ob for i,ob in enumerate(add_ons(s,o)) if ob!=clip and ob not in o.values()}
objects={**o,**extras}
wa=[n for n,ob in objects.items() if ob.get('waist13') or ob.get('waist15')]
if tag in ('B1','D1'):
 assert len(wa)==1 and not objects[wa[0]].hide_render,wa
print(tag,'shoulder',len(ang),'waist',wa,flush=True)
from collections import Counter
record=[];missing=[];counts=Counter()
for i in range(1369):
 f=folder/f'{i}.visible'
 for _ in range(320):
  if f.exists():break
  time.sleep(.5)
 row=json.loads(f.read_text())
 if not row['flags']:continue
 frame=i/8
 s.frame_set(i//8,subframe=(i%8)/8);dg=C.evaluated_depsgraph_get()
 vs=[];fs=[];off=0;names=[];limits=[]
 for name,ob in objects.items():
  if ob.hide_render or ob.get('stool5311'):continue
  u,t=geom(ob,dg)
  if not len(t):continue
  vs.append(u);fs.append(t+off);off+=len(u);names.append(name);limits.append(len(t))
 bt=bvh(np.vstack(vs),np.vstack(fs))
 limits=np.cumsum(limits)
 with np.load(folder/f'{i}.npz')as z:origins=(z['pos']+z['n']*.025).tolist()
 for ia,idx in row['flags']:
  hit=bt.ray_cast(origins[idx],dirs[ia].tolist())
  if hit[0] is None:
   missing.append([frame,ia,idx]);continue
  name=names[int(np.searchsorted(limits,hit[2],side='right'))]
  counts[name]+=1
  record.append([frame,ia,idx,name,hit[3]])
 if len(record)%10==0:print(i,len(record),len(missing),flush=True)
out=dict(blockers=dict(counts),seen=missing,tested=len(record)+len(missing),occluded=record,elapsed=time.monotonic()-t0)
(dest15/'Audit/vis16Full.json').write_text(json.dumps(out))
print(counts,len(missing),flush=True)
