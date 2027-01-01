from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).parent))
from b12 import *
tag='Y5'if 'Y5'in sys.argv else 'Z1'
s,o,src=get12(tag,'disk' not in sys.argv)

from mathutils.bvhtree import BVHTree
import json,math
t0=time.monotonic()
# Reconstruct sample ids from the full-body triangles before the shoe clip mask.
srcface=np.load(temp/'showTargetsY5.npz')['faces'][911:1950]-len(k.v)
assert np.min(srcface)>=0
clip=o['0972'].copy()
for m in list(clip.modifiers):
 if m.type=='MASK':clip.modifiers.remove(m)
s.collection.objects.link(clip)
def bvh(p,f):
 return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
res={};diagnosis={}
a=np.radians(np.arange(-180,180,15));el=np.radians(-20)
dirs=np.stack([np.sin(a)*np.cos(el),-np.cos(a)*np.cos(el),np.full_like(a,np.sin(el))],axis=1)
faces=set()
for j in [1280]+[i for i in range(156*8,163*8+1) if i!=1280]:
 frame=j/8
 s.frame_set(j//8,subframe=(j%8)/8);dg=C.evaluated_depsgraph_get()
 v=coords(clip,dg);tri=v[srcface];p=tri.mean(1);q=k.unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
 start=p+q*.025
 vs=[];fs=[];off=0;part={}
 extras={f'Extra{i}':ob for i,ob in enumerate(add_ons(s,o)) if ob!=clip and ob not in o.values()}
 for n,ob in {**o,**extras}.items():
  if ob.hide_render or ob.get('stool5311'):continue
  u,f=geom(ob,dg)
  if not len(f) or u[:,2].min()>start[:,2].max():continue
  vs.append(u);fs.append(f+off);off+=len(u)
  if frame==160:
   part[n]=bvh(u,f),u,f
   if n in ('Dress','0940','Seat','0973','0972','Middle','Turn','Cascade'):
    print(n,'bounds',len(u),u.min(0).round(1),u.max(0).round(1),flush=True)
 bt=bvh(np.vstack(vs),np.vstack(fs))
 r={}
 for ia,d in enumerate(dirs):
  ix=np.array([i for i in np.flatnonzero(q@d>1e-6) if bt.ray_cast(start[i],d)[0]is None],int)
  if not len(ix):continue
  az=ia*15-180
  r[az]=[[int(i+911),srcface[i].tolist(),p[i].round(3).tolist()] for i in ix]
  faces.update(srcface[ix].ravel().tolist())
  if frame==160 and az==0:
   print('diagnosis',r[az],flush=True)
   for i in ix:
    ray=start[i]+np.arange(0,600,.25)[:,None]*d
    out={}
    for n in ('0973','Dress','0940','Seat','0972','Middle','Turn','Cascade'):
     if n not in part:continue
     b,u,f=part[n]
     subset=ray if n!='0972'else ray[100:]
     candidates=[b.find_nearest(pt)for pt in subset]
     m=np.argmin([a[-1]for a in candidates]);near=candidates[m];pt=np.array(near[0]);t=f[near[2]]
     out[n]=[round(float(near[-1]),3),subset[m].round(3).tolist(),pt.round(3).tolist(),t.tolist()]
    diagnosis[int(i+911)]=out
    if i==ix[0]:print('path',out,flush=True)
 res[frame]=r
 if j%8==0:print(tag,frame,'visible',[(a,len(val))for a,val in r.items()],round(time.monotonic()-t0,1),flush=True)
B.objects.remove(clip,do_unlink=True)
d=dict(method='geometry, front-facing centroids of 1039 waist triangles, 24 azimuths 15 deg apart, elevation -20, F156..163 at step 1/8; ray clearance probe mm every .25 along F160 front',frame_hits=res,skin_vertices=sorted(faces),F160_clearance=diagnosis)
(audit/('showLow'+tag+'.json')).write_text(json.dumps(d,separators=(',',':')))
print('summary',len(res),sum(bool(r)for r in res.values()),sum(len(r)for r in res.values()),max((len(e)for r in res.values()for e in r.values()),default=0),sorted(faces),round(time.monotonic()-t0,1),flush=True)
