from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
s,o=load541('B1',out)
T=ROOT541/'Temp'

from mathutils import Vector
Q=np.load(T/'wireBase.npz');L=np.load(T/'wireLabel.npy')
cfg=np.load(T.parent/'Tools/cuff541.npz')
k='0956';f=Q[k+'f'];m=cfg['0956mix']<.5
v=Q[k];idx=np.where(m)[0]
w=Q['0942'];faces=Q['0942f'];tri=w[faces]
mask=(m[f]).all(1);ff=f[mask]
ids=np.unique(ff)
norm=lambda x:np.linalg.norm(x,axis=-1)
unit=lambda x:x/np.maximum(norm(x)[...,None],1e-12)
dot=lambda x,y:np.sum(x*y,axis=-1)
G=tri.mean(1);c=w[:297].mean(0);axis=unit(np.array([-.30,-.21,-.93]))
tr=b16.tree(w,faces)
n0=Q['0939'];F0=Q['0939f'];sleeve=b16.tree(n0,F0)
stars=b16.tree(v,f[(~m[f]).all(1)])
def test(x,name,report=False):
 p=x[ids]
 def closest(tree,p):
  res=[tree.find_nearest(Vector(pt))for pt in p]
  return np.array([np.array(a[0])for a in res]),np.array([np.array(a[1])for a in res]),np.array([a[2]for a in res]),np.array([a[3]for a in res])
 q,n,i,d=closest(tr,p);a=q-c
 ds=dot(p-q,unit(a-dot(a,axis)[:,None]*axis))
 mt=b16.tree(x,ff)
 h=np.array(b16.hits(tr,mt),int).reshape(-1,2)
 print(name,'cross',len(h),'star',len(b16.hits(stars,mt)),'sleeve',len(b16.hits(sleeve,mt)),'ds',np.percentile(d,[0,50,100]).round(2),'closest',ids[np.argmin(d)])
 if report:
  for l in [0,1,8,9,7]:
   b=L[ids]==l
   print(l,'min',np.percentile(d[b],[0,5,50,100]).round(2),'minIndex',ids[b][d[b].argmin()])
   if l in [0,1,7]:
    print(np.c_[ids[b],p[b],d[b],ds[b],i[b],q[b],n[b]][::16].round(2))
  if len(h):print('verts',np.unique(ff[h[:,1]])[:50])
for u in [0,4,7,11,15,18]:
 a=np.clip((1+.0+(v[:,1]+75)/-95),0,1)
 a=np.clip((8-v[:,1])/89,0,1)
 b=np.clip((v[:,1]+25)/58,0,1)
 q=v+a[:,None]*np.array([-0.23*u,-u,.1*u])+b[:,None]*np.array([1.,-u*.35,0])
 test(q,u,u in (0,11))

