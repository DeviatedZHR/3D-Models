from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from mathutils.bvhtree import BVHTree
pairs=[('0955','0941',[(0,229),(229,453)]),('0956','0942',[(471,695),(238,471)])]
def rot(v,p):
 a,b,c=np.linalg.svd((v-v.mean(0)).T@(p-p.mean(0)));return a@c
def delta(s,o):
 ans={}
 for n,cuff,parts in pairs:
  ob=o[n];X=np.array([a.co[:]for a in ob.data.vertices])*1000
  dd=np.zeros_like(X);records=[]
  for lo,hi in parts:
   x=X[lo:hi];center=x.mean(0)
   N=np.linalg.svd(x-center,False)[2][-1];N*=np.sign(N[0]*x.mean(0)[0])
   z=(x-center)@N;footprint=x-np.outer(z,N)
   H=[]
   for frame in (171,0,1,1.375,1.75,2,2.5,3,37,60,74,75,90,110,130,150,160,168):
    s.frame_set(int(frame),subframe=frame%1);dg=C.evaluated_depsgraph_get();v,t=b16.geom(ob,dg)
    w,t=b16.geom(o[cuff],dg);tree=b16.tree(w,t)
    p=v[lo:hi];R=rot(x,p);normal=N@R
    origin=(footprint-center)@R+p.mean(0)
    h=[tree.ray_cast(q+28*normal,-normal,65)[3] for q in origin]
    if None in h:raise ValueError((n,lo,frame,h.count(None)))
    H.append(28-np.array(h))
   front=np.amax(H,0)
   # fair the bed over the star instead of imprinting individual facets
   dist=np.linalg.norm(footprint[None]-footprint[:,None],axis=2)
   kernel=np.exp(-dist**2/(2*4**2));kernel/=kernel.sum(1)[:,None]
   front=kernel@front
   # Keep the relief while bending the mounting surface to the sleeve.
   relief=np.where(z< -1.8, (z+1.8)*.33-1.8,z)
   target=front+.55+relief-relief.min()
   dd[lo:hi]=np.outer(target-z,N)
   records.append([lo,hi,float(np.min(front)),float(np.max(front)),float(np.max(np.ptp(H,axis=0)))])
  print(n,records,flush=True);ans[n]=dd
 np.savez(ROOT541/'Tools/fair541.npz',**ans)
def apply(s,o):
 changes=np.load(ROOT541/'Tools/fair541.npz')
 for n in changes.files:
  ob=o[n]
  if ob.data.users>1:ob.data=ob.data.copy()
  for a,vec in zip(ob.data.vertices,changes[n]):
   if np.any(vec!=0):a.co=np.array(a.co)+vec*.001
  if ob.data.shape_keys:
   ks=ob.data.shape_keys.key_blocks
   print('keys',n,len(ks),list(ks.keys())[:4])
   for key in ks:
    x=np.empty(len(key.data)*3,'f')
    key.data.foreach_get('co',x)
    key.data.foreach_set('co',(x+changes[n].astype('f').ravel()*.001))
  ob.data.update();ob.update_tag();ob['cuff_fixture']='V54.1 | 局部贴合袖筒、保留四尖凸棱'
if __name__=='__main__':
 s,o=load541();delta(s,o);apply(s,o)
 from star541 import values
 for f in (171,37,130,160):
  s.frame_set(f);print(f);values(o,C.evaluated_depsgraph_get())
