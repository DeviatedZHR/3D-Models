from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).parent))
if 'C1' in sys.argv:
 sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'V53.15/Tools'))
 from b14 import *
 get16=get14
else:from b16 import *
dest15=Path(__file__).resolve().parents[1]
tag='C1'if 'C1'in sys.argv else 'D1'
s,o,src=get16(tag,'source'in sys.argv)

from mathutils.bvhtree import BVHTree
import json,math
t0=time.monotonic()
# Reconstruct sample ids from the full-body triangles before the shoe clip mask.
pool=np.load(dest15.parent/'V53.14'/'Temp/showTargetsB1.npz')['faces']
ids0=np.r_[np.arange(911,1950),np.arange(7010,len(pool))]
srcface=pool[ids0]-len(k.v)
assert len(srcface)==1267
assert np.min(srcface)>=0
clip=o['0972'].copy()
for m in list(clip.modifiers):
 if m.type=='MASK':clip.modifiers.remove(m)
s.collection.objects.link(clip)
def bvh(p,f):
 return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)

els=[-20,-35,-50];azs=list(range(-180,180,15))
ang=np.array([(a,l) for l in els for a in azs])
a,e=np.radians(ang).T
dirs=np.stack([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)],1)
frames={};hits=[];verts=set()
extras={f'Extra{i}':ob for i,ob in enumerate(add_ons(s,o)) if ob!=clip and ob not in o.values()}
objects={**o,**extras}
wa=[n for n,ob in objects.items() if ob.get('waist13') or ob.get('waist15')]
if tag in ('C1','D1'):
 assert len(wa)==1 and not objects[wa[0]].hide_render,wa
print(tag,'low views',len(ang),'waist',wa,flush=True)
for j in range(156*8,163*8+1):
 frame=j/8
 s.frame_set(j//8,subframe=(j%8)/8);dg=C.evaluated_depsgraph_get()
 # Match the representation and barycentric interpolation of the full-frame lattice.
 v=coords(clip,dg).astype('f');tri=v[srcface];p=np.einsum('ijk,ij->ik',tri,np.full((len(tri),3),1/3));q=k.unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
 start=p+q*.025
 vs=[];fs=[];off=0;count=0
 for n,ob in objects.items():
  if ob.hide_render or ob.get('stool5311'):continue
  u,f=geom(ob,dg)
  if not len(f) or u[:,2].min()>start[:,2].max():continue
  if n in wa:count+=len(u)
  vs.append(u);fs.append(f+off);off+=len(u)
 if tag in ('C1','D1'):assert count>0
 bt=bvh(np.vstack(vs),np.vstack(fs))
 pts=start.tolist();r=[]
 for ia,d in enumerate(dirs.tolist()):
  ix=np.array([i for i in np.flatnonzero(q@d>1e-6) if bt.ray_cast(pts[i],d)[0]is None],int)
  if len(ix):
   hits.append([frame,ang[ia].tolist(),ids0[ix].tolist()])
   verts.update(srcface[ix].ravel().tolist())
  upper=int(np.sum(ix<1039));r.append([upper,len(ix)-upper])
 frames[frame]=r
 if j%8==0:
  print(tag,frame,'visible',np.array(r).reshape(3,24,2).max(1).tolist(),round(time.monotonic()-t0,1),flush=True)
B.objects.remove(clip,do_unlink=True)
d=dict(method='Blender, front-facing centroids of 1039 waist triangles and 228 lower waist triangles. F156..163 at step 1/8.',waist_vertices=count,angles=ang.tolist(),rows=frames,flags=hits,skin_vertices=sorted(verts))
(dest15/'Audit'/('showLow'+tag+'.json')).write_text(json.dumps(d,separators=(',',':')))
a=np.array(list(frames.values())).reshape(57,3,24,2)
for g in [a[...,0],a[...,1],a.sum(-1)]:
 print('summary',g.max((0,2)).tolist(),(g.max(2)>0).sum(0).tolist(),(g>0).sum((0,2)).tolist(),flush=True)
