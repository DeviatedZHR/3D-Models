from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree as BT
z=Path(__file__).resolve().parent
d=dict(np.load(z/'chest6.npz'))
names=['0940','0943','0937','0938','0939','Dress']
O,P,C,L,R,D=names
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
def calc(X,V):
 a=tree(X,t[P]);b=tree(V,t[O])
 pairs=a.overlap(b)
 if not pairs:return np.empty((0,2),'i')
 i,j=np.array(pairs).T
 h=(np.linalg.norm(X[t[P][i]][:,:,None]-V[t[O][j]][:,None],axis=-1).min((1,2))>.001)
 return np.column_stack((i[h],j[h]))
def find(fid):return d['fs'].tolist().index(fid)
def pose(i):return [d[n][i].copy()for n in names]
maps={n:match(d[P][0],d[n][0])for n in [O,C,L,R]}
if __name__=='__main__':
 op=set();ps=set();dp=set();seams=set()
 for i,f in enumerate(d['fs']):
  v,q,c,l,r,w=pose(i)
  a=calc(q,v);b=tree(v,t[O]).overlap(tree(w,t[D]))
  if len(a):
   ps.update(t[P][a[:,0]].ravel().tolist());op.update(t[O][a[:,1]].ravel().tolist())
   seams.update(tuple(z)for z in a.tolist())
  bi=sorted(set(k for m,j in b for k in t[O][m] if d[O][0,k,2]>1080))
  dp.update(bi)
  if len(a) or bi:print(f,len(a),len(b),len(bi),[(int(m),int(n)) for m,n in a],flush=True)
 print('seam triangles',seams)
 for g,ids in [(P,ps),(O,op),(O,dp)]:
  print(g)
  for idx in sorted(ids):
   c=(d[g][0,idx].round(1).tolist())
   joined=([(u,int(v[k]))for u,(m,v) in maps.items()for k in np.where(m==idx)[0]] if g==P else maps[O][0][np.where(maps[O][1]==idx)[0]].tolist())
   print(int(idx),c,joined)
