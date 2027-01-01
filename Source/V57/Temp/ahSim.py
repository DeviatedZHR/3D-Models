import bpy,numpy as np,json,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree as BV
from collections import Counter
out=Path(__file__).resolve().parent
keys=['0938','0939','0940','0943','0937','0972','Dress']
data=dict(np.load(out/'ahB.npz'))
tri={k:data[k+'t']for k in keys}
a=['0938','0939','0940'];d='0943'
rest={k:data[k+'354']*1e3 for k in keys}
def get(f):
 return {k:data[k+str(f)]*1e3 for k in keys}
def contacts(v,verbose=False,extra=False):
 for k in a:
  v[d][data[k+'j']]=v[k][data[k+'i']]
 def tree(k):
  if k not in trees:trees[k]=BV.FromPolygons(v[k].tolist(),tri[k].tolist(),all_triangles=True)
  return trees[k]
 trees={}
 pairs=[(k,d)for k in a]+[(a[2],k)for k in a[:2]]
 if extra:pairs+=[(k,l)for k in a[:2]for l in ['0972','0937','Dress']]
 result={}
 for k,l in pairs:
  h=tree(k).overlap(tree(l))
  if not h:continue
  i,j=np.array(h).T;u,w=tri[k][i],tri[l][j]
  if l==d:
   i=np.linalg.norm(v[k][u][:,:,None]-v[l][w][:,None],axis=-1).min((1,2))>.001;u,w=u[i],w[i]
  if len(u):
   result[k+l]=len(u)
   if verbose:print(k,l,len(u),np.unique(u),np.unique(w))
 return result
def smooth(t):u=np.clip(t,0.,1.);return u*u*(3-2*u)
def spread(v,dx,base=None):
 for k,sign in zip(a[:2],[1,-1]):
  amp=smooth((rest[k][:,2]-1160.)/86.)*smooth((237.-abs(rest[k][:,0]))/70.)
  dis=dx[0 if sign==1 else 1]
  v[k][:]+=amp[:,None]*np.array([sign*dis,0.,0.])[None,:]
frames=[14,24,32,34,36,40,42,54,84,90,96,124,126,128,130,132,134,140,142,146,148,150,152,154,156]
if __name__=='__main__':
 for f in frames:
  print('F',f)
  for u in [0,2,4,6,8,10,15]:
   v=get(f);spread(v,(u,u));c=contacts(v,verbose=u==8)
   print(u,c)
   if not c:break
