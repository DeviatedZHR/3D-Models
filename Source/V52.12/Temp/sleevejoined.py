import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path.cwd()/'Tools'),str(Path.cwd().parent/'V52.11/Tools')]
from core11 import *
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='B3');activate(sc,0);ob=ids(sc);ar=rigof(sc)
ns=['0937','0938','0939','0940','0943','0974']
from sleeve12 import apply
from mathutils.bvhtree import BVHTree
print(apply(sc,ob))
import body12
print(body12.apply(sc,ob))
s=json.load(open(D/'Audit/seams11.json'))
allnames=ns+['0958','0954','0000','0972','Dress']
w=np.load(D/'Temp/B3.npz');ii=list(w['ids']);part=w['part'];ff=w['f'];edge={}
for n in ns:
 t=ff[part[ff[:,0]]==ii.index(n)]-np.where(part==ii.index(n))[0][0];edge[n]=np.unique(np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]],axis=0),axis=1),axis=0)
for f in range(171):
 activate(sc,f);dg=C.evaluated_depsgraph_get();p={};t={};tree={}
 for n in allnames:
  m=ob[n].evaluated_get(dg).data; p[n]=morph10.coords(m.vertices)
  m.calc_loop_triangles();t[n]=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t[n].ravel())
  tree[n]=BVHTree.FromPolygons(p[n].tolist(),t[n].tolist(),all_triangles=True)
 if f==0:rest=p
 metric=[];hi=[]
 for n in ns:
  i,j=edge[n].T
  ln=lambda r:np.linalg.norm(r[n][i]-r[n][j],axis=1)
  a=ln(rest);r=ln(p)/np.maximum(.0001,a)
  metric.append(int(((a>2)&(r>2)).sum()));hi.append(round(float(r[a>2].max()),2))
 err=0
 for k,h in s.items():
  n,m=k.split('_');i,j=np.array(h).T;err=max(err,np.linalg.norm(p[n][i]-p[m][j],axis=1).max())
 hit={}
 for j,n in enumerate(allnames):
  if n in ['0972','Dress']:continue
  for m in allnames[j:]:
   if m not in ['0972','Dress','0958'] or n==m:continue
   q=np.array(tree[n].overlap(tree[m]),int)
   if not len(q):continue
   if n==m:q=q[q[:,0]<q[:,1]]
   if not len(q):continue
   u=p[n][t[n][q[:,0]]];v=p[m][t[m][q[:,1]]]
   filt=(np.linalg.norm(u[:,:,None,:]-v[:,None,:,:],axis=3).min((1,2))>.002)
   if filt.any():hit[n+'/'+m]=int(filt.sum())
 a,b=ar.pose.bones['DEF-UpperArm_1.R'],ar.pose.bones['DEF-Forearm_1.R'];r=round((a.head.y-b.head.y)*1000,3)
 if hit or err>.001 or f in [0,1,13,25,37,85,120,130,150,160]:print(f,r,sum(metric),round(max(hi),2),round(err,4),hit,flush=True)
 if hit or f in [0,1,13,25,37,85,120,130,150,160]:np.savez(Path.cwd()/('Temp/sleeve'+str(f)+'.npz'),**p,**{'f'+n:v for n,v in t.items()})

