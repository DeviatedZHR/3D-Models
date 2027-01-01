from pathlib import Path
import sys,numpy as np
sys.path.insert(0,'D:/model/V53.3/Tools')
from hits533 import *
d=np.load(T/'S0.npz');lab=d['ids'][d['part']];n=lab=='0937'
v=np.load(T/'filmS0.npy',mmap_mode='r')[:,n];t=np.load(T/'trisS0.npy',mmap_mode='r')
a=np.nonzero(n)[0][0];m=lab[t[0,:,0]]=='0937'
rig=np.load(T/'filmSeq.npz');print(rig.files)
s=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
w=[]
for side in ['L','R']:
 b,e=[rig['h'][:,rig['bn'].tolist().index('DEF-'+part+'.'+side),:]for part in ['UpperArm_1','Forearm_1']]
 w.append(s((b[:,2]-e[:,2]-abs(e[:,1]-b[:,1])*.68-97)/51))
x,y,z=v.transpose(2,0,1)
def run(lo,hi,low,top,dz):
 weight=s((abs(x)-lo)/(hi-lo))*s((z-low)/(top-low))*s((1417-z)/40)*np.where(x<0,w[1][:,None],w[0][:,None])
 p=v.copy();p[:,:,0]-=8.8*weight*np.sign(x);p[:,:,2]-=dz*weight
 r=[]
 for j in range(171):
  if not weight[j].any():continue
  u=p[j]*.001;f=t[j,m]-a;b=BVHTree.FromPolygons(u.tolist(),f.tolist(),all_triangles=True)
  h=hits(u,f,b,u,f,b,True)
  if h:r.append((j,h))
 print((lo,hi,low,top,dz),len(r),r[:10],flush=True)
for args in [(81,180,1250,1359,1.6),(81,180,1250,1359,0),(81,180,1249,1377,0),(81,180,1248,1332,1.6),(87,178,1250,1341,.7),(74,194,1250,1330,0),(90,190,1248,1355,2),(92,200,1250,1370,0)]:
 run(*args)
