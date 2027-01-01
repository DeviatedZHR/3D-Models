import sys,os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path.cwd()/'Tools'))
from core12 import *
from mathutils.bvhtree import BVHTree
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='T1');activate(sc,0);ob=ids(sc);ar=rigof(sc);o=ob['0939']
def data(n):
 m=ob[n].evaluated_get(C.evaluated_depsgraph_get()).data;m.calc_loop_triangles()
 p=morph10.coords(m.vertices)
 f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 return p,f,BVHTree.FromPolygons((p*.001).tolist(),f.tolist(),all_triangles=True)
def hits(a,b=None):
 p,t,g=a;q,u,h=b if b is not None else a
 j=np.array(g.overlap(h),int)
 if not len(j):return []
 if b is None:
  j=j[j[:,0]<j[:,1]]
 if not len(j):return []
 a=p[t[j[:,0]]];b=q[u[j[:,1]]]
 keep=np.linalg.norm(a[:,:,None,:]-b[:,None,:,:],axis=3).min((1,2))>.002
 return j[keep].tolist()

import relief12
print(relief12.apply(sc,ob))
s=json.load(open('../V52.11/Audit/seams11.json'))
d=Path('Temp');m=np.load(d/'T1.npz');ids=np.where(m['part']==list(m['ids']).index('0939'))[0]
t=np.load(d/'trisT1.npy',mmap_mode='r');v=np.load(d/'filmT1.npy',mmap_mode='r')
f=t[0];f=f[(f[:,0]>=ids[0])&(f[:,0]<=ids[-1])]-ids[0]
e=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0)
a,b=e.T;ln=lambda p:np.linalg.norm(p[a]-p[b],axis=1)
rest=ln(v[0,ids]);maxerr=0;summary=[];maxstretch=[];maxd=0
for i in range(171):
 activate(sc,i);p,t,g=data('0939')
 if not i:base=ln(p)
 old=ln(v[i,ids])/np.maximum(.0001,rest);new=ln(p)/np.maximum(base,.0001)
 maxstretch.append([old[rest>2].max(),new[base>2].max(),np.sum(old[rest>2]>2),np.sum(new[base>2]>2)])
 maxd=max(maxd,np.linalg.norm((p-v[i,ids]),axis=1).max())
 hit=hits((p,t,g));bad=[(x,y)for x,y in hit if np.any(np.isin(np.r_[t[x],t[y]],[596,597,601,603,604]))]
 other={n:len(hits((p,t,g),data(n)))for n in ['0972','0958','0954','0940']}
 for n in ['0943','0974']:
  j,k=np.array(s['0939_'+n]).T;q=data(n)[0];maxerr=max(maxerr,np.linalg.norm(p[j]-q[k],axis=1).max())
 if hit or sum(other.values()):summary.append((i,len(hit),len(bad),sum(other.values())))
 if bad or sum(other.values()):print(i,bad,other,flush=True)
print('summary',summary)
print('stretch',np.max(maxstretch,axis=0),np.sum(maxstretch,axis=0),'seam',maxerr,'d',maxd)

