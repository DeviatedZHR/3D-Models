from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree as BT
z=Path(__file__).resolve().parent
d={(k[1:]if k[0]=='v' else 'fs' if k=='frames' else k):v for k,v in np.load(z/'yc.npz').items()}
names=['0940','0943','0937','0939','Dress']
O,P,C,R,D=names
for n in names:d[n]=d[n].astype(float)*1000
def tree(v,t):return BT.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
t={n:d['t'+n] for n in names}
def hits(a,b,m,n):
 pairs=a.overlap(b)
 if not pairs:return np.empty((0,2),'i')
 i,j=np.array(pairs).T
 if n!=D:
  h=(np.linalg.norm(m[t[P][i]][:,:,None]-n0[t[O][j]][:,None],axis=-1).min((1,2))>.001)
  i,j=i[h],j[h]
 return np.column_stack((i,j))
def match(x,y):
 a=np.linalg.norm(x[:,None]-y[None,:],axis=-1)
 return np.where(a<.001)
def calc(X,V,other=O):
 a=tree(X,t[P]);b=tree(V,t[other])
 pairs=a.overlap(b)
 if not pairs:return np.empty((0,2),'i')
 i,j=np.array(pairs).T
 h=(np.linalg.norm(X[t[P][i]][:,:,None]-V[t[other][j]][:,None],axis=-1).min((1,2))>.001)
 return np.column_stack((i[h],j[h]))
def find(fid):return d['fs'].tolist().index(fid)
def pose(i):return [d[n][i].copy()for n in names]
maps={n:match(d[P][0],d[n][0])for n in [O,C,R]}

def ramp(v,a,b):
 h=min(1,max(0,(v-a)/(b-a)));return h*h*(3-2*h)
totals={}
for i,f in enumerate(d['fs']):
 v,q,c,r,w=pose(i)
 arm=r[161]-r[745];gate=ramp(arm[2],125,180)*ramp(arm[1],56,36)*ramp(v[171,0]-c[37,0],1,4)
 v[[129,126,131,167,168,169,170],0]-=4.42*gate
 w2=ramp(v[80,2]-v[2089,2],92,124)*ramp(v[105,1]-v[54,1],-31,-19)
 v[[105,106]]+=np.array([0,3,2])*w2
 v[85]+=np.array([.32,0,.87])*w2
 ia,ib=maps[O];q[ia]=v[ib]
 a=calc(q,v)
 b=calc(q,r,R)
 if len(b) and i%7==0:print(f,sorted(set(k for m,n in b for k in t[R][n].tolist())),sorted(set(k for m,n in b for k in t[P][m].tolist())))
 for k,j in a:
  totals[int(k)]=totals.get(int(k),0)+1
print(totals)
