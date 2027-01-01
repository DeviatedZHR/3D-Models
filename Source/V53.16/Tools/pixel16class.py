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
pts={'482':weights, '503':pool['bary'][503]}
for label,res,x,y in [('4K',2160,2264,538),('1080',1080,1134,269),('blocked4K',2160,2283,540)]:
 center=(sample['o']-np.array([0,0,1340]))@M
 p=(np.array([x+.5-res*8/9,res/2-y-.5])*360/res)-center[:2]
 pts[label]=np.linalg.solve(np.c_[sample['source'][:,:2],np.ones(3)].T,np.r_[p,1])
print(pts)
s,o,_=get16('D1')
clip=o['0972'].copy()
for m in list(clip.modifiers):
 if m.type=='MASK':clip.modifiers.remove(m)
s.collection.objects.link(clip)
def bvh(ob,dg):
 p,t=geom(ob,dg)
 return BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
def ray(q,axis):
 return {key:tree.ray_cast(q.tolist(),axis.tolist())[3]for key,tree in trees.items()}
def near(q):return {key:tree.find_nearest(q.tolist())[3] for key,tree in trees.items()}
def protected(h):
 return h['0937']is not None and all(h[k]is None or h[k]>=h['0937']-.001 for k in ['0938','0939','0940','0943'])
res={'sha':sample['sha'].item(),'data':{}}
for frame in [171.,16.625,16.75,57.25,57.375]:
 s.frame_set(int(frame),subframe=frame%1);dg=C.evaluated_depsgraph_get()
 trees={k:bvh(o[k],dg)for k in ['0937','0938','0939','0940','0943','Facing','Dress']}
 v=coords(clip,dg)
 tri=v[ind];n=np.cross(tri[1]-tri[0],tri[2]-tri[0]);n=n/np.linalg.norm(n);up=np.array([0.,0.,1.])
 allp=np.einsum('ijk,ij->ik',v[pool['faces'][:911]-len(k.v)],pool['bary'][:911])
 rec=res['data'][str(frame)]={}
 for label,wt in pts.items():
  q=wt@tri
  probes=ray(q,n);upright=ray(q,up);surface=near(q);camera=ray(q,d)
  sd=np.linalg.norm(allp-q,axis=1)
  a=rec[label]=dict(bary=wt.tolist(),world=q.tolist(),distNearestPool=float(np.min(sd)),vertical=upright,normal=probes,nearest=surface,camera=camera,static_selection=protected(upright) and protected(probes))
  qlist=[]
  for i in range(-8,9):
   for j in range(-8,9):
    test=wt+np.array([i,j,-i-j])*.01
    if min(test)<0:continue
    loc=test@tri
    h=ray(loc,n);g=ray(loc,up)
    qlist.append([int(protected(h)and protected(g)),int(h['0937']is not None),int(h['Facing']is not None),int(any(k is not None for k in h.values())),int(any(k is not None for k in g.values()))])
  a['nearby']=np.sum(qlist,axis=0).tolist()+[len(qlist)]
  if frame in [171.,16.75]:print(frame,label,'xyz',q.round(2),'pool',min(sd),'near',a['nearby'],'dist',round(surface['Facing'],4),'normal',probes,'up',upright)
(A/'pixel16class.json').write_text(json.dumps(res,indent=1),'utf8')

