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

candidates=sys.argv[sys.argv.index('--')+1:]
opts=['disk','Y5','Z1']
for arg in candidates:
 if arg in opts: continue
 x=np.load((home/'Tools/field.npy')if arg=='current'else temp/(arg+'.npy'))
 for i in range(4):
  k0='V5312_bias_'+str(i);idx=0
  for n in labels:
   ob=o[n];cnt=len(ob.data.vertices);att=ob.data.attributes[k0]
   att.data.foreach_set('vector',(x[i,idx:idx+cnt]*.001).astype('f').ravel());idx+=cnt
   ob.data.update();ob.update_tag()
  assert idx==x.shape[1]
 C.view_layer.update()
 mp={}
 for frame in (156.75,157.5,158.75,159.,160.,160.25,160.5,161.25,162.):
  s.frame_set(int(frame),subframe=frame%1);dg=C.evaluated_depsgraph_get()
  v=coords(clip,dg);tri=v[srcface];p=tri.mean(1);q=k.unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
  start=p+q*.025
  vs=[];fs=[];off=0;part={}
  extras={f'Extra{i}':ob for i,ob in enumerate(add_ons(s,o)) if ob!=clip and ob not in o.values()}
  for n,ob in {**o,**extras}.items():
   if ob.hide_render or ob.get('stool5311'): continue
   u,f=geom(ob,dg)
   if not len(f) or u[:,2].min()>start[:,2].max():continue
   vs.append(u);fs.append(f+off);off+=len(u)
  bt=bvh(np.vstack(vs),np.vstack(fs))
  mp[frame]={}
  for ia,d in enumerate(dirs):
   ix=np.array([i for i in np.flatnonzero(q@d>1e-6) if bt.ray_cast(start[i],d)[0]is None],int)
   if len(ix):mp[frame][ia*15-180]=len(ix)
 print(arg,mp,'total',sum(sum(d.values()) for d in mp.values()),flush=True)
B.objects.remove(clip,do_unlink=True)